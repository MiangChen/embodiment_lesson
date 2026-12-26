# 设备资产库 · 机械臂 / 深度相机 / NVIDIA Orin

这里保存第二轮寻源确认的 **9 个模型**。每个模型都有可直接加载的 GLB 2.0 文件与一张预览图，共 94,925,804 字节（约 90.5 MiB）。全部文件位于机器人项目的 `assets/` 内，可离线使用。

> 本目录是**独立设备资产库**。现有 v0.5 调试中心场景与导出没有被修改，这 9 个模型尚未摆入场景。

## 模型清单

| 类别 | 模型 | GLB 模型 | 预览 | 估算三角面 | 原始许可 |
| --- | --- | --- | --- | ---: | --- |
| 机械臂 | 松灵 AgileX **PiPER** 六轴机械臂 | [agilex_piper.glb](arms/agilex_piper.glb) | [查看](previews/agilex_piper.png) | 247,500 | MIT |
| 机械臂 | 大象 **myArm M750** | [elephant_myarm_m750.glb](arms/elephant_myarm_m750.glb) | [查看](previews/elephant_myarm_m750.png) | 1,380,504 | BSD-2-Clause |
| 机械臂 | 大象 **myCobot 320 Pi** | [elephant_mycobot_320_pi.glb](arms/elephant_mycobot_320_pi.glb) | [查看](previews/elephant_mycobot_320_pi.png) | 377,704 | BSD-2-Clause |
| 机械臂 | 大象 **myCobot Pro 630** | [elephant_mycobot_pro_630.glb](arms/elephant_mycobot_pro_630.glb) | [查看](previews/elephant_mycobot_pro_630.png) | 260,588 | BSD-2-Clause |
| 机械臂 | 大象 **myArm C650** | [elephant_myarm_c650.glb](arms/elephant_myarm_c650.glb) | [查看](previews/elephant_myarm_c650.png) | 1,334,640 | BSD-2-Clause |
| 深度相机 | **Intel RealSense D435i** | [intel_realsense_d435i.glb](cameras/intel_realsense_d435i.glb) | [查看](previews/intel_realsense_d435i.png) | 231,186 | Apache-2.0 |
| 计算平台 | **NVIDIA Jetson Orin Nano 开发套件** | [nvidia_jetson_orin_nano_devkit.glb](compute/nvidia_jetson_orin_nano_devkit.glb) | [查看](previews/nvidia_jetson_orin_nano_devkit.png) | 505,612 | NVIDIA 网站 / EULA |
| 计算平台 | **NVIDIA Jetson Orin NX / Orin Nano 模组** | [nvidia_jetson_orin_nx_nano_module.glb](compute/nvidia_jetson_orin_nx_nano_module.glb) | [查看](previews/nvidia_jetson_orin_nx_nano_module.png) | 2,812 | NVIDIA 网站 / EULA |
| 计算平台 | **NVIDIA Jetson AGX Orin 模组** | [nvidia_jetson_agx_orin_module.glb](compute/nvidia_jetson_agx_orin_module.glb) | [查看](previews/nvidia_jetson_agx_orin_module.png) | 75,148 | NVIDIA 网站 / EULA |

结构化数据见 [manifest.json](manifest.json)（完整 SHA-256、字节数、来源、尺寸与备注）和 [catalog.csv](catalog.csv)（便于筛选的目录）。

## 来源与使用边界

- **官方原始文件**保留在 [assets/round2_official/](../round2_official/)：松灵 / AgileX `piper_ros`、大象 `mycobot_ros2`、IntelRealSense `realsense-ros`、NVIDIA 官方 STEP。机械臂与相机的官方网格大多为单色；本库 GLB 中的银灰、白色、深色属于便于查看的示意着色，**不是官方最终涂装**。
- **Orin 三款**由 NVIDIA 官方公开 STEP 转换而来，GLB 中的颜色是 CAD 分层配色，不代表最终产品颜色；NVIDIA CAD 受网站 / EULA 约束，不属于开源许可。
- **机械臂与相机**是官方 URDF / DAE 的静态零位工作副本，不含关节驱动、动画或物理仿真。M750、C650 等网格较密，用于实时渲染前建议减面。
- **D435i** 采用官方 D435i xacro 引用的 D435 外壳网格，实测外形约 89.9 × 25 × 25.05 mm。
- 本轮未找到合格现成品的 **碎石坑** 与 **白色洁净工作台** 不在此资产库中；寻源记录见 [第二轮寻源报告](../../exports/sourcing_round2/report.md)。
- 生成过程的中间文件仍保留在 `build/sourcing_round2/`；本目录是已批准模型的归档位置。除 `manifest.json` 与 `catalog.csv` 外，模型文件与预览均为工作副本的原样复制，SHA-256 与源文件一致。
