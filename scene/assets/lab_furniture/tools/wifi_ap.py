zoom=2.0
mat('Housing','eff3f4',.05,.35);mat('Edge','c1cbd1',.48,.28);mat('Black','17232b',.15,.38);mat('LED','36e3b0',0,.18,2.0);mat('BlueLED','51b9ff',0,.18,1.8);mat('Port','d59d2d',.32,.28)
group('01  吸顶无线AP  |  180 × 180 × 40 mm')
cyl('Housing',(0,0,20),90,38,n=64,r2=86)
cyl('Edge',(0,0,.6),87,1.2,n=64)
cyl('Edge',(0,0,3),79,4,n=64)
for a in range(0,360,45):
 x=55*math.cos(radians(a));y=55*math.sin(radians(a))
 box('Black',(x,y,39),(3,3,1.8),.6)
for a in [0,90,180,270]:
 x=38*math.cos(radians(a));y=38*math.sin(radians(a))
 cyl('LED' if a in [0,180] else 'BlueLED',(x,y,39),3.2,1.5,n=24)
box('Port',(0,-72,20),(32,12,14),1.2)
box('Black',(0,-79,20),(25,1,8),.4)
for a in range(0,360,30):
 x=70*math.cos(radians(a));y=70*math.sin(radians(a))
 box('Black',(x,y,20),(3,9,2),.6)
finish('AP 外壳与指示灯')
custom.update(diameter_mm=180,height_mm=40,lan='1000 Mbps',wifi='Wi-Fi 6',bands='2.4G + 5G',poe=True)
shot={'hero':((.72,-.94,.72),(0,0,.02),52,2300,1700),'front':((0,-1.18,.37),(0,0,.02),58,2200,1500),'detail':((.47,-.62,.48),(0,-.02,.03),55,2200,1500)}
