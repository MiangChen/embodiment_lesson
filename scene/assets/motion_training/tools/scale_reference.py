def preview_go2(x,y,bottom,angle=0):
 coll='03_Unitree_Go2_quadruped'
 with D.libraries.load(str(R/'exports/debug_center_north_5x4.blend'),link=False) as (a,z):
  assert coll in a.collections,a.collections;z.collections=[coll]
 ref=z.collections[0]
 go=obj('比例参考  |  原场地的 Go2，非本资产',st);go.instance_type='COLLECTION';go.instance_collection=ref
 ref.instance_offset=(3.46,5.68,.08712968);go.location=(x,y,bottom);go.rotation_euler.z=radians(angle)
 b.context.view_layer.update();g=b.context.evaluated_depsgraph_get()
 items=[v.matrix_world.copy() for v in g.object_instances if v.is_instance and v.object.type=='MESH' and v.parent.original==go]
 assert len(items)==17,len(items)
 return go
