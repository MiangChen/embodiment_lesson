def timber(n='AshGrain',tone='d9bb94',rough=.5):
 mat(n,tone,.0,rough);m=M[n];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 tex=nt.nodes.new('ShaderNodeTexImage')
 pic=D.images.load(str(P/'materials/ash_grain.png'),check_existing=True);pic.pack();pic.filepath_raw='//../materials/ash_grain.png'
 tex.image=pic
 nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 bs.inputs['Specular IOR Level'].default_value=.25
def wooduv(o,origin=0,scale=1.85):
 me=o.data;uv=me.uv_layers.new(name='Grain')
 for p in me.polygons:
  axes=sorted(range(3),key=lambda i:abs(p.normal[i]))
  ax,ay=sorted(axes[:2])
  for j in p.loop_indices:
   pt=me.vertices[me.loops[j].vertex_index].co
   uv.data[j].uv=(.37+(pt[ax]+origin)/scale,.44+2*pt[ay]/scale)
 return o
