import bpy, math, json, random, sys, os
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for d in ['renders','lightmaps','animation','handoff']: (R/d).mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[1].default_value=.3
s.view_settings.view_transform='AgX'
COL={}
for name in ['Architecture','Artwork','Water','Botanical','Lighting','Cameras','Paths','Markers']:
 c=bpy.data.collections.new(name);s.collection.children.link(c);COL[name]=c

def put(o,coll):
 for c in list(o.users_collection):c.objects.unlink(o)
 COL[coll].objects.link(o);return o

def material(name,color,rough=.8,metal=0,emission=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
 return m
plaster=material('plaster_off_white',(.72,.67,.60));gold=material('gilded_baguette',(.58,.36,.115),.28,.75)
canvas=material('canvas_neutral_video_placeholder',(.35,.35,.35),.95)
water=material('water_replace_with_shader',(.16,.24,.29),.08,.7)
sky=material('matte_skylight',(.8,.87,1),.9,0,.8)
leaf=material('sage_lily',(.15,.24,.12),.75);petal=material('peach_lily',(.76,.46,.49),.7);pollen=material('lily_gold',(.7,.42,.06),.8)

def mesh(name,vs,fs,mat,coll='Architecture',uv=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);COL[coll].objects.link(o);me.materials.append(mat)
 if uv is not None:
  layer=me.uv_layers.new(name='UVMap')
  for poly in me.polygons:
   for li in poly.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
 return o

def cube(name,loc,dim,mat,coll='Architecture',rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;o.rotation_euler[2]=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);put(o,coll);return o

def join(obs,name):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=name;return o

def empty(name,loc,coll='Markers'):
 o=bpy.data.objects.new(name,None);COL[coll].objects.link(o);o.location=loc;o.empty_display_size=.3;return o
L=72.626;OY=L+7.5*math.sqrt(1-(4/12.5)**2)

def path(y):
 return Vector((0,y,0)),Vector((1,0,0))
N=160
# Straight gallery: 12 m clear width, 8 m pool, 2 m walkways.
# Arched recesses are actual meshed openings with reveals and recessed backs.
wallpieces=[]
def face(name,points,material=plaster):
 return mesh(name,points,[tuple(range(len(points)))],material)
def panel(x,y0,y1,z0,z1):
 return face('wall_panel',[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)])
for side in [-1,1]:
 x=side*6;deep=side*6.6
 centers=[15.1,29.3,43.5,57.7] if side==-1 else [8,22.2,36.4,50.6,64.8]
 last=0;r=.82;spring=3.1
 for cy in centers:
  wallpieces.append(panel(x,last,cy-r,0,5.3))
  outline=[(x,cy-r,.12),(x,cy-r,spring)]
  for j in range(33):
   t=math.pi-math.pi*j/32;outline.append((x,cy+r*math.cos(t),spring+r*math.sin(t)))
  outline.append((x,cy+r,.12))
  wallpieces.append(face('niche_back',[(deep,y,z) for _,y,z in outline]))
  for j in range(len(outline)-1):
   p,q=outline[j:j+2];wallpieces.append(face('niche_reveal',[p,q,(deep,q[1],q[2]),(deep,p[1],p[2])]))
  wallpieces.append(face('niche_sill',[(x,cy-r,.12),(x,cy+r,.12),(deep,cy+r,.12),(deep,cy-r,.12)]))
  for j in range(32):
   t0=math.pi-math.pi*j/32;t1=math.pi-math.pi*(j+1)/32
   y0=cy+r*math.cos(t0);y1=cy+r*math.cos(t1);z0=spring+r*math.sin(t0);z1=spring+r*math.sin(t1)
   wallpieces.append(face('over_arch',[(x,y0,z0),(x,y1,z1),(x,y1,5.3),(x,y0,5.3)]))
  last=cy+r
 wallpieces.append(panel(x,last,L,0,5.3))
 # Outer shell and wall thickness visible in cutaway.
 wallpieces.append(panel(side*6.85,0,L,-.4,5.3))
 wallpieces.append(face('wall_cap',[(x,0,5.3),(x,L,5.3),(side*6.85,L,5.3),(side*6.85,0,5.3)]))
# Barrel shoulders, terminating at central 6 m skylight.
for side in [-1,1]:
 vs=[];fs=[]
 for j in range(49):
  t=j/48;ang=t*math.pi/2;x=side*(6-3*(1-math.cos(ang)));z=5.3+2.5*math.sin(ang)
  vs.extend([(x,0,z),(x,L,z)])
 for j in range(48):k=j*2;fs.append((k,k+1,k+3,k+2))
 o=mesh('vault_shoulder',vs,fs,plaster)
 for p in o.data.polygons:p.use_smooth=True
 wallpieces.append(o)
# Oval wall ends match the 8 m entrance; there is no cap obstructing the route.
a0=-math.pi/2+math.asin(4/12.5);a1=3*math.pi/2-math.asin(4/12.5)
vs=[];fs=[]
for j in range(N+1):
 a=a0+(a1-a0)*j/N;vs.extend([(12.5*math.cos(a),OY+7.5*math.sin(a),-.4),(12.5*math.cos(a),OY+7.5*math.sin(a),7.2)])
for j in range(N):k=j*2;fs.append((k,k+1,k+3,k+2))
o=mesh('oval_wall',vs,fs,plaster)
for p in o.data.polygons:p.use_smooth=True
wallpieces.append(o)
# Monumental connecting arch, 8 m wide / 6.8 m high, 45 cm deep.
for yy in [L,L+.45]:
 for sign in [-1,1]:wallpieces.append(face('portal_pier',[(sign*4,yy,.12),(sign*6,yy,.12),(sign*6,yy,7.8),(sign*4,yy,7.8)]))
 for j in range(64):
  a=math.pi*j/64;b=math.pi*(j+1)/64
  x0=4*math.cos(a);x1=4*math.cos(b);z0=2.8+4*math.sin(a);z1=2.8+4*math.sin(b)
  wallpieces.append(face('portal_arch',[(x0,yy,z0),(x1,yy,z1),(x1,yy,7.8),(x0,yy,7.8)]))
for j in range(64):
 a=math.pi*j/64;b=math.pi*(j+1)/64
 x0=4*math.cos(a);x1=4*math.cos(b);z0=2.8+4*math.sin(a);z1=2.8+4*math.sin(b)
 wallpieces.append(face('portal_soffit',[(x0,L,z0),(x1,L,z1),(x1,L+.45,z1),(x0,L+.45,z0)]))
for x in [-4,4]:wallpieces.append(face('portal_jamb',[(x,L,.12),(x,L,2.8),(x,L+.45,2.8),(x,L+.45,.12)]))
wall=join(wallpieces,'wall')
wall['design_revision']='v2 straight gallery / reference drawings approved by user'
# Pool continues through arch into the oval; all water triangles are coplanar without overlaps.
wa0=-math.pi/2+math.asin(4/11.2);wa1=3*math.pi/2-math.asin(4/11.2)
water_end=OY-6.2*math.sqrt(1-(4/11.2)**2)
wv=[(-4,0,0),(4,0,0),(4,water_end,0),(-4,water_end,0)];wf=[(0,1,2,3)]
center=len(wv);wv.append((0,OY,0));base=len(wv)
for j in range(N+1):
 a=wa0+(wa1-wa0)*j/N;wv.append((11.2*math.cos(a),OY+6.2*math.sin(a),0))
for j in range(N):wf.append((center,base+j,base+j+1))
wf.append((center,base+N,base))
w=mesh('water',wv,wf,water,'Water');w['shader_role']='normal mapped planar water; web reflection shader'
bottom=mesh('basin',[(x,y,-.32) for x,y,z in wv],wf,plaster)
stone=material('warm_limestone',(.7,.65,.57),.7)
walk=[]
for side in [-1,1]:
 walk.append(cube('walkway', (side*5,L/2,-.02),(2,L,.28),stone))
 walk.append(cube('pool_coping',(side*4.04,L/2,.1),(.16,L,.14),stone))
 # Subtle narrow joints mark 2 m stone slabs.
 for j in range(1,int(L/2)):
  cube('stone_joint',(side*5,j*2,.122),(1.9,.008,.002),plaster)
# Oval perimeter promenade.
vs=[];fs=[]
for j in range(N+1):
 t=j/N;a=a0+(a1-a0)*t;b=wa0+(wa1-wa0)*t
 vs.extend([(12.5*math.cos(a),OY+7.5*math.sin(a),.12),(11.2*math.cos(b),OY+6.2*math.sin(b),.12)])
for j in range(N):k=2*j;fs.append((k,k+1,k+3,k+2))
walk.append(mesh('oval_walkway',vs,fs,stone));join(walk,'walkways')
# Glass strip with a thin white structural grid.
cv=[];cf=[]
for j in range(17):
 x=-3+6*j/16;z=7.8+.2*(1-(x/3)**2);cv.extend([(x,0,z),(x,L,z)])
for j in range(16):k=j*2;cf.append((k,k+1,k+3,k+2))
ceil=mesh('ceiling',cv,cf,sky)
for p in ceil.data.polygons:p.use_smooth=True
for x in [-3,-1.5,0,1.5,3]:cube('skylight_longitudinal',(x,L/2,7.78+.2*(1-(x/3)**2)),(.06,L,.09),plaster)
for j in range(37):
 y=L*j/36
 for k in range(16):
  x=-3+6*(k+.5)/16;cube('skylight_crossbar',(x,y,7.78+.2*(1-(x/3)**2)),(6/16+.01,.055,.07),plaster)
# Oval ceiling with luminous ellipse and solid perimeter, like the references.
cv=[(0,OY,8)];cf=[]
for j in range(129):
 a=2*math.pi*j/128;cv.append((8.5*math.cos(a),OY+4.5*math.sin(a),7.8))
for j in range(128):cf.append((0,j+1,j+2))
mesh('ceiling_oval',cv,cf,sky)
vs=[];fs=[]
for j in range(129):
 a=2*math.pi*j/128;vs.extend([(8.5*math.cos(a),OY+4.5*math.sin(a),7.8),(12.5*math.cos(a),OY+7.5*math.sin(a),7.2)])
for j in range(128):k=2*j;fs.append((k,k+1,k+3,k+2))
mesh('oval_ceiling_surround',vs,fs,plaster)
# Real artwork proportions, representative versions for series. Sizes metres, scale x2 (large Women x1.5).
artwork=[('Впечатление. Восходящее солнце','1872',.63,.48,2,'Loop'),('Женщины в саду','1866',2.05,2.55,1.5,'Before'),('Маки','1873',.653,.50,2,'Loop'),('Женщина с зонтиком','1875',.813,1,2,'Loop'),('Вокзал Сен-Лазар','1877',1.04,.75,2,'Before'),('Стога','1890–91',.92,.73,2,'Scrub'),('Руанский собор','1892–94',.73,1.07,2,'Scrub'),('Парламент. Лондон','1900–05',.92,.81,2,'Loop'),('Японский мостик','1899',1,.81,2,'Portal'),('Кувшинки','1914–26',3,2,2,'360')]
meta=[];stops=[];closeups=[];spots=[]
def camera(name,pos,target):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);COL['Cameras'].objects.link(o);d.lens=30;d.clip_start=.03;d.clip_end=200;pose(o,pos,target);return o

def pose(o,p,t):
 o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()

def keypose(o,p,t,frame):
 pose(o,p,t);o.keyframe_insert('location',frame=frame);o.keyframe_insert('rotation_euler',frame=frame)

def light(name,typ,pos,energy,color,target=None,size=4):
 d=bpy.data.lights.new(name,typ);d.energy=energy;d.color=color
 if typ=='AREA':d.shape='DISK';d.size=size
 if typ=='SPOT':d.spot_size=math.radians(75);d.spot_blend=.8;d.shadow_soft_size=.3
 o=bpy.data.objects.new(name,d);COL['Lighting'].objects.link(o);o.location=pos
 if target is not None:pose(o,pos,target)
 return o
for i,(title,year,rw,rh,scale,interaction) in enumerate(artwork,1):
 width,height=rw*scale,rh*scale
 if i<10:
  y=8+(i-1)*7.1;c,n=path(y);side=-1 if i%2 else 1;normal=-side*n;u=Vector((-normal.y,normal.x,0));pos=c+side*5.93*n;pos.z=2.8 if i==2 else 2.3
  stop=c+normal*.3;stop.z=.95
 else:
  pos=Vector((0,OY+6.65,2.9));normal=Vector((0,-1,0));u=Vector((1,0,0));stop=Vector((0,OY,.95))
 angle=math.atan2(u.y,u.x);z=Vector((0,0,1));v=[pos-u*width/2-z*height/2,pos+u*width/2-z*height/2,pos+u*width/2+z*height/2,pos-u*width/2+z*height/2]
 o=mesh('canvas_%02d'%i,v,[(0,1,2,3)],canvas,'Artwork',[(0,0),(1,0),(1,1),(0,1)])
 o['title']=title;o['year']=year;o['interaction']=interaction;o['texture_role']='video';o['original_dimensions_m']=[rw,rh];o['display_scale']=scale
 pieces=[]
 for sign in [-1,1]:
  pieces.append(cube('baguette',pos+z*sign*(height/2+.025),(width+.1,.065,.05),gold,'Artwork',angle))
  pieces.append(cube('baguette',pos+u*sign*(width/2+.025),(.05,.065,height+.1),gold,'Artwork',angle))
 f=join(pieces,'frame_%02d'%i);be=f.modifiers.new('Fine rounded gilding','BEVEL');be.width=.009;be.segments=3
 close=pos+normal*max(width/.78,height/.54);close.z=pos.z;target=pos+u*width*.22
 empty('stop_%02d'%i,stop);empty('closeup_%02d'%i,close);empty('look_%02d'%i,pos)
 ca=camera('camera_closeup_%02d'%i,stop,pos)
 for frame,t in [(1,0),(13,.15625),(25,.5),(37,.84375),(49,1)]:keypose(ca,stop.lerp(close,t),pos.lerp(target,t),frame)
 ca.animation_data.action.name='closeup_%02d'%i
 sp=light('picture_light_%02d'%i,'SPOT',pos+normal*.6+z*(height/2+.35),130,(1,.84,.64),pos,size=.4);spots.append(sp)
 stops.append(stop);closeups.append(close)
 meta.append(dict(id=i,title=title,year=year,interaction=interaction,dimensions=[width,height],stop=list(stop),closeup=list(close),target=list(pos),closeupTarget=list(target),normal=list(normal)))
# Curved 360-degree panorama placeholder, entrance excluded; framing remains on canvas_10.
vs=[];fs=[];uv=[]
for j in range(241):
 a=a0+(a1-a0)*j/240;x=12.42*math.cos(a);y=OY+7.42*math.sin(a)
 vs.extend([(x,y,1.1),(x,y,4.5)]);uv.extend([(j/240,0),(j/240,1)])
for j in range(240):a=j*2;fs.append((a,a+1,a+3,a+2))
pano=mesh('panorama_360',vs,fs,canvas,'Artwork',uv);pano['texture_role']='equirectangular water lilies panorama; neutral placeholder'
# 12 sparse botanical clusters; density increases at oval.
random.seed(42)
for i,(y,off) in enumerate([(5,-2.8),(22,3.2),(39,-3.1),(53,3),(64,-2.7),(72,3),(76,-7),(78,6),(82,-8),(84,5),(84,-3),(80,9)],1):
 c,n=path(min(y,L));pos=c+n*off if y<L else Vector((off,y,0));parts=[]
 for j in range(3):
  r=random.uniform(.17,.26);px=pos.x+random.uniform(-.3,.3);py=pos.y+random.uniform(-.3,.3)
  vs=[(px,py,.02)]+[(px+r*math.cos(a),py+r*.8*math.sin(a),.02) for a in [(.18+k*(2*math.pi-.36)/24) for k in range(25)]]
  parts.append(mesh('leaf',vs,[(0,k,k+1) for k in range(1,25)],leaf,'Botanical'))
 for ring in range(2):
  for j in range(8):
   a=j*2*math.pi/8+ring*.3;r=.11-ring*.04;bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1,location=(pos.x-r*math.sin(a),pos.y+r*math.cos(a),.07+ring*.04));o=bpy.context.object;o.scale=(.045,.14-ring*.025,.025);o.rotation_euler=(.3+ring*.35,0,a);o.data.materials.append(petal);put(o,'Botanical');parts.append(o)
 o=join(parts,'lily_%02d'%i)
 bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');base=o.location.copy()
 for frame,dz,dx in [(1,0,0),(49,.008,.02),(97,0,0),(145,-.008,-.02),(193,0,0)]:o.location=base+Vector((dx,0,dz));o.keyframe_insert('location',frame=frame)
 o.animation_data.action.name='lily_drift_%02d'%i
# Skylight pools provide diffuse illumination along the full route.
rooflights=[]
for j,y in enumerate([3,13,23,33,43,53,63,71]):
 c,n=path(y);rooflights.append(light('skylight_%02d'%j,'AREA',(c.x,y,7.05),950,(1,.85,.74),(c.x,y,0),7))
for x in [-6,0,6]:rooflights.append(light('oval_skylight_'+str(x),'AREA',(x,OY,7.1),1100,(.7,.8,1),(x,OY,0),8))
# Camera motion samples: slow through each stop, faster between. Stored both as curves and JSON.
route=[]
route.append((0,Vector((0,2,.9)),Vector((.3,12,2.4))))
for i,m in enumerate(meta[:9]):
 progress=.07+i*.075;st=Vector(m['stop']);look=Vector(m['target']);c,n=path(st.y)
 forward=Vector((path(min(L,st.y+8))[0].x,st.y+8,1.7))
 route.extend([(progress-.016,st+Vector((0,-.6,0)),forward.lerp(look,.6)),(progress,st,forward.lerp(look,.65)),(progress+.016,st+Vector((0,.6,0)),forward.lerp(look,.6))])
route.extend([(.735,Vector((0,72,.95)),Vector((0,81,2.7))),(.78,Vector((0,OY,.95)),Vector((0,OY+7,2.7)))])
for j in range(1,49):
 t=j/48;a=t*2*math.pi;route.append((.78+.18*t,Vector((0,OY,.95)),Vector((10*math.sin(a),OY+6*math.cos(a),2.7))))
route.extend([(.98,Vector((0,OY,2.8)),Vector((0,OY+2,7.8))),(1,Vector((0,OY,6)),Vector((0,OY+.01,8)))])
route.sort(key=lambda x:x[0])
for name,idx in [('camera_path',1),('camera_target',2)]:
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(route)-1)
 for pt,row in zip(sp.points,route):pt.co=(*row[idx],1)
 o=bpy.data.objects.new(name,cu);COL['Paths'].objects.link(o);o.hide_render=True
 marker=empty(name+'_data',(0,0,0),'Paths');marker['samples']=json.dumps([[r[0],*r[idx]] for r in route]);marker['coordinate_system']='Blender Z up; JSON handoff Y up'
cam=camera('camera_scroll',route[0][1],route[0][2]);s.camera=cam
last=None
for p,po,ta in route:
 pose(cam,po,ta)
 if last is not None:cam.rotation_euler.make_compatible(last)
 last=cam.rotation_euler.copy();fr=1+round(p*1440);cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
cam.animation_data.action.name='scroll_60_seconds'
intro=camera('camera_intro',(0,-4,.65),(0,10,2.3));intro.data.dof.use_dof=True;intro.data.dof.aperture_fstop=.9
for frame,t in [(1,0),(25,.36),(49,.64),(73,.84),(97,.96),(121,1)]:
 keypose(intro,(0,-4+6*t,.65+.25*t),(.3*t,10+2*t,2.3+.1*t),frame);intro.data.dof.focus_distance=.4+11.6*t;intro.data.keyframe_insert('dof.focus_distance',frame=frame);intro.data.dof.aperture_fstop=.9+4.7*t;intro.data.keyframe_insert('dof.aperture_fstop',frame=frame)
intro.animation_data.action.name='intro_5_seconds'
portal=camera('camera_portal',closeups[8],meta[8]['target']);pp=Vector(meta[8]['target']);pn=Vector(meta[8]['normal'])
for fr,t in [(1,0),(25,.5),(49,1)]:keypose(portal,closeups[8].lerp(pp-pn*.9,t),pp-pn*3,fr)
portal.animation_data.action.name='portal_09';empty('portal_video_seam',pp)
# Lighting values are explicit and reusable by web implementation.
states=[dict(id='dawn',label='Рассвет',at=0,color='#FFD4C1',power=850,fog='#C7AEC8',density=.012,exposure=.15,water='#819DAB',picture=110,sky=.8),dict(id='noon',label='Полдень',at=.23,color='#DEEBFF',power=1500,fog='#D2E0EF',density=.004,exposure=0,water='#91AFB7',picture=80,sky=1.1),dict(id='afternoon',label='После полудня',at=.45,color='#FFD29A',power=1200,fog='#D8C6BA',density=.006,exposure=-.1,water='#9EADA4',picture=140,sky=.9),dict(id='sunset',label='Закат',at=.595,color='#FF9C73',power=720,fog='#8E769F',density=.015,exposure=.1,water='#837B99',picture=200,sky=.55),dict(id='twilight',label='Сумерки',at=.67,color='#8999E8',power=260,fog='#60668C',density=.019,exposure=.25,water='#566881',picture=240,sky=.22),dict(id='night',label='Ночь',at=.78,color='#344A92',power=70,fog='#202B51',density=.012,exposure=.35,water='#263E65',picture=60,sky=.06)]
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in [1,3,5])
def apply_state(st):
 for o in rooflights:o.data.color=rgb(st['color']);o.data.energy=st['power']
 for o in spots:o.data.energy=st['picture']
 p=sky.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*rgb(st['color']),1);p.inputs['Emission Strength'].default_value=st['sky']
 p=water.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(st['water']),1)
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(*rgb(st['fog']),1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.16 if st['id']!='night' else .025
 s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=st['exposure']
# Interior wall normals must face the room for diffuse baking.
import bmesh
bm=bmesh.new();bm.from_mesh(wall.data)
for f in bm.faces:
 c=f.calc_center_median()
 target=Vector((0,OY,3)) if c.y>L+.46 else Vector((0,min(c.y,L-1),2.7))
 if f.normal.dot(target-c)<0:f.normal_flip()
bm.to_mesh(wall.data);bm.free();wall.data.update()
# Wall UV2 equivalent: same complete atlas in both UV sets for broad engine compatibility.
bpy.ops.object.select_all(action='DESELECT');wall.select_set(True);bpy.context.view_layer.objects.active=wall;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.025);bpy.ops.object.mode_set(mode='OBJECT');wall.data.uv_layers.active.name='LightmapUV';wall['lightmap_uv_channel']=0

# Supplied material images are packed; originals remain untouched in references/.
def tex(name,filename,noncolor=False):
 im=bpy.data.images.load(str(R/'textures'/filename));im.name=name
 if noncolor:im.colorspace_settings.name='Non-Color'
 im.pack();return im
plasterimg=tex('Plaster supplied','plaster.jpg');sageimg=tex('Sage supplied','sage.jpg');skyimg=tex('Frosted skylight supplied','skylight.jpg');normalimg=tex('Water normal supplied','water-normal.png',True)
def image_node(mat,im,uvname='MaterialUV'):
 nt=mat.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';u=nt.nodes.new('ShaderNodeUVMap');u.uv_map=uvname;nt.links.new(u.outputs['UV'],t.inputs['Vector']);return t
for ob in COL['Architecture'].objects:
 if ob.type!='MESH':continue
 layer=ob.data.uv_layers.get('MaterialUV') or ob.data.uv_layers.new(name='MaterialUV')
 for poly in ob.data.polygons:
  # Dominant-axis projection, with world coordinates for consistent material scale.
  normal=poly.normal;axis=max(range(3),key=lambda k:abs(normal[k]))
  for li in poly.loop_indices:
   co=ob.matrix_world@ob.data.vertices[ob.data.loops[li].vertex_index].co
   axes=[j for j in range(3) if j!=axis];size=8 if ob.name.startswith('ceiling') else 4
   layer.data[li].uv=(co[axes[0]]/size,co[axes[1]]/size)
 # Set active render UV to atlas only for wall; keep MaterialUV for other architecture.
 ob.data.uv_layers.active_index=0
p=image_node(plaster,plasterimg);plaster.node_tree.links.new(p.outputs['Color'],plaster.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
p=image_node(stone,plasterimg);stone.node_tree.links.new(p.outputs['Color'],stone.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
basinmat=material('sage_basin',(.4,.5,.45),.8);bottom.data.materials[0]=basinmat;p=image_node(basinmat,sageimg);basinmat.node_tree.links.new(p.outputs['Color'],basinmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
p=image_node(sky,skyimg);sky.node_tree.links.new(p.outputs['Color'],sky.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
# Use image for emission too, allowing the six-state power to modulate it.
sky.node_tree.links.new(p.outputs['Color'],sky.node_tree.nodes['Principled BSDF'].inputs['Emission Color'])
uv=w.data.uv_layers.new(name='MaterialUV')
for lp in w.data.loops:
 co=w.data.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(co.x/4,co.y/4)
t=image_node(water,normalimg);nm=water.node_tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.16;water.node_tree.links.new(t.outputs['Color'],nm.inputs['Color']);water.node_tree.links.new(nm.outputs['Normal'],water.node_tree.nodes['Principled BSDF'].inputs['Normal'])
petal.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.88,.63,.69,1)
# Pollen geometry follows the supplied flower reference; no white-background image card.
for i in range(1,13):
 ob=bpy.data.objects['lily_%02d'%i];s.frame_set(1);center=ob.location.copy()
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(center.x,center.y,.115));o=bpy.context.object;o.name='lily_stamens_%02d'%i;o.scale=(.055,.055,.04);o.data.materials.append(pollen);put(o,'Botanical');o.parent=ob;o.matrix_parent_inverse=ob.matrix_world.inverted()
# Ambient occlusion node improves source render, omitted from GLB material graph until bake.
apply_state(states[0]);s.frame_set(1)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
# Y-up handoff coordinates match glTF.
def y_up(v):return [v[0],v[2],-v[1]]
handoff={'units':'metres','up':'Y','focalLengthMM':30,'duration':60,'introDuration':5,'route':[dict(progress=p,position=y_up(po),target=y_up(ta)) for p,po,ta in route],'artworks':[{**m,**{k:y_up(m[k]) for k in ['stop','closeup','target','closeupTarget','normal']}} for m in meta],'lighting':states,'architecture':{'revision':2,'layout':'straight gallery with arched recesses and walkways','galleryLength':L,'galleryWidth':12,'poolWidth':8,'walkwayWidth':2,'ovalSize':[25,15]},'notes':['Series proportions are representative versions; confirm exact paintings before replacing video.','Canvas 10 dimensions are a design placeholder for the late Water Lilies series, not a selected Orangerie panel.','Focus animation is stored in .blend and JSON; glTF does not standardize camera depth of field.','Portal seam must be matched with the future garden video.']}
(R/'handoff/scene.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2))
(R/'handoff/lighting.json').write_text(json.dumps(states,ensure_ascii=False,indent=2))
# Set timeline to full scroll; all short actions retained in export.
s.frame_start=1;s.frame_end=1441
bpy.ops.wm.save_as_mainfile(filepath=str(R/'monet-100.blend'))
# Convert only bevel curves to mesh. Path splines stay editable in the source.
for o in list(COL['Architecture'].objects):
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
# Save baked-light capable source first; render/bake script runs separately.
bpy.ops.export_scene.gltf(filepath=str(R/'monet-100-uncompressed.glb'),export_format='GLB',export_cameras=True,export_lights=True,export_extras=True,export_animations=True,export_frame_range=False,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True)
print('BUILD_COMPLETE',len(bpy.data.objects))
