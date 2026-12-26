import bpy as b,os
from pathlib import Path
from mathutils import Vector
b.ops.wm.open_mainfile(filepath=str(Path(os.getenv('U'))/'ai_workstation.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
for o in s.objects:
 if o.type=='MESH':
  o.hide_render=not any(c.name.startswith(('13  ','09  ')) for c in o.users_collection)
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.resolution_x=2000;s.render.resolution_y=1900;s.cycles.samples=24
cam=s.camera;cam.data.lens=59;cam.location=(-1.55,-.78,1.49);cam.rotation_euler=(Vector((-.45,-.04,.948))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=.78
s.render.filepath=os.environ['F']+'/piper_screen.png'
b.ops.render.render(write_still=True)
