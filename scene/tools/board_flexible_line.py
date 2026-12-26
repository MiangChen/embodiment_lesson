"""Render a printable visual index using Pillow and the local macOS typefaces."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import json
A=Path(__file__).resolve().parents[1]/'assets/flexible_line'
ms=json.loads((A/'manifest.json').read_text())['models']
W=2320;H=3434
sheet=Image.new('RGB',(W,H),'#F4F6F8')
d=ImageDraw.Draw(sheet)
ink='#13263A';teal='#007970';grey='#51657B'
def txt(x,y,text,sz,style='CN',fill=ink,align='lm'):
 font=ImageFont.truetype('/System/Library/Fonts/'+{'CN':'STHeiti Medium.ttc','DIN':'Supplemental/DIN Alternate Bold.ttf','EN':'Supplemental/Arial.ttf'}[style],sz,index=1 if style=='CN' else 0)
 d.text((x,y),text,fill,font,anchor=align)
d.rectangle((0,0,W,243),fill=ink)
d.rectangle((72,66,81,178),fill='#43D4C3')
txt(115,94,'柔性产线资产目录',70,fill='white')
txt(118,167,'ROBOT DEBUG CENTER     /     FLEXIBLE ASSEMBLY',33,'DIN','#84DAD0')
txt(W-72,99,'22 项资产    /    总成与组件',39,fill='white',align='rm')
txt(W-72,166,'尺寸按 X × Y × Z 排列，单位为毫米',30,fill='#C3D1DF',align='rm')
for i,m in enumerate(ms):
 k=0 if i==0 else i+1
 x=72+k%4*552;y=297+k//4*504
 w=520 if i else 1072
 im=Image.open(A/m['preview']).convert('RGB')
 if i==0:im=im.crop((0,127,960,598))
 else:im=im.crop((0,0,960,720))
 if i==0:
  im=im.resize((762,374),Image.Resampling.LANCZOS)
  sheet.paste(im,(x+155,y))
  for j in [0,761]:
   sheet.paste(im.crop((j,0,j+1,374)).resize((155,374)),(x+(917 if j else 0),y))
 else:
  im=im.resize((520,390),Image.Resampling.LANCZOS).crop((0,8,520,382));sheet.paste(im,(x,y))
 d.rectangle((x,y,x+66,y+52),fill=teal if i<3 or i>=19 else ink)
 txt(x+33,y+26,f'{i+1:02d}',30,'DIN','white','mm')
 txt(x,y+412,m['display_name'],36)
 dims=' × '.join(f'{v*1000:.1f}'.removesuffix('.0') for v in m['blender_extents_m'])
 txt(x,y+459,dims,31,'EN',grey)
 if i==0:txt(x+w,y+437,'含控制台及背景墙',30,fill=grey,align='rm')
txt(1730,2919,'5 × 4 m',58,'DIN',teal)
txt(1730,3002,'20   扩展沙盘及设备',35)
txt(1730,3068,'21   扩展空沙盘',35)
txt(1730,3134,'22   原沙盘与四周通道',35)
d.line((72,3333,W-72,3333),fill='#AFC0CC',width=2)
txt(72,3381,'20 和 21 按沙盘外沿计，22 按含通道的占地计。三者台面距地面均为 97.5 mm。',30,fill=grey)
txt(W-72,3381,'ASSETS  /  01',31,'DIN',teal,'rm')
sheet.save(A/'previews/catalog.png')
