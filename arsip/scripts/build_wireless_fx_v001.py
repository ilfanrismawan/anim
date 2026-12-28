"""FX asset only: driven illustrative field/current/heat, linked approved references."""
import bpy, math, json, hashlib, sys, ast, struct, bmesh
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingFX');OUT.mkdir(parents=True,exist_ok=True)
PRE=OUT/'previews';PRE.mkdir(exist_ok=True);MOTION=PRE/'motion_frames_v002';MOTION.mkdir(exist_ok=True)
FILE=OUT/'wireless_charging_fx_v001.blend';AS=Path('D:/Anim/Assets')
TX=AS/'WirelessChargingTX/wireless_charging_tx_v001.blend';RX=AS/'WirelessChargingRX/wireless_charging_rx_v001.blend';POWER=AS/'WirelessChargingPower/wireless_charging_power_v001.blend'
SOURCES=[TX,RX,POWER,AS/'WirelessChargingPad/wireless_charging_pad_v001.blend',AS/'WirelessChargingMagnet/wireless_charging_magnet_v001.blend',AS/'01_existing_iphone_prepared.blend',AS/'iphone14-battery/iphone14-battery.blend']
MODE='previews' if '--previews' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
for p,names in [(Path('D:/Anim/arsip/scripts/build_wireless_tx_v001.py'),{'coll','move','empty','mat','finish','box','wire','aim','light'}),(Path('D:/Anim/arsip/scripts/build_wireless_power_v001.py'),{'text'})]:
    t=ast.parse(p.read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(p),'exec'),globals())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x):(OUT/n).write_text(json.dumps(x,indent=2),encoding='utf-8')
def driver(owner,prop,expr,vars,index=None):
    fc=owner.driver_add(prop) if index is None else owner.driver_add(prop,index);d=fc.driver;d.type='SCRIPTED';d.expression=expr
    for name,key in vars.items():
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=bpy.data.objects['FX_Master'];v.targets[0].data_path='["'+key+'"]'
    return fc
def overlay_material(name,color,expr,vars,strength=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    out=n.new('ShaderNodeOutputMaterial');transparent=n.new('ShaderNodeBsdfTransparent');emit=n.new('ShaderNodeEmission');emit.inputs['Color'].default_value=(*color,1);emit.inputs['Strength'].default_value=strength
    mix=n.new('ShaderNodeMixShader');mix.name='FX_GatedMix';m.node_tree.links.new(transparent.outputs[0],mix.inputs[1]);m.node_tree.links.new(emit.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs['Surface'])
    driver(mix.inputs[0],'default_value',expr,vars);return m
def cone(name,pos,direction,c,parent,material,radius=.0011,depth=.0035):
    base=empty(name+'_Tangent',pos,c,parent);base.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
    reverse=empty(name+'_Reverse',(0,0,0),c,base)
    bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=radius,radius2=0,depth=depth,location=(0,0,0))
    o=finish(bpy.context.object,name,material,c,reverse)
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==3
    return base,reverse,o
def curve_point(r,z,angle,theta):return Vector((-.055+r*math.cos(angle),r*math.sin(angle),z))
def instance(name,path,collection,c,loc,rot=(0,0,0),scale=1):
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        if collection not in src.collections:raise RuntimeError(collection+' absent')
        dst.collections=[collection]
    o=empty(name,loc,c);o.instance_type='COLLECTION';o.instance_collection=dst.collections[0];o.rotation_euler=rot;o.scale=(scale,)*3;return o
def curves_of(action,slot):
    if hasattr(action,'fcurves'):return list(action.fcurves)
    curves=[]
    for layer in action.layers:
        for strip in layer.strips:
            if hasattr(strip,'channelbag'):
                bag=strip.channelbag(slot)
                if bag:curves.extend(bag.fcurves)
    return curves
def mode(view):
    master=bpy.data.objects['FX_Master']
    vals={'field':(1,0,0,0),'flow':(0,1,1,0),'heat':(0,0,0,1),'overview':(1,1,1,1)}[view]
    for key,v in zip(['show_field','show_ac','show_dc','show_heat'],vals):master[key]=v
    master.update_tag()
    bpy.context.view_layer.update()
def render(view,res,samples,frame):
    mode(view);s=bpy.context.scene;s.frame_set(frame);s.render.resolution_x=s.render.resolution_y=res;s.cycles.samples=samples;s.render.filepath=str(PRE/f'fx_{view}.png')
    bpy.context.view_layer.update();bpy.ops.render.render(write_still=True);print('FX_PREVIEW',view,flush=True)
def clean():
    mode('overview');s=bpy.context.scene;s.frame_set(13);s.render.resolution_x=s.render.resolution_y=800;s.cycles.samples=8;s.render.filepath=str(PRE/'fx_overview.png')

if MODE=='build':
    if FILE.exists():raise RuntimeError('Existing FX asset; use --previews/--validate, do not rebuild')
    dump('sources_before.json',{str(p):sha(p) for p in SOURCES})
    for p in [TX,RX,POWER]:
        m=json.loads((p.parent/'asset_manifest.json').read_text())
        if sha(p)!=m['assets'][0]['source_sha256']:raise RuntimeError('Approved source hash differs')
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    asset=coll('WC_FX');field=coll('WC_FX_Field',asset);ac=coll('WC_FX_AC',asset);dc=coll('WC_FX_DC',asset);heat=coll('WC_FX_Heat',asset);legend=coll('WC_FX_Legend',asset);anchors=coll('WC_FX_Anchors',asset);studio=coll('PREVIEW_FX_Studio')
    master=empty('FX_Master',(0,0,0),asset)
    defaults={'powered':1.,'phase':0.,'receiver_visual_gain':1.,'heat_level':.3,'show_field':1.,'show_ac':1.,'show_dc':1.,'show_heat':1.}
    for key,val in defaults.items():
        master[key]=val;master.id_properties_ui(key).update(min=0,max=math.tau*10 if key=='phase' else 1,description='Illustrative visual phase in radians, not physical frequency' if key=='phase' else 'Keyframeable visual control, not a measured physical quantity')
    master['scope']='Field/current/heat and explanatory legend only; no charging UI or final scene assembly'
    master['metaphor']='Cyan curves are schematic closed field contours. Arrowheads represent direction, not electrons crossing the gap. No solved physical fields.'
    for name,loc in [('ANCHOR_FX_TX',(-.055,0,-.016)),('ANCHOR_FX_RX',(-.055,0,.018)),('ANCHOR_FX_POWER',(.065,0,0)),('ANCHOR_FX_DC_Pos',(.145,.0026,.003)),('ANCHOR_FX_DC_Neg',(.145,-.0026,.003))]:empty(name,loc,anchors,master)
    fieldmat=overlay_material('FX_CyanField',(.025,.48,.95),'p*f*abs(cos(a))*0.70',{'p':'powered','f':'show_field','a':'phase'},1.8)
    arrowfield=overlay_material('FX_CyanDirection',(.03,.65,1),'p*f*abs(cos(a))',{'p':'powered','f':'show_field','a':'phase'},1.6)
    acmat=mat('FX_CopperRoute',(.48,.16,.05),.65,.4);acarrow=mat('FX_CopperDirection',(.8,.30,.08),.35,.32)
    dcmat=mat('FX_GreenRoute',(.025,.27,.16),.3,.42);dcarrow=mat('FX_GreenDirection',(.045,.63,.30),.25,.3)
    heatmat=overlay_material('FX_AmberHeatZone',(1,.23,.025),'h*v*0.17',{'h':'heat_level','v':'show_heat'},.8)
    ink=mat('FX_LegendInk',(.60,.75,.81),.05,.5)
    # Eight CLOSED loops, not rays or electrical arcs. Shape is pedagogical.
    for i in range(8):
        orient=math.tau*i/8;R=.020 if i%2==0 else .026;C=.025 if i%2==0 else .035;H=.043 if i%2==0 else .048
        points=[]
        for j in range(193):
            t=math.tau*j/192;r=C+R*math.cos(t);points.append(tuple(curve_point(r,H*math.sin(t),orient,t)))
        o=wire(f'FX_FieldLoop_{i:02d}',points,.00020,fieldmat,field,master,True);o['closed_contour']=True;o['not_a_beam']=True
        for k,t in enumerate([1.1,4.25]):
            pos=curve_point(C+R*math.cos(t),H*math.sin(t),orient,t);tangent=Vector((-R*math.sin(t)*math.cos(orient),-R*math.sin(t)*math.sin(orient),H*math.cos(t)))
            base,rev,arrow=cone(f'FX_FieldDirection_{i}_{k}',pos,tangent,field,master,arrowfield)
            driver(rev,'rotation_euler','3.14159265359 if cos(a)<0 else 0',{'a':'phase'},0)
            for axis in range(3):driver(arrow,'scale','p*f*abs(cos(a))',{'p':'powered','f':'show_field','a':'phase'},axis)
    # Link receiver and transmitter, opposite active faces. Existing materials untouched.
    tx=instance('PREVIEW_LinkedTX',TX,'WC_TX',studio,(-.055,0,-.016))
    rx=instance('PREVIEW_LinkedRX',RX,'WC_RX',studio,(-.055,0,.018),(math.pi,0,0))
    power=instance('PREVIEW_LinkedPOWER',POWER,'WC_POWER',studio,(.065,0,0),scale=.65)
    bpy.context.view_layer.update()
    def point_from(inst,name):
        ob=next(o for o in inst.instance_collection.all_objects if o.name==name)
        return inst.matrix_world@ob.matrix_world.translation
    connections=[]
    for i,(ra,pa) in enumerate([('ANCHOR_RX_AC_A','ANCHOR_POWER_AC_A'),('ANCHOR_RX_AC_B','ANCHOR_POWER_AC_B')]):
        p0=point_from(rx,ra);p3=point_from(power,pa);p1=Vector((-.018,.055+i*.004,.014));p2=Vector((.012,.026+i*.004,.007))
        pts=[p0,p1,p2,p3];wire(f'FX_AC_Route_{i}',[tuple(p) for p in pts],.00014,acmat,ac,master,True)
        base,rev,arrow=cone(f'FX_AC_Direction_{i}',(p1+p2)/2,p2-p1,ac,master,acarrow)
        sign='+' if i==0 else '-'
        for axis in range(3):driver(base,'location',f'{p1[axis]}+({p2[axis]-p1[axis]})*(0.5{sign}0.18*sin(a))',{'a':'phase'},axis)
        driver(rev,'rotation_euler','3.14159265359 if cos(a)<0 else 0' if i==0 else '3.14159265359 if cos(a)>=0 else 0',{'a':'phase'},0)
        for axis in range(3):driver(arrow,'scale','p*s*g*abs(cos(a))',{'p':'powered','s':'show_ac','g':'receiver_visual_gain','a':'phase'},axis)
        connections.append(dict(id='AC'+str(i),rx_anchor=ra,power_anchor=pa,start=list(p0),end=list(p3),scope='Local receiver circuit only; no current trace crosses TX/RX gap'))
    # DC markers have a single direction per route, with opposite return direction.
    for i,name in enumerate(['ANCHOR_POWER_BAT_Pos','ANCHOR_POWER_BAT_Neg']):
        p0=point_from(power,name);p1=Vector((.145,p0.y,p0.z));wire(f'FX_DC_Route_{i}',[tuple(p0),tuple(p1)],.00016,dcmat,dc,master,True)
        for k in range(3):
            base,rev,arrow=cone(f'FX_DC_Direction_{i}_{k}',(p0+p1)/2,(1 if i==0 else -1,0,0),dc,master,dcarrow,.0009,.0027)
            progress=f'((a/6.28318530718*0.7+{k/3})%1)'
            driver(base,'location',f'{p0.x}+{p1.x-p0.x}*'+(progress if i==0 else '(1-'+progress+')'),{'a':'phase'},0)
            for axis in range(3):driver(arrow,'scale','p*s*g',{'p':'powered','s':'show_dc','g':'receiver_visual_gain'},axis)
    for name,loc in [('TX',(-.055,0,-.018)),('RX',(-.055,0,.019))]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=loc);o=bpy.context.object;o.scale=(.035,.035,.00075)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,'FX_HeatZone_'+name,heatmat,heat,master)
        for f in o.data.polygons:f.use_smooth=True
        if hasattr(o,'visible_shadow'):o.visible_shadow=False
    text('FX_Title','FX / VISUALISASI KONSEP',(.012,.078,.001),.005,ink,legend,master)
    text('FX_Legend_FieldAC','CYAN: MEDAN  |  TEMBAGA: ARUS AC',(.065,-.058,.003),.0038,ink,legend,master)
    text('FX_Legend_DCHeat','HIJAU: ARUS DC  |  AMBER: ZONA PANAS',(.065,-.068,.003),.0038,ink,legend,master)
    text('FX_Legend_Caveat','ILUSTRASI / BUKAN SIMULASI TERUKUR',(.065,-.078,.003),.0032,ink,legend,master)
    text('FX_ToBattery','menuju baterai',(.120,-.012,.001),.0027,ink,legend,master)
    # Demo only, 60 frames/30fps. Phase is slowed for visibility, not frequency.
    for f,v in [(1,0),(61,math.tau*2.5)]:master['phase']=v;master.keyframe_insert(data_path='["phase"]',frame=f)
    for f,v in [(1,0),(4,0),(5,1),(48,1),(49,0),(60,0)]:master['powered']=v;master.keyframe_insert(data_path='["powered"]',frame=f)
    for f,v in [(1,0),(5,.03),(25,.40),(48,.65),(60,.18)]:master['heat_level']=v;master.keyframe_insert(data_path='["heat_level"]',frame=f)
    act=master.animation_data.action;slot=master.animation_data.action_slot
    for fc in curves_of(act,slot):
        for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'powered' in fc.data_path else 'LINEAR'
    asset.asset_mark();asset.asset_data.description='Driven pedagogical field contours, AC/DC direction markers, qualitative heat zones and legend. 2s diagnostic demo, not final video.'
    floor=mat('PREVIEW_FX_Floor',(.020,.030,.043),.05,.55);box('PREVIEW_FX_Floor',(0,0,-.052),(3,3,.001),floor,studio,None,.00001)
    world=bpy.data.worlds.new('PREVIEW_FX_World');world.use_nodes=True;s.world=world
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.14,.18,.24,1);bg.inputs['Strength'].default_value=.3
    light('PREVIEW_FX_Key',(-.13,-.15,.23),.85,.20,(.83,.93,1),studio)
    light('PREVIEW_FX_Rim',(.16,.12,.17),.85,.16,(1,.82,.58),studio)
    light('PREVIEW_FX_Fill',(-.13,.13,.16),.55,.15,(.55,.75,1),studio)
    d=bpy.data.cameras.new('CAM_FX_Overview');d.type='ORTHO';d.ortho_scale=.315;d.clip_start=.001;d.clip_end=10
    cam=bpy.data.objects.new('CAM_FX_Overview',d);studio.objects.link(cam);cam.location=(.12,-.29,.28);aim(cam,(.012,-.005,0));s.camera=cam
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_percentage=100
    try:s.view_settings.view_transform='AgX'
    except TypeError:pass
    s.render.fps=30;s.frame_start=1;s.frame_end=60;clean();dump('connections.json',connections)
    bpy.ops.wm.save_as_mainfile(filepath=str(FILE));render('overview',500,8,13)
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='previews':
        for name,y in [('FX_Legend_FieldAC',-.058),('FX_Legend_DCHeat',-.068),('FX_Legend_Caveat',-.078)]:bpy.data.objects[name].location=(.065,y,.003)
        # Refine this unfinished FX only: AC return direction must oppose the outgoing wire.
        for fc in bpy.data.objects['FX_AC_Direction_1_Tangent'].animation_data.drivers:fc.driver.expression=fc.driver.expression.replace('(0.5+0.18*sin(a))','(0.5-0.18*sin(a))')
        for fc in bpy.data.objects['FX_AC_Direction_1_Reverse'].animation_data.drivers:fc.driver.expression='3.14159265359 if cos(a)>=0 else 0'
        bpy.data.objects['FX_Master'].update_tag();bpy.context.view_layer.update()
        for view,frame in [('field',13),('flow',13),('heat',43),('overview',13)]:
            p=PRE/f'fx_{view}.png'
            # These layers hide AC markers; their reviewed images remain valid.
            if view in ['field','heat'] and p.exists() and struct.unpack('>II',p.read_bytes()[16:24])==(800,800):continue
            render(view,800,8,frame)
        # Sample source timeline at 15 fps for a 2s asset-motion diagnostic.
        mode('overview');s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=360;s.cycles.samples=2
        for i,frame in enumerate(range(1,61,2)):
            p=MOTION/f'frame_{i:04d}.png'
            if p.exists():continue
            s.frame_set(frame);s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
            print('FX_MOTION',i,frame,flush=True)
        clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['previews','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False);master=bpy.data.objects['FX_Master'];s=bpy.context.scene;mode('overview')
    asset=bpy.data.collections['WC_FX'];objs=list(asset.all_objects);meshes=[o for o in objs if o.type=='MESH'];errors=[];nonmanifold=[]
    for o in meshes:
        bm=bmesh.new();bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges):nonmanifold.append(o.name)
        bm.free()
    def sample(frame):
        s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        nodes=bpy.data.materials['FX_CyanField'].evaluated_get(dg).node_tree.nodes
        return dict(frame=frame,powered=float(master['powered']),phase=float(master['phase']),heat=float(master['heat_level']),field_alpha=float(nodes['FX_GatedMix'].inputs[0].default_value),field_scale=list(bpy.data.objects['FX_FieldDirection_0_0'].evaluated_get(dg).scale),field_reverse=float(bpy.data.objects['FX_FieldDirection_0_0_Reverse'].evaluated_get(dg).rotation_euler.x),ac_position=list(bpy.data.objects['FX_AC_Direction_0_Tangent'].evaluated_get(dg).location),ac_reverse=float(bpy.data.objects['FX_AC_Direction_0_Reverse'].evaluated_get(dg).rotation_euler.x),ac_return_reverse=float(bpy.data.objects['FX_AC_Direction_1_Reverse'].evaluated_get(dg).rotation_euler.x),dc_position=list(bpy.data.objects['FX_DC_Direction_0_0_Tangent'].evaluated_get(dg).location),dc_scale=list(bpy.data.objects['FX_DC_Direction_0_0'].evaluated_get(dg).scale))
    baseline={f:sample(f) for f in [1,7,13,25,37,49,59]};scrub=[49,7,37,1,59,13,25];deterministic=all(sample(f)==baseline[f] for f in scrub)
    on=baseline[13];off=baseline[49];power_gating=abs(off['field_alpha'])<1e-7 and max(abs(v) for v in off['field_scale']+off['dc_scale'])<1e-7 and on['field_alpha']>.1 and min(on['dc_scale'])>.9
    heat_cools=baseline[49]['heat']>baseline[59]['heat']>0
    ac_pair_opposed=all(abs(abs(baseline[f]['ac_reverse']-baseline[f]['ac_return_reverse'])-math.pi)<1e-5 for f in [13,25,37])
    s.frame_set(13);master['receiver_visual_gain']=0;master.update_tag();bpy.context.view_layer.update();gain_zero=max(abs(v) for v in bpy.data.objects['FX_DC_Direction_0_0'].evaluated_get(bpy.context.evaluated_depsgraph_get()).scale)<1e-7;master['receiver_visual_gain']=1;master.update_tag();bpy.context.view_layer.update()
    layer_tests={}
    for preset in ['field','flow','heat']:
        mode(preset);s.frame_set(13);bpy.context.view_layer.update();sampled=sample(13);dg=bpy.context.evaluated_depsgraph_get()
        ac_scale=max(abs(v) for v in bpy.data.objects['FX_AC_Direction_0'].evaluated_get(dg).scale)
        heat_alpha=bpy.data.materials['FX_AmberHeatZone'].evaluated_get(dg).node_tree.nodes['FX_GatedMix'].inputs[0].default_value
        layer_tests[preset]=dict(field=sampled['field_alpha'],ac=ac_scale,dc=max(abs(v) for v in sampled['dc_scale']),heat=float(heat_alpha))
    modes_ok=layer_tests['field']['field']>.1 and layer_tests['field']['ac']==0 and layer_tests['field']['dc']==0 and layer_tests['field']['heat']==0 and layer_tests['flow']['field']==0 and layer_tests['flow']['ac']>.9 and layer_tests['flow']['dc']>.9 and layer_tests['flow']['heat']==0 and layer_tests['heat']['field']==0 and layer_tests['heat']['ac']==0 and layer_tests['heat']['dc']==0 and layer_tests['heat']['heat']>0
    mode('overview');s.frame_set(13);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();bad_drivers=[]
    for o in objs:
        for d in o.animation_data.drivers if o.animation_data else []:
            if not d.driver.is_valid:bad_drivers.append(o.name+':'+d.data_path)
    for m in bpy.data.materials:
        if m.library or not m.node_tree:continue
        for d in m.node_tree.animation_data.drivers if m.node_tree.animation_data else []:
            if not d.driver.is_valid:bad_drivers.append(m.name+':'+d.data_path)
    framing=[]
    for o in objs:
        if o.type not in ['MESH','CURVE','FONT'] or o.name.startswith('FX_FieldDirection') and o.type=='MESH':continue
        ev=o.evaluated_get(dg);me=ev.to_mesh();ps=[world_to_camera_view(s,s.camera,ev.matrix_world@v.co) for v in me.vertices]
        if any(v.z<=0 or not .015<=v.x<=.985 or not .015<=v.y<=.985 for v in ps):framing.append(o.name)
        ev.to_mesh_clear()
    links={n:bpy.data.objects[n].instance_collection.library is not None for n in ['PREVIEW_LinkedTX','PREVIEW_LinkedRX','PREVIEW_LinkedPOWER']}
    deps=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).exists()) for l in bpy.data.libraries]
    before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES};preview=[]
    for view in ['field','flow','heat','overview']:
        p=PRE/f'fx_{view}.png';data=p.read_bytes() if p.exists() else b'';preview.append(dict(path=str(p),dimensions=struct.unpack('>II',data[16:24]) if data[:8]==b'\x89PNG\r\n\x1a\n' else None,bytes=len(data)))
    closed=[]
    for i in range(8):
        sp=bpy.data.objects[f'FX_FieldLoop_{i:02d}'].data.splines[0];closed.append((Vector(sp.points[0].co[:3])-Vector(sp.points[-1].co[:3])).length<1e-8)
    if nonmanifold:errors.append('Base mesh topology')
    if not deterministic or not power_gating or not gain_zero or not heat_cools or not modes_ok or not ac_pair_opposed:errors.append('Control/evaluation tests')
    if bad_drivers:errors.append('Invalid drivers')
    if framing:errors.append('Framing')
    if before!=after:errors.append('Source hash changed')
    if not all(links.values()) or not all(x['exists'] for x in deps):errors.append('Library dependencies')
    if not all(closed):errors.append('Open field contours')
    if any(x['dimensions']!=(800,800) for x in preview):errors.append('Final still previews')
    if len(list(MOTION.glob('frame_*.png')))!=30:errors.append('Motion frames incomplete')
    clean();report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objs),mesh_objects=len(meshes),curve_objects=sum(o.type=='CURVE' for o in objs),nonmanifold_base_meshes=nonmanifold,controls={k:master[k] for k in defaults} if 'defaults' in globals() else {k:master[k] for k in ['powered','phase','receiver_visual_gain','heat_level','show_field','show_ac','show_dc','show_heat']},deterministic_scrub=deterministic,power_gating=power_gating,receiver_gain_zero_test=gain_zero,heat_persists_then_cools_after_off=heat_cools,closed_field_contours=closed,invalid_drivers=bad_drivers,framing=framing,source_hashes_before=before,source_hashes_after=after,sources_unchanged=before==after,linked_previous_assets=links,libraries=deps,previews=preview,motion=dict(source_frames=60,source_fps=30,sampled_frames=30,preview_fps=15,preview_seconds=2,resolution=[400,400]),samples=baseline,visual_review='pending',scope='FX rig and 2-second diagnostic demo only; not final 67.3-second animation or a field/thermal solver. No UI_CHARGE created.')
    report['layer_mode_tests']=layer_tests;report['layer_modes_pass']=modes_ok
    report['ac_pair_opposed']=ac_pair_opposed;report['motion']['resolution']=[360,360];report['motion']['frames_directory']=str(MOTION)
    dump('validation.json',report);dump('asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='FX',path=str(FILE),phase='6 — sixth asset group; FX rig and motion test',status='data_validated' if not errors else 'needs_review',collection='WC_FX',dependencies=[str(TX),str(RX),str(POWER)],anchors=['ANCHOR_FX_TX','ANCHOR_FX_RX','ANCHOR_FX_POWER','ANCHOR_FX_DC_Pos','ANCHOR_FX_DC_Neg'],controls=['powered','phase','receiver_visual_gain','heat_level','show_field','show_ac','show_dc','show_heat'],source_sha256=sha(FILE))]));print('FX_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
