# Render stage in its own collection, separate from drag-and-drop geometry.
st=col(s.collection,'摄影棚  ·  仅渲染时显示',8)
s.world=D.worlds.new('Neutral daylight')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.75,.81,.94,1);bg.inputs[1].default_value=.40
def point(o,tgt):o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
def softbox(n,pt,tgt,w,h,energy,col):
 l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w*zoom;l.size_y=h*zoom;l.energy=energy*zoom**2;l.color=col
 ob=obj(n,st,l);ob.location=Vector(pt)*zoom;point(ob,Vector(tgt)*zoom)
def sheet(n,vs,hexcol):
 mesh=D.meshes.new(n);mesh.from_pydata(vs,[],[(0,1,2,3)]);mat(n,hexcol,0,.8);mesh.materials.append(M[n])
 return obj(n,st,mesh)
def reference(asset_name,loc,angle=0):
 info2=json.loads((P/'tools'/'catalog.json').read_text())[asset_name]
 with b.data.libraries.load(str(P/'models'/(asset_name+'.blend')),link=False) as (source,target):target.collections=[info2['title']]
 ref=target.collections[0];ref.asset_clear();ref.use_fake_user=False
 ins=obj('合看  |  '+asset_name,st);ins.instance_type='COLLECTION';ins.instance_collection=ref;ins.location=loc;ins.rotation_euler.z=radians(angle)
 return ins
if stage=='wall':
 sheet('浅灰墙面',[(-16,.001,-10),(16,.001,-10),(16,.001,16),(-16,.001,16)],'bec5c8')
 softbox('窗光',(-2.8,-2.0,3.6),(0,0,.5),2.3,2.9,315,(1,.93,.85))
 softbox('反光板',(3.8,-1.1,1.7),(.8,0,.44),2,2.4,110,(.76,.87,1))
 softbox('条形柔光',(.5,-.36,2.9),(0,0,.37),4,.46,90,(1,.99,.96))
else:
 sheet('影棚地面',[(-100,-100,-.0001),(100,-100,-.0001),(100,100,-.0001),(-100,100,-.0001)],'8093a5')
 softbox('窗光',(-1.72,-1.84,2.8),(0,0,.54),1.7,1.7,105,(1,.92,.83))
 softbox('右补光',(2.4,-1,1.96),(0,0,.62),1.5,1.5,52,(.84,.9,1))
 softbox('轮廓光',(-.1,1.42,2.43),(0,0,.64),2.1,1,115,(.77,.88,1))
 softbox('前补光',(.23,-2.38,.94),(0,0,.45),1.35,1.6,25,(.96,.97,1))
if 'extra_lights' in globals():extra_lights()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.15
cams={}
for n,values in shot.items():
 pos,aim,lens,wd,ht=values
 d=D.cameras.new(n);cam=obj(n,st,d);cam.location=pos;point(cam,aim);d.clip_start=.004;d.clip_end=200
 if lens<0:d.type='ORTHO';d.ortho_scale=-lens
 else:d.lens=lens
 cams[n]=cam
def setcam(n):
 s.camera=cams[n];wd,ht=shot[n][3:];s.render.resolution_x=wd;s.render.resolution_y=ht
setcam('hero')
for scr in D.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
   v=sp.region_3d;v.view_perspective='ORTHO';v.view_rotation=s.camera.rotation_euler.to_quaternion()
   v.view_distance=max(info['dimensions'])*.0013;v.view_location=shot['hero'][1];sp.clip_start=.0003
for n,cam in cams.items():
 if mode!='final' and n not in args and not (len(args)==0 and n=='hero'):continue
 if stage=='wall':D.objects['浅灰墙面'].hide_render=bool(cam.location.y>0)
 if 'prepare_shot' in globals():prepare_shot(n)
 setcam(n);s.cycles.samples=5 if mode!='final' else 24;s.cycles.use_adaptive_sampling=mode=='final';s.cycles.adaptive_threshold=.03
 if mode!='final':s.render.resolution_percentage=48
 path=(W if mode!='final' else P/'previews')/(key+'_'+n+'.png');s.render.filepath=str(path)
 b.ops.render.render(write_still=True)
if mode=='final':
 st.hide_viewport=True
 for oo in st.objects:oo.hide_select=True
 if stage=='wall':D.objects['浅灰墙面'].hide_render=False
 if 'prepare_shot' in globals():prepare_shot('hero')
 setcam('hero');s.render.filepath='//';s.cycles.samples=48
 with b.context.temp_override(id=master):b.ops.ed.lib_id_load_custom_preview(filepath=str(P/'previews'/(key+'_hero.png')))
 b.ops.wm.save_as_mainfile(filepath=str(model.with_suffix('.blend')),compress=True,relative_remap=False)
