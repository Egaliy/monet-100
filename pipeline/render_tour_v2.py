import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(R/'monet-100.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.display.render_aa='5';s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=.5;s.display.shading.color_type='SINGLE';s.display.shading.single_color=(.68,.67,.65);s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.background_type='WORLD';s.world.color=(.4,.4,.4)
s.camera=bpy.data.objects['camera_scroll'];s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
(R/'animation/frames-v2').mkdir(exist_ok=True)
# Full 60-second spline rendered at native 24fps.
for i in range(1441):
 
 if (R/'animation/frames-v2'/('%04d.jpg'%i)).exists():continue
 s.frame_set(1+i);s.render.filepath=str(R/'animation/frames-v2'/('%04d.jpg'%i));bpy.ops.render.render(write_still=True)
print('TOUR_COMPLETE',flush=True)
