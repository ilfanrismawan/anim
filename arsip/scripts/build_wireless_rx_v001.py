"""Only RX stage. Reuse bpy helpers; link completed phone, pad and TX without editing them."""
import bpy, math, json, hashlib, sys, struct, bmesh, ast
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingRX');OUT.mkdir(parents=True,exist_ok=True)
PRE=OUT/'previews';PRE.mkdir(exist_ok=True)
FILE=OUT/'wireless_charging_rx_v001.blend'
ROOT=Path('D:/Anim/Assets')
PAD=ROOT/'WirelessChargingPad/wireless_charging_pad_v001.blend'
TX=ROOT/'WirelessChargingTX/wireless_charging_tx_v001.blend'
PHONE=ROOT/'01_existing_iphone_prepared.blend'
ORIGINAL=ROOT/'iphone-14-max-blend/source/iPhone 14 Max.blend'
SOURCES=[PAD,TX,PHONE,ORIGINAL]
MODE='previews' if '--previews' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
# Reuse only function definitions from the existing production script.
# Its top-level modeling code is never executed, so no previous asset is rebuilt.
helpers=Path('D:/Anim/arsip/scripts/build_wireless_tx_v001.py')
tree=ast.parse(helpers.read_text(encoding='utf-8'))
names={'coll','move','empty','mat','finish','box','wire','annulus','aim','light'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(helpers),'exec'),globals())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def instance(name,path,collection,studio):
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        if collection not in src.collections:raise RuntimeError('Missing collection '+collection)
        dst.collections=[collection]
    o=empty(name,(0,0,0),studio);o.instance_type='COLLECTION';o.instance_collection=dst.collections[0]
    o.hide_render=True;o.hide_viewport=True;return o
def state(view):
    context=view=='context';s=bpy.context.scene;root=bpy.data.objects['WC_RX_Root']
    root.location=(0,0,.020) if context else (0,0,0);root.rotation_euler=(math.pi,0,0) if context else (0,0,0)
    for name in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX','PREVIEW_LinkedPhone']:
        bpy.data.objects[name].hide_render=not context;bpy.data.objects[name].hide_viewport=not context
    bpy.data.objects['PREVIEW_RX_Floor'].location.z=-.062 if context else -.003
    s.camera=bpy.data.objects['CAM_RX_'+('context' if context else 'top' if view=='top' else 'hero')]
    bpy.context.view_layer.update()
def render(view,res,samples):
    state(view);s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=res;s.cycles.samples=samples
    s.render.filepath=str(PRE/('rx_'+view+'.png'));bpy.ops.render.render(write_still=True);print('RX_PREVIEW',view,flush=True)
def clean():
    state('hero');s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=800;s.cycles.samples=12;s.render.filepath=str(PRE/'rx_hero.png')

if MODE=='build':
    if FILE.exists():raise RuntimeError('Completed/in-progress RX exists; use --previews or --validate instead of regenerating')
    dump('sources_before.json',{str(p):sha(p) for p in SOURCES})
    for p in [PAD,TX]:
        m=json.loads((p.parent/'asset_manifest.json').read_text(encoding='utf-8'))
        if sha(p)!=m['assets'][0]['source_sha256']:raise RuntimeError('Completed source hash differs: '+str(p))
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    asset=coll('WC_RX');wind=coll('WC_RX_Winding',asset);support=coll('WC_RX_Support',asset);flex=coll('WC_RX_Flex',asset);anchors=coll('WC_RX_Anchors',asset);studio=coll('PREVIEW_RX_Studio')
    root=empty('WC_RX_Root',(0,0,0),asset)
    root['asset_id']='RX';root['conceptual_geometry']=True;root['design_turns']=14;root['active_face_axis']='+Z local; context rotates X 180 degrees to face transmitter below'
    root['scope']='Receiver winding, backing, flex and AC terminals only; no rectifier, battery or magnets'
    root['design_only']='No measured Apple internals, electrical specifications or Qi certification implied'
    copper=mat('RX_EnamelCopper',(.55,.17,.052),.86,.30)
    graphite=mat('RX_FerriteBacking',(.018,.025,.035),.05,.68,True)
    amber=mat('RX_AmberPolyimide',(.24,.080,.015),.18,.43)
    gold=mat('RX_GoldContact',(.62,.37,.085),.85,.27)
    trace=mat('RX_FlexTrace',(.37,.18,.035),.75,.38)
    mark=mat('RX_IdentificationInk',(.30,.36,.41),.1,.55)
    annulus('RX_FerriteBacking',.0255,.0048,0,.00055,graphite,support,root)
    points=[];turns=14;n=turns*160
    for i in range(n+1):
        f=i/n;t=turns*math.tau*f;r=.0065+(.0225-.0065)*f
        points.append((r*math.cos(t),r*math.sin(t),.00095))
    coil=wire('RX_ContinuousSpiral',points,.00035,copper,wind,root,True)
    coil['continuous_open_winding']=True;coil['insulation']='Enamel appearance, not strand-level litz';coil['design_turns']=14
    wire('RX_InnerReturn',[(.0065,0,.00095),(.0033,0,.00095),(.0024,0,-.00105),(.0024,-.017,-.00105),(.0024,-.027,-.00105),(-.003,-.030,.0009)],.00035,copper,wind,root)
    wire('RX_OuterReturn',[(.0225,0,.00095),(.025,-.004,.00095),(.024,-.012,.00095),(.016,-.023,.00095),(.003,-.030,.0009)],.00035,copper,wind,root)
    # Flat output tail; AC terminals, not a charger circuit or direct battery connection.
    box('RX_FlexTail',(0,-.037,.00024),(.010,.024,.00028),amber,flex,root,.0005)
    for i,x in enumerate([-.003,.003]):
        box(f'RX_CoilJoin_{i}',(x,-.030,.00052),(.0019,.002,.00022),gold,flex,root,.0001)
        box(f'RX_Trace_{i}',(x,-.0385,.00040),(.00048,.015,.00006),trace,flex,root,.00004)
        box(f'RX_AC_Contact_{i}',(x,-.047,.00046),(.002,.0032,.00018),gold,flex,root,.00012)
    d=bpy.data.curves.new('RX_IdentificationText','FONT');d.body='RX';d.size=.0045;d.extrude=0;d.align_x='CENTER'
    label=bpy.data.objects.new('RX_BackLabel',d);support.objects.link(label);label.parent=root;label.location=(0,.010,-.00029);label.rotation_euler=(math.pi,0,0);d.materials.append(mark)
    for name,loc in [('ANCHOR_RXCenter',(0,0,0)),('ANCHOR_RXActiveFace',(0,0,.0013)),('ANCHOR_RXPhoneSide',(0,0,-.000275)),('ANCHOR_RX_AC_A',(-.003,-.047,.00046)),('ANCHOR_RX_AC_B',(.003,-.047,.00046)),('ANCHOR_RXPowerInput',(0,-.047,.00046))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Conceptual RX coil, ferrite and two-terminal AC output flex. Append WC_RX; receiver rectifier intentionally absent.'
    pad=instance('PREVIEW_LinkedPad',PAD,'WC_Pad',studio);pad.location=(0,0,-.060)
    tx=instance('PREVIEW_LinkedTX',TX,'WC_TX',studio);tx.location=(0,0,-.030)
    phone=instance('PREVIEW_LinkedPhone',PHONE,'iPhone 14 Max',studio)
    bpy.context.view_layer.update()
    # Normalize only the collection instance to a chosen 78mm illustration width.
    body=next(o for o in phone.instance_collection.all_objects if o.name=='Body')
    coords=[body.matrix_world@Vector(c) for c in body.bound_box]
    width=max(v.x for v in coords)-min(v.x for v in coords)
    if width<=0:raise RuntimeError('Invalid source phone bounds')
    scale=.078/width;phone.scale=(scale,)*3;phone.location=(-.075,.025,.064)
    phone['source_width_units']=width;phone['illustration_width_m']=.078;phone['not_dimension_claim']=True
    dump('phone_instance_audit.json',dict(source=str(PHONE),collection=phone.instance_collection.name,body_world_width_source_units=width,instance_uniform_scale=scale,illustration_width_m=.078,normal_reference='Prepared phone manifest: +Z is screen outward; backside faces -Z. Instance retains source orientation.',caveat='Dimensions are illustration normalization, not validation of SKU or source geometry accuracy.'))
    floor=mat('PREVIEW_RX_Backdrop',(.025,.037,.050),.05,.54)
    box('PREVIEW_RX_Floor',(0,0,-.003),(3,3,.001),floor,studio,None,.00001)
    world=bpy.data.worlds.new('PREVIEW_RX_World');s.world=world;world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.16,.20,.26,1);bg.inputs['Strength'].default_value=.3
    light('PREVIEW_RX_Key',(-.08,-.08,.15),.32,.12,(.82,.92,1),studio)
    light('PREVIEW_RX_Rim',(.10,.05,.12),.40,.10,(1,.77,.52),studio)
    light('PREVIEW_RX_Fill',(-.08,.09,.09),.24,.10,(.58,.77,1),studio)
    for name,loc,target,scale in [('hero',(.08,-.12,.13),(0,-.009,0),.098),('top',(0,-.011,.2),(0,-.011,0),.095),('context',(.28,-.38,.26),(.005,.020,-.004),.32)]:
        d=bpy.data.cameras.new('CAM_RX_'+name);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=10
        o=bpy.data.objects.new('CAM_RX_'+name,d);studio.objects.link(o);o.location=loc;aim(o,target)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_percentage=100
    try:s.view_settings.view_transform='AgX'
    except TypeError:pass
    s.render.fps=30;s.frame_start=s.frame_end=1;clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))
    render('blocking',450,8)
    # Low-cost context check before final three previews.
    render('context',450,8);clean()
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='previews':
        # Presentation refinements only: old geometry/materials remain linked and unchanged.
        bpy.data.objects['PREVIEW_RX_Floor'].dimensions.x=3;bpy.data.objects['PREVIEW_RX_Floor'].dimensions.y=3
        for name in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX']:
            bpy.data.objects[name].location.x=0;bpy.data.objects[name].location.y=0
        for v in ['hero','top','context']:render(v,800,12)
        clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['previews','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False);bpy.context.view_layer.update()
    asset=bpy.data.collections['WC_RX'];objects=list(asset.all_objects);meshes=[o for o in objects if o.type=='MESH'];curves=[o for o in objects if o.type=='CURVE'];errors=[]
    nonmanifold=[];degenerate=[]
    for o in meshes:
        bm=bmesh.new();bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges):nonmanifold.append(o.name)
        if any(f.calc_area()<1e-14 for f in bm.faces):degenerate.append(o.name)
        bm.free()
    # Validate surface intersections and clearances on evaluated geometry.
    dg=bpy.context.evaluated_depsgraph_get();back=BVHTree.FromObject(bpy.data.objects['RX_FerriteBacking'],dg);intersections={}
    for name in ['RX_ContinuousSpiral','RX_InnerReturn','RX_OuterReturn']:
        ev=bpy.data.objects[name].evaluated_get(dg);m=ev.to_mesh();tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons]);intersections[name]=len(back.overlap(tree));ev.to_mesh_clear()
    framing={};context_sources={}
    for view in ['hero','top','context']:
        state(view);dg=bpy.context.evaluated_depsgraph_get();cam=bpy.context.scene.camera;issues=[]
        for o in meshes+curves+[bpy.data.objects['RX_BackLabel']]:
            ev=o.evaluated_get(dg);m=ev.to_mesh();projected=[world_to_camera_view(bpy.context.scene,cam,ev.matrix_world@v.co) for v in m.vertices]
            if any(v.z<=0 or not .025<=v.x<=.975 or not .025<=v.y<=.975 for v in projected):issues.append(o.name)
            ev.to_mesh_clear()
        framing[view]=issues
        if view=='context':
            for inst_name in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX','PREVIEW_LinkedPhone']:
                inst=bpy.data.objects[inst_name];bad=[]
                for o in inst.instance_collection.all_objects:
                    if o.type not in ['MESH','CURVE','FONT']:continue
                    ev=o.evaluated_get(dg);m=ev.to_mesh();pts=[world_to_camera_view(bpy.context.scene,cam,inst.matrix_world@ev.matrix_world@v.co) for v in m.vertices]
                    if any(v.z<=0 or not .015<=v.x<=.985 or not .015<=v.y<=.985 for v in pts):bad.append(o.name)
                    ev.to_mesh_clear()
                context_sources[inst_name]=bad
    # Active face must face the source TX in the context presentation.
    rn=bpy.data.objects['WC_RX_Root'].matrix_world.to_3x3()@Vector((0,0,1))
    txi=bpy.data.objects['PREVIEW_LinkedTX'];toward=txi.location-bpy.data.objects['WC_RX_Root'].location
    face_toward_tx=rn.dot(toward)>0
    clean()
    before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES}
    deps=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).is_file()) for l in bpy.data.libraries]
    links={n:bpy.data.objects[n].instance_collection.library is not None for n in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX','PREVIEW_LinkedPhone']}
    hierarchy=all(o.name=='WC_RX_Root' or o.parent is not None for o in objects)
    pitch=(.0225-.0065)/14;gap=pitch-.0007
    previews=[]
    for v in ['hero','top','context']:
        p=PRE/f'rx_{v}.png';data=p.read_bytes() if p.is_file() else b''
        previews.append(dict(path=str(p),dimensions=struct.unpack('>II',data[16:24]) if data[:8]==b'\x89PNG\r\n\x1a\n' else None,bytes=len(data)))
    if nonmanifold or degenerate:errors.append('Base mesh topology')
    if any(intersections.values()):errors.append('Wire/backing intersections')
    if any(framing.values()) or any(context_sources.values()):errors.append('Preview framing')
    if before!=after:errors.append('Source file changed')
    if not all(links.values()) or not all(x['exists'] for x in deps):errors.append('Missing library reuse')
    if not hierarchy or any(o.library is not None for o in objects):errors.append('RX ownership/hierarchy')
    if not face_toward_tx:errors.append('RX active face orientation')
    if gap<=0:errors.append('Spiral clearance')
    if any(o.animation_data for o in objects):errors.append('Unexpected animation')
    if any(p['dimensions']!=(800,800) for p in previews):errors.append('Final previews absent')
    report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objects),mesh_objects=len(meshes),curve_objects=len(curves),base_mesh_vertices=sum(len(o.data.vertices) for o in meshes),base_mesh_polygons=sum(len(o.data.polygons) for o in meshes),nonmanifold_base_meshes=nonmanifold,degenerate_faces=degenerate,wire_backing_intersections=intersections,all_objects_parented=hierarchy,anchors={o.name:list(o.location) for o in objects if o.name.startswith('ANCHOR_')},design_only=dict(turns=14,coil_centerline_radius_m=[.0065,.0225],wire_diameter_m=.0007,radial_pitch_m=pitch,nominal_radial_gap_m=gap),framing=framing,source_context_framing=context_sources,active_face_points_to_tx=face_toward_tx,linked_previous_assets=links,libraries=deps,source_hashes_before=before,source_hashes_after=after,sources_unchanged=before==after,previews=previews,visual_review='pending',integration_status='Exploded illustration only; source phone and pad remain closed exterior geometry. No internal-fit, device-specific CAD or electrical simulation claim.',not_created=['receiver rectifier/power module','magnets','field effects','animation'])
    dump('validation.json',report)
    dump('asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='RX',path=str(FILE),phase='6 — third new asset only',status='data_validated' if not errors else 'needs_review',collection='WC_RX',dependencies=[str(p) for p in [PAD,TX,PHONE]],anchors=list(report['anchors']),source_sha256=sha(FILE))]))
    print('RX_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
