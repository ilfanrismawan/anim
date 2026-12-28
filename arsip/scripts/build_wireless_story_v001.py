import bpy, math, json, hashlib, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path('D:/Anim/arsip/productions/wireless_story_v001'); ROOT.mkdir(parents=True,exist_ok=True)
AS=Path('D:/Anim/Assets'); REV=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(n,v): (ROOT/n).write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf8')
def append(path,collection):
    with bpy.data.libraries.load(str(path),link=False) as (a,b): b.collections=[collection]
    c=b.collections[0]; bpy.context.scene.collection.children.link(c); return c
def empty(n):
    o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);return o
def key(o,path,f,v):
    setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
def vis(objects,f,on):
    for o in list(objects):
        if o is None:continue
        for p in ['hide_render','hide_viewport']:key(o,p,f,not on)
def mount(c,n,scale=1,loc=(0,0,0),rot=(0,0,0)):
    r=empty(n)
    bpy.context.view_layer.update()
    # Collections can have external orientation parents: preserve their evaluated world transforms.
    members=set(c.all_objects)
    for o in members:
        if o.parent not in members:
            m=o.matrix_world.copy();o.parent=r;o.matrix_world=m
    r.scale=(scale,)*3;r.location=loc;r.rotation_euler=rot;return r
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,loc,power,color,size):
    d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(n,d);bpy.context.scene.collection.objects.link(o);o.location=loc;aim(o,(.05,0,.02));return o

if '--render' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'wireless_story_v001.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    mode=sys.argv[sys.argv.index('--render')+1]
    shots=json.loads((ROOT/'timeline.json').read_text(encoding='utf8'))['shots']
    if mode=='blocking':frames=[int((x['start_frame']+x['end_frame'])/2) for x in shots];folder=ROOT/'blocking_v002'
    elif mode=='motion': frames=list(range(shots[2]['start_frame'],shots[2]['start_frame']+60,5));folder=ROOT/'motion'
    else:frames=sorted(set(range(1,2021,5))|{x['start_frame'] for x in shots});folder=ROOT/'frames'
    folder.mkdir(exist_ok=True)
    s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100
    for f in frames:
        p=folder/f'frame_{f:04d}.png'
        if p.exists():continue
        s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('RENDERED',mode,f,flush=True)
    dump('render_'+mode+'.json',{'frames':frames,'width':360,'height':640,'folder':str(folder)})
    sys.exit()

bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=8
s.render.fps=30;s.frame_start=1;s.frame_end=2020;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.world=bpy.data.worlds.new('Story_World');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.022,.04,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.35
s.view_settings.view_transform='AgX'
manifest=json.loads((REV/'asset_manifest.json').read_text(encoding='utf8'));before={a['path']:sha(a['path']) for a in manifest['assets']}
groups={}
for a in manifest['assets']:
    if a['id'] in ['UI','UI_CHARGE']:continue
    groups[a['id']]=append(a['path'],a['collection'])
pad=mount(groups['PAD'],'STORY_Pad');tx=mount(groups['TX'],'STORY_TX',loc=(0,0,.0048))
rx=mount(groups['RX'],'STORY_RX',loc=(0,0,.0388),rot=(math.pi,0,0))
power=mount(groups['POWER'],'STORY_POWER',.65,(.12,0,.0208))
mag=mount(groups['MAGNET'],'STORY_Magnet',loc=(0,0,.029))
fx=bpy.data.objects['FX_Master'];fx.animation_data_clear();fx.location=(.055,0,.0208)
for o in groups['FX'].all_objects:
    if o.type=='FONT':o.hide_render=True;o.hide_viewport=True
phone_path=AS/'01_existing_iphone_prepared.blend';phonec=append(phone_path,'iPhone 14 Max');phone=mount(phonec,'STORY_Phone',.078/2.02839,loc=(0,0,.0168))
batpath=AS/'iphone14-battery/iphone14-battery.blend';batc=append(batpath,'BATTERY | editable components')
bat=mount(batc,'STORY_Battery',.043/4.95,loc=(.215,0,.035))
before[str(phone_path)]=sha(phone_path);before[str(batpath)]=sha(batpath)
# Reuse the existing studio sweep rather than create a new environment mesh.
envpath=AS/'08_cinematic_environment.blend'
with bpy.data.libraries.load(str(envpath),link=False) as (a,b):b.objects=['ENV08_ProductSeamlessSweep']
env=b.objects[0];s.collection.objects.link(env);env.parent=None;env.location=(.08,0,-.065);env.rotation_euler=(0,0,0);env.scale=(.04,)*3
env.data=env.data.copy();env.data.materials.clear()
floor=bpy.data.materials.new('STORY_NavyStudio');floor.diffuse_color=(.012,.024,.042,1);floor.use_nodes=True
floor.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.012,.024,.042,1)
floor.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.72;env.data.materials.append(floor)
# A local curve adapter carries the existing cable beyond the frame. No unplugged USB tip is shown.
cable=bpy.data.objects['PAD_FixedPowerCable'];cable.data=cable.data.copy()
for sp in cable.data.splines:
    if sp.type=='BEZIER':
        for p in sp.bezier_points:
            if p.co.x>.055:p.co.y+=.23*(p.co.x-.055)/.075
    else:
        for p in sp.points:
            if p.co.x>.055:p.co.y+=.23*(p.co.x-.055)/.075
before[str(envpath)]=sha(envpath)
light('STORY_Key',(-.15,-.22,.33),7,(.76,.88,1),.28)
light('STORY_Rim',(.28,.14,.25),9,(1,.67,.36),.22)
light('STORY_Fill',(-.12,.18,.2),4,(.3,.65,1),.24)
d=bpy.data.cameras.new('STORY_Camera');d.type='ORTHO';d.ortho_scale=.28;d.clip_start=.001;d.clip_end=10
cam=bpy.data.objects.new('STORY_Camera',d);s.collection.objects.link(cam);s.camera=cam
# Audio is packed in the .blend and also retained as an untouched source for encoding.
ed=s.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
audio=strips.new_sound('Approved VO — original speed',str(REV/'Voice Over wireless charger.mp3'),channel=1,frame_start=1)
audio.volume=1
alignment=json.loads((ROOT/'voice_alignment_asr.json').read_text(encoding='utf8'))
segments=alignment['segments']
needles=['charger','di dalam','medan','pen','listrik','magnet','sebagian','kabel berhenti']
# Read explicit scene boundaries derived from inspected ASR, never the superseded 60s plan.
boundaries=json.loads((ROOT/'scene_boundaries.json').read_text(encoding='utf8'))
starts=[1]+[round(t*30)+1 for t in boundaries]+[2021]
shots=json.loads((REV/'shot_plan.json').read_text(encoding='utf8'))['shots']
camplans=[((.10,-.22,.23),(0,0,.025),.29),((.07,-.17,.13),(.005,.017,.008),.22),((.09,-.15,.18),(0,0,.012),.22),((.12,-.19,.13),(0,0,.026),.25),((.18,-.19,.23),(.12,0,.022),.22),((.28,-.18,.24),(.215,0,.03),.22),((.12,-.18,.2),(0,0,.028),.24),((.10,-.18,.13),(0,0,.024),.24),((.11,-.22,.25),(0,0,.025),.30)]
camplans[3]=((.10,-.22,.16),(0,0,.043),.34)
camplans[6]=((.10,-.22,.20),(0,0,.038),.33)
camplans[2]=((.09,-.15,.18),(0,0,.012),.27)
camplans[7]=((.10,-.18,.13),(0,0,.024),.28)
base=[pad,tx,rx,power,mag,phone,bat]
fxsets={kind:[o for o in groups['FX'].all_objects if o.name.startswith(prefix)] for kind,prefix in [('field','FX_Field'),('ac','FX_AC'),('dc','FX_DC'),('heat','FX_Heat')]}
padsolid=[o for o in groups['PAD'].all_objects if o.name in ['PAD_BaseShell','PAD_TopBezel','PAD_ContactSilicone','PAD_ServiceSeam'] or 'Guide' in o.name]
txarrows=[]
for j in range(3):
    o=bpy.data.objects['FX_AC_Direction_0'].copy();o.name='STORY_TX_AC_'+str(j);o.animation_data_clear();o.parent=None;s.collection.objects.link(o);txarrows.append(o)
for i,shot in enumerate(shots):
    a,b=starts[i],starts[i+1]-1;shot.update(start_frame=a,end_frame=b,start_seconds=(a-1)/30,end_seconds=b/30,duration_seconds=(b-a+1)/30,status='animated_preview',timing_status='ASR scene alignment; original approved script retained')
    s.timeline_markers.new(shot['id']+' '+shot['title'],frame=a)
    on={0:['PAD','PHONE'],1:['PAD','PHONE'],2:['PAD','TX'],3:['PAD','TX','RX','PHONE'],4:['RX','POWER'],5:['POWER','BAT'],6:['TX','RX','MAGNET','PHONE'],7:['PAD','TX','RX'],8:['PAD','PHONE']}[i]
    for k,c in groups.items():
        if k!='FX':vis(c.all_objects,a,k in on)
    vis(phonec.all_objects,a,'PHONE' in on);vis(batc.all_objects,a,'BAT' in on)
    if i in [2,3,7]:vis(padsolid,a,False)
    vis([o for o in groups['PAD'].all_objects if o.name.startswith('PAD_USB_C')],a,False)
    vis(txarrows,a,i==2)
    for kind,obs in fxsets.items():vis(obs,a,kind in {2:['field'],3:['field'],4:['ac','dc'],5:['dc'],7:['field','heat']}.get(i,[]))
    for prop,value in {'powered':1.,'show_field':1.,'show_ac':1.,'show_dc':1.,'show_heat':1.,'receiver_visual_gain':1.,'heat_level':.6 if i==7 else 0.}.items():
        fx[prop]=value;fx.keyframe_insert(data_path='["'+prop+'"]',frame=a)
    for f in range(a,b+1,5):
        fx['phase']=(f-a)/30*math.tau*.65;fx.keyframe_insert(data_path='["phase"]',frame=f)
        if i==2:
            phase=(f-a)/30*math.tau*.65
            for j,o in enumerate(txarrows):
                ang=j*math.tau/3+.27*math.sin(phase);o.location=(.019*math.cos(ang),.019*math.sin(ang),.0077)
                direction=Vector((-math.sin(ang),math.cos(ang),0))*(1 if math.cos(phase)>=0 else -1)
                o.rotation_euler=direction.to_track_quat('Z','Y').to_euler();o.scale=(1,1,1)
                o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
    pos,target,scale=camplans[i]
    for f,mul in [(a,1.045),(b,.955)]:
        cam.location=Vector(target)+(Vector(pos)-Vector(target))*mul;aim(cam,target);cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
        d.ortho_scale=scale*mul;d.keyframe_insert(data_path='ortho_scale',frame=f)
    # Explicit reset at every cut, followed by scene-specific motion.
    key(phone,'location',a,(0,0,.0168 if i in [0,1,8] else .085))
    key(rx,'location',a,(0,0,.0388));key(mag,'location',a,(0,0,.029))
    for o in [phone,rx,mag]:key(o,'location',b,o.location.copy())
    if i==0:
        key(phone,'location',a,(0,0,.065));key(phone,'location',min(b,a+65),(0,0,.0168))
    if i==3:
        key(phone,'location',b,(0,.018,.105));key(rx,'location',b,(0,0,.045))
    if i==6:
        for o,z in [(rx,.0388),(mag,.029),(phone,.085)]:
            key(o,'location',a,(.019,0,z));key(o,'location',a+int((b-a)*.5),(0,0,z))
    if i==7:
        key(rx,'location',a,(0,0,.0388));key(rx,'location',b,(.018,0,.0388))
        fx['receiver_visual_gain']=.55;fx.keyframe_insert(data_path='["receiver_visual_gain"]',frame=b)
    if i==4:
        for n in ['POWER_RectifierRoot','POWER_FilterRoot','POWER_ChargeRoot']:
            o=bpy.data.objects.get(n)
            if o:
                v=o.location.copy();key(o,'location',a,v);key(o,'location',a+25,v+Vector((0,0,.002)));key(o,'location',b,v)
# Boolean visibility must jump exactly at a cut. Numeric motion uses linear interpolation for determinism.
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if 'hide_' in fc.data_path or fc.data_path.startswith('["show') or fc.data_path=='["heat_level"]' else 'LINEAR'
s['scientific_status']='Conceptual cutaway; field/current speed and gain illustrative, not measured Apple internals.'
s['final_render_authorized']=False;s['audio_duration_seconds']=67.31755102040816
s.frame_set(100);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'wireless_story_v001.blend'))
dump('timeline.json',{'fps':30,'total_frames':2020,'audio_duration_seconds':67.31755102040816,'shots':shots,'source_script':str(REV/'NASKAH_PENGGUNA.txt'),'timing_evidence':'voice_alignment_asr.json / scene_boundaries.json'})
dump('source_integrity.json',{'before':before,'after':{p:sha(p) for p in before},'unchanged':all(sha(p)==v for p,v in before.items())})
dump('integration_validation.json',{'objects':len(s.objects),'frame_end':s.frame_end,'shots':len(shots),'audio_strips':1,'final_rendered':False,'missing_files':[x.filepath for x in bpy.data.images if x.source=='FILE' and not x.packed_file and x.filepath and not Path(bpy.path.abspath(x.filepath)).exists()],'note':'Data validation only; visual blocking and motion review pending.'})
print('STORY_BUILD_COMPLETE',flush=True)
