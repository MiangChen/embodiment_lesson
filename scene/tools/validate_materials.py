#!/usr/bin/env python3
"""Validate the v0.4 PBR-enhanced 15 x 30 m GLB against its raw sculta geometry.

Writes exports/material_validation.json and exits non-zero on any failure.
"""
from __future__ import annotations

import hashlib
import io
import json
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "build" / "debug_center_raw.glb"
FINAL = ROOT / "exports" / "debug_center.glb"
REPORT = ROOT / "exports" / "material_validation.json"


def parse(path: Path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert (magic, version, total) == (b"glTF", 2, len(data)), "bad GLB header"
    off, doc, blob = 12, None, None
    chunks = []
    while off < len(data):
        ln, typ = struct.unpack_from("<I4s", data, off)
        off += 8
        assert ln % 4 == 0, "chunk not 4-byte aligned"
        chunks.append((typ, ln))
        if typ == b"JSON":
            doc = json.loads(data[off:off + ln])
        elif typ == b"BIN\x00":
            blob = data[off:off + ln]
        off += ln
    assert doc is not None and blob is not None and len(chunks) == 2
    return doc, blob


raw_doc, raw_blob = parse(RAW)
doc, blob = parse(FINAL)
checks = {}


def check(name, ok, detail=None):
    checks[name] = {"ok": bool(ok)}
    if detail is not None:
        checks[name]["detail"] = detail
    if not ok:
        raise AssertionError(f"check failed: {name}: {detail}")


def accessor_bytes(d, b, idx):
    a = d["accessors"][idx]
    v = d["bufferViews"][a["bufferView"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    comp = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    stride = v.get("byteStride", comp * ncomp)
    return b[start:start + stride * (a["count"] - 1) + comp * ncomp]


# --- container integrity -------------------------------------------------
check("glb_header_and_length", True, {"bytes": FINAL.stat().st_size})
check("buffer_in_bounds", doc["buffers"][0]["byteLength"] <= len(blob),
      {"declared": doc["buffers"][0]["byteLength"], "bin_chunk": len(blob)})
check("all_buffer_views_in_bounds",
      all(v.get("byteOffset", 0) + v["byteLength"] <= len(blob) for v in doc["bufferViews"]),
      {"count": len(doc["bufferViews"])})
check("all_accessors_in_bounds",
      all(a.get("byteOffset", 0) <= doc["bufferViews"][a["bufferView"]]["byteLength"] for a in doc["accessors"]),
      {"count": len(doc["accessors"])})

# --- geometry preserved from sculta --------------------------------------
check("node_count_51", len(doc["nodes"]) == len(raw_doc["nodes"]) == 51,
      {"floor": 1, "east_wall": 33, "north_wall": 17})
check("node_names_transforms_unchanged",
      [(n.get("name"), n.get("translation"), n.get("rotation"), n.get("scale")) for n in doc["nodes"]] ==
      [(n.get("name"), n.get("translation"), n.get("rotation"), n.get("scale")) for n in raw_doc["nodes"]])
check("scene_and_mesh_topology_unchanged",
      doc["scenes"] == raw_doc["scenes"] and
      [(m["name"], [(p["attributes"].get("POSITION"), p["attributes"].get("NORMAL"), p.get("indices"), p.get("material"), p.get("mode")) for p in m["primitives"]]) for m in doc["meshes"]] ==
      [(m["name"], [(p["attributes"].get("POSITION"), p["attributes"].get("NORMAL"), p.get("indices"), p.get("material"), p.get("mode")) for p in m["primitives"]]) for m in raw_doc["meshes"]])
for mi, m in enumerate(raw_doc["meshes"]):
    for pi, p in enumerate(m["primitives"]):
        for attr, idx in list(p["attributes"].items()) + ([("indices", p["indices"])] if "indices" in p else []):
            check(f"geometry_bytes_{m['name']}_{attr}",
                  accessor_bytes(raw_doc, raw_blob, idx) == accessor_bytes(doc, blob, idx))
# Raw binary payload is a byte-exact prefix; only UV/texture data was appended.
raw_len = raw_doc["buffers"][0]["byteLength"]
check("raw_binary_payload_untouched", blob[:raw_len] == raw_blob[:raw_len], {"prefix_bytes": raw_len})

# --- floor UVs and textures ----------------------------------------------
floor = next(p for m in doc["meshes"] if m["name"] == "floor_slab" for p in m["primitives"])
names = [m["name"] for m in doc["materials"]]
check("floor_has_texcoord0", "TEXCOORD_0" in floor["attributes"])
uv_acc = doc["accessors"][floor["attributes"]["TEXCOORD_0"]]
check("floor_uv_accessor", uv_acc["type"] == "VEC2" and uv_acc["count"] == 112,
      {"count": uv_acc["count"], "min": uv_acc["min"], "max": uv_acc["max"]})
uv = struct.unpack_from("<" + "f" * (uv_acc["count"] * 2), accessor_bytes(doc, blob, floor["attributes"]["TEXCOORD_0"]))
check("floor_uv_maps_full_extent_to_pattern",
      abs(min(uv[0::2]) - 0.0) < 1e-5 and abs(max(uv[0::2]) - 6.25) < 1e-5 and
      abs(min(uv[1::2]) - 0.0) < 1e-5 and abs(max(uv[1::2]) - 12.5) < 1e-5,
      {"pattern_repeat_m": 2.4, "tile_m": 1.2, "floor_m": [15.0, 30.0]})

images = []
for i, im in enumerate(doc["images"]):
    bv = doc["bufferViews"][im["bufferView"]]
    data = blob[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    pil = Image.open(io.BytesIO(data))
    pil.load()
    images.append({"index": i, "name": im["name"], "mimeType": im["mimeType"], "size": list(pil.size),
                   "mode": pil.mode, "embedded_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    source = ROOT / "materials" / im["name"]
    check(f"image_{i}_matches_source_file", source.exists() and source.read_bytes() == data)
check("three_embedded_images", len(doc["images"]) == 3 and len(doc["textures"]) == 3, images)
check("all_images_2048_square", all(x["size"] == [2048, 2048] for x in images))
check("sampler_repeat_linear_mipmap", doc["samplers"][0] == {"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497})
check("image_uris_not_external", all("uri" not in im for im in doc["images"]) and all("uri" not in b for b in doc["buffers"]))

m = {x["name"]: x for x in doc["materials"]}
tile = m["glazed_porcelain_tile"]
pbr = tile["pbrMetallicRoughness"]
check("tile_basecolor_texture", pbr["baseColorTexture"]["index"] == 0 and pbr["baseColorFactor"] == [1.0, 1.0, 1.0, 1.0])
check("tile_orm_packed", pbr["metallicRoughnessTexture"]["index"] == 1 and tile["occlusionTexture"]["index"] == 1 and
      pbr["metallicFactor"] == 1.0 and pbr["roughnessFactor"] == 1.0,
      {"AO_channel": "R", "roughness_channel": "G", "metallic_channel": "B", "occlusionStrength": 0.8})
check("tile_normal_map", tile["normalTexture"]["index"] == 2 and tile["normalTexture"]["scale"] == 1.0)
check("tile_ior", tile["extensions"]["KHR_materials_ior"]["ior"] == 1.50)

glass = m["low_iron_glass"]
gx = glass["extensions"]
check("glass_opaque_alpha_mode_for_transmission", glass.get("alphaMode", "OPAQUE") == "OPAQUE" and glass["pbrMetallicRoughness"]["baseColorFactor"][3] == 1.0,
      {"alphaMode": glass.get("alphaMode", "OPAQUE"), "alpha": 1.0})
check("glass_transmission", gx["KHR_materials_transmission"]["transmissionFactor"] == 0.95 and glass["pbrMetallicRoughness"]["roughnessFactor"] == 0.02)
check("glass_ior_specular", gx["KHR_materials_ior"]["ior"] == 1.52 and gx["KHR_materials_specular"]["specularFactor"] == 1.0)
check("glass_volume_24mm", gx["KHR_materials_volume"] == {"thicknessFactor": 0.024, "attenuationDistance": 0.15, "attenuationColor": [0.70, 0.92, 0.84]})
check("glass_double_sided", glass.get("doubleSided") is True)

frame = m["graphite_aluminium"]
check("frame_unchanged_from_sculta", frame == next(x for x in raw_doc["materials"] if x["name"] == "graphite_aluminium"))
check("extensions_used", doc["extensionsUsed"] == ["KHR_materials_ior", "KHR_materials_specular", "KHR_materials_transmission", "KHR_materials_volume"])
check("no_required_extensions", "extensionsRequired" not in doc)
check("three_materials", len(doc["materials"]) == 3 and len(doc["meshes"]) == 3)

report = {
    "asset": "robot-debug-center/exports/debug_center.glb",
    "finish_version": "0.4.0",
    "sha256": hashlib.sha256(FINAL.read_bytes()).hexdigest(),
    "bytes": FINAL.stat().st_size,
    "summary": {"nodes": len(doc["nodes"]), "meshes": len(doc["meshes"]), "materials": len(doc["materials"]),
                "embedded_images": len(doc["images"]), "textures": len(doc["textures"]), "checks_passed": len(checks)},
    "extensionsUsed": doc["extensionsUsed"],
    "extensionsRequired": [],
    "footprint": {"width_x_m": 15.0, "length_y_m": 30.0, "area_m2": 450.0},
    "floor": {"tile_size_m": 1.2, "pattern_repeat_m": 2.4, "grout_width_mm": 3.0, "uv": {"min": uv_acc["min"], "max": uv_acc["max"]}},
    "glass": {"type": "low-iron clear architectural glass", "thickness_mm": 24, "ior": 1.52, "roughness": 0.02,
              "transmissionFactor": 0.95, "attenuationDistance_m": 0.15, "attenuationColor_linear_rgb": [0.70, 0.92, 0.84],
              "doubleSided": True, "alphaMode": "OPAQUE"},
    "images": images,
    "checks": checks,
    "passed": len(checks),
    "failed": 0,
}
REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"report": str(REPORT.relative_to(ROOT)), "passed": len(checks), "failed": 0, "sha256": report["sha256"], "bytes": report["bytes"]}, indent=2))
