from pathlib import Path
import os,json,math,sys
F=Path(os.environ['F']);sys.path.insert(0,str(F))
from corridors import report
B=Path(os.environ['B']);L=Path(os.environ['L']);U=Path(os.environ['U'])
data=json.loads((F/'exact.json').read_text())
meta=json.loads((L/'tools/catalog.json').read_text())
items=[]
for i,(x,y,ang) in enumerate(data['layout']):
 items.append(dict(asset="desk",name="工训桌 %02d  |  %d 排 %d 列"%(i+1,1+i//6,1+i%6),xyz=[x,y,0],yaw=180+ang,group="08  双人工训桌  |  24 套",row=i//6))
def equip(asset,name,xyz,yaw=180,group='09  教师授课区'):
 assert meta[asset].get('review')=='已通过'
 items.append(dict(asset=asset,name=name,xyz=xyz,yaw=yaw,group=group))
equip('board','86 寸教学一体机',[0,-14.88,data['lower_edge']])
if meta.get('lectern',{}).get('review')=='已通过':equip('lectern','教师讲台',[-.02,-12.94,0],0)
if meta.get('teaching_wall',{}).get('review')=='已通过':equip('teaching_wall','教学背景墙',[0,-15,0])
if meta.get('speakers',{}).get('review')=='已通过':
 for sign,desc in [(-1,'主箱'),(1,'副箱')]:
  equip('speakers','壁挂音箱  |  '+desc,[sign*2.738,-14.866,2.16]);items[-1]['select']=0 if sign==-1 else 1
data['clearances']=report(data['layout'])
print(data['clearances'])
assert data['clearances']['free_gap']>=.95
assert data['clearances']['banks']==8 and len([i for i in items if i['asset']=='desk'])==24
data['placements']=items
(F/'room.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
