import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(R/'monet-100.blend'))
for action in list(bpy.data.actions):
 if action.users==0:bpy.data.actions.remove(action)
for o in bpy.data.objects:
 if o.animation_data and o.animation_data.action:
  a=o.animation_data.action
  if o.name.startswith('camera_closeup_'):a.name=o.name.replace('camera_','')
  if o.name=='camera_portal':a.name='portal_09'
for p in (R/'lightmaps').glob('wall_*.png'):
 name='lightmap_'+p.stem[5:]
 im=bpy.data.images.get(name)
 if im:
  if im.packed_file:im.unpack(method='REMOVE')
  im.filepath=str(p);im.reload()
 else:im=bpy.data.images.load(str(p));im.name=name
 im.use_fake_user=True;im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(R/'monet-100.blend'))
mat=bpy.data.materials['wall_lightmap'];node=mat.node_tree.nodes.get('Baked irradiance');node.image=bpy.data.images['lightmap_dawn'];mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for o in list(bpy.data.collections['Architecture'].objects):
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
bpy.ops.export_scene.gltf(filepath=str(R/'monet-100-uncompressed.glb'),export_format='GLB',export_cameras=True,export_lights=True,export_extras=True,export_animations=True,export_frame_range=False,export_animation_mode='ACTIONS',export_force_sampling=True)
