"""Run after Blender verification, in Python with Pillow. Publish inventory and checksums."""
from pathlib import Path
import json,struct,csv,hashlib,io
from PIL import Image
R=Path(__file__).resolve().parents[1]
A=R/'assets/flexible_line';W=R/'build/flexible_line'
def load(n):return json.loads((W/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
models=load('models.json');rt=load('roundtrip.json');lib=load('library_check.json')
assert len(models)==len(rt)==22
src=A/'source/柔性产线实训沙盘.blend'
original=[p for d in [A/'source',A/'previews/original'] for p in sorted(d.iterdir()) if p.suffix in ['.png','.blend','.sculta']]
assert len(original)==6
for m,hit in zip(models,rt):
 p=A/m['file'];preview=A/m['preview'];raw=p.read_bytes()
 magic,v,n,sz,t=struct.unpack_from('<4sIII4s',raw)
 assert magic==b'glTF' and n==len(raw) and v==2 and t==b'JSON'
 j=json.loads(raw[20:20+sz]);off=20+sz
 length,t=struct.unpack_from('<I4s',raw,off)
 assert length+off+8==n and t==b'BIN\x00'
 assert len(j['buffers'])==1 and 'uri' not in j['buffers'][0]
 assert len(j['scenes'])==1 and len(j['scenes'][0]['nodes'])==1
 assert not j.get('cameras') and not j.get('animations') and 'KHR_lights_punctual' not in j.get('extensionsUsed',[])
 assert sum('mesh' in node for node in j['nodes'])==m['mesh_objects']==hit['mesh_objects'] and m['id']==hit['id']
 for im in j.get('images',[]):
  assert 'uri' not in im
  bv=j['bufferViews'][im['bufferView']];start=off+8+bv.get('byteOffset',0)
  Image.open(io.BytesIO(raw[start:start+bv['byteLength']])).load()
 with Image.open(preview) as im:
  assert im.size==(960,720)
  im.verify()
 prim=[q for node in j['nodes'] if 'mesh' in node for q in j['meshes'][node['mesh']]['primitives']]
 assert all(q.get('mode',4)==4 for q in prim)
 x,y,z=m['blender_extents_m']
 m.update(path=str(p.relative_to(R)),format='GLB 2.0',formats='Blender + Sculta',license='用户提供的项目模型，未另附授权条款',raw='assets/flexible_line/source',source_file=str(src.relative_to(R)),source_sha256=digest(src),sha256=digest(p),bytes=n,preview_bytes=preview.stat().st_size,preview_sha256=digest(preview),triangles=sum(j['accessors'][q['indices']]['count']//3 for q in prim),vertices=sum(j['accessors'][q['attributes']['POSITION']]['count'] for q in prim),extents_m=[x,z,y],source_glb_nodes=len(j['nodes']),source_glb_meshes=len(j['meshes']),source_glb_materials=len(j['materials']),source_glb_textures=len(j.get('textures',[])),source_glb_images=len(j.get('images',[])))
assets={'library':'robot-debug-center / flexible line assets','version':'1.1','description':'柔性产线资产，独立于调试中心的已摆放对象。总成与组件存在包含关系。','units':'meters','gltf_up_axis':'Y','blender_up_axis':'Z','source_policy':'原始文件在 source 与 previews/original。工作资产不包含原地面、灯光、镜头和尺寸框。总成中控制台相对原文件降低 10.5 mm，背景墙升高 22.5 mm，与沙盘底面齐平。','source_files':[dict(file=str(p.relative_to(A)),bytes=p.stat().st_size,sha256=digest(p)) for p in original],'models':models}
dump(A/'manifest.json',assets)
with (A/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f);names='id category display_name path preview bytes triangles license formats sha256'.split()
 wr.writerow(names+['X_mm','Y_mm','Z_mm','collection'])
 for m in models:wr.writerow([m[k] for k in names]+[round(x*1000,2) for x in m['blender_extents_m']]+[m['collection']])
dump(A/'validation.json',dict(blender=lib,roundtrip=rt,verified_glbs=22,standalone_glbs=22,verified_previews=22,library_sha256=digest(A/'flexible_line.blend'),center_with_assets_sha256=digest(R/'exports/debug_center_with_assets.blend')))
rows=[]
for m in models:
 dims=' × '.join(f'{v*1000:.1f}'.removesuffix('.0') for v in m['blender_extents_m'])
 rows.append(f"| {m['collection'][:2]} | [{m['display_name']}]({m['file']}) | {m['category']} | {dims} | [查看]({m['preview']}) |")
top="""# 柔性产线资产库

[打开带资产的调试中心](../../exports/debug_center_with_assets.blend) · [独立 Blender 资产库](flexible_line.blend) · [清单 CSV](catalog.csv) · [清单 JSON](manifest.json) · [校验结果](validation.json)

调试中心的 131 个在场对象保持原位。打开带资产的工程，切换到「柔性产线」工作区，在下方资产浏览器选择「当前文件」，拖入所需集合。可在 Blender 中将集合实例转为真实对象，以便单独编辑零件。

![柔性产线模型索引](previews/catalog.png)

## 5 × 4 米版本

[俯视尺寸对照](previews/plan_5x4.png) · [扩展沙盘全景](previews/overview_5x4.png)

- **20 实训沙盘**的底座外沿为 5 × 4 m，台面高 97.5 mm，含设备总高 697 mm。保留原设备尺寸，重新布置车辆与工位，围板设于左右及后侧。外侧人员通道另计。
- **21 空沙盘**与 20 共用同一布局，含围栏、标线与网格。围板顶部距地面 364.5 mm。
- **22 含通道占地**以原始 2.77 × 1.87 m 沙盘居中，5 × 4 m 为地标外界。左右各预留 1.115 m，前后各 1.065 m。通道为平面预留范围。
- 三项均不含控制台和背景墙。独立资产库默认展示 20，调试中心内的资产通过「当前文件」调用。引导线用于布局展示，未验证车辆动力学或安全间距。

## 原尺寸版本

- 需要整套设备和屏墙时选 **01**。仅需沙盘及车、工位时选 **02**。这两套均已组装好，无需再叠加单件。
- 自行布置时选 **03** 空沙盘。放在地面后，沙盘面高 97.5 mm。将 04 至 09 放在这个高度即可。机器人朝向按车头沿局部 +X 统一。
- 04 与 05 含底盘和上装。两款车的底盘均为 348 × 230 × 220 mm，05 的托盘向前伸出，整车长 446 mm。
- 机械臂、底盘、升降及视觉组件来自上级总成，均为静态展示模型。22 个条目包含可替换使用的总成与部件，不能相加作为设备数量。

## 模型索引

尺寸取自实际网格顶点，按 Blender 的 X × Y × Z 排列，单位 mm。GLB 采用米制、Y 向上，底面归零，贴图内嵌。点击名称打开独立 GLB。

| 编号 | 模型 | 类别 | 尺寸（mm） | 预览 |
| --- | --- | --- | --- | --- |
"""
tail="""

## 原件和处理记录

[原始 Blender 工程](source/柔性产线实训沙盘.blend) · [Sculta 源文件](source/柔性产线建模源文件.sculta) · [原全景](previews/original/产线全景.png) · [沙盘布局](previews/original/沙盘布局.png) · [抓取特写](previews/original/抓取特写.png) · [车身尺寸](previews/original/车身尺寸.png)

原始工程完整保留。独立资产剔除了拍摄用地板、灯光、镜头和车身尺寸参照框。01 中教学控制台降低 10.5 mm，背景墙升高 22.5 mm，让三者共用同一地面。GLB 的透明围板用 0.17 不透明度近似原生混合材质，Blender 保留原着色节点。位置与旋转记录在清单的 pivot_in_source_m 和 yaw_in_source_deg 中。02、03 的底面均比原坐标零点低 97.5 mm。

在项目根目录下，按顺序用 Blender 5.2 后台运行 tools/build_flexible_line.py、tools/render_flexible_line.py、tools/package_flexible_line.py、tools/extend_flexible_line.py（追加 -- --export）、tools/render_flexible_line.py（追加 -- --extended）、tools/extend_flexible_line.py（无附加参数）、tools/validate_flexible_line.py，最后用带 Pillow 的 Python 运行 tools/catalog_flexible_line.py。脚本按路径重建资产及带资产的工程副本，原版 exports/debug_center.blend 只读。总览拼图可用 tools/board_flexible_line.py 更新。对照图用 tools/plan_flexible_line.py 更新。
"""
(A/'README.md').write_text(top+'\n'.join(rows)+tail)
