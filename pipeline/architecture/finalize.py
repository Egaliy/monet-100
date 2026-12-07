import bpy
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]/'architecture-only';bpy.ops.wm.open_mainfile(filepath=str(R/'gallery-architecture.blend'));s=bpy.context.scene;cam=s.camera;cam.animation_data_clear()
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
for i in range(720):
 u=i/719;e=u*u*(3-2*u);cam.location=(0,2+58.626*e,1.65+.35*e);target=Vector(cam.location)+Vector((0,18,1.1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1)
cam.animation_data.action.name='Architecture_flythrough_30s';s.frame_end=720;s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'gallery-architecture.blend'))
bpy.ops.export_scene.gltf(filepath=str(R/'gallery-architecture.glb'),export_format='GLB',export_cameras=True,export_lights=False,export_animations=True,export_frame_range=True,export_animation_mode='ACTIONS',export_force_sampling=True)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
for i in range(720):
 s.frame_set(i+1);s.render.filepath=str(R/'frames'/f'{i:04d}.jpg');bpy.ops.render.render(write_still=True)
print('DONE',flush=True)
