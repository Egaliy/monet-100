import bpy,bmesh,math,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(R/'monet-100.blend'))
s=bpy.context.scene
wall=bpy.data.objects['wall'];bm=bmesh.new();bm.from_mesh(wall.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
bmesh.ops.dissolve_degenerate(bm,dist=.00001,edges=list(bm.edges))
bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges),delimit={'NORMAL','MATERIAL'})
bm.to_mesh(wall.data);bm.free();wall.data.update()
bpy.ops.object.select_all(action='DESELECT');wall.select_set(True);bpy.context.view_layer.objects.active=wall
wall.data.uv_layers.active_index=0
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003);bpy.ops.object.mode_set(mode='OBJECT')
# Dilation fills narrow island edges; UV1 remains a metric material projection.
mat=wall.data.materials[0];node=mat.node_tree.nodes.get('Baked irradiance');mat.node_tree.nodes.active=node
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='METAL';prefs.get_devices()
 for d in prefs.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
except:pass
states=json.loads((R/'handoff/lighting.json').read_text())
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in [1,3,5])
def apply(st):
 for o in bpy.data.objects:
  if o.type=='LIGHT':
   if o.name.startswith(('skylight_','oval_skylight_')):o.data.energy=st['power'];o.data.color=rgb(st['color'])
   else:o.data.energy=st['picture']
 bpy.data.materials['matte_skylight'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=st['sky']
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(*rgb(st['fog']),1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.16 if st['id']!='night' else .025
s.render.bake.use_pass_direct=True;s.render.bake.use_pass_indirect=True;s.render.bake.use_pass_color=True;s.render.bake.margin=8
for st in states:
 apply(st);im=bpy.data.images.get('lightmap_'+st['id']);node.image=im
 if im.packed_file:im.unpack(method='REMOVE')
 bpy.ops.object.bake(type='DIFFUSE');im.filepath_raw=str(R/'lightmaps'/('wall_'+st['id']+'.png'));im.file_format='PNG';im.save();im.pack();print('BAKE_DONE',st['id'],flush=True)
apply(states[0]);s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'monet-100.blend'))
