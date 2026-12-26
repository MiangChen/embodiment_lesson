"""Reimport the final GLBs in Blender, verify actual dimensions and render previews."""
import bpy as b, numpy as np, sys, json, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
A=R/'assets/flexible_line';W=R/'build/flexible_line';D=b.data
models=json.loads((W/'models.json').read_text())
def points(obs):
 pts=[]
 for o in obs:
  a=np.empty(len(o.data.vertices)*3,np.float32)
  o.data.vertices.foreach_get('co',a)
  mx=np.array(o.matrix_world)
  pts.append(a.reshape(-1,3)@mx[:3,:3].T+mx[:3,3])
 return np.vstack(pts)
def one(m):
 key=m['id']
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=str(A/m['file']),import_pack_images=True)
 s=b.context.scene
 assert not any(o.type in {'CAMERA','LIGHT'} for o in s.objects)
 mesh=[o for o in s.objects if o.type=='MESH']
 assert len(mesh)==m['mesh_objects'],key
 pts=points(mesh);lo=pts.min(0);hi=pts.max(0)
 error=float(np.max(np.abs(np.array([lo,hi])-m['blender_bounds_m'])))
 print('TEST',key,lo,hi,error,flush=True)
 assert error<.00001 and abs(lo[2])<1e-5,key
 scale=max(hi-lo)
 center=Vector((lo+hi)/2)
 if key=='flexible_line':
  for name in ['Wall_','Leg_','Foundation_']:
   assert abs(points([o for o in mesh if o.name.startswith(name)])[:,2].min())<1e-5
 world=D.worlds.new('Studio');s.world=world;world.use_nodes=True
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.72,.83,1,1);bg.inputs[1].default_value=.52
 b.ops.mesh.primitive_plane_add(size=scale*80,location=(0,0,-.000055))
 mat=D.materials.new('Sweep');mat.use_nodes=True;pr=mat.node_tree.nodes.get('Principled BSDF');pr.inputs[0].default_value=(.48,.54,.63,1);pr.inputs['Roughness'].default_value=.73
 b.context.object.data.materials.append(mat)
 def light(position,power,size,color):
  ld=D.lights.new('Studio softbox','AREA');ld.energy=power*scale**2;ld.shape='DISK';ld.size=size*scale;ld.color=color
  o=D.objects.new('Studio softbox',ld);s.collection.objects.link(o);o.location=center+Vector(position)*scale;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 light((-.82,-.94,1.5),44,1.18,(1,.93,.86));light((1.4,-.35,.8),23,.95,(.66,.81,1));light((.42,1.05,1.28),48,1.1,(.8,.89,1))
 d=D.cameras.new('Catalog');cam=D.objects.new('Catalog',d);s.collection.objects.link(cam);s.camera=cam;d.type='ORTHO';d.clip_start=.001;d.clip_end=400
 angle={'zone_5x4':(.21,-1,1.32),'populated_sandbox_5x4':(.32,-1,.96),'training_sandbox_5x4':(.32,-1,.96),'flexible_line':(.13,-1,.35),'populated_sandbox':(.38,-1,.8),'training_sandbox':(.38,-1,.8),'teaching_console':(.45,-1,.42),'display_wall':(.15,-1,.20),'mobile_manipulator':(1,-1.48,.84),'material_carrier':(1,-1.48,.85),'chassis_01':(1,-1.48,.84),'chassis_02':(1,-1.48,.84),'pick_arm':(.58,-1,.53),'place_arm':(-.53,-1,.53),'lift_module':(-.56,-1,.75)}.get(key,(.5,-1,.57))
 vec=Vector(angle).normalized();rot=(-vec).to_track_quat('-Z','Y');cam.rotation_euler=rot.to_euler()
 xy=pts@np.array(rot.to_matrix())[:,:2]
 a=xy.min(0);z=xy.max(0);mid=(a+z)/2;size=z-a
 cam.location=(rot@Vector((*mid,0)))+vec*(vec.dot(center)+scale*3)
 d.ortho_scale=max(size[0],size[1]*4/3)*1.16
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=10;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=False;s.cycles.sample_clamp_indirect=3
 s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.2
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.filepath=str(A/m['preview']);b.ops.render.render(write_still=True)
 if key in ('populated_sandbox_5x4','zone_5x4'):
  s.cycles.samples=16
  if key=='populated_sandbox_5x4':
   s.render.resolution_x=2160;s.render.resolution_y=1620
   d.ortho_scale/=1.035
   s.render.filepath=str(W/'perspective.png');b.ops.render.render(write_still=True)
  s.render.resolution_x=2000;s.render.resolution_y=1600
  cam.rotation_euler=(0,0,0);cam.location=(0,0,10);d.ortho_scale=5.48
  s.render.filepath=str(W/(key+'_plan.png'));b.ops.render.render(write_still=True)
 return dict(id=key,mesh_objects=len(mesh),min_z_m=round(float(lo[2]),8),max_bound_error_m=round(error,9))
records=[]
if '--extended' in sys.argv:
 records=json.loads((W/'roundtrip.json').read_text())[:19];models=models[19:]
for m in models:
 records.append(one(m))
 (W/'roundtrip.json').write_text(json.dumps(records,indent=2))
