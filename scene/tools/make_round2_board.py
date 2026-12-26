from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'exports/sourcing_round2'
PRE=OUT/'previews'
FONT='/System/Library/Fonts/STHeiti Medium.ttc'
def f(n): return ImageFont.truetype(FONT,n)
W=1800; M=48; GAP=24; CW=(W-2*M-2*GAP)//3; IMG_H=420; CARD_H=592; HEADER=184; FOOTER=250; ROWGAP=26
H=HEADER+3*CARD_H+2*ROWGAP+FOOTER
im=Image.new('RGB',(W,H),(13,19,27)); d=ImageDraw.Draw(im)
# subtle header band
d.rectangle((0,0,W,HEADER-8),fill=(17,25,35))
d.rectangle((M,44,M+8,124),fill=(89,205,164))
d.text((M+28,36),'具身智能训练场景｜第二轮资产寻源',font=f(52),fill=(239,244,248))
d.text((M+30,108),'官方来源 · 9 个可追溯模型预览   |   碎石坑与白色洁净工作台存在成品缺口',font=f(26),fill=(168,184,201))
d.text((W-M-330,54),'ROUND 2  /  OFFICIAL ASSETS',font=f(21),fill=(117,221,170))
cards=[
 ('piper.png','松灵 AgileX PiPER 六轴机械臂','官方 URDF + DAE · MIT','负载 1.5 kg · 工作半径 626 mm · 轻量桌面操作首选'),
 ('myarm_m750.png','大象 myArm M750 六轴机械臂','官方 URDF + DAE · BSD-2-Clause','9 个连杆 · 零位约 138 万三角面 · 高精度外观网格'),
 ('mycobot_320_pi_2022.png','大象 myCobot 320 Pi 六轴机械臂','官方 URDF + DAE · BSD-2-Clause','负载 1 kg · 工作半径 350 mm · 小型桌面操作'),
 ('mycobot_pro_630.png','大象 myCobot Pro 630 六轴机械臂','官方 URDF + DAE · BSD-2-Clause','7 个连杆 · 零位高约 0.866 m · 较大行程候选'),
 ('myarm_c650.png','大象 myArm C650 六轴机械臂','官方 URDF + DAE · BSD-2-Clause','9 个连杆 · 零位宽约 0.581 m · myArm 系列备选'),
 ('d435i.png','Intel RealSense D435i 深度相机','官方 ROS2 描述网格 · Apache-2.0','机身约 89.9 × 25 × 25.05 mm · 官方单色 DAE'),
 ('orin_nano_devkit.png','NVIDIA Jetson Orin Nano 开发套件','NVIDIA 官方 STEP · 公开下载','P3766 模组包络 + P3768 载板 · CAD 分层配色'),
 ('orin_nx_nano_module.png','NVIDIA Orin NX / Nano 模组','NVIDIA 官方 STEP · 公开下载','P3767 · 约 69.6 × 45 × 7.7 mm · CAD 分层配色'),
 ('agx_orin_module.png','NVIDIA Jetson AGX Orin 模组','NVIDIA 官方 STEP · 公开下载','P3701 · 约 87 × 100 × 16.3 mm · 简化外壳'),
]
def fit(text,font,maxw):
    if d.textlength(text,font=font)<=maxw: return text
    while len(text)>1 and d.textlength(text+'…',font=font)>maxw: text=text[:-1]
    return text+'…'
for i,(fn,title,tag,detail) in enumerate(cards):
    r,c=divmod(i,3); x=M+c*(CW+GAP); y=HEADER+r*(CARD_H+ROWGAP)
    d.rounded_rectangle((x,y,x+CW,y+CARD_H),radius=18,fill=(23,31,42),outline=(49,64,82),width=2)
    src=Image.open(PRE/fn).convert('RGB'); src.thumbnail((CW,IMG_H),Image.Resampling.LANCZOS)
    px=x+(CW-src.width)//2; py=y+(IMG_H-src.height)//2
    im.paste(src,(px,py))
    d.text((x+22,y+IMG_H+18),fit(title,f(31),CW-44),font=f(31),fill=(239,244,248))
    d.text((x+22,y+IMG_H+63),fit(tag,f(21),CW-44),font=f(21),fill=(117,221,170))
    d.text((x+22,y+IMG_H+99),fit(detail,f(21),CW-44),font=f(21),fill=(181,194,209))
# footer gap notes
fy=HEADER+3*CARD_H+2*ROWGAP+22
d.line((M,fy-8,W-M,fy-8),fill=(55,70,88),width=2)
d.text((M,fy+16),'本轮缺口｜两项需要定制或二次加工',font=f(34),fill=(255,201,113))
d.text((M,fy+70),'碎石坑：未找到现成的 ≈3×3 m 有边框成品。建议复用沙坑边框，表面采用扫描碎石或程序化碎石填充。',font=f(26),fill=(216,224,233))
d.text((M,fy+110),'白色工作台：未找到同时满足 ≥1500×700×750 mm、白色、光洁易清洁、优质钢架的量产模型。建议按规格定制。',font=f(26),fill=(216,224,233))
d.text((M,fy+164),'注：机械臂与相机的预览着色为示意，官方 DAE 多为单色；Orin 颜色来自 STEP 图层。原始官方文件均单独保留。',font=f(22),fill=(143,161,180))
out=OUT/'contact_round2_zh.jpg'; im.save(out,quality=91,optimize=True,progressive=True); print(out,im.size,out.stat().st_size)
