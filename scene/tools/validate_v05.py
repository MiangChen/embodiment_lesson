#!/usr/bin/env python3
"""Validate the exported v0.5 scene (GLB structure, materials, build report).

Read-only with respect to the assets; writes exports/v05_validation.json.
Run with the system Python (numpy/Pillow not required).
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "exports" / "debug_center.glb"
BLEND = ROOT / "exports" / "debug_center.blend"
REPORT = ROOT / "exports" / "v05_build_report.json"
OUT = ROOT / "exports" / "v05_validation.json"

checks: list[dict] = []


def check(name: str, condition: bool, detail=None):
    checks.append({"check": name, "ok": bool(condition), "detail": detail})


def close(a, b, tol=1e-5):
    return abs(float(a) - float(b)) <= tol


def parse_glb(path: Path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and total == len(data)
    offset = 12
    chunks = []
    while offset < total:
        length, kind = struct.unpack_from("<I4s", data, offset)
        chunks.append((kind, data[offset + 8:offset + 8 + length]))
        offset += 8 + length
    assert len(chunks) == 2 and chunks[0][0] == b"JSON" and chunks[1][0] == b"BIN\x00"
    return data, json.loads(chunks[0][1]), chunks[1][1]


data, doc, binary = parse_glb(GLB)
report = json.loads(REPORT.read_text(encoding="utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

check("GLB 2.0 container is well formed", True, {"bytes": len(data), "sha256": sha(GLB)})
check("report version is 0.5.0", report["version"] == "0.5.0")
check("GLB generator", "Khronos glTF Blender I/O" in doc["asset"].get("generator", ""), doc["asset"])
check("node count", len(doc["nodes"]) == 131, len(doc["nodes"]))
check("mesh count", len(doc["meshes"]) == 83, len(doc["meshes"]))
check("material count", len(doc["materials"]) == 16, len(doc["materials"]))
check("embedded image count", len(doc.get("images", [])) == 10, len(doc.get("images", [])))
check("report mesh object count", report["scene"]["mesh_objects"] == 131)
check("report active material count", len(report["scene"]["materials"]) == 16)
check("report packed image count", report["scene"]["packed_images"] == 10)
check("no animations or skins", not doc.get("animations") and not doc.get("skins"))
check("no cameras or lights in asset", not doc.get("cameras") and "KHR_lights_punctual" not in doc.get("extensions", {}))

mats = {m["name"]: m for m in doc["materials"]}
expected_mats = {"low_iron_glass", "graphite_aluminium", "glazed_porcelain_tile", "V05_cast_concrete_curb", "V05_sand_warm_beige", "V05_weathered_slate_coping", "V05_painted_steel_blue_grey", "V05_zinc_plated_bolts", "V05_Unitree_cool_grey_shell", "V05_Unitree_warm_white", "V05_Unitree_dark_hardware", "V05_Unitree_black_rubber", "V05_Go2W_wheel_graphite", "V05_R1_satin_light_grey", "V05_R1_ceramic_white", "V05_R1_dark_graphite"}
check("all expected materials present", set(mats) == expected_mats, sorted(set(mats) ^ expected_mats))

# --- architecture shell material parity ------------------------------------
glass = mats["low_iron_glass"]
ge = glass.get("extensions", {})
gp = glass["pbrMetallicRoughness"]
check("glass is double sided", glass.get("doubleSided") is True)
check("glass is opaque-alpha PBR", "alphaMode" not in glass and gp["baseColorFactor"][3] == 1.0)
check("glass transmission", close(ge["KHR_materials_transmission"]["transmissionFactor"], 0.95))
check("glass IOR", close(ge["KHR_materials_ior"]["ior"], 1.52))
check("glass specular", ge.get("KHR_materials_specular", {}).get("specularFactor") == 1.0)
gv = ge["KHR_materials_volume"]
check("glass volume", close(gv["thicknessFactor"], 0.024) and close(gv["attenuationDistance"], 0.15) and all(close(a, b) for a, b in zip(gv["attenuationColor"], [0.7, 0.92, 0.84])))
check("glass PBR factors", all(close(a, b) for a, b in zip(gp["baseColorFactor"], [0.955, 0.985, 0.965, 1.0])) and close(gp["roughnessFactor"], 0.02) and gp["metallicFactor"] == 0.0)
tile = mats["glazed_porcelain_tile"]
tp = tile["pbrMetallicRoughness"]
check("tile has base colour, ORM, normal and AO textures", all(k in tp for k in ("baseColorTexture", "metallicRoughnessTexture")) and "normalTexture" in tile and "occlusionTexture" in tile)
check("tile ORM texture shared with AO", tile["occlusionTexture"]["index"] == tp["metallicRoughnessTexture"]["index"])
check("tile normal scale", close(tile["normalTexture"].get("scale", 1.0), 1.0))
frame = mats["graphite_aluminium"]["pbrMetallicRoughness"]
check("frame graphite PBR", close(frame["metallicFactor"], 0.82) and close(frame["roughnessFactor"], 0.30))

# --- v0.5 training-prop and robot materials --------------------------------
sand = mats["V05_sand_warm_beige"]
sp = sand["pbrMetallicRoughness"]
check("sand is textured matte dielectric", "baseColorTexture" in sp and "normalTexture" in sand and close(sp["roughnessFactor"], 0.80) and sp["metallicFactor"] == 0.0)
check("sand normal strength", close(sand["normalTexture"].get("scale", 1.0), 1.45))
steel = mats["V05_painted_steel_blue_grey"]
stp = steel["pbrMetallicRoughness"]
check("painted steel is textured", "baseColorTexture" in stp and "normalTexture" in steel and close(stp["roughnessFactor"], 0.46) and close(stp["metallicFactor"], 0.25))
for name, rough in [("V05_cast_concrete_curb", 0.83), ("V05_weathered_slate_coping", 0.72)]:
    m = mats[name]
    p = m["pbrMetallicRoughness"]
    check(name + " textures and roughness", "baseColorTexture" in p and "normalTexture" in m and close(p["roughnessFactor"], rough))
shell = mats["V05_Unitree_cool_grey_shell"]
sp2 = shell["pbrMetallicRoughness"]
check("Unitree cool-grey shell clearcoat", close(shell["extensions"]["KHR_materials_clearcoat"]["clearcoatFactor"], 0.28) and close(sp2["roughnessFactor"], 0.36) and close(sp2["metallicFactor"], 0.08))
check("clearcoat extension used", "KHR_materials_clearcoat" in doc.get("extensionsUsed", []))
check("no required extensions", not doc.get("extensionsRequired"))
check("expected extensions used", set(["KHR_materials_transmission", "KHR_materials_volume", "KHR_materials_specular", "KHR_materials_ior", "KHR_materials_clearcoat"]).issubset(set(doc.get("extensionsUsed", []))))

# --- self-contained resources ----------------------------------------------
check("single embedded binary buffer", len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0] and doc["buffers"][0]["byteLength"] <= len(binary))
check("all images embedded", all("bufferView" in i and "uri" not in i for i in doc["images"]))
check("all images jpeg/png", all(i.get("mimeType") in ("image/jpeg", "image/png") for i in doc["images"]))
for tex in doc["textures"]:
    assert 0 <= tex["source"] < len(doc["images"])
check("texture indices resolve", len(doc["textures"]) == 11)

# --- accessors stay within bufferViews -------------------------------------
comp_size = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
accessor_ok = True
for a in doc["accessors"]:
    if "bufferView" not in a:
        continue
    bv = doc["bufferViews"][a["bufferView"]]
    width = comp_size[a["componentType"]] * ncomp[a["type"]]
    stride = bv.get("byteStride", width)
    end = a.get("byteOffset", 0) + (a["count"] - 1) * stride + width if a["count"] else 0
    if end > bv["byteLength"] or bv.get("byteOffset", 0) + bv["byteLength"] > len(binary):
        accessor_ok = False
check("all accessors and bufferViews in bounds", accessor_ok, len(doc["accessors"]))

# --- report geometry / placement -------------------------------------------
A = report["assets"]
check("shell remains 51 meshes", report["shell"]["mesh_objects"] == 51)
check("shell bounds unchanged", report["shell"]["bounds"] == {"min": [-7.5, -15.0, -0.2], "max": [7.5, 15.0, 4.5]})
check("overall scene bounds", report["scene"]["overall_bounds"] == {"min": [-7.5, -15.0, -0.2], "max": [7.5, 15.0, 4.5]})
check("R1 has 41 visual link objects", A["Unitree_R1"]["objects"] == 41)
check("R1 height matches 1.230 m product figure", close(A["Unitree_R1"]["bounds"]["max"][2] - A["Unitree_R1"]["bounds"]["min"][2], 1.2302, 0.001))
check("R1 stands on finished floor", close(A["Unitree_R1"]["bounds"]["min"][2], 0.0))
check("Go2 has 17 visual link objects", A["Unitree_Go2"]["objects"] == 17)
check("Go2-W has 17 visual link objects", A["Unitree_Go2W"]["objects"] == 17)
gz = A["Unitree_Go2"]["ground_z"]
check("Go2 rests on displaced sand inside pit", 0.0566 <= gz <= 0.1158 and close(gz, A["Unitree_Go2"]["bounds"]["min"][2]), gz)
check("Go2 footprint lies inside sand opening", A["Unitree_Go2"]["bounds"]["min"][0] > 2.61 and A["Unitree_Go2"]["bounds"]["max"][0] < 5.29 and A["Unitree_Go2"]["bounds"]["min"][1] > 4.81 and A["Unitree_Go2"]["bounds"]["max"][1] < 7.49)
check("Go2-W wheels on finished floor", close(A["Unitree_Go2W"]["ground_z"], 0.0) and close(A["Unitree_Go2W"]["bounds"]["min"][2], 0.0))
check("Go2-W is outside pit footprint", A["Unitree_Go2W"]["bounds"]["min"][0] > 5.45)
st = A["S02_stairs_proxy"]["bounds"]
check("stairs proxy is floor-supported", close(st["min"][2], 0.0) and close(st["max"][2], 1.902, 0.002), st)
pit = A["P06_sandpit_proxy"]
check("sandpit proxy is 3.0 m square with 0.13 m rim", pit["outer_size_m"] == 3.0 and close(pit["rim_top_z"], 0.13) and close(pit["bounds"]["max"][0] - pit["bounds"]["min"][0], 3.0) and close(pit["bounds"]["max"][1] - pit["bounds"]["min"][1], 3.0))
check("sandpit is in NE quadrant clear of glass", pit["bounds"]["min"][0] >= 0 and pit["bounds"]["max"][0] <= 7.5 and pit["bounds"]["min"][1] >= 0 and pit["bounds"]["max"][1] <= 15.0)
check("stairs are in NE quadrant clear of glass", st["min"][0] >= 0 and st["max"][0] <= 7.5 and st["min"][1] >= 0 and st["max"][1] <= 15.0)
check("Go2-W on tile clear of pit and glass", A["Unitree_Go2W"]["bounds"]["min"][0] > 5.45 and A["Unitree_Go2W"]["bounds"]["max"][0] < 7.5)
check("report output sizes match files", REPORT.exists() and report["outputs"]["glb_bytes"] == GLB.stat().st_size and report["outputs"]["blend_bytes"] == BLEND.stat().st_size)
check("assets disclose proxies", "not the original mesh" in A["S02_stairs_proxy"]["kind"] and "not the original mesh" in A["P06_sandpit_proxy"]["kind"])
check("report lists three official Unitree robots", all(k in A for k in ("Unitree_R1", "Unitree_Go2", "Unitree_Go2W")))

failed = [c for c in checks if not c["ok"]]
out = {
    "version": "0.5.0",
    "passed": len(checks) - len(failed),
    "failed": len(failed),
    "total": len(checks),
    "artifacts": {"glb": {"path": "exports/debug_center.glb", "bytes": GLB.stat().st_size, "sha256": sha(GLB)}, "blend": {"path": "exports/debug_center.blend", "bytes": BLEND.stat().st_size, "sha256": sha(BLEND)}},
    "gltf": {"nodes": len(doc["nodes"]), "meshes": len(doc["meshes"]), "materials": len(doc["materials"]), "textures": len(doc["textures"]), "embedded_images": len(doc["images"]), "extensionsUsed": doc.get("extensionsUsed", []), "extensionsRequired": doc.get("extensionsRequired", [])},
    "checks": checks,
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"v0.5 validation: {out['passed']}/{out['total']} passed, {out['failed']} failed")
for c in failed:
    print("FAIL", c["check"], c["detail"])
raise SystemExit(1 if failed else 0)
