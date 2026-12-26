# 柔性产线资产库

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
| 01 | [产线总成](assemblies/flexible_line.glb) | 总成 | 7671.5 × 3245 × 2700 | [查看](previews/flexible_line.png) |
| 02 | [实训沙盘总成](assemblies/populated_sandbox.glb) | 总成 | 2770 × 1870 × 697 | [查看](previews/populated_sandbox.png) |
| 03 | [空沙盘与围板](platforms/training_sandbox.glb) | 沙盘 | 2770 × 1870 × 364.5 | [查看](previews/training_sandbox.png) |
| 04 | [移动操作机器人](robots/mobile_manipulator.glb) | 移动机器人 | 348 × 230 × 496.9 | [查看](previews/mobile_manipulator.png) |
| 05 | [物料搬运车](robots/material_carrier.glb) | 移动机器人 | 446 × 230 × 415.5 | [查看](previews/material_carrier.png) |
| 06 | [双机械臂作业台](stations/dual_arm_cell.glb) | 工位 | 855 × 551 × 458.4 | [查看](previews/dual_arm_cell.png) |
| 07 | [视觉检测线](stations/vision_inspection.glb) | 工位 | 736 × 259 × 599.5 | [查看](previews/vision_inspection.png) |
| 08 | [原料工位](stations/raw_materials.glb) | 工位 | 410 × 335 × 426 | [查看](previews/raw_materials.png) |
| 09 | [成品工位](stations/finished_goods.glb) | 工位 | 410 × 335 × 426 | [查看](previews/finished_goods.png) |
| 10 | [教学控制台](stations/teaching_console.glb) | 工位 | 3036 × 721.5 × 1390 | [查看](previews/teaching_console.png) |
| 11 | [展示背景墙](fixtures/display_wall.glb) | 配套 | 7671.5 × 180 × 2700 | [查看](previews/display_wall.png) |
| 12 | [车载机械臂](arms/mobile_arm.glb) | 机械臂 | 279.3 × 193 × 306.9 | [查看](previews/mobile_arm.png) |
| 13 | [取件机械臂](arms/pick_arm.glb) | 机械臂 | 246.9 × 242.5 × 306.9 | [查看](previews/pick_arm.png) |
| 14 | [放置机械臂](arms/place_arm.glb) | 机械臂 | 242.5 × 246.9 × 306.9 | [查看](previews/place_arm.png) |
| 15 | [移动操作底盘](components/chassis_01.glb) | 组件 | 348 × 230 × 220 | [查看](previews/chassis_01.png) |
| 16 | [物料搬运底盘](components/chassis_02.glb) | 组件 | 348 × 230 × 220 | [查看](previews/chassis_02.png) |
| 17 | [载物升降组件](components/lift_module.glb) | 组件 | 269.7 × 240.6 × 228.5 | [查看](previews/lift_module.png) |
| 18 | [双目视觉组件](components/stereo_vision.glb) | 组件 | 133 × 97.8 × 305.5 | [查看](previews/stereo_vision.png) |
| 19 | [作业台底座](components/workbench.glb) | 组件 | 855 × 551 × 186.2 | [查看](previews/workbench.png) |
| 20 | [实训沙盘 5×4 m](assemblies/populated_sandbox_5x4.glb) | 总成 | 5000 × 4000 × 697 | [查看](previews/populated_sandbox_5x4.png) |
| 21 | [空沙盘 5×4 m](platforms/training_sandbox_5x4.glb) | 沙盘 | 5000 × 4000 × 364.5 | [查看](previews/training_sandbox_5x4.png) |
| 22 | [含通道占地 5×4 m](assemblies/zone_5x4.glb) | 布置 | 5000 × 4000 × 697 | [查看](previews/zone_5x4.png) |

## 原件和处理记录

[原始 Blender 工程](source/柔性产线实训沙盘.blend) · [Sculta 源文件](source/柔性产线建模源文件.sculta) · [原全景](previews/original/产线全景.png) · [沙盘布局](previews/original/沙盘布局.png) · [抓取特写](previews/original/抓取特写.png) · [车身尺寸](previews/original/车身尺寸.png)

原始工程完整保留。独立资产剔除了拍摄用地板、灯光、镜头和车身尺寸参照框。01 中教学控制台降低 10.5 mm，背景墙升高 22.5 mm，让三者共用同一地面。GLB 的透明围板用 0.17 不透明度近似原生混合材质，Blender 保留原着色节点。位置与旋转记录在清单的 pivot_in_source_m 和 yaw_in_source_deg 中。02、03 的底面均比原坐标零点低 97.5 mm。

在项目根目录下，按顺序用 Blender 5.2 后台运行 tools/build_flexible_line.py、tools/render_flexible_line.py、tools/package_flexible_line.py、tools/extend_flexible_line.py（追加 -- --export）、tools/render_flexible_line.py（追加 -- --extended）、tools/extend_flexible_line.py（无附加参数）、tools/validate_flexible_line.py，最后用带 Pillow 的 Python 运行 tools/catalog_flexible_line.py。脚本按路径重建资产及带资产的工程副本，原版 exports/debug_center.blend 只读。总览拼图可用 tools/board_flexible_line.py 更新。对照图用 tools/plan_flexible_line.py 更新。
