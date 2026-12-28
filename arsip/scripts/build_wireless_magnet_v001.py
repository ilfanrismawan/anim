"""MAGNET asset only; link completed PAD/TX for an exploded static preview."""
import bpy, math, json, hashlib, sys, ast, bmesh, struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingMagnet');OUT.mkdir(parents=True,exist_ok=True)
PRE=OUT/'previews';PRE.mkdir(exist_ok=True);FILE=OUT/'wireless_charging_magnet_v001.blend'
AS=Path('D:/Anim/Assets');PAD=AS/'WirelessChargingPad/wireless_charging_pad_v001.blend';TX=AS/'WirelessChargingTX/wireless_charging_tx_v001.blend'
SOURCES=[PAD,TX,AS/'WirelessChargingRX/wireless_charging_rx_v001.blend',AS/'WirelessChargingPower/wireless_charging_power_v001.blend',AS/'01_existing_iphone_prepared.blend',AS/'iphone14-battery/iphone14-battery.blend']
MODE='previews' if '--previews' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
helpers=Path('D:/Anim/arsip/scripts/build_wireless_tx_v001.py');tree=ast.parse(helpers.read_text(encoding='utf-8'))
names={'coll','move','empty','mat','finish','box','annulus','aim','light'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(helpers),'exec'),globals())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x):(OUT/n).write_text(json.dumps(x,indent=2),encoding='utf-8')
def wedge(name,a,b,c,root,material):
    verts=[];n=24
    for z,r in [(.00035,.0327),(.00035,.0385),(.00175,.0327),(.00175,.0385)]:
        verts.extend([(r*math.cos(a+(b-a)*j/n),r*math.sin(a+(b-a)*j/n),z) for j in range(n+1)])
    k=n+1;faces=[]
    for j in range(n):
        t=j+1
        faces += [(k+j,k+t,3*k+t,3*k+j),(t,j,2*k+j,2*k+t),(2*k+j,2*k+t,3*k+t,3*k+j),(j,t,k+t,k+j)]
    faces += [(0,k,3*k,2*k),(n,2*k+n,3*k+n,k+n)]
    me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);c.objects.link(o);o.parent=root;me.materials.append(material)
    for j,p in enumerate(me.polygons):p.use_smooth=j<n*4 and j%4 in [0,1]
    bev=o.modifiers.new('Segment edge radius','BEVEL');bev.width=.00020;bev.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def link(name,path,collection,c):
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        if collection not in src.collections:raise RuntimeError(collection+' missing')
        dst.collections=[collection]
    o=empty(name,(0,0,0),c);o.instance_type='COLLECTION';o.instance_collection=dst.collections[0];o.hide_render=o.hide_viewport=True;return o
def state(view):
    context=view=='context';bpy.data.objects['WC_MAGNET_Root'].location=(0,0,.024) if context else (0,0,0)
    for n in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX']:bpy.data.objects[n].hide_render=not context;bpy.data.objects[n].hide_viewport=not context
    bpy.data.objects['PREVIEW_MAGNET_Floor'].location.z=-.034 if context else -.002
    bpy.context.scene.camera=bpy.data.objects['CAM_MAGNET_'+('context' if context else 'top' if view=='top' else 'hero')];bpy.context.view_layer.update()
def render(view,res,samples):
    state(view);s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=res;s.cycles.samples=samples;s.render.filepath=str(PRE/f'magnet_{view}.png')
    bpy.ops.render.render(write_still=True);print('MAGNET_PREVIEW',view,flush=True)
def clean():
    state('hero');s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=800;s.cycles.samples=12;s.render.filepath=str(PRE/'magnet_hero.png')

if MODE=='build':
    if FILE.exists():raise RuntimeError('MAGNET already exists; do not rebuild. Use --previews/--validate.')
    dump('sources_before.json',{str(p):sha(p) for p in SOURCES})
    for p in [PAD,TX]:
        m=json.loads((p.parent/'asset_manifest.json').read_text())
        if sha(p)!=m['assets'][0]['source_sha256']:raise RuntimeError('Source differs from approved manifest')
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    asset=coll('WC_MAGNET');segments=coll('WC_MAGNET_Segments',asset);support=coll('WC_MAGNET_Carrier',asset);anchors=coll('WC_MAGNET_Anchors',asset);studio=coll('PREVIEW_MAGNET_Studio')
    root=empty('WC_MAGNET_Root',(0,0,0),asset)
    root['asset_id']='MAGNET';root['scope']='Conceptual alignment ring only; no coil or power source'
    root['design_segments']=16;root['not_apple_cad']=True;root['not_polarity_map']=True;root['not_force_simulation']=True
    root['local_normal']='+Z';root['design_only']='All sizes, segmentation, material appearance and carrier are illustrative choices, not measured product internals.'
    steel=mat('MAGNET_SatinMetal',(.32,.39,.46),.92,.28,True)
    carrier=mat('MAGNET_CarrierGraphite',(.016,.024,.032),.08,.62,True)
    annulus('MAGNET_ConceptCarrier',.0391,.0321,0,.0006,carrier,support,root)
    for i in range(16):
        a=math.tau*i/16+math.radians(1);b=math.tau*(i+1)/16-math.radians(1)
        o=wedge(f'MAGNET_Segment_{i:02d}',a,b,segments,root,steel);o['index']=i;o['pole_assignment']='not specified; no NS coloring'
    for name,loc in [('ANCHOR_MAGNET_Center',(0,0,0)),('ANCHOR_MAGNET_Front',(0,0,.00175)),('ANCHOR_MAGNET_Back',(0,0,-.0003)),('ANCHOR_MAGNET_AxisX',(.0391,0,0)),('ANCHOR_MAGNET_AxisY',(0,.0391,0))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Generic segmented alignment ring with carrier, separate from transmitter coil. No Apple geometry, polarity or force claims.'
    pad=link('PREVIEW_LinkedPad',PAD,'WC_Pad',studio);pad.location=(0,0,-.032)
    tx=link('PREVIEW_LinkedTX',TX,'WC_TX',studio);tx.location=(0,0,0)
    floor=mat('PREVIEW_MAGNET_Floor',(.025,.037,.05),.05,.54);box('PREVIEW_MAGNET_Floor',(0,0,-.002),(3,3,.001),floor,studio,None,.00001)
    world=bpy.data.worlds.new('PREVIEW_MAGNET_World');world.use_nodes=True;s.world=world
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.16,.20,.26,1);bg.inputs['Strength'].default_value=.3
    light('PREVIEW_MAGNET_Key',(-.09,-.10,.17),.42,.14,(.82,.92,1),studio)
    light('PREVIEW_MAGNET_Rim',(.13,.06,.15),.52,.13,(1,.82,.62),studio)
    light('PREVIEW_MAGNET_Fill',(-.10,.12,.11),.30,.12,(.57,.76,1),studio)
    for name,loc,target,ortho in [('hero',(.09,-.12,.16),(0,0,0),.112),('top',(0,0,.22),(0,0,0),.101),('context',(.23,-.29,.25),(.035,.030,-.004),.26)]:
        d=bpy.data.cameras.new('CAM_MAGNET_'+name);d.type='ORTHO';d.ortho_scale=ortho;d.clip_start=.001;d.clip_end=10
        o=bpy.data.objects.new('CAM_MAGNET_'+name,d);studio.objects.link(o);o.location=loc;aim(o,target)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_percentage=100
    try:s.view_settings.view_transform='AgX'
    except TypeError:pass
    s.render.fps=30;s.frame_start=s.frame_end=1;clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE));render('blocking',450,8);render('context',450,8)
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='previews':
        for view in ['hero','top','context']:render(view,800,12)
        clean();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['previews','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False);bpy.context.view_layer.update()
    asset=bpy.data.collections['WC_MAGNET'];objs=list(asset.all_objects);meshes=[o for o in objs if o.type=='MESH'];errors=[];nonmanifold=[];degenerate=[]
    for o in meshes:
        bm=bmesh.new();bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges):nonmanifold.append(o.name)
        if any(f.calc_area()<1e-14 for f in bm.faces):degenerate.append(o.name)
        bm.free()
    dg=bpy.context.evaluated_depsgraph_get();seg=[o for o in meshes if o.name.startswith('MAGNET_Segment_')];trees={o.name:BVHTree.FromObject(o,dg) for o in seg};overlap=[]
    for i,a in enumerate(seg):
        for b in seg[i+1:]:
            n=len(trees[a.name].overlap(trees[b.name]))
            if n:overlap.append(dict(a=a.name,b=b.name,surface_pairs=n))
    framing={};sourceframing={}
    for view in ['hero','top','context']:
        state(view);dg=bpy.context.evaluated_depsgraph_get();cam=bpy.context.scene.camera;bad=[]
        for o in meshes:
            ev=o.evaluated_get(dg);me=ev.to_mesh();ps=[world_to_camera_view(bpy.context.scene,cam,ev.matrix_world@v.co) for v in me.vertices]
            if any(v.z<=0 or not .025<=v.x<=.975 or not .025<=v.y<=.975 for v in ps):bad.append(o.name)
            ev.to_mesh_clear()
        framing[view]=bad
        if view=='context':
            for name in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX']:
                insto=bpy.data.objects[name];bad=[]
                for o in insto.instance_collection.all_objects:
                    if o.type not in ['MESH','CURVE','FONT']:continue
                    ev=o.evaluated_get(dg);me=ev.to_mesh();ps=[world_to_camera_view(bpy.context.scene,cam,insto.matrix_world@ev.matrix_world@v.co) for v in me.vertices]
                    if any(v.z<=0 or not .015<=v.x<=.985 or not .015<=v.y<=.985 for v in ps):bad.append(o.name)
                    ev.to_mesh_clear()
                sourceframing[name]=bad
    centers_xy={n:list(bpy.data.objects[n].location[:2]) for n in ['WC_MAGNET_Root','PREVIEW_LinkedTX','PREVIEW_LinkedPad']};coaxial=all(abs(x)<1e-7 for c in centers_xy.values() for x in c);clean()
    before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES}
    links={n:bpy.data.objects[n].instance_collection.library is not None for n in ['PREVIEW_LinkedPad','PREVIEW_LinkedTX']};deps=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).is_file()) for l in bpy.data.libraries]
    hierarchy=all(o.name=='WC_MAGNET_Root' or o.parent is not None for o in objs);preview=[]
    for view in ['hero','top','context']:
        p=PRE/f'magnet_{view}.png';d=p.read_bytes() if p.exists() else b'';preview.append(dict(path=str(p),dimensions=struct.unpack('>II',d[16:24]) if d[:8]==b'\x89PNG\r\n\x1a\n' else None,bytes=len(d)))
    if nonmanifold or degenerate or overlap:errors.append('Mesh topology or segment surface overlap')
    if any(framing.values()) or any(sourceframing.values()):errors.append('Framing')
    if before!=after:errors.append('Source changed')
    if not hierarchy or any(o.library for o in objs):errors.append('MAGNET hierarchy/ownership')
    if not all(links.values()) or not all(d['exists'] for d in deps):errors.append('Libraries')
    if not coaxial:errors.append('Context axes')
    if any(p['dimensions']!=(800,800) for p in preview):errors.append('Preview PNGs')
    if any(o.animation_data for o in objs):errors.append('Unexpected animation')
    report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objs),mesh_objects=len(meshes),base_mesh_vertices=sum(len(o.data.vertices) for o in meshes),base_mesh_polygons=sum(len(o.data.polygons) for o in meshes),nonmanifold_base_meshes=nonmanifold,degenerate_faces=degenerate,segment_count=len(seg),segment_surface_overlap=overlap,all_objects_parented=hierarchy,anchors={o.name:list(o.location) for o in objs if o.name.startswith('ANCHOR_')},framing=framing,source_context_framing=sourceframing,coaxial_xy=coaxial,source_hashes_before=before,source_hashes_after=after,sources_unchanged=before==after,linked_previous_assets=links,libraries=deps,previews=preview,visual_review='pending',design_only=dict(segment_count=16,segment_inner_radius_m=.0327,segment_outer_radius_m=.0385,segment_height_m=.0014,angular_gap_degrees=2),integration_status='Exploded illustration only; not validated inside solid pad housing. No measured Apple geometry, pole assignment, force or electrical simulation.',not_created=['dynamic field effects','UI_CHARGE','animation'])
    dump('validation.json',report);dump('asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='MAGNET',path=str(FILE),phase='6 — fifth new asset only',status='data_validated' if not errors else 'needs_review',collection='WC_MAGNET',dependencies=[str(PAD),str(TX)],anchors=list(report['anchors']),source_sha256=sha(FILE))]));print('MAGNET_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
