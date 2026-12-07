import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]/'architecture-only'
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'monet-100.blend'))
s=bpy.context.scene
# A separate architecture-only scene; the textured source remains untouched.
for o in list(bpy.data.objects):
 if o.name not in bpy.data.collections['Architecture'].objects:
  bpy.data.objects.remove(o,do_unlink=True)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if im.name not in ['Render Result','Viewer Node']:bpy.data.images.remove(im)
clay=bpy.data.materials.new('Neutral clay');clay.use_nodes=True;p=clay.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.65,.65,.65,1);p.inputs['Roughness'].default_value=.85
for o in bpy.data.objects:
 if o.type=='MESH':o.data.materials.clear();o.data.materials.append(clay)
for c in list(bpy.data.collections):
 if c.name!='Architecture' and not c.objects:bpy.data.collections.remove(c)
camdata=bpy.data.cameras.new('Architecture flythrough');cam=bpy.data.objects.new('Architecture flythrough',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.lens=26;camdata.clip_start=.03;camdata.clip_end=250
OY=72.626+7.5*math.sqrt(1-(4/12.5)**2)
frames=840
for i in range(frames):
 t=i/24
 if t<=29:
  u=t/29;e=u*u*(3-2*u);pos=Vector((0,2+(OY-2)*e,1.65+.35*e));target=pos+Vector((0,18,1.1))
 else:
  u=(t-29)/6;e=u*u*(3-2*u);a=e*math.radians(55);pos=Vector((0,OY,2));target=pos+Vector((12*math.sin(a),12*math.cos(a),1.1))
 cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1)
cam.animation_data.action.name='Architecture_flythrough_35s'
s.frame_start=1;s.frame_end=frames;s.render.fps=24;s.frame_set(1)
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.display.render_aa='8';sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.4;sh.color_type='SINGLE';sh.single_color=(.65,.65,.65);sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.1;sh.background_type='WORLD';s.world.color=(.28,.28,.28)
s.world.use_nodes=False;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
bpy.ops.wm.save_as_mainfile(filepath=str(R/'gallery-architecture.blend'))
bpy.ops.export_scene.gltf(filepath=str(R/'gallery-architecture.glb'),export_format='GLB',export_cameras=True,export_lights=False,export_animations=True,export_frame_range=True,export_animation_mode='ACTIONS',export_force_sampling=True)
(R/'frames').mkdir(exist_ok=True)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
for i in range(frames):
 s.frame_set(i+1);s.render.filepath=str(R/'frames'/f'{i:04d}.jpg');bpy.ops.render.render(write_still=True)
 if i%120==0:print('FRAME',i,flush=True)
print('DONE',flush=True)
