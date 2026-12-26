stage='wall';zoom=.245
mat('MeshEdge','343c43',.43,.49)
mat('Rear','27313a',.27,.41)
for sign in [-1,1]:
 head='主箱' if sign<0 else '副箱'
 group(('01  左  |  主音箱' if sign<0 else '02  右  |  副音箱'),(sign*152,0,0),5 if sign<0 else 4)
 # Mounting yoke clamped to the side pivots.
 for z in (41,263):panel('Alloy',(0,-5,z),138,18,9,4)
 for j in [-1,1]:
  panel('Alloy',(j*86,-5,152),40,240,10,6)
  box('Alloy',(j*106,-84,165),(6,163,42),2)
  cyl('Alloy',(j*106,-165,165),21,5.87,side,48)
  cyl('Steel',(j*100,-165,165),18,6,side,48)
  cyl('Frame',(j*111,-165,165),15,4,side,48)
  cyl('Charcoal',(j*115,-165,165),12,4,side,30)
  bolts(j*117.32,-165,165,7,'Al',(0,90*j,0))
  for z in (68,236):bolts(j*86,-10.5,z,5)
 finish(head+'  |  U 形钢制壁挂架')
 box('Porcelain',(0,-158,165),(196,176,330),14)
 panel('Ash',(0,-245,165),194,327,9,14)
 panel('Pearl',(0,-251,165),194,326,8,13)
 panel('Graphite',(0,-256,165),177,310,6,11)
 panel('MeshEdge',(0,-259.4,165),168,298,1.8,8)
 finish(head+'  |  弧边箱体和前格栅压圈',(0,-165,165))
 tex=plate('perforation',0,-260.42,165,160,288)
 tex.name=head+'  |  冲孔网罩与两分频单元示意'
 M['perforation'].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.65
 panel('Charcoal',(0,-260.95,32),43,12,1.1,2)
 for i in range(3):box('WhiteLED' if i!=1 else 'MintLED',(-5+i*5,-261.72,32),(2.8,.56,5+(i==1)*3),.2)
 if sign<0:cyl('MintLED',(68,-261,31),1.8,1.3,front,20)
 finish(head+'  |  标识及指示灯')
 for x in [-74,74]:
  for z in [23,307]:bolts(x,-69.5,z,4,'Frame',(-90,0,0))
 for z in [270,285]:
  for i in range(-7,8):box('Steel',(i*9,-69.64,z),(3,1.1,9),.48)
 if sign<0:
  # Offset from the mounting plate to keep the rear connectors accessible.
  panel('Rear',(0,-69.65,152),116,193,3,8)
  for x in (-50,50):
   for z in [63,239]:bolts(x,-67.75,z,3,'Al',(-90,0,0))
  for x in (-29,29):
   cyl('Frame',(x,-65,189),12,6,front,40);cyl('Charcoal',(x,-57,189),10,13,front,40)
   box('Pearl',(x,-50.28,194),(1.6,1,6),.46)
  for x,m0 in [(-19,'Red'),(19,'Pearl')]:
   cyl('Al',(x,-65,137),8,6,front);cyl(m0,(x,-61,137),6,4,front);cyl('Carbon',(x,-58.5,137),3.3,1.5,front)
  box('Carbon',(-23,-65,91),(23,6,20),2);box('Red',(-23,-60,91),(15,5,14),1.8,(7,0,0))
  plate('amplifier',0,-67.9,152,110,178.75).rotation_euler.z=pi
 else:
  panel('Rear',(0,-69.65,98),92,44,3,6)
 box('PCB',(19,-63,91),(32,10,14),1)
 for x in (12,26):cyl('Al',(x,-57,91),4,2,front,20);box('Rubber',(x,-55.6,91),(4,1,1))
 finish(head+'  |  背面检修盖与接线端子')
custom.update(baffle_width_mm=196,cabinet_height_mm=330,pair_count=1,woofer_in=5.5,tweeter_in=3)
def extra_lights():softbox('后面板柔光',(-1.64,2.65,1.52),(-.61,0,.58),1.54,1.6,110,(.88,.92,1))
shot={'hero':((.705,-1.456,.52),(.023,-.134,.158),65,2490,1610),'detail':((-.325,.865,.25),(-.153,-.103,.166),74,1980,1610)}
