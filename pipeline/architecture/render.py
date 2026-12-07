import bpy,math
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'architecture-only';bpy.ops.wm.open_mainfile(filepath=str(R/'gallery-architecture.blend'));s=bpy.context.scene
old=bpy.data.objects.get('skylight_grid_cross')
if old:bpy.data.objects.remove(old,do_unlink=True)
v=[];f=[]
for j in range(37):
 base=len(v);y=72.626*j/36
 for k in range(33):
  x=-3+6*k/32;z=7.78+.2*(1-(x/3)**2)
  v.extend([(x,y-.028,z-.035),(x,y+.028,z-.035),(x,y+.028,z+.035),(x,y-.028,z+.035)])
 for k in range(32):
  a=base+4*k
  for q in range(4):f.append((a+q,a+(q+1)%4,a+4+(q+1)%4,a+4+q))
me=bpy.data.meshes.new('Smooth skylight grid');me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new('skylight_grid_cross',me);bpy.data.collections['Architecture'].objects.link(ob);me.materials.append(bpy.data.materials['Neutral clay'])
s.view_settings.exposure=.85;s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'gallery-architecture.blend'))
bpy.ops.export_scene.gltf(filepath=str(R/'gallery-architecture.glb'),export_format='GLB',export_cameras=True,export_lights=False,export_animations=True,export_frame_range=True,export_animation_mode='ACTIONS',export_force_sampling=True)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
for i in range(840):
 s.frame_set(i+1);s.render.filepath=str(R/'frames'/f'{i:04d}.jpg');bpy.ops.render.render(write_still=True)
print('DONE',flush=True)
