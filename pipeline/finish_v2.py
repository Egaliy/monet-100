import bpy,json,math,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(R/'monet-100.blend'))
s=bpy.context.scene;states=json.loads((R/'handoff/lighting.json').read_text())
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in [1,3,5])
def apply(st):
 for o in bpy.data.objects:
  if o.type=='LIGHT':
   if o.name.startswith(('skylight_','oval_skylight_')):o.data.energy=st['power'];o.data.color=rgb(st['color'])
   else:o.data.energy=st['picture']
 p=bpy.data.materials['matte_skylight'].node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*rgb(st['color']),1);p.inputs['Emission Strength'].default_value=st['sky']
 p=bpy.data.materials['water_replace_with_shader'].node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(st['water']),1)
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(*rgb(st['fog']),1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.16 if st['id']!='night' else .025
 s.view_settings.exposure=st['exposure']
# Use Metal when supported; fallback CPU remains valid.
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='METAL';prefs.get_devices()
 for d in prefs.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
except Exception as e: print('CPU_FALLBACK',e)
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
# Consolidate repeated structural parts for efficient web rendering.
for prefix,name in [('skylight_longitudinal','skylight_grid_long'),('skylight_crossbar','skylight_grid_cross'),('stone_joint','stone_joints')]:
 obs=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefix)]
 if obs:
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();obs[0].name=name
# Remove orphan actions left by starting from the previous scene.
for a in list(bpy.data.actions):
 if a.users==0:bpy.data.actions.remove(a)
for o in bpy.data.objects:
 if o.animation_data and o.animation_data.action:
  if o.name.startswith('camera_closeup_'):o.animation_data.action.name=o.name.replace('camera_','')
  elif o.name=='camera_portal':o.animation_data.action.name='portal_09'
s.camera=bpy.data.objects['camera_scroll'];s.frame_set(1);s.render.resolution_percentage=65
s.render.filepath=str(R/'renders/architecture-v2-check.png');bpy.ops.render.render(write_still=True)
s.render.resolution_percentage=100
wall=bpy.data.objects['wall'];mat=wall.data.materials[0].copy();mat.name='wall_lightmap';wall.data.materials[0]=mat
node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.name='Baked irradiance';mat.node_tree.nodes.active=node
bpy.ops.object.select_all(action='DESELECT');wall.select_set(True);bpy.context.view_layer.objects.active=wall
s.render.bake.use_pass_direct=True;s.render.bake.use_pass_indirect=True;s.render.bake.use_pass_color=True;s.render.bake.margin=12
images=[]
for st in states:
 apply(st);im=bpy.data.images.new('lightmap_'+st['id'],width=2048,height=2048,alpha=False);node.image=im;mat.node_tree.nodes.active=node
 print('BAKE_START',st['id'],flush=True);bpy.ops.object.bake(type='DIFFUSE');im.filepath_raw=str(R/'lightmaps'/('wall_'+st['id']+'.png'));im.file_format='PNG';im.save();images.append(im);print('BAKE_DONE',st['id'],flush=True)
# Keep original physically lit source for cycles references; images packed for handoff.
for im in images:im.use_fake_user=True;im.pack()
apply(states[0]);s.frame_set(1);s.camera=bpy.data.objects['camera_scroll']
bpy.ops.wm.save_as_mainfile(filepath=str(R/'monet-100.blend'))
# Export default dawn bake as base color; external six-state files use identical UV.
node.image=images[0];mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for o in list(bpy.data.collections['Architecture'].objects):
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
bpy.ops.export_scene.gltf(filepath=str(R/'monet-100-uncompressed.glb'),export_format='GLB',export_cameras=True,export_lights=True,export_extras=True,export_animations=True,export_frame_range=False,export_animation_mode='ACTIONS',export_force_sampling=True)
# Do not double-light reference renders: remove baked texture connection.
for link in list(mat.node_tree.links):
 if link.from_node==node:mat.node_tree.links.remove(link)
source=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n!=node);mat.node_tree.links.new(source.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
s.cycles.samples=16;s.render.image_settings.file_format='PNG'
# Exact same view for all six states.
s.frame_set(1);s.camera=bpy.data.objects['camera_scroll']
for st in states:
 apply(st);s.render.filepath=str(R/'renders'/(st['id']+'.png'));print('RENDER_START',st['id'],flush=True);bpy.ops.render.render(write_still=True);print('RENDER_DONE',st['id'],flush=True)
print('FINISH_COMPLETE',flush=True)
