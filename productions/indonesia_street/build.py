import bpy, math, random, os, json
from mathutils import Vector
random.seed(42)
ROOT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def mat(n,c,rough=.75):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
 return m
cream=mat('Plester krem',(.7,.65,.49));white=mat('Putih',(.88,.87,.77));red=mat('Merah',(.7,.035,.025));wood=mat('Kayu',(.23,.105,.045));metal=mat('Besi',(.09,.12,.13));blue=mat('Biru plastik',(.025,.12,.65));yellow=mat('Kuning',(.95,.61,.025));green=mat('Rambu hijau',(.025,.22,.13));glass=mat('Kaca biru gelap',(.075,.19,.22),.22);black=mat('Karet',(.025,.03,.032));concrete=mat('Beton',(.43,.44,.39));asphalt=mat('Aspal',(.105,.12,.13));leaf=[mat('Daun '+str(i),c) for i,c in enumerate([(.12,.29,.045),(.22,.38,.065),(.08,.22,.055)])];tiles=[mat('Genteng '+str(i),(.35+i*.035,.105+i*.012,.045+i*.008)) for i in range(4)]
def box(n,loc,size,m,bevel=0):
 mesh=bpy.data.meshes.new(n);sx,sy,sz=[v/2 for v in size]
 mesh.from_pydata([(-sx,-sy,-sz),(-sx,-sy,sz),(-sx,sy,-sz),(-sx,sy,sz),(sx,-sy,-sz),(sx,-sy,sz),(sx,sy,-sz),(sx,sy,sz)],[],[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)])
 mesh.update();o=bpy.data.objects.new(n,mesh);S.collection.objects.link(o);o.location=loc;mesh.materials.append(m)
 if bevel: mod=o.modifiers.new('Tepi halus','BEVEL');mod.width=bevel;mod.segments=2;o.modifiers.new('Normal','WEIGHTED_NORMAL')
 return o
def rod(n,a,b,r,m,verts=10):
 d=Vector(b)-Vector(a);v=[(r*math.cos(i*2*math.pi/verts),r*math.sin(i*2*math.pi/verts),z) for z in [-d.length/2,d.length/2] for i in range(verts)]
 f=[tuple(range(verts-1,-1,-1)),tuple(range(verts,2*verts))]+[(i,(i+1)%verts,(i+1)%verts+verts,i+verts) for i in range(verts)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new(n,mesh);S.collection.objects.link(o);o.location=(Vector(a)+Vector(b))/2;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();mesh.materials.append(m);return o
def curve(n,pts,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=1;s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(n,c);S.collection.objects.link(o);o.data.materials.append(m);return o
def text(n,body,loc,size,m):
 c=bpy.data.curves.new(n,'FONT');c.body=body;c.size=size;c.align_x='CENTER';c.extrude=.002;o=bpy.data.objects.new(n,c);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);return o
def save(stage):
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,stage+'.blend'))
box('Tanah',(0,19,-.27),(28,68,.4),leaf[0]);box('Jalan aspal',(0,19,-.02),(8.8,65,.12),asphalt)
for x in [-4.25,4.25]:box('Garis tepi',(x,19,.047),(.09,65,.012),white)
for y in range(-12,52,5):box('Marka putus',(0,y,.05),(.13,2.7,.015),white)
for side in [-1,1]:
 box('Trotoar',(side*5.4,19,.1),(1.9,65,.25),concrete)
 for j,y in enumerate(range(-13,52)):
  box('Kanstin hitam putih',(side*4.55,y,.16),(.22,.94,.32),white if j%2 else black)
  box('Ubin pemandu',(side*5.1,y,.24),(.32,.94,.035),yellow)
 for y in range(-12,52,2):
  box('Nat trotoar',(side*5.55,y,.23),(1.6,.025,.015),metal)
save('01_jalan')
def house(x,y,idx,warung=False):
 w=5.4;d=5.6;z=3.4
 box('Rumah plester', (x,y,z/2+.25),(w,d,z),cream if idx%2 else white,.04)
 # roof ridge along X, slopes along Y
 for sign in [-1,1]:
  o=box('Atap genteng',(x,y+sign*1.55,4.05),(6.05,3.55,.16),tiles[idx%4]);o.rotation_euler.x=-sign*math.atan2(1.4,3.1)
  for k in range(21):
   for row in range(6):
    yy=sign*(.27+row*.55);zz=4.79-abs(yy)*.45
    o=box('Baris genteng',(x-2.9+k*.29,y+yy,zz),(.265,.60,.075),tiles[(k+row)%4]);o.rotation_euler.x=-sign*.423
 front=y-d/2-.03
 box('Pintu',(x+.9,front,1.35),(1.05,.1,2.2),wood,.03)
 for xx in [x-1.55,x-.25]:
  box('Bingkai jendela',(xx,front-.04,1.95),(1.05,.12,1.25),wood)
  box('Jendela',(xx,front-.12,1.95),(.88,.05,1.08),glass)
  for dx in [-.3,0,.3]:rod('Teralis',(xx+dx,front-.17,1.42),(xx+dx,front-.17,2.48),.018,metal)
 if warung:
  box('Bukaan warung',(x-.45,front-.17,1.8),(3.8,.12,2.45),wood)
  box('Meja warung',(x-.45,front-.7,1.05),(3.9,.9,.13),wood,.035)
  for xx in [x-2,x+1.1]:box('Kaki meja',(xx,front-.7,.62),(.12,.7,.85),wood)
  for z in [1.3,1.8,2.3]:
   box('Rak barang',(x-.6,front-.28,z),(3.3,.3,.06),wood)
   for k in range(11):box('Kemasan dagangan',(x-2+k*.28,front-.32,z+.14),(.18,.16,.24),[red,yellow,blue,green][k%4],.015)
  box('Spanduk krem',(x,front-.3,3.08),(4.7,.05,.95),white)
  box('Kepala spanduk',(x,front-.34,3.36),(4.7,.035,.38),red)
  text('Nama warung','WARUNG MAKAN',(x,front-.37,3.24),.35,yellow)
  text('Menu','NASI RAMES  -  SOTO AYAM\nMIE GORENG  -  KOPI',(x,front-.38,3.0),.17,wood)
  for xx in [x-1.3,x-.3,x+.7]:
   box('Bangku biru',(xx,front-1.35,.62),(.65,.65,.12),blue,.07)
   for dx in [-.23,.23]:
    for dy in [-.23,.23]:box('Kaki bangku',(xx+dx,front-1.35+dy,.42),(.09,.09,.4),blue)
  rod('Galon air',(x+1.1,front-.7,1.13),(x+1.1,front-.7,1.75),.23,blue,16)
for side in [-1,1]:
 for i,y in enumerate([0,9,18,27,36,45]):house(side*9,y,i,side==-1 and i==0)
save('02_bangunan')
# minimarket at near right
box('Minimarket',(9,-8,2),(6,5,3.7),white,.04)
for x in [7.2,9,10.8]:box('Etalase minimarket',(x,-10.54,1.8),(1.65,.06,2.5),glass)
for z,m in [(3.4,red),(3.14,yellow),(2.92,blue)]:box('Lis minimarket',(9,-10.6,z),(6.2,.12,.2),m)
text('Nama minimarket','MINIMARKET',(9,-10.7,3.85),.45,blue)
rod('Tiang papan toko',(6.3,-7,.2),(6.3,-7,6.7),.08,metal)
box('Papan toko',(6.3,-7,6.25),(2.9,.16,1.5),white,.09)
for z,m in [(6.78,red),(5.95,yellow),(5.65,blue)]:box('Warna papan',(6.3,-7.1,z),(2.75,.04,.23),m)
text('Tulisan toko','MINI MART',(6.3,-7.14,6.22),.32,blue)
def flag(x,y):
 rod('Tiang bendera',(x,y,.23),(x,y,5.8),.035,metal)
 for j,m in enumerate([red,white]):
  verts=[]
  for k in range(9):
   u=k/8;verts.extend([(x+u*1.25,y+.12*math.sin(u*9),5.6-j*.43),(x+u*1.25,y+.12*math.sin(u*9),5.17-j*.43)])
  mesh=bpy.data.meshes.new('Kain bendera');mesh.from_pydata(verts,[],[(k*2,k*2+1,k*2+3,k*2+2) for k in range(8)]);o=bpy.data.objects.new('Merah Putih',mesh);S.collection.objects.link(o);mesh.materials.append(m)
for x,y in [(-5.9,-2),(6,7),(-6,20),(6,34)]:flag(x,y)
for side in [-1,1]:
 for y in [-6,10,26,42]:
  x=side*5.9;rod('Tiang PLN',(x,y,.2),(x,y,8),.105,concrete);rod('Palang listrik',(x-.8,y,7.7),(x+.8,y,7.7),.065,metal)
  for dx in [-.65,0,.65]:
   rod('Isolator',(x+dx,y,7.65),(x+dx,y,8.1),.085,wood)
   if y<42:curve('Kabel listrik',[(x+dx,y+t*16,8.07-.65*math.sin(t*math.pi)) for t in [i/16 for i in range(17)]],.018,black)
  curve('Lengan lampu',[(x,y,6.2),(x,y,6.8),(x-side*.3,y,7),(x-side*1.4,y,7)],.055,metal)
  box('Lampu jalan',(x-side*1.4,y,6.99),(.7,.25,.12),white,.04)
rod('Tiang rambu',(-4.9,10,.2),(-4.9,10,6.2),.07,metal)
box('Rambu arah',(-3.7,10,5.8),(3.4,.14,1.45),green,.05)
for z,body in [(6.19,'^ LEMBANG  14 km'),(5.75,'^ SUBANG    32 km'),(5.31,'^ JAKARTA  142 km')]:text('Arah jalan',body,(-3.7,9.91,z),.245,white)
save('03_identitas_indonesia')
def tree(x,y,s=1):
 rod('Batang pohon',(x,y,.2),(x+.18,y,4.8*s),.18*s,wood)
 for j in range(9):
  a=j*2.4;end=(x+math.cos(a)*1.5*s,y+math.sin(a)*1.5*s,(4.2+random.random()*1.5)*s)
  rod('Cabang',(x,y,3.2*s),end,.07*s,wood)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=end);o=bpy.context.object;o.name='Kanopi tropis';o.scale=(1.4*s,1.25*s,.95*s);o.data.materials.append(leaf[j%3])
for side in [-1,1]:
 for y in [-10,5,20,35,49]:tree(side*6.1,y,random.uniform(.85,1.12))
 for y in [-4,3,13,23,33]:
  x=side*6.5;rod('Pot tanaman',(x,y,.24),(x,y,.64),.28,tiles[1])
  for j in range(7):
   a=j*2.4;rod('Daun pot',(x,y,.62),(x+.35*math.cos(a),y+.35*math.sin(a),1.2+random.random()*.4),.055,leaf[j%3],6)
# distant mountain silhouettes
for x,z,r in [(-17,8,16),(0,10,19),(22,7,17)]:
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,65,z-7));o=bpy.context.object;o.name='Bukit latar';o.scale=(r,10,z+5);o.data.materials.append(mat('Hijau kabut '+str(x),(.22,.36,.35)))
def scooter(x,y):
 for yy in [y-.62,y+.62]:
  o=rod('Roda motor',(x-.12,yy,.38),(x+.12,yy,.38),.34,black,16)
 box('Bodi motor',(x,y,.72),(.48,1.3,.5),red,.12);box('Jok motor',(x,y+.15,1.02),(.45,.8,.12),black,.08)
 rod('Setang motor',(x-.4,y-.48,1.35),(x+.4,y-.48,1.35),.045,metal);box('Lampu motor',(x,y-.7,.96),(.3,.12,.2),white,.04)
scooter(-2,2);scooter(5.5,-8)
S.world=bpy.data.worlds.new('Langit');S.world.use_nodes=True
bg=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.47,.66,.84,1);bg.inputs[1].default_value=.45
bpy.ops.object.light_add(type='SUN',location=(0,0,15));bpy.context.object.name='Matahari sore';bpy.context.object.rotation_euler=(math.radians(28),math.radians(-25),math.radians(-32));bpy.context.object.data.energy=2.5;bpy.context.object.data.angle=.08
def cam(n,loc,target,lens):
 bpy.ops.object.camera_add(location=loc);o=bpy.context.object;o.name=n;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=250;return o
S.camera=cam('Kamera jalan',(2,-22,3.0),(-.8,15,3.1),29)
cam('Kamera overview',(29,-31,25),(0,15,0),36)
try:S.render.engine='CYCLES' if False else 'CYCLES_NO'
except TypeError:
 for engine in ['BLENDER_EEVEE','BLENDER_EEVEE_NEXT']:
  try:S.render.engine=engine;break
  except TypeError:pass
S.render.resolution_x=1400;S.render.resolution_y=900;S.render.resolution_percentage=75
S.render.image_settings.file_format='PNG';S.render.filepath=os.path.join(ROOT,'preview_jalan.png')
S.view_settings.view_transform='AgX'
# sort editable objects into semantic collections
for key,terms in {'Jalan':['Jalan','Marka','Garis','Trotoar','Kanstin','Ubin','Nat','Tanah'],'Vegetasi':['pohon','Cabang','Kanopi','Pot','Daun','Bukit'],'Utilitas':['PLN','listrik','Kabel','Isolator','lampu','Lampu jalan'],'Identitas':['bendera','Merah Putih','rambu','Rambu','Arah'],'Kamera_Lampu':['Kamera','Matahari']}.items():
 c=bpy.data.collections.new(key);S.collection.children.link(c)
 for o in list(S.collection.objects):
  if any(t in o.name for t in terms):S.collection.objects.unlink(o);c.objects.link(o)
S['Project']='Lingkungan jalan Indonesia; stylized, editable, meters';S['Checkpoint_policy']='Save As numbered version before every subsequent editing session'
save('04_indonesia_street_final')
with open(os.path.join(ROOT,'manifest.json'),'w') as f:json.dump({'objects':len(S.objects),'file':bpy.data.filepath,'cameras':[o.name for o in S.objects if o.type=='CAMERA'],'style':'simplified Indonesian neighborhood','seed':42},f,indent=2)
bpy.ops.render.render(write_still=True)
print('DONE',bpy.data.filepath,len(S.objects))
