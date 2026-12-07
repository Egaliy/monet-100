import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'architecture-only';bpy.ops.wm.open_mainfile(filepath=str(R/'gallery-architecture.blend'))
s=bpy.context.scene;sh=s.display.shading;sh.light='MATCAP';sh.studio_light='basic_1.exr';sh.show_shadows=False;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1;sh.curvature_valley_factor=1;s.frame_set(351);s.render.image_settings.file_format='PNG';s.render.filepath=str(R/'clay-check.png');bpy.ops.render.render(write_still=True)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'gallery-architecture.blend'))
