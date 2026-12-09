"""Build only PAD asset, studio previews and read-only validation in Blender bpy."""
import bpy, math, json, hashlib, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
BASE=Path('D:/Anim/Assets/WirelessChargingPad')
BASE.mkdir(parents=True,exist_ok=True)
PRE=BASE/'previews'; PRE.mkdir(exist_ok=True)
BLEND=BASE/'wireless_charging_pad_v001.blend'
VALIDATE='--validate' in sys.argv
REFINE='--refine' in sys.argv
source_paths=[Path('D:/Anim/Assets/01_existing_iphone_prepared.blend'),Path('D:/Anim/Assets/iphone-14-max-blend/source/iPhone 14 Max.blend')]
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}

def collection(name):
    c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def move(o,c):
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o)
def material(name,color,metal=0,rough=.4,micro=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if micro:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=14000
        tex=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(tex.outputs['Object'],n.inputs['Vector'])
        bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.000018
        m.node_tree.links.new(n.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
def finish(o,name,mat,col,parent=None,bevel=0):
    o.name=name;move(o,col);o.parent=parent
    if mat:o.data.materials.append(mat)
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
        if bevel:
            b=o.modifiers.new('Edge radii','BEVEL');b.width=bevel;b.segments=4
            b=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL');b.keep_sharp=True
    return o
def cyl(name,radius,depth,z,mat,col,parent,bevel=0,xy=(0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=radius,depth=depth,location=(*xy,z))
    return finish(bpy.context.object,name,mat,col,parent,bevel)
def cube(name,loc,dims,mat,col,parent=None,bevel=.0004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,mat,col,parent,bevel)
def ring(name,r,minor,z,mat,col,parent):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=128,minor_segments=12,location=(0,0,z))
    o=finish(bpy.context.object,name,mat,col,parent)
    for f in o.data.polygons:f.use_smooth=True
    return o
def empty(name,loc,col,parent=None):
    o=bpy.data.objects.new(name,None);col.objects.link(o);o.location=loc;o.parent=parent;o.empty_display_size=.008;return o
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size,color,target=(0,0,.004)):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=loc;point(o,target);return o

if not VALIDATE and not REFINE:
    if BLEND.exists():raise RuntimeError('Completed asset exists; refuse overwrite. Use --validate or a new version.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    asset=collection('WC_Pad');body=collection('WC_Pad_Housing');cablecol=collection('WC_Pad_Cable');anchors=collection('WC_Pad_Anchors');studio=collection('PREVIEW_Studio')
    # Nest appendable asset components under WC_Pad, keep studio separate.
    for c in [body,cablecol,anchors]:scene.collection.children.unlink(c);asset.children.link(c)
    root=empty('WC_Pad_Root',(0,0,0),asset)
    root['asset_id']='PAD';root['design']='Generic conceptual pad; not Apple CAD, certified product, or exact MagSafe replica'
    root['nominal_diameter_m']=.086;root['contact_height_m']=.009;root['axis']='Z outward; cable exits +Y'
    root['stage_scope']='External housing, fixed cable, connector only; no TX coil, RX coil, magnets or power circuitry'
    silver=material('WC_SatinAluminium',(.39,.43,.47),.92,.28,True)
    edge=material('WC_PolishedEdge',(.57,.62,.66),.95,.19)
    rubber=material('WC_GraphiteSilicone',(.025,.033,.039),0,.62,True)
    gasket=material('WC_DarkGasket',(.009,.013,.018),0,.54)
    cablemat=material('WC_SoftCable',(.075,.089,.10),0,.53,True)
    mark=material('WC_SubtleMark',(.065,.083,.092),.05,.48)
    led=material('WC_IndicatorLens',(.16,.58,.54),.05,.24)
    p=next(n for n in led.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(.08,.5,.4,1);p.inputs['Emission Strength'].default_value=.35
    gold=material('WC_ContactMetal',(.45,.26,.08),.85,.26)
    # Metric external concept: 86 mm wide; contact top at Z=9 mm.
    cyl('PAD_BaseShell',.043,.0064,.004,silver,body,root,.0007)
    cyl('PAD_ServiceSeam',.0425,.00035,.00723,gasket,body,root,.00012)
    lid=empty('PAD_LidRoot',(0,0,0),body,root)
    cyl('PAD_TopBezel',.0427,.0012,.00795,edge,body,lid,.00035)
    cyl('PAD_ContactSilicone',.0408,.001,.0085,rubber,body,lid,.0003)
    # Low contrast cosmetic alignment mark, no magnet ring implied.
    ring('PAD_CosmeticContactGuide',.030,.00008,.00901,mark,body,lid)
    cyl('PAD_UndersideInset',.038,.00065,.00055,rubber,body,root,.00025)
    ring('PAD_NonSlipFoot',.034,.00065,.00065,gasket,body,root)
    indicator=cube('PAD_StatusLens',(0,-.04265,.0044),(.005,.0006,.0011),led,body,root,.00045)
    boot=cube('PAD_CableStrainRelief',(0,.046,.0045),(.008,.016,.0047),rubber,cablecol,root,.0015)
    # A fixed cable is part of the PAD assembly, not a second mechanism asset.
    curve=bpy.data.curves.new('PAD_CablePath','CURVE');curve.dimensions='3D';curve.resolution_u=24;curve.bevel_depth=.00165;curve.bevel_resolution=5;curve.use_fill_caps=True
    spl=curve.splines.new('BEZIER');points=[(0,.049,.0045),(0,.071,.0020),(.022,.102,.0017),(.069,.112,.0017),(.118,.088,.0017),(.126,.044,.0017)]
    spl.bezier_points.add(len(points)-1)
    for b,co in zip(spl.bezier_points,points):b.co=co;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
    cable=bpy.data.objects.new('PAD_FixedPowerCable',curve);cablecol.objects.link(cable);cable.parent=root;curve.materials.append(cablemat)
    plugroot=empty('PAD_ConnectorRoot',(.126,.044,.0017),cablecol,root)
    cube('PAD_USB_C_Overmold',(.126,.035,.0026),(.011,.019,.0052),cablemat,cablecol,root,.002)
    cube('PAD_USB_C_MetalShell',(.126,.022,.0026),(.0083,.008,.0028),silver,cablecol,root,.0011)
    cube('PAD_USB_C_DarkOpening',(.126,.0179,.0026),(.0066,.0003,.0015),gasket,cablecol,root,.0006)
    # Essential attachment points, without creating future mechanism geometry.
    for name,loc in [('ANCHOR_PadSurface',(0,0,.009)),('ANCHOR_TXCenter',(0,0,.0048)),('ANCHOR_CableExit',(0,.043,.0045)),('ANCHOR_PadBottom',(0,0,0)),('ANCHOR_ConnectorTip',(.126,.0178,.0026))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Generic 86mm wireless charging pad exterior, cable and connector. Internal mechanisms intentionally absent. Append WC_Pad only.'
    floor=material('PREVIEW_Charcoal',(.032,.044,.055),.15,.43)
    ground=cube('PREVIEW_Floor',(0,0,-.002),(.9,.9,.0039),floor,studio,bevel=.00001)
    world=bpy.data.worlds.new('PREVIEW_StudioWorld');scene.world=world;world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.16,.20,.26,1);world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.35
    area('PREVIEW_Key',(-.11,-.12,.23),.54,.20,(.86,.93,1))
    area('PREVIEW_Strip',(.16,.07,.18),.72,.16,(1,.88,.7))
    area('PREVIEW_Fill',(-.14,.18,.10),.42,.16,(.57,.75,1))
    bottom=area('PREVIEW_UndersideLight',(.06,-.10,-.14),.42,.16,(.8,.9,1));bottom.hide_render=True
    cams={}
    for name,loc,target,ortho in [('Hero',(.19,-.23,.24),(.040,.035,.003),.22),('Top',(.035,.04,.33),(.035,.04,0),.235),('Underside',(.15,-.20,-.23),(.035,.03,.003),.245)]:
        d=bpy.data.cameras.new('CAM_PAD_'+name);d.type='ORTHO';d.ortho_scale=ortho;d.clip_start=.001;d.clip_end=10
        o=bpy.data.objects.new('CAM_PAD_'+name,d);studio.objects.link(o);o.location=loc;point(o,target);cams[name]=o
    scene.camera=cams['Hero'];scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    try:scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True
    except Exception:scene.render.engine='BLENDER_EEVEE'
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=False;scene.render.fps=30;scene.frame_start=1;scene.frame_end=1
    # Available display transforms vary by Blender build.
    try:scene.view_settings.view_transform='AgX'
    except TypeError:pass
    scene['asset_scope']='PAD exterior only';scene['not_animated']=True
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    for name in ['Hero','Top','Underside']:
        scene.camera=cams[name];ground.hide_render=name=='Underside';bottom.hide_render=name!='Underside'
        scene.render.resolution_x=900;scene.render.resolution_y=900
        scene.render.filepath=str(PRE/('pad_'+name.lower()+'.png'))
        bpy.ops.render.render(write_still=True)
    # Saved .blend retains clean hero studio state (no animation).
    scene.camera=cams['Hero'];ground.hide_render=False;bottom.hide_render=True
    scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.filepath=str(PRE/'pad_hero.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))

if REFINE:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    for name,power in [('PREVIEW_Key',.54),('PREVIEW_Strip',.72),('PREVIEW_Fill',.42),('PREVIEW_UndersideLight',.42)]:bpy.data.objects[name].data.energy=power
    bpy.data.objects['CAM_PAD_Hero'].data.ortho_scale=.22
    scene.cycles.samples=16
    # Connector handle now actually moves its shell and grip, with world transforms preserved.
    connector=bpy.data.objects['PAD_ConnectorRoot']
    for name in ['PAD_USB_C_Overmold','PAD_USB_C_MetalShell','PAD_USB_C_DarkOpening']:
        o=bpy.data.objects[name];mw=o.matrix_world.copy();o.parent=connector;o.matrix_world=mw
    for name in ['Hero','Top','Underside']:
        scene.camera=bpy.data.objects['CAM_PAD_'+name]
        bpy.data.objects['PREVIEW_Floor'].hide_render=name=='Underside'
        bpy.data.objects['PREVIEW_UndersideLight'].hide_render=name!='Underside'
        scene.render.resolution_x=900;scene.render.resolution_y=900
        scene.render.filepath=str(PRE/('pad_'+name.lower()+'.png'))
        bpy.ops.render.render(write_still=True)
        print('REFINED_PREVIEW',name,flush=True)
    scene.camera=bpy.data.objects['CAM_PAD_Hero'];bpy.data.objects['PREVIEW_Floor'].hide_render=False;bpy.data.objects['PREVIEW_UndersideLight'].hide_render=True
    scene.render.filepath=str(PRE/'pad_hero.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))

# Always reopen the saved result before validating data.
bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
scene=bpy.context.scene;root=bpy.data.objects['WC_Pad_Root'];asset=bpy.data.collections['WC_Pad']
objects=list(asset.all_objects);meshes=[o for o in objects if o.type=='MESH'];curves=[o for o in objects if o.type=='CURVE']
nonmanifold=[];badnormals=[]
import bmesh
for o in meshes:
    bm=bmesh.new();bm.from_mesh(o.data)
    if any(not e.is_manifold for e in bm.edges):nonmanifold.append(o.name)
    if any(f.calc_area()<=1e-14 for f in bm.faces):badnormals.append(o.name)
    bm.free()
missing=[]
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file():missing.append(i.filepath)
bpy.context.view_layer.update()
camera=scene.camera;framing=[];framing_all_views={}
# Project evaluated surface vertices rather than AABB corners: a round puck's
# enclosing box and a curved cable's box contain empty corners outside geometry.
dg=bpy.context.evaluated_depsgraph_get()
for view in ['Hero','Top','Underside']:
    issues=[];cam=bpy.data.objects['CAM_PAD_'+view]
    for o in meshes+curves:
        ev=o.evaluated_get(dg);mesh=ev.to_mesh()
        coords=[world_to_camera_view(scene,cam,ev.matrix_world@v.co) for v in mesh.vertices]
        if any(c.z<=0 or c.x<.025 or c.x>.975 or c.y<.025 or c.y>.975 for c in coords):issues.append(o.name)
        ev.to_mesh_clear()
    framing_all_views[view]=issues
framing=framing_all_views['Hero']
preview=[]
import struct
for name in ['hero','top','underside']:
    p=PRE/f'pad_{name}.png';data=p.read_bytes() if p.exists() else b''
    size=struct.unpack('>II',data[16:24]) if data[:8]==b'\x89PNG\r\n\x1a\n' else None
    preview.append(dict(path=str(p),dimensions=size,bytes=len(data)))
report=dict(blender_version=bpy.app.version_string,reopened_saved_blend=True,blend=str(BLEND),asset_collection=asset.name,
    asset_objects=len(objects),mesh_objects=len(meshes),curve_objects=len(curves),base_vertices=sum(len(o.data.vertices) for o in meshes),
    base_polygons=sum(len(o.data.polygons) for o in meshes),non_manifold_base_meshes=nonmanifold,degenerate_faces=badnormals,
    missing_images=missing,hero_framing_issues=framing,framing_all_views=framing_all_views,framing_method='evaluated surface vertices, 2.5 percent margin',nominal_diameter_m=.086,contact_height_m=.009,
    foot_bottom_z=0,anchors={o.name:list(o.location) for o in objects if o.name.startswith('ANCHOR_')},
    all_asset_objects_parented=all(o==root or o.parent is not None for o in objects),
    animation_present=any(o.animation_data for o in objects),no_iphone_objects=not any('iphone' in o.name.lower() for o in bpy.data.objects),
    source_hashes={str(p):dict(before=hashes[str(p)],after=hashlib.sha256(p.read_bytes()).hexdigest()) for p in source_paths},
    previews=preview,limitations=['Conceptual external product, not Apple CAD or certified hardware.','No TX/RX coils, magnets, charging electronics or animation created.','Cable uses fixed designed curve; not a dynamics simulation.','Preview studio is separate from appendable WC_Pad collection.'])
report['passed']=not(nonmanifold or badnormals or missing or any(framing_all_views.values())) and all(p['dimensions'] for p in preview) and report['all_asset_objects_parented'] and not report['animation_present'] and report['no_iphone_objects'] and all(v['before']==v['after'] for v in report['source_hashes'].values())
(BASE/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
manifest=dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='PAD',path=str(BLEND),phase='6 — first missing asset only',status='data_validated' if report['passed'] else 'needs_review',collection='WC_Pad',dependencies=[],anchors=list(report['anchors']),source_sha256=hashlib.sha256(BLEND.read_bytes()).hexdigest())])
(BASE/'asset_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('PAD_VALIDATION',json.dumps(report),flush=True)
if not report['passed']:raise RuntimeError('Asset validation failed; see validation.json')
