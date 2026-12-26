# 实训中心 3D 场景与 Blender 资产库（`scene/`）

本目录由原 `robot-debug-center` 工程精简迁移而来（从 2.38 GB / 977 文件瘦身至 **560 MB / 347 文件**，零 `.glb` 冗余、全文件 ≤100 MB）：
- **仅保留可编辑源文件**：全部核心 `.blend` 工程 + 官方 URDF/DAE/STL 模型 + PBR 贴图 + 高清渲染图 + 自动化 Python 构建脚本；
- **已剔除冗余与淘汰设备**：移除了所有 >100 MB 导出 `.glb`、历史旧版草稿及已取消的大象机械臂与桌面 Orin 大包（保留了松灵 PiPER、RealSense D435i、宇树 Go2 / R1 / Go2-W）。

---

## 实训中心 3D 效果图一览

### 1. 实训中心宽幅全景剖切图（24 桌 + 制造沙盘 + 越障训练场 + 86 寸大屏）
![全景剖切渲染图](previews/panorama_cutaway.png)

### 2. 24 桌 48 席实训大厅全景与平面排布
![实训大厅全景](previews/ai_lab24/hall.png)

![24桌平面排布](previews/ai_lab24/deskplan.png)

### 3. 双人 AI 机器人工训桌样机
![AI工训桌样机](assets/training_workstation/previews/hero.png)

### 4. 北侧微缩沙盘与碎石坑越障训练场
![北侧沙盘全景](previews/debug_center_north_5x4_overview.png)

![碎石坑训练场](previews/gravel_pit_overview.png)

---

## 目录结构

| 路径 | 内容说明 |
| :--- | :--- |
| `exports/debug_center_north_5x4_24desks_approved_05-11.blend` | **最新已确认总装工程（98.4 MB）**：15×30m 实训中心 + 24 桌 48 席 + 已确认 05~11 设施（附 `.md` 说明） |
| `assets/training_workstation/` | 双人 AI 工训桌独立样机（`ai_workstation.blend` + 贴图 + 渲染图 + 脚本） |
| `assets/unitree/` | 宇树官方模型库（`go2/`、`r1/`、`go2w/` URDF/DAE/STL） |
| `assets/urdf/` | 松灵 PiPER 与 Intel RealSense D435i 官方 URDF / DAE / Xacro 源文件 |
| `assets/motion_training/` | 具身智能训练场地资产（台阶、斜坡、塑胶软地、障碍模块及 `gravel_pit.blend` 碎石坑源文件） |
| `assets/flexible_line/` | 制造业微缩沙盘与柔性产线资产库（`flexible_line.blend`、清单与预览图） |
| `assets/lab_furniture/` | 实训室基础设施与家具（6m 落地柜、网络机柜、交换机、无线 AP、扩声音箱等 `.blend` 与渲染图） |
| `assets/equipment/` | 已选设备（PiPER / RealSense D435i）预览图与清单索引 |
| `materials/` | 碎石、沙坑、混凝土、瓷砖等 PBR 材质贴图 |
| `previews/` | 实训中心全场/平面/近景/24 桌排布高清渲染图 |
| `src/` & `tools/` | 场景源码（`.sculta`）与 Blender 自动化排布、建场、渲染及校验 Python 脚本 |
