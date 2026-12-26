import bpy,sys,math,os,time
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
glb,out=argv[0],argv[1]
opt={'width':900,'height':700,'samples':32,'az':-55.0,'el':26.0,'bg':0.08,'ground':(0.12,0.14,0.17),'zoom':1.0,'lens':55.0,'exposure':0.0,'rotx':0.0}
for i in range(2,len(argv),2): opt[argv[i].lstrip('-')]=type(opt[argv[i].lstrip('-')])(argv[i+1]) if argv[i].lstrip('-')!='ground' else tuple(float(x) for x in argv[i+1].split(','))
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
objs=[o for o in scene.objects if o.type=='MESH']
bpy.context.view_layer.update()
pts=[]
for o in objs:
 for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
center=(mn+mx)/2; ext=mx-mn; maxext=max(ext)
print('IMPORTED',len(objs),'meshes bounds',tuple(round(x,4) for x in mn),tuple(round(x,4) for x in mx),flush=True)
# Normalise model to max extent 1.25 units, bottom on z=0, centered in XY
root=bpy.data.objects.new('PreviewRoot',None); scene.collection.objects.link(root)
for o in list(scene.objects):
 if o is not root and o.parent is None: o.parent=root
scale=1.25/maxext; root.scale=(scale,scale,scale); root.rotation_euler=(math.radians(opt['rotx']),0,0)
bpy.context.view_layer.update()
pts=[]
for o in objs:
 for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
center=(mn+mx)/2
# material cleanup: clamp overly dark/rough? keep imported
# world
world=bpy.data.worlds.new('StudioWorld'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(opt['bg']*0.85,opt['bg']*1.0,opt['bg']*1.35,1); bg.inputs[1].default_value=0.9
# ground plane
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-0.004))
plane=bpy.context.object; plane.name='PreviewGround'
gm=bpy.data.materials.new('PreviewGroundMat'); gm.use_nodes=True; bs=gm.node_tree.nodes.get('Principled BSDF'); gc=opt['ground']; bs.inputs['Base Color'].default_value=(gc[0],gc[1],gc[2],1); bs.inputs['Roughness'].default_value=0.62; bs.inputs['Metallic'].default_value=0.0; plane.data.materials.append(gm)
# camera
az=math.radians(opt['az']); el=math.radians(opt['el'])
dist=2.30/opt['zoom'] # tuned for lens55
cam_data=bpy.data.cameras.new('PreviewCam'); cam=bpy.data.objects.new('PreviewCam',cam_data); scene.collection.objects.link(cam); scene.camera=cam; cam_data.lens=opt['lens']
target=center+Vector((0,0,0.03*maxext*scale))
cam.location=target+Vector((dist*math.cos(el)*math.cos(az),dist*math.cos(el)*math.sin(az),dist*math.sin(el)))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
# lights
def area(name,loc,energy,size,color):
 ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.shape='DISK'; ld.size=size; ld.color=color
 lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo); lo.location=loc; lo.rotation_euler=(Vector((0,0,0.45))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('Key',(-1.7,-1.8,2.4),220,2.2,(1.0,0.97,0.93))
area('Fill',(2.0,-1.2,1.35),95,2.4,(0.86,0.92,1.0))
area('Rim',(0.8,1.8,2.1),210,1.6,(0.92,0.96,1.0))
area('Top',(0.0,0.0,2.6),45,2.0,(1.0,1.0,1.0))
# render settings
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=opt['samples']; scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=0.025; scene.cycles.use_denoising=True
scene.cycles.max_bounces=8; scene.cycles.diffuse_bounces=3; scene.cycles.glossy_bounces=4
scene.render.resolution_x=opt['width']; scene.render.resolution_y=opt['height']; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=opt['exposure']
scene.render.filepath=out; scene.render.threads_mode='AUTO'
print('RENDER',out,'objects',len(objs),'scale',scale,flush=True)
bpy.ops.render.render(write_still=True)
print('DONE',out,round(time.time()-t0,1),'s',flush=True)
