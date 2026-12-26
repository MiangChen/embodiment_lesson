#!/usr/bin/env python3
"""Upgrade the raw sculta GLB with production PBR finishes.

Geometry is NOT rebuilt here: all positions, normals, indices, node transforms and
part names from sculta are preserved. This pass only adds material data:

  * floor_slab: planar world-space UVs + embedded porcelain-tile albedo, normal
    and ORM textures (1.20 m tiles, 2.40 m seamless pattern), IOR 1.50;
    UV origin is anchored to the south-west floor corner for the 15 x 30 m shell
  * low_iron_glass: physically based clear glass - transmission, IOR 1.52,
    specular, 24 mm volume with subtle iron-green attenuation
  * graphite_aluminium: keeps sculta's dark anodised metal finish

Usage: python3 tools/enhance_materials.py [raw.glb] [out.glb]
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW = ROOT / "build" / "debug_center_raw.glb"
DEFAULT_OUT = ROOT / "exports" / "debug_center.glb"
TEXTURES = ROOT / "materials"

TILE_M = 1.20
PATTERN_M = 2.40
# Raw sculta GLB is glTF Y-up: world X is width, world Z is the 30 m length.
FLOOR_XMIN, FLOOR_ZMIN = -7.5, -15.0

IMAGES = [
    ("porcelain_tile_basecolor.jpg", "image/jpeg", "porcelain_tile_basecolor"),
    ("porcelain_tile_orm.png", "image/png", "porcelain_tile_orm"),
    ("porcelain_tile_normal.png", "image/png", "porcelain_tile_normal"),
]
TEX_BASE, TEX_ORM, TEX_NORMAL = 0, 1, 2


def read_glb(path: Path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and total == len(data), "not a valid GLB 2.0"
    off = 12
    doc = None
    blob = b""
    while off < len(data):
        ln, typ = struct.unpack_from("<I4s", data, off)
        off += 8
        chunk = data[off:off + ln]
        off += ln
        if typ == b"JSON":
            doc = json.loads(chunk)
        elif typ == b"BIN\x00":
            blob = chunk
    assert doc is not None and blob, "GLB is missing JSON or BIN chunk"
    return doc, bytearray(blob)


def write_glb(path: Path, doc, blob: bytes):
    doc["buffers"][0]["byteLength"] = len(blob)
    js = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    bin_chunk = blob + b"\x00" * ((4 - len(blob) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bin_chunk)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON"))
        f.write(js)
        f.write(struct.pack("<I4s", len(bin_chunk), b"BIN\x00"))
        f.write(bin_chunk)


def append_aligned(blob: bytearray, data: bytes, align: int = 4) -> int:
    pad = (-len(blob)) % align
    if pad:
        blob.extend(b"\x00" * pad)
    offset = len(blob)
    blob.extend(data)
    return offset


def add_uvs(doc, blob):
    """Add TEXCOORD_0 to the floor primitive; planar projection in world metres."""
    material_names = [m.get("name", "") for m in doc["materials"]]
    tile_mat_index = material_names.index("glazed_porcelain_tile")
    added = 0
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            if prim.get("material") != tile_mat_index:
                continue
            assert "TEXCOORD_0" not in prim["attributes"], "raw GLB already has floor UVs"
            acc = doc["accessors"][prim["attributes"]["POSITION"]]
            bv = doc["bufferViews"][acc["bufferView"]]
            assert acc["componentType"] == 5126 and acc["type"] == "VEC3"
            stride = bv.get("byteStride", 12)
            start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            uv = bytearray()
            for i in range(acc["count"]):
                x, _y, z = struct.unpack_from("<fff", blob, start + i * stride)
                u = (x - FLOOR_XMIN) / PATTERN_M
                v = (z - FLOOR_ZMIN) / PATTERN_M
                uv.extend(struct.pack("<ff", u, v))
            off = append_aligned(blob, bytes(uv))
            doc["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(uv), "target": 34962})
            doc["accessors"].append({
                "bufferView": len(doc["bufferViews"]) - 1,
                "componentType": 5126,
                "count": acc["count"],
                "type": "VEC2",
                "min": [min(struct.unpack_from("<ff", uv, i * 8)[0] for i in range(acc["count"])),
                        min(struct.unpack_from("<ff", uv, i * 8)[1] for i in range(acc["count"]))],
                "max": [max(struct.unpack_from("<ff", uv, i * 8)[0] for i in range(acc["count"])),
                        max(struct.unpack_from("<ff", uv, i * 8)[1] for i in range(acc["count"]))],
            })
            prim["attributes"]["TEXCOORD_0"] = len(doc["accessors"]) - 1
            added += 1
    assert added == 1, f"expected exactly one floor primitive, got {added}"
    return added


def embed_textures(doc, blob):
    doc.setdefault("samplers", [])
    doc.setdefault("images", [])
    doc.setdefault("textures", [])
    sampler_index = len(doc["samplers"])
    doc["samplers"].append({"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497})
    info = []
    for filename, mime, tex_name in IMAGES:
        data = (TEXTURES / filename).read_bytes()
        off = append_aligned(blob, data)
        doc["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data)})
        doc["images"].append({"bufferView": len(doc["bufferViews"]) - 1, "mimeType": mime, "name": filename})
        doc["textures"].append({"sampler": sampler_index, "source": len(doc["images"]) - 1, "name": tex_name})
        info.append({"name": filename, "mimeType": mime, "bytes": len(data)})
    return info


def upgrade_materials(doc):
    names = [m.get("name") for m in doc["materials"]]
    glass = doc["materials"][names.index("low_iron_glass")]
    # Physically clear low-iron architectural glass. KHR transmission is alpha
    # coverage 1.0 (OPAQUE) per the glTF specification; alphaMode BLEND is removed.
    glass.pop("alphaMode", None)
    glass.pop("alphaCutoff", None)
    glass["doubleSided"] = True
    glass["pbrMetallicRoughness"] = {
        "baseColorFactor": [0.955, 0.985, 0.965, 1.0],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.020,
    }
    glass["extensions"] = {
        "KHR_materials_transmission": {"transmissionFactor": 0.95},
        "KHR_materials_ior": {"ior": 1.52},
        "KHR_materials_specular": {"specularFactor": 1.0, "specularColorFactor": [1.0, 1.0, 1.0]},
        "KHR_materials_volume": {
            "thicknessFactor": 0.024,
            "attenuationDistance": 0.15,
            "attenuationColor": [0.70, 0.92, 0.84],
        },
    }

    tile = doc["materials"][names.index("glazed_porcelain_tile")]
    tile.clear()
    tile.update({
        "name": "glazed_porcelain_tile",
        "pbrMetallicRoughness": {
            "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
            "baseColorTexture": {"index": TEX_BASE, "texCoord": 0},
            "metallicFactor": 1.0,
            "roughnessFactor": 1.0,
            "metallicRoughnessTexture": {"index": TEX_ORM, "texCoord": 0},
        },
        "normalTexture": {"index": TEX_NORMAL, "texCoord": 0, "scale": 1.0},
        "occlusionTexture": {"index": TEX_ORM, "texCoord": 0, "strength": 0.80},
        "doubleSided": False,
        "extensions": {"KHR_materials_ior": {"ior": 1.50}},
    })

    # Keep graphite_aluminium from sculta untouched.
    used = set()
    for m in doc["materials"]:
        used.update(m.get("extensions", {}).keys())
    doc["extensionsUsed"] = sorted(used)
    doc.pop("extensionsRequired", None)
    doc["asset"]["generator"] = "sculta-core 0.4.7 + debug-center-pbr 1.0"
    doc["asset"].setdefault("extras", {})["finish"] = "v0.4 low-iron glass + glazed porcelain tile PBR (15 x 30 m shell)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw", nargs="?", default=str(DEFAULT_RAW))
    ap.add_argument("out", nargs="?", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    doc, blob = read_glb(Path(args.raw))
    added = add_uvs(doc, blob)
    info = embed_textures(doc, blob)
    upgrade_materials(doc)
    write_glb(Path(args.out), doc, bytes(blob))
    print(json.dumps({
        "out": str(args.out),
        "bytes": Path(args.out).stat().st_size,
        "floor_primitives_with_uv": added,
        "textures": info,
        "extensionsUsed": doc["extensionsUsed"],
        "materials": [m["name"] for m in doc["materials"]],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
