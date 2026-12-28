"""TX asset only. Link existing pad for a non-destructive exploded context preview."""
import bpy, math, json, hashlib, sys, struct, bmesh
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingTX'); OUT.mkdir(parents=True,exist_ok=True)
PRE=OUT/'previews'; PRE.mkdir(exist_ok=True)
FILE=OUT/'wireless_charging_tx_v001.blend'
PAD=Path('D:/Anim/Assets/WirelessChargingPad/wireless_charging_pad_v001.blend')
SOURCES=[PAD,Path('D:/Anim/Assets/01_existing_iphone_prepared.blend'),Path('D:/Anim/Assets/iphone-14-max-blend/source/iPhone 14 Max.blend')]
MODE='previews' if '--previews' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def coll(name,parent=None):
    c=bpy.data.collections.new(name);(parent.children if parent else bpy.context.scene.collection.children).link(c);return c
def move(o,c):
    for x in list(o.users_collection):x.objects.unlink(o)
    c.objects.link(o)
def empty(name,loc,c,parent=None):
    o=bpy.data.objects.new(name,None);c.objects.link(o);o.location=loc;o.parent=parent;o.empty_display_size=.004;return o
def mat(name,color,metal=0,rough=.4,micro=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if micro:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=22000
        tex=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(tex.outputs['Object'],n.inputs['Vector'])
        b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.15;b.inputs['Distance'].default_value=.000012
        m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
    return m
def finish(o,name,m,c,root,bevel=0):
    o.name=name;move(o,c);o.parent=root
    if m:o.data.materials.append(m)
    if o.type=='MESH':
        for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
        if bevel:
            b=o.modifiers.new('Manufactured edge radius','BEVEL');b.width=bevel;b.segments=3
            b=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');b.keep_sharp=True
    return o
def box(name,loc,size,m,c,root,bevel=.00015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,m,c,root,bevel)
def wire(name,pts,radius,m,c,root,poly=False):
    d=bpy.data.curves.new(name+'_Path','CURVE');d.dimensions='3D';d.resolution_u=12;d.bevel_depth=radius;d.bevel_resolution=3;d.use_fill_caps=True
    sp=d.splines.new('POLY' if poly else 'BEZIER')
    if poly:
        sp.points.add(len(pts)-1)
        for p,co in zip(sp.points,pts):p.co=(*co,1)
    else:
        sp.bezier_points.add(len(pts)-1)
        for p,co in zip(sp.bezier_points,pts):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,d);c.objects.link(o);o.parent=root;d.materials.append(m);return o
def annulus(name,ro,ri,z,h,m,c,root):
    verts=[];n=128
    for zz,r in [(z-h/2,ro),(z+h/2,ro),(z-h/2,ri),(z+h/2,ri)]:
        verts.extend([(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),zz) for i in range(n)])
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces += [(i,j,n+j,n+i),(2*n+j,2*n+i,3*n+i,3*n+j),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)]
    mesh=bpy.data.meshes.new(name+'_Mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.parent=root;mesh.materials.append(m)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    for i,p in enumerate(mesh.polygons):p.use_smooth=i%4 in [0,1]
    b=o.modifiers.new('Ferrite edge relief','BEVEL');b.width=.00013;b.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,color,studio,target=(0,0,0)):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=loc;aim(o,target)
def render(name,res,samples):
    s=bpy.context.scene;context=name=='context'
    bpy.data.objects['PREVIEW_ExistingPad'].hide_render=not context
    bpy.data.objects['PREVIEW_ExistingPad'].hide_viewport=not context
    bpy.data.objects['PREVIEW_Floor'].location.z=-.034 if context else -.003
    s.camera=bpy.data.objects['CAM_TX_'+('context' if context else 'top' if name=='top' else 'hero')]
    s.render.resolution_x=res;s.render.resolution_y=res;s.cycles.samples=samples
    s.render.filepath=str(PRE/('tx_'+name+'.png'));bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True);print('TX_PREVIEW',name,flush=True)
def clean_state():
    s=bpy.context.scene;s.camera=bpy.data.objects['CAM_TX_hero'];s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=12
    bpy.data.objects['PREVIEW_ExistingPad'].hide_render=True;bpy.data.objects['PREVIEW_ExistingPad'].hide_viewport=True
    bpy.data.objects['PREVIEW_Floor'].location.z=-.003;s.render.filepath=str(PRE/'tx_hero.png')

if MODE=='build':
    if FILE.exists():raise RuntimeError('Existing asset detected; do not regenerate. Use --previews/--validate.')
    before={str(p):sha(p) for p in SOURCES};dump(OUT/'sources_before.json',before)
    manifest=json.loads((PAD.parent/'asset_manifest.json').read_text(encoding='utf-8'))
    if sha(PAD)!=manifest['assets'][0]['source_sha256']:raise RuntimeError('Pad hash differs from approved manifest')
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    asset=coll('WC_TX');winding=coll('WC_TX_Winding',asset);support=coll('WC_TX_Support',asset);driver=coll('WC_TX_DriverConcept',asset);anchors=coll('WC_TX_Anchors',asset);studio=coll('PREVIEW_TX_Studio')
    root=empty('WC_TX_Root',(0,0,0),asset)
    root['asset_id']='TX';root['scope']='Transmitter winding + ferrite + simplified driver concept only'
    root['conceptual_geometry']=True;root['design_turns']=17;root['wire_radius_m']=.00042;root['spiral_inner_radius_m']=.008;root['spiral_outer_radius_m']=.028
    root['not_electrical_spec']='Design values for visibility, not measurements of Apple or a certified Qi reference coil'
    copper=mat('TX_EnamelCopper',(.57,.19,.065),.88,.29)
    ferrite=mat('TX_FerriteGraphite',(.018,.023,.029),.08,.68,True)
    pcb=mat('TX_DeepGreenPCB',(.014,.075,.056),.15,.45)
    black=mat('TX_DriverPackage',(.012,.017,.022),.04,.43)
    gold=mat('TX_TerminalGold',(.57,.36,.09),.82,.3)
    tin=mat('TX_SolderAndPins',(.44,.49,.52),.9,.24)
    ceramic=mat('TX_Ceramic',(.28,.23,.16),.05,.55)
    annulus('TX_FerriteBacking',.031,.006,0,.0008,ferrite,support,root)
    pts=[];turns=17;n=turns*80
    for i in range(n+1):
        f=i/n;t=math.tau*turns*f;r=.008+(.028-.008)*f;pts.append((r*math.cos(t),r*math.sin(t),.0013))
    coil=wire('TX_ContinuousSpiral',pts,.00042,copper,winding,root,True)
    coil['turns']=17;coil['continuous_open_winding']=True;coil['winding_insulation']='Enamel appearance; no strand-level litz geometry'
    # Inner return enters the central opening, passes BELOW the ferrite, then rises outside its radius.
    inner=[(.008,0,.0013),(.004,0,.0013),(.003,0,-.00125),(.003,-.019,-.00125),(.003,-.033,-.00125),(-.004,-.034,.0016)]
    wire('TX_InnerInsulatedReturn',inner,.00042,copper,winding,root)
    # Outer return stays beyond winding radius, and reaches separate terminal B.
    outer=[(.028,0,.0013),(.0305,-.004,.0013),(.029,-.016,.0013),(.020,-.027,.0013),(.006,-.034,.0016)]
    wire('TX_OuterReturn',outer,.00042,copper,winding,root)
    # Small driver is an explanatory block arrangement, not a PCB schematic.
    box('TX_DriverPCB',(0,-.034,.0007),(.020,.0078,.0009),pcb,driver,root,.0003)
    box('TX_DriverIC_Concept',(0,-.034,.00165),(.0036,.0026,.001),black,driver,root)
    for side,x in [('A',-.004),('B',.006)]:
        box('TX_CoilTerminal_'+side,(x,-.034,.00127),(.0024,.0023,.00024),gold,driver,root,.0001)
    for i in range(4):
        for sign in [-1,1]:box(f'TX_Pin_{sign}_{i}',(sign*.002,-.034+(i-1.5)*.0006,.00143),(.0006,.00028,.00022),tin,driver,root,.00004)
    for i,x in enumerate([-.007,.008]):
        box(f'TX_ResonantComponentConcept_{i}',(x,-.0357,.00165),(.0017,.001,.0009),ceramic,driver,root)
    for i,x in enumerate([-.002,.002]):box(f'TX_SupplyPad_{i}',(x,-.037,.00125),(.0017,.0012,.00018),gold,driver,root,.00008)
    for name,loc in [('ANCHOR_TXCenter',(0,0,0)),('ANCHOR_TXFace',(0,0,.00172)),('ANCHOR_TXTerminalA',(-.004,-.034,.0016)),('ANCHOR_TXTerminalB',(.006,-.034,.0016)),('ANCHOR_TXDriverInput',(0,-.037,.00125))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Conceptual transmitter winding with separate inner return, ferrite and driver; append WC_TX only. No receiver or field FX.'
    # True library link of completed pad; never copy or rebuild its geometry.
    with bpy.data.libraries.load(str(PAD),link=True) as (src,dst):
        if 'WC_Pad' not in src.collections:raise RuntimeError('Source pad collection absent')
        dst.collections=['WC_Pad']
    instance=empty('PREVIEW_ExistingPad',(0,0,-.032),studio);instance.instance_type='COLLECTION';instance.instance_collection=dst.collections[0];instance.hide_render=True;instance.hide_viewport=True
    instance['presentation']='Exploded only: pad remains intact; TX lifted for education. No assembled housing clearance claim.'
    floor=mat('PREVIEW_TX_Backdrop',(.027,.038,.050),.05,.53)
    box('PREVIEW_Floor',(0,0,-.003),(.8,.8,.001),floor,studio,None,.00001)
    world=bpy.data.worlds.new('PREVIEW_TX_World');s.world=world;world.use_nodes=True
    next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value=(.16,.20,.26,1)
    next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=.3
    light('PREVIEW_TX_Key',(-.08,-.08,.15),.32,.12,(.82,.92,1),studio)
    light('PREVIEW_TX_WarmRim',(.10,.05,.12),.40,.10,(1,.77,.52),studio)
    light('PREVIEW_TX_Fill',(-.08,.09,.09),.24,.10,(.58,.77,1),studio)
    for name,loc,target,scale in [('hero',(.095,-.125,.14),(0,-.003,0),.098),('top',(0,-.004,.20),(0,-.004,0),.090),('context',(.22,-.27,.25),(.035,.033,-.012),.245)]:
        d=bpy.data.cameras.new('CAM_TX_'+name);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=10
        o=bpy.data.objects.new('CAM_TX_'+name,d);studio.objects.link(o);o.location=loc;aim(o,target)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_percentage=100
    try:s.view_settings.view_transform='AgX'
    except TypeError:pass
    s.render.fps=30;s.frame_start=s.frame_end=1
    clean_state();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))
    render('blocking',450,8)
    print('TX_BLOCKING_COMPLETE',flush=True)
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='previews':
        for name in ['hero','top','context']:render(name,800,12)
        clean_state();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['previews','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update();s=bpy.context.scene;asset=bpy.data.collections['WC_TX'];objs=list(asset.all_objects)
    meshes=[o for o in objs if o.type=='MESH'];curves=[o for o in objs if o.type=='CURVE'];errors=[]
    manifold=[];degenerate=[]
    for o in meshes:
        bm=bmesh.new();bm.from_mesh(o.data)
        if any(not e.is_manifold for e in bm.edges):manifold.append(o.name)
        if any(f.calc_area()<1e-14 for f in bm.faces):degenerate.append(o.name)
        bm.free()
    before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES}
    sources_unchanged=before==after
    deps=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).exists()) for l in bpy.data.libraries]
    local_only=all(o.library is None for o in objs)
    linked_pad=bpy.data.objects['PREVIEW_ExistingPad'].instance_collection
    instance_ok=linked_pad.name=='WC_Pad' and linked_pad.library is not None
    anchors={o.name:list(o.location) for o in objs if o.name.startswith('ANCHOR_')}
    root=bpy.data.objects['WC_TX_Root'];hierarchy=all(o==root or o.parent is not None for o in objs)
    dg=bpy.context.evaluated_depsgraph_get();framing={}
    for view in ['hero','top','context']:
        s.camera=bpy.data.objects['CAM_TX_'+view];issues=[]
        for o in meshes+curves:
            ev=o.evaluated_get(dg);me=ev.to_mesh();coords=[world_to_camera_view(s,s.camera,ev.matrix_world@v.co) for v in me.vertices]
            if any(v.z<=0 or v.x<.03 or v.x>.97 or v.y<.03 or v.y>.97 for v in coords):issues.append(o.name)
            ev.to_mesh_clear()
        framing[view]=issues
    # Validate reused pad in context via its instance transform, no local copy.
    ctx=s.camera=bpy.data.objects['CAM_TX_context'];inst=bpy.data.objects['PREVIEW_ExistingPad'];ctx_pad_issues=[]
    for o in linked_pad.all_objects:
        if o.type not in ['MESH','CURVE']:continue
        ev=o.evaluated_get(dg);me=ev.to_mesh();coords=[world_to_camera_view(s,ctx,inst.matrix_world@ev.matrix_world@v.co) for v in me.vertices]
        if any(v.z<=0 or v.x<.02 or v.x>.98 or v.y<.02 or v.y>.98 for v in coords):ctx_pad_issues.append(o.name)
        ev.to_mesh_clear()
    previews=[]
    for view in ['hero','top','context']:
        p=PRE/f'tx_{view}.png';data=p.read_bytes() if p.exists() else b''
        previews.append(dict(path=str(p),dimensions=struct.unpack('>II',data[16:24]) if data[:8]==b'\x89PNG\r\n\x1a\n' else None,bytes=len(data)))
    from mathutils.bvhtree import BVHTree
    backing_bvh=BVHTree.FromObject(bpy.data.objects['TX_FerriteBacking'],dg)
    backing_intersections={}
    for name in ['TX_ContinuousSpiral','TX_InnerInsulatedReturn','TX_OuterReturn']:
        ev=bpy.data.objects[name].evaluated_get(dg);me=ev.to_mesh()
        pts=[ev.matrix_world@v.co for v in me.vertices];polys=[list(p.vertices) for p in me.polygons]
        tree=BVHTree.FromPolygons(pts,polys)
        backing_intersections[name]=len(backing_bvh.overlap(tree));ev.to_mesh_clear()
    pitch=(.028-.008)/17;wire_diameter=.00084;clearance=pitch-wire_diameter
    if not sources_unchanged:errors.append('Source hash changed')
    if manifold or degenerate:errors.append('Base mesh topology')
    if not local_only or not hierarchy or not instance_ok:errors.append('Asset ownership/hierarchy/link')
    if any(framing.values()) or ctx_pad_issues:errors.append('Framing')
    if not all(p['dimensions']==(800,800) for p in previews):errors.append('Preview PNGs')
    if not all(d['exists'] for d in deps):errors.append('Missing library')
    if clearance<=0:errors.append('Winding spacing')
    if any(backing_intersections.values()):errors.append('Winding intersects ferrite backing')
    if any(o.animation_data for o in objs):errors.append('Unexpected animation')
    clean_state()
    report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objs),mesh_objects=len(meshes),curve_objects=len(curves),base_mesh_vertices=sum(len(o.data.vertices) for o in meshes),base_mesh_polygons=sum(len(o.data.polygons) for o in meshes),nonmanifold_base_meshes=manifold,degenerate_faces=degenerate,all_objects_local=local_only,all_objects_parented=hierarchy,anchors=anchors,framing_evaluated_vertices=framing,pad_context_framing=ctx_pad_issues,source_hashes_before=before,source_hashes_after=after,sources_unchanged=sources_unchanged,existing_pad_library_link=instance_ok,libraries=deps,previews=previews,design_values_not_measurements=dict(turns=17,radial_pitch_m=pitch,wire_diameter_m=wire_diameter,radial_clearance_m=clearance),integration_status='Exploded view only; existing solid pad housing has no internal cavity. No internal-fit validation claimed.',not_created=['RX','POWER receiver rectifier','MAGNET','field effects','animation'],visual_review='pending')
    report['winding_backing_surface_intersections']=backing_intersections
    dump(OUT/'validation.json',report)
    dump(OUT/'asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='TX',path=str(FILE),phase='6 — second new asset only',status='data_validated' if not errors else 'needs_review',collection='WC_TX',dependencies=[str(PAD)],anchors=list(anchors),source_sha256=sha(FILE))]))
    print('TX_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
