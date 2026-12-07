import json,struct,math
from pathlib import Path
R=Path(__file__).resolve().parents[1]
b=(R/'monet-100.glb').read_bytes();assert b[:4]==b'glTF';n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);names={n.get('name'):n for n in g['nodes']}
required=['wall','ceiling','water','camera_path','camera_target','camera_intro','camera_scroll','panorama_360']+[f'{prefix}_{i:02}' for prefix in ['frame','canvas','stop','closeup'] for i in range(1,11)]+[f'lily_{i:02}' for i in range(1,13)]
missing=[x for x in required if x not in names];assert not missing,missing
tris=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'] if p.get('mode',4)==4)
assert tris<200000;assert len(b)<15*1024**2
animations={a['name'] for a in g['animations']};assert {'intro_5_seconds','scroll_60_seconds','portal_09'}<=animations
for i in range(1,11):
 assert f'closeup_{i:02}' in animations
 mesh=g['meshes'][names[f'canvas_{i:02}']['mesh']]
 for p in mesh['primitives']: assert 'TEXCOORD_0' in p['attributes']
report={'valid':True,'triangles':tris,'nodes':len(g['nodes']),'meshes':len(g['meshes']),'cameras':len(g['cameras']),'animations':sorted(animations),'bytes':len(b),'extensions':g.get('extensionsUsed',[]),'requiredNodesVerified':len(required),'lightmapFiles':len(list((R/'lightmaps').glob('wall_*.png'))),'notes':['Khronos validator is also run separately.','Depth of field is not a glTF core camera feature; supplied in Blender and web intro.']}
(R/'handoff/validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
