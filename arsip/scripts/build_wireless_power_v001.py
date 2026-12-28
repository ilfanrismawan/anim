"""POWER stage only: reusable 3D functional diagram, existing RX and battery linked."""
import bpy, math, json, hashlib, sys, ast, bmesh, struct
from pathlib import Path
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingPower');OUT.mkdir(parents=True,exist_ok=True)
PRE=OUT/'previews';PRE.mkdir(exist_ok=True)
FILE=OUT/'wireless_charging_power_v001.blend'
AS=Path('D:/Anim/Assets');RX=AS/'WirelessChargingRX/wireless_charging_rx_v001.blend';BAT=AS/'iphone14-battery/iphone14-battery.blend'
SOURCES=[RX,BAT,AS/'WirelessChargingTX/wireless_charging_tx_v001.blend',AS/'WirelessChargingPad/wireless_charging_pad_v001.blend',AS/'01_existing_iphone_prepared.blend']
MODE='previews' if '--previews' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
helpers=Path('D:/Anim/arsip/scripts/build_wireless_tx_v001.py');tree=ast.parse(helpers.read_text(encoding='utf-8'))
names={'coll','move','empty','mat','finish','box','wire','aim','light'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(helpers),'exec'),globals())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,x):(OUT/name).write_text(json.dumps(x,indent=2),encoding='utf-8')
def text(name,body,loc,size,material,c,parent=None):
    d=bpy.data.curves.new(name+'_Font','FONT');d.body=body;d.align_x='CENTER';d.size=size;d.extrude=0
    o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=loc;o.parent=parent;d.materials.append(material);return o
def inst(name,p,collection,c):
    with bpy.data.libraries.load(str(p),link=True) as (src,dst):
        if collection not in src.collections:raise RuntimeError('Source collection missing: '+collection)
        dst.collections=[collection]
    o=empty(name,(0,0,0),c);o.instance_type='COLLECTION';o.instance_collection=dst.collections[0];o.hide_render=o.hide_viewport=True;return o
def state(view):
    context=view=='context'
    for n in ['PREVIEW_LinkedRX','PREVIEW_LinkedBattery']:
        bpy.data.objects[n].hide_render=not context;bpy.data.objects[n].hide_viewport=not context
    for o in bpy.data.collections['PREVIEW_POWER_FlowLabels'].objects:o.hide_render=not context;o.hide_viewport=not context
    bpy.context.scene.camera=bpy.data.objects['CAM_POWER_'+('context' if context else 'top' if view=='top' else 'hero')]
    bpy.context.view_layer.update()
def render(view,res,samples):
    state(view);s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=res;s.cycles.samples=samples
    s.render.filepath=str(PRE/f'power_{view}.png');bpy.ops.render.render(write_still=True);print('POWER_PREVIEW',view,flush=True)
def clean():
    state('hero');s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=900;s.cycles.samples=12;s.render.filepath=str(PRE/'power_hero.png')

if MODE=='build':
    if FILE.exists():raise RuntimeError('Existing POWER detected; do not regenerate')
    dump('sources_before.json',{str(p):sha(p) for p in SOURCES})
    m=json.loads((RX.parent/'asset_manifest.json').read_text())
    if sha(RX)!=m['assets'][0]['source_sha256']:raise RuntimeError('RX source hash differs from approved manifest')
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    asset=coll('WC_POWER');base=coll('WC_POWER_Base',asset);blocks=coll('WC_POWER_FunctionBlocks',asset);signal=coll('WC_POWER_StaticDiagram',asset);anchors=coll('WC_POWER_Anchors',asset)
    studio=coll('PREVIEW_POWER_Studio');labels=coll('PREVIEW_POWER_FlowLabels',studio)
    root=empty('WC_POWER_Root',(0,0,0),asset)
    root['asset_id']='POWER';root['scope']='Conceptual rectifier, smoothing filter and charging control function diagram only'
    root['not_apple_cad']=True;root['not_a_pcb_schematic']=True;root['waveforms']='Normalized static teaching glyphs; no time/voltage/current measurements or simulation'
    board=mat('POWER_DeepTealBase',(.012,.075,.069),.23,.40)
    metal=mat('POWER_SatinFrame',(.30,.37,.40),.88,.29)
    graphite=mat('POWER_FunctionBlock',(.018,.027,.035),.12,.40)
    gold=mat('POWER_Terminals',(.62,.37,.09),.87,.27)
    ink=mat('POWER_LightLettering',(.65,.78,.81),.05,.50)
    ac=mat('POWER_AC_Copper',(.57,.20,.065),.80,.30)
    mint=mat('POWER_DC_Mint',(.075,.47,.34),.25,.35)
    grey=mat('POWER_AxisGrey',(.08,.13,.16),.1,.6)
    box('POWER_Frame',(0,0,.0001),(.116,.048,.0012),metal,base,root,.0015)
    box('POWER_DiagramBase',(0,0,.0009),(.112,.044,.001),board,base,root,.001)
    text('POWER_Title','POWER / ILUSTRASI KONSEP',(0,.0173,.00145),.0027,ink,signal,root)
    titles=['PENYEARAH','FILTER','PENGATUR'];subs=['DC berdenyut','ripple berkurang','daya pengisian']
    xs=[-.032,0,.032]
    for i,(x,title,sub) in enumerate(zip(xs,titles,subs)):
        group=empty('POWER_'+['RectifierRoot','FilterRoot','ChargeRoot'][i],(0,0,0),blocks,root)
        box(f'POWER_FunctionBlock_{i}',(x,0,.003),(.026,.025,.0032),graphite,blocks,group,.0009)
        text(f'POWER_Label_{i}',title,(x,.0074,.00466),.0022,ink,signal,group)
        text(f'POWER_Subtitle_{i}',sub,(x,-.0092,.00466),.00175,ink,signal,group)
        # Axis baseline, then abstract rectified / smoothed / controlled signal.
        wire(f'POWER_Baseline_{i}',[(x-.010,-.003,.00468),(x+.010,-.003,.00468)],.00006,grey,signal,group,True)
        points=[]
        for j in range(161):
            f=j/160
            amplitude=abs(math.sin(f*math.tau*2)) if i==0 else .70+.065*math.cos(f*math.tau*4) if i==1 else .67
            points.append((x-.010+.020*f,-.003+.007*amplitude,.00483))
        o=wire(f'POWER_NormalizedGlyph_{i}',points,.00014,ac if i==0 else mint,signal,group,True)
        o['meaning']=['rectified unipolar, conceptual','reduced ripple, conceptual','controlled charging output, conceptual'][i]
        o['not_measured']=True
    for side,x in [('AC',-.053),('BAT',.053)]:
        for j,y in enumerate([-.004,.004]):box(f'POWER_{side}_Terminal_{j}',(x,y,.00165),(.0042,.003,.0004),gold,base,root,.0002)
    text('POWER_InputLabel','AC ~',(-.050,-.015,.00146),.0024,ink,signal,root)
    text('POWER_OutputLabel','BAT +/-',(.047,-.015,.00146),.0022,ink,signal,root)
    # These paired routes depict function flow, not a validated circuit netlist.
    for i,y in enumerate([-.004,.004]):
        for j,(a,b) in enumerate([(-.051,-.045),(-.019,-.013),(.013,.019),(.045,.051)]):
            wire(f'POWER_FunctionRoute_{i}_{j}',[(a,y,.00165),(b,y,.00165)],.00024,gold,signal,root,True)
    for name,loc in [('ANCHOR_POWER_AC_A',(-.053,-.004,.00165)),('ANCHOR_POWER_AC_B',(-.053,.004,.00165)),('ANCHOR_POWER_Rectified',( -.019,0,.00165)),('ANCHOR_POWER_Filtered',(.013,0,.00165)),('ANCHOR_POWER_BAT_Pos',(.053,.004,.00165)),('ANCHOR_POWER_BAT_Neg',(.053,-.004,.00165)),('ANCHOR_POWER_Center',(0,0,0))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Reusable 3D function diagram: rectifier > smoothing filter > charging control. Not a device PCB, not an electrical simulation.'
    rx=inst('PREVIEW_LinkedRX',RX,'WC_RX',studio);rx.location=(-.113,.010,.002)
    bat=inst('PREVIEW_LinkedBattery',BAT,'BATTERY | editable components',studio)
    if any(o.name in ['Studio surface','Cube'] or o.type in ['LIGHT','CAMERA'] for o in bat.instance_collection.all_objects):raise RuntimeError('Battery component collection includes unrelated studio objects')
    bpy.context.view_layer.update()
    pouch=next(o for o in bat.instance_collection.all_objects if o.name=='01 | lithium-ion pouch')
    pts=[pouch.matrix_world@Vector(c) for c in pouch.bound_box];mn=Vector(tuple(min(v[i] for v in pts) for i in range(3)));mx=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
    scale=.043/(mx.x-mn.x);bat.scale=(scale,)*3;center=(mn+mx)/2;bat.location=Vector((.119,.002,.006))-center*scale
    dump('battery_instance_audit.json',dict(source=str(BAT),collection=bat.instance_collection.name,source_center=list(center),source_width=mx.x-mn.x,instance_scale=scale,illustration_width_m=.043,source_objects=[o.name for o in bat.instance_collection.all_objects],caveat='Illustrative scale only; no battery internals or polarity/connector assignment inferred from exterior labels.'))
    # Context arrows express functional handoff only; no wire is attached to an unknown battery pin.
    for name,x,bodytext in [('RXCaption',-.113,'RX / AC'),('POWERCaption',0,'POWER'),('BatteryCaption',.119,'BATERAI')]:text('PREVIEW_'+name,bodytext,(x,.064,.002),.005,ink,labels)
    for n,x in enumerate([-.075,.078]):text(f'PREVIEW_FlowArrow_{n}','>',(x,0,.005),.010,ink,labels)
    text('PREVIEW_ContextNote','ALUR FUNGSI / SKALA DISEDERHANAKAN',(0,-.071,.001),.0035,ink,labels)
    floor=mat('PREVIEW_POWER_Floor',(.025,.037,.05),.06,.54);box('PREVIEW_POWER_Floor',(0,0,-.003),(3,3,.001),floor,studio,None,.00001)
    world=bpy.data.worlds.new('PREVIEW_POWER_World');world.use_nodes=True;s.world=world
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.16,.20,.26,1);bg.inputs['Strength'].default_value=.3
    light('PREVIEW_POWER_Key',(-.12,-.10,.20),.70,.17,(.82,.92,1),studio)
    light('PREVIEW_POWER_Rim',(.15,.09,.15),.65,.13,(1,.82,.60),studio)
    light('PREVIEW_POWER_Fill',(-.12,.12,.14),.48,.14,(.60,.78,1),studio)
    for name,loc,target,ortho in [('hero',(.075,-.13,.24),(0,0,.002),.155),('top',(0,0,.26),(0,0,0),.150),('context',(.10,-.20,.42),(0,-.002,0),.350)]:
        d=bpy.data.cameras.new('CAM_POWER_'+name);d.type='ORTHO';d.ortho_scale=ortho;d.clip_start=.001;d.clip_end=10
        o=bpy.data.objects.new('CAM_POWER_'+name,d);studio.objects.link(o);o.location=loc;aim(o,target)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_percentage=100
    try:s.view_settings.view_transform='AgX'
    except TypeError:pass
    s.render.fps=30;s.frame_start=s.frame_end=1;clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))
    render('blocking',500,8);render('context',500,8)
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='previews':
        for view in ['hero','top','context']:render(view,900,12)
        clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['previews','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False);bpy.context.view_layer.update()
    asset=bpy.data.collections['WC_POWER'];objs=list(asset.all_objects);meshes=[o for o in objs if o.type=='MESH'];errors=[];nonmanifold=[];degenerate=[]
    for o in meshes:
        bm=bmesh.new();bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges):nonmanifold.append(o.name)
        if any(f.calc_area()<1e-14 for f in bm.faces):degenerate.append(o.name)
        bm.free()
    framing={};sourceframing={}
    for view in ['hero','top','context']:
        state(view);dg=bpy.context.evaluated_depsgraph_get();cam=bpy.context.scene.camera;bad=[]
        for o in objs:
            if o.type not in ['MESH','CURVE','FONT']:continue
            ev=o.evaluated_get(dg);me=ev.to_mesh();ps=[world_to_camera_view(bpy.context.scene,cam,ev.matrix_world@v.co) for v in me.vertices]
            if any(v.z<=0 or not .025<=v.x<=.975 or not .025<=v.y<=.975 for v in ps):bad.append(o.name)
            ev.to_mesh_clear()
        framing[view]=bad
        if view=='context':
            for name in ['PREVIEW_LinkedRX','PREVIEW_LinkedBattery']:
                insto=bpy.data.objects[name];bad=[]
                for o in insto.instance_collection.all_objects:
                    if o.type not in ['MESH','CURVE','FONT']:continue
                    ev=o.evaluated_get(dg);me=ev.to_mesh();ps=[world_to_camera_view(bpy.context.scene,cam,insto.matrix_world@ev.matrix_world@v.co) for v in me.vertices]
                    if any(v.z<=0 or not .015<=v.x<=.985 or not .015<=v.y<=.985 for v in ps):bad.append(o.name)
                    ev.to_mesh_clear()
                sourceframing[name]=bad
    clean();before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES}
    links={n:bpy.data.objects[n].instance_collection.library is not None for n in ['PREVIEW_LinkedRX','PREVIEW_LinkedBattery']}
    deps=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).is_file()) for l in bpy.data.libraries]
    hierarchy=all(o.name=='WC_POWER_Root' or o.parent is not None for o in objs)
    preview=[]
    for view in ['hero','top','context']:
        p=PRE/f'power_{view}.png';d=p.read_bytes() if p.exists() else b''
        preview.append(dict(path=str(p),dimensions=struct.unpack('>II',d[16:24]) if d[:8]==b'\x89PNG\r\n\x1a\n' else None,bytes=len(d)))
    if nonmanifold or degenerate:errors.append('Mesh topology')
    if any(framing.values()) or any(sourceframing.values()):errors.append('Framing')
    if before!=after:errors.append('Source hash changed')
    if not hierarchy or any(o.library for o in objs):errors.append('POWER ownership/hierarchy')
    if not all(links.values()) or not all(d['exists'] for d in deps):errors.append('Library dependencies')
    if any(p['dimensions']!=(900,900) for p in preview):errors.append('Final PNGs')
    if any(o.animation_data for o in objs):errors.append('Unexpected animation')
    report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objs),mesh_objects=len(meshes),curve_objects=sum(o.type=='CURVE' for o in objs),font_objects=sum(o.type=='FONT' for o in objs),base_mesh_vertices=sum(len(o.data.vertices) for o in meshes),base_mesh_polygons=sum(len(o.data.polygons) for o in meshes),nonmanifold_base_meshes=nonmanifold,degenerate_faces=degenerate,all_objects_parented=hierarchy,anchors={o.name:list(o.location) for o in objs if o.name.startswith('ANCHOR_')},framing=framing,source_context_framing=sourceframing,source_hashes_before=before,source_hashes_after=after,sources_unchanged=before==after,linked_previous_assets=links,libraries=deps,previews=preview,visual_review='pending',scientific_scope='Static function diagram: rectifier > smoothing > charging control. Not a circuit netlist, measured waveforms, individual Apple chips, hardware simulation or physical fit.',not_created=['magnets','dynamic field effects','animation'])
    dump('validation.json',report);dump('asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='POWER',path=str(FILE),phase='6 — fourth new asset only',status='data_validated' if not errors else 'needs_review',collection='WC_POWER',dependencies=[str(RX),str(BAT)],anchors=list(report['anchors']),source_sha256=sha(FILE))]))
    print('POWER_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
