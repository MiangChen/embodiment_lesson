# 24 张双人工训桌试排

[Blender](../../build/ai_lab24/room.blend) · [GLB](../../build/ai_lab24/room.glb) · [全景](../../build/ai_lab24/hall.png) · [工训区俯视](../../build/ai_lab24/deskplan.png) · [全场](../../build/ai_lab24/whole.png) · [视线](../../build/ai_lab24/plan24.png) · [测量记录](../../build/ai_lab24/room-ok.json)

沿用北侧 5 × 4 米沙盘的总场景。24 桌、48 凳分 4 排，每排左右各 3 桌连排。每组三连桌长 4.50 m。主通道净宽 2.10 m，排中心间距 2.60 m，前排凳子到后排桌沿的净距约 1.49 m。每张桌子可以单独移动。南侧安装 86 英寸教学一体机。白色背景墙仅作预览，未写入场地。原工程和北侧设备没有改动。

试排使用同一款双人工训桌的共享网格，5060 与 5080 共用外观。视线是从各凳面中心正上方射向教学屏的 17 × 11 个采样点，未包含人体、反光及文字辨识。模型的净距仅供空间设计参考。

在装有 Blender 5.2、Python 3、NumPy、Shapely 和 Pillow 的 Mac 上，可用 `bash tools/ai_lab24/run.sh` 重建。位置参数在 `exact.py` 中，`arrange.py` 按已通过的教学资产添加设备。输出存入 `build/ai_lab24/`。
