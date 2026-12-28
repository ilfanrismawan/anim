import bpy,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
P=Path('D:/Anim/arsip/productions/wireless_story_v002');PLAN=json.loads((P/'shot_plan_v002.json').read_text(encoding='utf8'));SHOTS=PLAN['shots'];SRC=Path('D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend')
def dump(n,d):(P/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
def key(o,k,f,v):
    setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def vis(obs,f,on):
    for o in list(obs):
        for attr in ['hide_render','hide_viewport']:key(o,attr,f,not on)
def col(n):c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def place(o,dims,center,rotation=None):
    o.parent=None;bb=[Vector(v) for v in o.bound_box];lo=Vector(tuple(min(v[k] for v in bb) for k in range(3)));hi=Vector(tuple(max(v[k] for v in bb) for k in range(3)))
    sc=Vector(tuple(dims[k]/max(1e-9,(hi-lo)[k]) for k in range(3)))
    o.matrix_world=Matrix.Translation(Vector(center))@(rotation or Matrix.Identity(4))@Matrix.Diagonal((*sc,1))@Matrix.Translation(-(lo+hi)*.5)
def mat(n,color,metal=0,rough=.5,emission=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if 'Emission Color' in bs.inputs:bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=emission
    return m
def box(n,loc,dims,m,c):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o);o.data.materials.append(m);be=o.modifiers.new('Soft edges','BEVEL');be.width=min(dims)*.12;be.segments=3
    return o
def text(n,body,loc,size,m,c):
    d=bpy.data.curves.new(n,'FONT');d.body=body;d.size=size;d.align_x='CENTER';o=bpy.data.objects.new(n,d);c.objects.link(o);o.location=loc;d.materials.append(m);return o
def wire(n,pts,m,c):
    d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=.0002;d.bevel_resolution=3;sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    o=bpy.data.objects.new(n,d);c.objects.link(o);d.materials.append(m);return o
def setup_blur(scene):
    vl=scene.view_layers[0];vl.use_pass_cryptomatte_object=True;vl.pass_cryptomatte_depth=6
    tree=bpy.data.node_groups.new('REV02_FocusBackground','CompositorNodeTree');scene.compositing_node_group=tree;tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=tree.nodes.new('CompositorNodeRLayers');rl.scene=scene;rl.layer=vl.name
    mask=tree.nodes.new('CompositorNodeCryptomatteV2');mask.scene=scene;mask.layer_name=vl.name+'.CryptoObject';mask.matte_id=','.join(o.name for o in scene.objects if o.type in ['MESH','CURVE','FONT'] and not o.name.startswith('ENV08_'))
    blur=tree.nodes.new('CompositorNodeBlur');blur.name='REV02_BackgroundBlur';blur.inputs['Size'].default_value=(24,24);tree.links.new(rl.outputs['Image'],blur.inputs['Image'])
    mix=tree.nodes.new('ShaderNodeMix');mix.data_type='RGBA';tree.links.new(mask.outputs['Matte'],mix.inputs[0]);tree.links.new(blur.outputs[0],next(i for i in mix.inputs if i.name=='A' and i.type=='RGBA'));tree.links.new(rl.outputs['Image'],next(i for i in mix.inputs if i.name=='B' and i.type=='RGBA'))
    out=tree.nodes.new('NodeGroupOutput');tree.links.new(next(i for i in mix.outputs if i.type=='RGBA'),out.inputs[0])
    return tree

if '--render' in sys.argv:
    mode=sys.argv[sys.argv.index('--render')+1];bpy.ops.wm.open_mainfile(filepath=str(P/'wireless_story_v002.blend'),load_ui=False,use_scripts=False);s=bpy.context.scene
    s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100;s.eevee.taa_render_samples=8
    s.compositing_node_group.nodes['REV02_BackgroundBlur'].inputs['Size'].default_value=(8,8)
    frames=[(v['start_frame']+v['end_frame'])//2 for v in SHOTS] if mode=='blocking' else sorted(set(range(1,2021,3))|{v['start_frame'] for v in SHOTS})
    
    if mode=='motion':frames=sorted({v[k] for i,v in enumerate(SHOTS) if i in [6,15,18,23] for k in ['start_frame','end_frame']}|{round(65.82*30)+1})
    folder=P/('blocking_v002' if mode=='blocking' else 'motion_test' if mode=='motion' else 'preview_frames');folder.mkdir(exist_ok=True)
    for f in frames:
        dst=folder/f'frame_{f:04d}.png'
        if dst.exists() and dst.stat().st_size>1000:continue
        s.frame_set(f);s.render.filepath=str(dst);bpy.ops.render.render(write_still=True);print('REV02_FRAME',mode,f,flush=True)
    dump('render_'+mode+'.json',{'frames':frames,'dimensions':[360,640],'preview_samples':8,'timeline_fps':30,'visual_sampling_fps':10 if mode!='blocking' else None});sys.exit()

before={str(SRC):hashlib.sha256(SRC.read_bytes()).hexdigest()}
bpy.ops.wm.open_mainfile(filepath=str(SRC),load_ui=False,use_scripts=False);s=bpy.context.scene;s.frame_set(148)
for o in s.objects:
    if o.animation_data:o.animation_data.action=None
if s.camera.data.animation_data:s.camera.data.animation_data.action=None
s.timeline_markers.clear();s.eevee.taa_render_samples=32;s.eevee.use_raytracing=False;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.image_settings.compression=15
cam=s.camera;d=cam.data;d.type='PERSP';d.lens=50;d.sensor_fit='VERTICAL';d.sensor_height=36;d.dof.use_dof=False;d.dof.aperture_fstop=1.4
focus=bpy.data.objects.new('REV02_FocusTarget',None);s.collection.objects.link(focus);d.dof.focus_object=focus
environment=Path('D:/Anim/Assets/08_cinematic_environment.blend');before[str(environment)]=hashlib.sha256(environment.read_bytes()).hexdigest()
with bpy.data.libraries.load(str(environment),link=False) as (a,b):b.objects=['ENV08_OakDesktop','ENV08_SoftBeigeWall']
desk,wall=b.objects
for o in b.objects:s.collection.objects.link(o)
place(desk,(.64,.77,.0114),(0,.05,-.0057));place(wall,(.86,.009,.5),(.165,0,.25),Matrix.Rotation(math.pi/2,4,'Z'))
studio=bpy.data.objects['ENV08_ProductSeamlessSweep']
context=col('REV02_PowerSourceContext');chem=col('REV02_ChemicalDiagram');flow=col('REV02_CorrectedDCPath');native=col('REV02_NativeScreenUI')
white=mat('REV02_WhitePlastic',(.72,.74,.72),0,.4);black=mat('REV02_SocketDark',(.008,.012,.017),0,.65);silver=mat('REV02_PinMetal',(.45,.48,.5),.8,.3);mint=mat('REV02_MintSignal',(.05,.65,.38),.1,.4,.2);ink=mat('REV02_DiagramInk',(.65,.82,.89),0,.7,.2)
box('REV02_WallSocketPlate',(.1555,-.001,.032),(.003,.068,.064),white,context)
box('REV02_USBPowerAdapter',(.1364,-.001,.013),(.035,.042,.026),white,context)
box('REV02_USBConnectedSocket',(.126,.02015,.0126),(.009,.0005,.004),black,context)
for j in [-1,1]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.002,depth=.012,location=(.151,j*.008-.001,.013),rotation=(0,math.pi/2,0));o=bpy.context.object;o.name='REV02_InsertedMainsPin_'+str(j);o.data.materials.append(silver)
    for c in list(o.users_collection):c.objects.unlink(o)
    context.objects.link(o)
# Restore the pad's existing original cable shape, then raise only the connector end to mate with the supply.
with bpy.data.libraries.load('D:/Anim/Assets/WirelessChargingPad/wireless_charging_pad_v001.blend',link=False) as (a,b):b.objects=['PAD_FixedPowerCable']
loaded=b.objects[0];bpy.data.objects['PAD_FixedPowerCable'].data=loaded.data.copy();bpy.data.objects.remove(loaded)
for sp in bpy.data.objects['PAD_FixedPowerCable'].data.splines:
    for pt in sp.bezier_points if sp.type=='BEZIER' else sp.points:
        if pt.co.x>.06:pt.co.z+=.010*min(1,(pt.co.x-.06)/.06)
bpy.data.objects['PAD_ConnectorRoot'].location.z+=.010
image_path=Path('D:/Anim/Assets/WirelessChargingUI/overlays/battery_charging.png');before[str(image_path)]=hashlib.sha256(image_path.read_bytes()).hexdigest()
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,.01715));icon=bpy.context.object;icon.name='REV02_OnScreenChargingIcon';icon.scale=(.028,.028,1)
for c in list(icon.users_collection):c.objects.unlink(icon)
native.objects.link(icon);m=bpy.data.materials.new('REV02_ExistingChargingIcon');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(image_path));em=nt.nodes.new('ShaderNodeEmission');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(im.outputs['Color'],em.inputs[0]);nt.links.new(im.outputs['Alpha'],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0]);icon.data.materials.append(m)
# Generic battery chemistry adapter, using reusable block and sphere geometry from the completed assets.
negative=mat('REV02_NegativeElectrode',(.08,.20,.29),.1,.4);positive=mat('REV02_PositiveElectrode',(.48,.18,.08),.3,.4)
box('REV02_ElectrodeNegative',(.202,0,.041),(.010,.052,.0018),negative,chem);box('REV02_ElectrodePositive',(.228,0,.041),(.010,.052,.0018),positive,chem)
text('REV02_ChemTitle','SKEMA LI-ION',(.215,.038,.043),.0035,ink,chem)
text('REV02_NegativeLabel','(-)',(.202,.028,.043),.004,ink,chem);text('REV02_PositiveLabel','(+)',(.228,.028,.043),.004,ink,chem)
text('REV02_IonLabel','Li+',(.215,-.032,.043),.004,mint,chem)
ions=[];seed=bpy.data.objects['FX_HeatZone_TX']
for j in range(12):
    o=bpy.data.objects.new('REV02_LithiumIon_'+str(j),seed.data.copy());chem.objects.link(o);place(o,(.0027,.0027,.0027),(.224,-.020+j*.0036,.0435));o.data.materials.clear();o.data.materials.append(mint);ions.append(o)
# Corrected DC conductor terminates at the actual existing connector, not the pouch sidewall.
dc_paths=[]
for j,y in enumerate([.0026,-.0026]):
    pts=[(.15445,y,.0218725),(.164,y,.022),(.170,-.008+j*.002,.034),(.17799,-.0035+j*.0028,.03854)]
    dc_paths.append(pts);wire('REV02_DC_Conductor_'+str(j),pts,mint,flow)
dc_arrows=[]
for j in range(2):
    for k in range(3):
        o=bpy.data.objects.new('REV02_DC_Arrow_'+str(j)+'_'+str(k),bpy.data.objects['FX_DC_Direction_0_0'].data.copy());flow.objects.link(o);o.data.materials.clear();o.data.materials.append(mint);dc_arrows.append((o,j,k))
rx_arrows=[]
for j in range(2):
    o=bpy.data.objects.new('REV02_RX_InducedAC_'+str(j),bpy.data.objects['FX_AC_Direction_0'].data.copy());s.collection.objects.link(o);rx_arrows.append(o)
phone=bpy.data.objects['STORY_Phone'];rx=bpy.data.objects['STORY_RX'];mag=bpy.data.objects['STORY_Magnet'];fx=bpy.data.objects['FX_Master'];lid=bpy.data.objects['PAD_LidRoot']
groups={k:list(bpy.data.collections[c].all_objects) for k,c in [('PAD','WC_Pad'),('TX','WC_TX'),('RX','WC_RX'),('POWER','WC_POWER'),('MAGNET','WC_MAGNET'),('PHONE','iPhone 14 Max'),('BATTERY','BATTERY | editable components')]}
field=[o for o in s.objects if o.name.startswith('FX_Field')];ac=[o for o in s.objects if o.name.startswith('FX_AC')];dc_old=[o for o in s.objects if o.name.startswith('FX_DC')];heat=[o for o in s.objects if o.name.startswith('FX_Heat')];tx_arrows=[o for o in s.objects if o.name.startswith('STORY_TX_AC')]
solid=[o for o in groups['PAD'] if o.name in ['PAD_BaseShell','PAD_ServiceSeam','PAD_TopBezel','PAD_ContactSilicone','PAD_CosmeticContactGuide']]
lidparts=[o for o in groups['PAD'] if o.parent==lid];plug=[o for o in groups['PAD'] if o.name.startswith('PAD_USB_C')]
for o in list(bpy.data.collections['WC_FX'].all_objects):
    if o.type=='FONT':o.hide_render=True;o.hide_viewport=True
onsets=[['PAD','PHONE'],['PAD','PHONE'],['PAD','PHONE'],['PAD','PHONE'],['PAD'],['PAD','PHONE'],['PAD','TX'],['TX'],['TX'],['TX','RX','PHONE'],['RX'],['TX','RX'],['POWER'],['POWER'],['POWER','BATTERY'],['BATTERY'],['TX','RX'],['RX','POWER','BATTERY'],['TX','RX','MAGNET'],['TX','RX','MAGNET','PAD'],['TX','RX'],['TX','RX'],['PAD','PHONE'],['PAD','PHONE','TX','RX']]
# Target, view direction and vertical framing are chosen for what the VO names.
cams=[((0,-.077,.013),(0,-1,.28),.085),((0,0,.015),(.45,-.8,1),.29),((0,0,.0172),(.1,-.2,1),.19),((0,-.025,.012),(-.35,-1,.75),.27),((.131,.023,.015),(-.5,1,.55),.115),((0,-.01,.011),(.1,-1,.12),.205),((0,0,.014),(.3,-.7,1),.19),((0,0,.006),(.02,-.04,1),.14),((0,0,.025),(.25,-.8,.85),.235),((0,0,.035),(.18,-1,.08),.235),((0,0,.0375),(.15,-.75,-.45),.12),((0,0,.023),(0,-1,.035),.18),((.0992,0,.024),(.05,-.15,1),.105),((.1408,0,.024),(.05,-.2,1),.11),((.173,-.004,.032),(.2,-.55,1),.14),((.215,0,.042),(.02,-.04,1),.145),((0,0,.023),(.05,-1,.04),.19),((.11,0,.029),(.1,-.25,1),.58),((0,0,.023),(0,0,1),.185),((0,0,.018),(.35,-.7,.8),.22),((0,0,.018),(.2,-.8,.5),.20),((0,0,.023),(.02,-.04,1),.20),((.055,.04,.006),(.2,-.8,1),.23),((0,0,.02),(.35,-.75,1),.29)]
for i,shot in enumerate(SHOTS):
    a,b=shot['start_frame'],shot['end_frame'];s.timeline_markers.new(shot['id']+' '+shot['title'],frame=a)
    for k,obs in groups.items():vis(obs,a,k in onsets[i])
    for objects in [field,ac,dc_old,heat,tx_arrows,rx_arrows,list(chem.objects),list(flow.objects)]:vis(objects,a,False)
    vis(field,a,i in [8,9,11,16,21,23]);vis(tx_arrows,a,i in [7,8]);vis(rx_arrows,a,i==10);vis(ac,a,i in [12,13,17]);vis(flow.objects,a,i in [12,13,14,17]);vis(heat,a,i==20)
    vis(context.objects,a,shot['environment']=='desk');vis([desk,wall],a,shot['environment']=='desk');vis([studio],a,shot['environment']!='desk')
    vis([icon],a,i in [2,3,5,22,23]);vis(plug,a,shot['environment']=='desk')
    if i in [6,19,23]:vis(solid,a,False)
    if i==6:vis(lidparts,a,True)
    key(phone,'location',a,(0,0,.085 if i==9 else .0168));key(phone,'location',b,phone.location.copy())
    key(rx,'location',a,(0,0,.0388));key(rx,'location',b,rx.location.copy());key(mag,'location',a,(0,0,.029));key(mag,'location',b,mag.location.copy());key(lid,'location',a,(0,0,0));key(lid,'location',b,(0,0,0))
    if i==6:key(lid,'location',b,(0,.06,.035))
    if i==18:
        for o,z in [(rx,.0388),(mag,.029)]:key(o,'location',a,(.020,0,z));key(o,'location',b,(0,0,z))
    if i==21:key(rx,'location',b,(.018,0,.0388))
    if i==15:
        vis(chem.objects,a,True)
        vis([o for o in groups['BATTERY'] if o.type=='FONT' or o.name.startswith(('01 |','Upper manufacturing','Lower manufacturing'))],a,False)
        for j,o in enumerate(ions):
            key(o,'location',a,(.224,-.020+j*.0036,.0435));key(o,'location',b,(.201+(j%3)*.001,-.020+j*.0036,.0435))
    if i==19:
        turn=round(52.96*30)+1;vis(field,turn,True)
    if i==23:
        close=round(65.82*30)+1;vis(groups['TX']+groups['RX']+field,close,False);vis(solid,close,True)
        key(phone,'location',a,(0,0,.085));key(phone,'location',close,(0,0,.0168));key(phone,'location',b,(0,0,.0168))
        key(rx,'location',a,(0,0,.0388));key(rx,'location',close,(0,0,.0105));key(rx,'location',b,(0,0,.0105))
    for prop,value in {'powered':1.,'show_field':1.,'show_ac':1.,'show_dc':1.,'show_heat':1.,'heat_level':.6 if i==20 else 0.,'receiver_visual_gain':1.}.items():
        fx[prop]=value;fx.keyframe_insert(data_path='["'+prop+'"]',frame=a)
    if i==21:fx['receiver_visual_gain']=.45;fx.keyframe_insert(data_path='["receiver_visual_gain"]',frame=b)
    target,direction,h=cams[i];target=Vector(target);direction=Vector(direction).normalized()
    for f,amount in [(a,1.025),(b,.975)]:
        dest=target.copy()
        if i==19 and f==b:dest=Vector((0,.035,.005))
        cam.location=dest+direction*(h*50/36)*amount;cam.rotation_euler=(dest-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);key(focus,'location',f,dest)
    for f in range(a,b+1,2):
        phase=f/30*math.tau*.65;fx['phase']=phase;fx.keyframe_insert(data_path='["phase"]',frame=f)
        for j,o in enumerate(tx_arrows):
            ang=j*math.tau/3+.27*math.sin(phase);o.location=(.019*math.cos(ang),.019*math.sin(ang),.0077);o.rotation_euler=(Vector((-math.sin(ang),math.cos(ang),0))*(1 if math.cos(phase)>=0 else -1)).to_track_quat('Z','Y').to_euler();o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
        for j,o in enumerate(rx_arrows):
            ang=j*math.pi+.27*math.sin(phase);o.location=(.014*math.cos(ang),.014*math.sin(ang),.0366);o.rotation_euler=(Vector((-math.sin(ang),math.cos(ang),0))*(1 if math.cos(phase)>=0 else -1)).to_track_quat('Z','Y').to_euler();o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
        for o,j,k in dc_arrows:
            u=((f/30*.5+k/3)%1);u=1-u if j else u;path=dc_paths[j];q=min(2,int(u*3));v=u*3-q;o.location=Vector(path[q]).lerp(Vector(path[q+1]),v);o.rotation_euler=((Vector(path[q+1])-Vector(path[q]))*(-1 if j else 1)).to_track_quat('Z','Y').to_euler();o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:p.interpolation='CONSTANT' if 'hide_' in fc.data_path or fc.data_path in ['["heat_level"]','["receiver_visual_gain"]'] else 'LINEAR'
setup_blur(s);s.frame_start=1;s.frame_end=2020;s.render.fps=30;s['revision']='24 mechanism-first shots, environment reused, selective background blur';s['background_blur_note']='Controlled Cryptomatte background blur, not an optically exact f/1.4 lens simulation; relevant foreground stays sharp.';s['final_render_authorized']=False
s.frame_set(100);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(P/'wireless_story_v002.blend'))
dump('source_integrity_v002.json',{'sources':before,'unchanged':all(hashlib.sha256(Path(n).read_bytes()).hexdigest()==h for n,h in before.items())})
dump('build_validation_v002.json',{'shots':24,'frames':2020,'fps':30,'final_samples':32,'raytracing':s.eevee.use_raytracing,'new_visual_adapters':['connected generic USB supply and socket','schematic lithium-ion charging diagram','existing icon on actual phone screen','DC conductors to actual battery connector'],'source_iphone_recreated':False,'final_rendered':False,'preview_pending':True})
print('REVISION_V002_BUILT',len(s.objects),'objects',flush=True)
