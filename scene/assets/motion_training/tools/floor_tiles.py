zoom=1.92
run('scale_reference')
mat('EPDM','356e5a',0,.79);mat('Base','27322e',0,.82)
nt=M['EPDM'].node_tree;bs=nt.nodes.get('Principled BSDF')
for n in ['rubber','rubber_n']:
 tex=nt.nodes.new('ShaderNodeTexImage')
 pic=D.images.load(str(P/'materials'/(n+'.png')));pic.pack();pic.filepath_raw='//../materials/'+n+'.png';tex.image=pic
 if n=='rubber':nt.links.new(tex.outputs[0],bs.inputs[0])
 else:
  pic.colorspace_settings.name='Non-Color';norm=nt.nodes.new('ShaderNodeNormalMap')
  norm.inputs['Strength'].default_value=.64;nt.links.new(tex.outputs[0],norm.inputs[1]);nt.links.new(norm.outputs[0],bs.inputs['Normal'])
group('01  软地  |  35 块可拆塑胶垫')
box('Base',(0,0,6.5),(500,500,13),1.25)
box('EPDM',(0,0,16.5),(499.3,499.3,7),2.4)
ob=finish('塑胶垫  01  |  500 × 500 mm')
uv=ob.data.uv_layers.new(name='UV')
for face in ob.data.polygons:
 i,j=sorted(sorted(range(3),key=lambda ii:abs(face.normal[ii]))[:2])
 for li in face.loop_indices:
  v=ob.data.vertices[ob.data.loops[li].vertex_index].co
  uv.data[li].uv=(v[i]*2+.5,v[j]*2+.5)
for j in range(5):
 for i in range(7):
  k=j*7+i
  if k==0:tile=ob
  else:tile=obj('塑胶垫  %02d  |  500 × 500 mm'%(k+1),C,ob.data,G)
  tile.location=(.5*(i-3),.5*(j-2),0);tile.rotation_euler.z=((3*i+j*5+i*j)%4)*pi*.5
  tile['行']=j+1;tile['列']=i+1
def extra_lights():
 global dog
 dog=preview_go2(-.075,.05,.020,-22)
 for l in D.lights:l.energy*=.65
 D.lights['右补光'].energy*=.6
def prepare_shot(n):dog.hide_render=n!='scale'
custom.update(tiles=35,pattern=[7,5],tile_mm=[500,500,20],top_layer_mm=7,area_m2=8.75)
shot={'hero':((-3.44,-5.15,4.48),(-.17,-.055,.002),51,2650,1750),'scale':((-2.84,-4.2,2.32),(-.2,-.14,.146),38,2500,1620),'detail':((-1.84,-1.86,.472),(-1.248,-1.087,.012),51,2080,1320)}
