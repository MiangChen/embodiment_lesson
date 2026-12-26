#!/usr/bin/env python3
"""Write the structured v0.5 manifest from the build/validation reports."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
old = json.loads((ROOT / "build/v0.4_final/manifest.json").read_text(encoding="utf-8"))
report = json.loads((ROOT / "exports/v05_build_report.json").read_text(encoding="utf-8"))
validation = json.loads((ROOT / "exports/v05_validation.json").read_text(encoding="utf-8"))


def sha(rel):
    p = ROOT / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def artifact(rel, note):
    p = ROOT / rel
    return {"path": rel, "bytes": p.stat().st_size if p.exists() else None, "sha256": sha(rel), "note": note}


preview_files = {
    "overview": "previews/debug_center_v0.5_overview.png",
    "stairs": "previews/debug_center_v0.5_stairs.png",
    "sandpit": "previews/debug_center_v0.5_sandpit.png",
}
textures = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "materials/v05").glob("*") if p.is_file())
unitree = ROOT / "assets/unitree"

A = report["assets"]
manifest = {
    "project": "robot-debug-center",
    "asset": "embodied_ai_training_zone_in_15x30_pavilion",
    "version": "0.5.0",
    "previous_version": "0.4.0",
    "units": "metres",
    "axes": {
        "world_assembly": "right-handed, Z up, +X east, +Y north; origin at finished-floor centre",
        "gltf": "glTF Y up; +X east, +Y up, +Z south; exporter converts Blender Z-up to Y-up",
        "blender": "same as world_assembly (Blender Z-up)",
    },
    "footprint": old["footprint"],
    "datums": old["datums"],
    "bbox_scene_zup": report["scene"]["overall_bounds"],
    "summary": {
        "mesh_objects": report["scene"]["mesh_objects"],
        "active_materials": len(report["scene"]["materials"]),
        "packed_images": report["scene"]["packed_images"],
        "triangles_est": report["scene"]["triangles_est"],
        "gltf_meshes": validation["gltf"]["meshes"],
        "gltf_nodes": validation["gltf"]["nodes"],
        "gltf_materials": validation["gltf"]["materials"],
        "gltf_textures": validation["gltf"]["textures"],
        "gltf_embedded_images": validation["gltf"]["embedded_images"],
        "gltf_extensionsUsed": validation["gltf"]["extensionsUsed"],
        "gltf_extensionsRequired": validation["gltf"]["extensionsRequired"],
    },
    "training_zone": {
        "name": "north-east quadrant of the pavilion",
        "x_range_m": [0.0, 7.5],
        "y_range_m": [0.0, 15.0],
        "area_m2": 112.5,
        "note": "All new robots and training props lie in this quadrant, clear of the east and north glass inner faces.",
    },
    "scene_layout": {
        "S02_stairs_proxy": {"origin_xyz": [4.48, 11.25, 0.0], "ascends": "+X east", "bounds": A["S02_stairs_proxy"]["bounds"], "design": {"treads": 5, "riser_m": 0.16, "going_m": 0.30, "top_platform_z_m": 0.80, "top_platform_depth_m": 0.42, "deck_width_m": 1.16, "overall_width_m": 1.32, "overall_length_m": 1.78388, "highest_rail_z_m": 1.902, "bearing_bars_per_tread": 19, "stringer_thickness_m": 0.045, "handrail_tube_radius_m": 0.022}},
        "P06_sandpit_proxy": {"center_xy": [3.95, 6.15], "outer_size_m": [3.0, 3.0], "border_width_m": 0.16, "rim_top_z_m": 0.13, "concrete_curb_top_z_m": 0.105, "slate_coping_thickness_m": 0.028, "inner_clear_size_m": [2.68, 2.68], "sand_grid": [181, 181], "sand_z_range_m": [0.0566, 0.1158], "sand_wind_ripple_wavelength_m": 0.105, "bounds": A["P06_sandpit_proxy"]["bounds"]},
        "Unitree_R1": {"xy": [4.13, 11.25], "yaw_deg": 0.0, "facing": "+X east, toward the stair foot", "bounds": A["Unitree_R1"]["bounds"], "pose": "zero joint angles (rest pose)"},
        "Unitree_Go2": {"xy": A["Unitree_Go2"]["xy"], "yaw_deg": A["Unitree_Go2"]["yaw_deg"], "ground_z": A["Unitree_Go2"]["ground_z"], "surface": "rippled sand inside the sandpit", "bounds": A["Unitree_Go2"]["bounds"], "pose": "zero joint angles (rest pose)"},
        "Unitree_Go2W": {"xy": A["Unitree_Go2W"]["xy"], "yaw_deg": A["Unitree_Go2W"]["yaw_deg"], "ground_z": A["Unitree_Go2W"]["ground_z"], "surface": "glazed porcelain tile east of the sandpit", "bounds": A["Unitree_Go2W"]["bounds"], "pose": "zero joint angles (rest pose)"},
    },
    "architecture_shell": {
        "inherited_from": "0.4.0",
        "description": "15 x 30 m slab + east 30 m glazed curtain wall + north short curtain wall forming an adjacent NE L; open roof and west/south sides.",
        "mesh_objects": report["shell"]["mesh_objects"],
        "bounds": report["shell"]["bounds"],
        "materials": old["materials"],
        "parts": old["parts"],
        "gltf_shell_only_v0_4": old["gltf"],
        "note": "v0.5 re-exports the shell through Blender. Glass parity fields are restored by build_v05.py after export; validation checks the final GLB, not the legacy v0.4 files.",
    },
    "robots": {
        "Unitree_R1": {"source_repo": "https://github.com/unitreerobotics/unitree_ros", "commit": "743b282fe037feace1e4a4b7e3439fbbdb16c4b6", "license": "BSD-3-Clause", "source_files": "assets/unitree/r1/R1.urdf + 43 referenced STL files under r1/meshes", "mesh_import": "Blender built-in STL importer; URDF zero-angle FK assembly", "visual_link_objects": 41, "pose": "zero joint angles, static visual meshes", "bounds": A["Unitree_R1"]["bounds"], "material_note": "URDF debug red/blue ankle links remapped to dark graphite for a consistent product look."},
        "Unitree_Go2": {"source_repo": "https://github.com/unitreerobotics/unitree_ros", "commit": "743b282fe037feace1e4a4b7e3439fbbdb16c4b6", "license": "BSD-3-Clause", "source_files": "assets/unitree/go2/go2_description.urdf + 7 DAE visual parts", "mesh_import": "DAE -> GLB with trimesh 5.2.6 / pycollada 0.9.3, then URDF zero-angle FK assembly", "visual_link_objects": 17, "pose": "zero joint angles, static visual meshes", "bounds": A["Unitree_Go2"]["bounds"]},
        "Unitree_Go2W": {"source_repo": "https://github.com/unitreerobotics/unitree_ros", "commit": "743b282fe037feace1e4a4b7e3439fbbdb16c4b6", "license": "BSD-3-Clause", "source_files": "assets/unitree/go2w/go2w_description.urdf + 6 DAE parts + 2 STL calf parts", "mesh_import": "DAE -> GLB with trimesh / pycollada; STL calves imported directly; URDF zero-angle FK assembly", "visual_link_objects": 17, "pose": "zero joint angles, static visual meshes", "bounds": A["Unitree_Go2W"]["bounds"], "material_note": "Wheel GLBs had no source material; assigned dark graphite rubber wheel material V05_Go2W_wheel_graphite."},
        "note": "Official Unitree ROS robot descriptions, not official Sketchfab downloads. No rigs, animation, collision shapes or physics simulation are included in the final asset.",
    },
    "training_props": {
        "S02_stairs_proxy": {"status": "procedural proxy rebuilt from the selected Sketchfab S02 thumbnail; NOT the original downloaded mesh", "selected_sketchfab_uid": "3d24438638fb4e6483375813d4ea6142", "original_download": "HTTP 401 Authentication credentials were not provided", "source_reference": "exports/sourcing/thumbnails/3d24438638fb4e6483375813d4ea6142.jpg", "objects": A["S02_stairs_proxy"]["objects"], "bounds": A["S02_stairs_proxy"]["bounds"], "materials": ["V05_painted_steel_blue_grey", "V05_zinc_plated_bolts"], "omitted_reference_details": ["rusty decorative pipes and tanks behind the stair", "outdoor weathering from the source scene"]},
        "P06_sandpit_proxy": {"status": "procedural proxy rebuilt from the selected Sketchfab P06 thumbnail; NOT the original downloaded mesh", "selected_sketchfab_uid": "af5c24879313468b807d84ac30d32173", "original_download": "HTTP 401 Authentication credentials were not provided", "source_reference": "exports/sourcing/thumbnails/af5c24879313468b807d84ac30d32173.jpg", "objects": A["P06_sandpit_proxy"]["objects"], "bounds": A["P06_sandpit_proxy"]["bounds"], "materials": ["V05_cast_concrete_curb", "V05_weathered_slate_coping", "V05_sand_warm_beige"], "omitted_reference_details": ["warning decal on the front-right side"]},
    },
    "v05_materials": {
        "V05_sand_warm_beige": {"type": "procedural warm beige coarse quartz sand, PBR basecolor + normal", "maps": ["materials/v05/sand_basecolor.jpg", "materials/v05/sand_normal.png"], "map_resolution": [1024, 1024], "texture_repeat_m": 0.52, "roughness": 0.80, "metallic": 0.0, "normal_scale": 1.45, "specular_factor": 0.40, "double_sided": True},
        "V05_cast_concrete_curb": {"type": "warm grey cast concrete curb, PBR basecolor + normal", "maps": ["materials/v05/concrete_basecolor.jpg", "materials/v05/concrete_normal.png"], "map_resolution": [1024, 1024], "texture_repeat_m": 0.80, "roughness": 0.83, "metallic": 0.0, "normal_scale": 0.95, "specular_factor": 0.80, "double_sided": True},
        "V05_weathered_slate_coping": {"type": "dark weathered slate coping, basecolor + normal", "maps": ["materials/v05/concrete_slate_basecolor.jpg", "materials/v05/concrete_normal.png"], "map_resolution": [1024, 1024], "texture_repeat_m": 0.80, "roughness": 0.72, "metallic": 0.0, "normal_scale": 0.90, "double_sided": True},
        "V05_painted_steel_blue_grey": {"type": "desaturated blue-grey weathered industrial enamel, basecolor + normal", "maps": ["materials/v05/painted_steel_basecolor.jpg", "materials/v05/painted_steel_normal.png"], "map_resolution": [512, 512], "texture_repeat_m": 0.40, "roughness": 0.46, "metallic": 0.25, "normal_scale": 1.0, "double_sided": True},
        "V05_zinc_plated_bolts": {"type": "zinc plated hardware", "color_srgb8": [155, 161, 166], "roughness": 0.30, "metallic": 0.88, "clearcoat": True},
        "V05_Unitree_cool_grey_shell": {"color_srgb8": [171, 177, 197], "roughness": 0.36, "metallic": 0.08, "clearcoat": 0.28, "clearcoat_roughness": 0.14},
        "V05_Unitree_warm_white": {"color_srgb8": [234, 240, 238], "roughness": 0.33, "metallic": 0.04, "clearcoat": 0.22},
        "V05_Unitree_dark_hardware": {"color_srgb8": [26, 29, 34], "roughness": 0.42, "metallic": 0.20},
        "V05_Unitree_black_rubber": {"color_srgb8": [18, 19, 21], "roughness": 0.82, "metallic": 0.0},
        "V05_Go2W_wheel_graphite": {"color_srgb8": [30, 32, 37], "roughness": 0.48, "metallic": 0.32, "note": "Assigned because the official wheel DAE had no material."},
        "V05_R1_ceramic_white": {"color_srgb8": [238, 237, 230], "roughness": 0.31, "metallic": 0.03, "clearcoat": 0.28},
        "V05_R1_satin_light_grey": {"color_srgb8": [174, 180, 186], "roughness": 0.39, "metallic": 0.12},
        "V05_R1_dark_graphite": {"color_srgb8": [48, 52, 59], "roughness": 0.36, "metallic": 0.26},
    },
    "textures": {"porcelain_tile": old["artifacts"]["textures"], "v05_source_maps": textures},
    "validation": {"report": "exports/v05_validation.json", "passed": validation["passed"], "failed": validation["failed"], "total": validation["total"], "version": "0.5.0", "note": "Final GLB, material values, embedded resources, proxy/robot counts and layout bounds. The v0.4-only raw-sculta byte-parity check is historical and is not claimed for the v0.5 composite."},
    "artifacts": {
        "glb": artifact("exports/debug_center.glb", "Final v0.5 composite asset (GLB)"),
        "blend": artifact("exports/debug_center.blend", "Editable asset-only Blender 5.2.4 project; packed textures, no staging lights/cameras"),
        "build_report": artifact("exports/v05_build_report.json", "Blender build measurements and output sizes"),
        "validation_report": artifact("exports/v05_validation.json", "Final 58-check report"),
        "manifest": {"path": "exports/manifest.json", "note": "This manifest; self-hash intentionally omitted."},
        "generators": ["tools/gen_v05_textures.py", "tools/build_v05.py", "tools/render_v05.py", "tools/validate_v05.py", "tools/write_manifest_v05.py"],
        "source_materials": textures,
        "unitree_source_root": "assets/unitree",
        "unitree_assets": {"r1": {"urdf": "assets/unitree/r1/R1.urdf", "mesh_files": len(list((unitree / "r1/meshes").glob("*.STL")))}, "go2": {"urdf": "assets/unitree/go2/go2_description.urdf", "source_parts": sorted(p.name for p in (unitree / "go2/dae").glob("*.dae")), "converted_glb": sorted(str(p.relative_to(ROOT)) for p in (unitree / "converted/go2").glob("*.glb"))}, "go2w": {"urdf": "assets/unitree/go2w/go2w_description.urdf", "source_parts": sorted(str(p.relative_to(ROOT)) for p in (unitree / "go2w/dae").glob("*") if p.is_file()), "converted_glb": sorted(str(p.relative_to(ROOT)) for p in (unitree / "converted/go2w").glob("*.glb"))}},
        "legacy_v0_4_backup": ["build/v0.4_final", "build/v0.4_previews"],
        "readme": "README.md",
    },
    "previews": {k: artifact(v, "Cycles CPU preview; includes preview-only staging not present in the asset") for k, v in preview_files.items()},
    "previews_note": "Cycles previews include preview-only procedural sky gradient, sun, fill light, plaza ground, garden wall, planters and hedges. None of this staging is in exports/debug_center.glb or exports/debug_center.blend. Preview PNGs were rendered from the final validated GLB.",
    "blender_file": {"path": "exports/debug_center.blend", "bytes": (ROOT / "exports/debug_center.blend").stat().st_size, "sha256": sha("exports/debug_center.blend"), "mesh_objects": 131, "mesh_datablocks": 83, "materials": 16, "packed_images": 10, "cameras_or_lights": 0, "collections": {"01_Architecture__15x30_shell": 51, "02_Unitree_R1_humanoid": 41, "03_Unitree_Go2_quadruped": 17, "04_Unitree_Go2W_wheeled_quadruped": 17, "05_Training_S02_Industrial_Stairs_PROXY": 2, "06_Training_P06_Sandpit_PROXY": 3}, "note": "Asset-only editable copy; textures packed; orphan source datablocks removed."},
    "change_from_previous": "v0.5 adds two procedural training props (S02-inspired stairs, P06-inspired sandpit) and three official Unitree robots (R1, Go2, Go2-W) in the NE quadrant of the unchanged 15 x 30 m shell; 131 mesh objects, 16 active materials and 10 embedded/packed images.",
    "known_limitations": ["S02 stairs and P06 sandpit are procedural proxies, not the original Sketchfab meshes; original downloads require authentication.", "All three robots are static zero-pose visual meshes from official URDF descriptions, without rigs, animations, collision proxies or dynamics.", "Stair/sandpit dimensions are engineering approximations from reference images, not measured original CAD.", "Preview staging is not part of the asset.", "Some simple glTF viewers may not render transmission/volume glass correctly."],
    "rebuild": {"textures": "/opt/anaconda3/bin/python3 tools/gen_v05_textures.py --size 1024", "build": "/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python tools/build_v05.py -- --shell-glb build/v0.4_final/debug_center.glb --out-blend exports/debug_center.blend --out-glb exports/debug_center.glb --report exports/v05_build_report.json", "validate": "/opt/anaconda3/bin/python3 tools/validate_v05.py", "manifest": "/opt/anaconda3/bin/python3 tools/write_manifest_v05.py"},
}
(ROOT / "exports/manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("manifest written", (ROOT / "exports/manifest.json").stat().st_size, "bytes")
print("glb", manifest["artifacts"]["glb"]["bytes"], manifest["artifacts"]["glb"]["sha256"])
print("blend", manifest["artifacts"]["blend"]["bytes"], manifest["artifacts"]["blend"]["sha256"])
for k, a in manifest["previews"].items():
    print("preview", k, a["bytes"], a["sha256"])
print("R1 mesh files", manifest["artifacts"]["unitree_assets"]["r1"]["mesh_files"])
