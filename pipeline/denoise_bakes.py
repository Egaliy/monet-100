import bpy,os
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=64;s.render.resolution_y=64;s.render.resolution_percentage=100;s.use_nodes=True;s.view_settings.view_transform='Standard';s.view_settings.look='None'
n=s.node_tree.nodes;n.clear();imnode=n.new('CompositorNodeImage');denoise=n.new('CompositorNodeDenoise');out=n.new('CompositorNodeOutputFile');out.base_path=str(R/'lightmaps/denoised');out.format.file_format='PNG';out.format.color_mode='RGB';out.format.color_depth='8';s.node_tree.links.new(imnode.outputs['Image'],denoise.inputs['Image']);s.node_tree.links.new(denoise.outputs['Image'],out.inputs[0])
for p in sorted((R/'lightmaps').glob('wall_*.png')):
 imnode.image=bpy.data.images.load(str(p));out.file_slots[0].path=p.stem+'_';bpy.ops.render.render();print('DENOISED',p.name,flush=True)
