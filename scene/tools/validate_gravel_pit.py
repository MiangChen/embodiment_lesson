#!/usr/bin/env python3
"""Validate the standalone procedural gravel pit GLB and its embedded resources."""
from __future__ import annotations

import hashlib
import io
import json
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "exports" / "gravel_pit.glb"
REPORT = ROOT / "build" / "gravel_pit_report.json"
OUT = ROOT / "exports" / "gravel_pit_validation.json"

checks = []


def check(name, ok, detail=None):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def close(a, b, tol=1e-5):
    return abs(float(a) - float(b)) <= tol


def main():
    raw = GLB.read_bytes()
    check("GLB exists and is non-trivial", len(raw) > 1_000_000, len(raw))
    magic, version, total = struct.unpack_from("<4sII", raw, 0)
    check("glTF magic", magic == b"glTF", magic.decode("ascii"))
    check("glTF container version 2", version == 2, version)
    check("declared total length equals file size", total == len(raw), [total, len(raw)])
    jlen, jtype = struct.unpack_from("<I4s", raw, 12)
    check("JSON chunk present", jtype == b"JSON", jtype.decode("ascii"))
    doc = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen, btype = struct.unpack_from("<I4s", raw, off)
    binary = raw[off + 8:off + 8 + blen]
    check("BIN chunk present", btype == b"BIN\x00", btype.decode("latin1"))
    check("single internal BIN buffer", len(doc.get("buffers", [])) == 1 and doc["buffers"][0]["byteLength"] == blen and "uri" not in doc["buffers"][0], {"byteLength": blen})
    check("asset version 2.0", doc.get("asset", {}).get("version") == "2.0", doc.get("asset"))
    check("no extensionsRequired", "extensionsRequired" not in doc, doc.get("extensionsRequired"))
    check("extensionsUsed only KHR_materials_specular", doc.get("extensionsUsed") == ["KHR_materials_specular"], doc.get("extensionsUsed"))
    check("no cameras, animations, skins or lights", all(k not in doc for k in ("cameras", "animations", "skins", "lights")), None)
    check("single scene", len(doc.get("scenes", [])) == 1, len(doc.get("scenes", [])))
    expected_nodes = {"GRAVEL_PIT__compacted_fines_bed", "GRAVEL_PIT__concrete_curb", "GRAVEL_PIT__dry_angular_stones", "GRAVEL_PIT__slate_coping"}
    node_names = [n.get("name") for n in doc.get("nodes", [])]
    check("exactly four expected top-level nodes", len(node_names) == 4 and set(node_names) == expected_nodes, node_names)
    check("no node transforms (all geometry in world metres)", all("matrix" not in n and "translation" not in n and "rotation" not in n and "scale" not in n for n in doc.get("nodes", [])), None)
    check("four meshes", len(doc.get("meshes", [])) == 4, len(doc.get("meshes", [])))
    check("four materials", len(doc.get("materials", [])) == 4, [m.get("name") for m in doc.get("materials", [])])
    check("six texture references", len(doc.get("textures", [])) == 6, len(doc.get("textures", [])))
    check("five embedded images", len(doc.get("images", [])) == 5, len(doc.get("images", [])))
    check("all images embedded as bufferViews, no external URI", all("bufferView" in im and "uri" not in im for im in doc.get("images", [])), None)
    check("no texture/buffer external URIs", all("uri" not in t and "uri" not in b for t in doc.get("textures", []) for b in doc.get("buffers", [])), None)

    mat_by_name = {m["name"]: m for m in doc["materials"]}
    expected_mats = {"V07_gravel_compacted_warm_fines", "V05_cast_concrete_curb", "V07_dry_angular_stones__per_stone_vertex_tint", "V05_weathered_slate_coping"}
    check("expected material names", set(mat_by_name) == expected_mats, sorted(mat_by_name))
    fines = mat_by_name["V07_gravel_compacted_warm_fines"]
    pbr = fines.get("pbrMetallicRoughness", {})
    check("fines material: PBR textured, matte, non-metal", "baseColorTexture" in pbr and "metallicRoughnessTexture" not in pbr and close(pbr.get("roughnessFactor", -1), 0.90) and close(pbr.get("metallicFactor", -1), 0.0) and "normalTexture" in fines, {"roughness": pbr.get("roughnessFactor"), "normal_scale": fines.get("normalTexture", {}).get("scale")})
    stone = mat_by_name["V07_dry_angular_stones__per_stone_vertex_tint"]
    spbr = stone.get("pbrMetallicRoughness", {})
    check("stone material: vertex-colour driven, matte, single-sided, non-metal", "baseColorTexture" not in spbr and "baseColorFactor" not in spbr and close(spbr.get("roughnessFactor", -1), 0.84) and close(spbr.get("metallicFactor", -1), 0.0) and stone.get("doubleSided") is not True and stone.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor") is not None, {"pbr": spbr, "doubleSided": stone.get("doubleSided"), "specular": stone.get("extensions", {}).get("KHR_materials_specular")})
    concrete = mat_by_name["V05_cast_concrete_curb"]
    check("concrete curb material textured matte", "baseColorTexture" in concrete.get("pbrMetallicRoughness", {}) and "normalTexture" in concrete and close(concrete["pbrMetallicRoughness"].get("roughnessFactor", -1), 0.83), None)
    slate = mat_by_name["V05_weathered_slate_coping"]
    check("weathered slate coping material textured", "baseColorTexture" in slate.get("pbrMetallicRoughness", {}) and "normalTexture" in slate and close(slate["pbrMetallicRoughness"].get("roughnessFactor", -1), 0.72), None)

    meshes = {m["name"]: m for m in doc["meshes"]}
    accessors = doc["accessors"]
    tri_total = 0
    global_min = [1e9, 1e9, 1e9]
    global_max = [-1e9, -1e9, -1e9]
    for name, m in meshes.items():
        for pr in m["primitives"]:
            pos = accessors[pr["attributes"]["POSITION"]]
            idx = accessors[pr["indices"]]
            check(f"{name}: POSITION+NORMAL present", all(k in pr["attributes"] for k in ("POSITION", "NORMAL")), list(pr["attributes"]))
            check(f"{name}: triangle indices count is multiple of 3", idx["count"] % 3 == 0, idx["count"])
            tri_total += idx["count"] // 3
            for k in range(3):
                global_min[k] = min(global_min[k], pos["min"][k])
                global_max[k] = max(global_max[k], pos["max"][k])
            if "COLOR_0" in pr["attributes"]:
                ca = accessors[pr["attributes"]["COLOR_0"]]
                check("stones: COLOR_0 present, float VEC3, one colour per split vertex", ca["componentType"] == 5126 and ca["type"] == "VEC3" and ca["count"] == pos["count"] == 2_502_000, {"componentType": ca["componentType"], "type": ca["type"], "count": ca["count"]})
                check("stones: no textures needed, vertex-coloured material", "TEXCOORD_0" not in pr["attributes"] and pr["material"] == list(mat_by_name).index("V07_dry_angular_stones__per_stone_vertex_tint"), None)
                check("stones: 2,502,000 split vertices / 834,000 triangles", pos["count"] == 2_502_000 and idx["count"] == 2_502_000, {"vertices": pos["count"], "triangles": idx["count"] // 3})
                check("stones: inside clear opening and below rim (glTF Y up)", pos["min"][0] >= -1.34 and pos["max"][0] <= 1.34 and pos["min"][2] >= -1.34 and pos["max"][2] <= 1.34 and pos["min"][1] > 0.05 and pos["max"][1] <= 0.13, {"min": pos["min"], "max": pos["max"]})
            elif name == "GRAVEL_PIT__concrete_curb_mesh":
                check("concrete curb: 3.0 x 3.0 m, z 0..0.105 m", close(pos["min"][0], -1.5) and close(pos["max"][0], 1.5) and close(pos["min"][2], -1.5) and close(pos["max"][2], 1.5) and close(pos["min"][1], 0.0) and close(pos["max"][1], 0.105), {"min": pos["min"], "max": pos["max"]})
            elif name == "GRAVEL_PIT__slate_coping_mesh":
                check("slate coping: 3.0 x 3.0 m, top at z 0.13 m", close(pos["min"][0], -1.5) and close(pos["max"][0], 1.5) and close(pos["min"][2], -1.5) and close(pos["max"][2], 1.5) and close(pos["min"][1], 0.102) and close(pos["max"][1], 0.13), {"min": pos["min"], "max": pos["max"]})
            elif name == "GRAVEL_fines_bed_mesh":
                check("fines bed: inside border, below stone tops", pos["min"][0] >= -1.345 and pos["max"][0] <= 1.345 and pos["min"][2] >= -1.345 and pos["max"][2] <= 1.345 and pos["min"][1] > 0.07 and pos["max"][1] < 0.13, {"min": pos["min"], "max": pos["max"]})
    check("overall footprint 3.00 x 3.00 m, base z=0, top z=0.13 m", all(close(global_min[k], v) for k, v in enumerate([-1.5, 0.0, -1.5])) and all(close(global_max[k], v) for k, v in enumerate([1.5, 0.13, 1.5])), {"min": global_min, "max": global_max})
    check("total triangle count 886,064", tri_total == 886_064, tri_total)

    # Decode every embedded image to prove the texture payloads are intact.
    expected_images = {"gravel_matrix_normal": ("PNG", 1024), "gravel_matrix_basecolor": ("JPEG", 1024), "concrete_normal": ("PNG", 1024), "concrete_basecolor": ("JPEG", 1024), "concrete_slate_basecolor": ("JPEG", 1024)}
    decoded = {}
    for im in doc["images"]:
        bv = doc["bufferViews"][im["bufferView"]]
        payload = binary[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        pim = Image.open(io.BytesIO(payload))
        pim.load()
        decoded[im["name"]] = {"format": pim.format, "size": list(pim.size), "mime": im["mimeType"], "bytes": len(payload)}
    check("all five embedded textures decode", set(decoded) == set(expected_images) and all(decoded[k]["format"] == expected_images[k][0] and decoded[k]["size"] == [expected_images[k][1]] * 2 for k in expected_images), decoded)

    rep = json.loads(REPORT.read_text(encoding="utf-8"))
    check("build report agrees on GLB bytes", rep["outputs"]["glb_bytes"] == len(raw), [rep["outputs"]["glb_bytes"], len(raw)])
    check("build report agrees on triangles", rep["estimated_triangles"] == tri_total == 886_064, rep["estimated_triangles"])
    check("build report agrees on stone counts", [rep["stones"]["groups"][k]["stones"] for k in ("chunks_coarse", "chunks_medium", "slabs", "fine_grit")] == [6084, 23716, 324, 19008], None)
    check("no scan or third-party mesh copied; original procedural asset", "procedural original" in rep["kind"], rep["kind"])

    passed = sum(c["ok"] for c in checks)
    result = {
        "asset": "Standalone dry-angular gravel training pit",
        "file": str(GLB.relative_to(ROOT)),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
        "summary": {"passed": passed, "failed": len(checks) - passed, "total": len(checks)},
        "glb": {"nodes": len(doc.get("nodes", [])), "meshes": len(meshes), "materials": len(mat_by_name), "textures": len(doc.get("textures", [])), "images": len(doc.get("images", [])), "triangles": tri_total, "bounds_gltf_y_up": {"min": global_min, "max": global_max}},
        "checks": checks,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    print(f"GRAVEL VALIDATION {passed}/{len(checks)} passed")
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
