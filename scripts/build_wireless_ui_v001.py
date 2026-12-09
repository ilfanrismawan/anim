"""UI_CHARGE only: pixel-space Blender vectors, RGBA overlays, reference mockup."""
import bpy, math, json, hashlib, sys, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=Path('D:/Anim/Assets/WirelessChargingUI');OUT.mkdir(parents=True,exist_ok=True)
PNG=OUT/'overlays';PNG.mkdir(exist_ok=True);PRE=OUT/'previews';PRE.mkdir(exist_ok=True)
FILE=OUT/'wireless_charging_ui_v001.blend';AS=Path('D:/Anim/Assets')
FX_IMAGE=AS/'WirelessChargingFX/previews/fx_overview.png'
SOURCES=[AS/'01_existing_iphone_prepared.blend',AS/'07_touch_response_ui.blend',AS/'WirelessChargingPad/wireless_charging_pad_v001.blend',AS/'WirelessChargingTX/wireless_charging_tx_v001.blend',AS/'WirelessChargingRX/wireless_charging_rx_v001.blend',AS/'WirelessChargingPower/wireless_charging_power_v001.blend',AS/'WirelessChargingMagnet/wireless_charging_magnet_v001.blend',AS/'WirelessChargingFX/wireless_charging_fx_v001.blend',FX_IMAGE]
MODE='export' if '--export' in sys.argv else 'validate' if '--validate' in sys.argv else 'build'
LABELS=[
('SC01','Tanpa kabel ke iPhone?','Baterai tetap terisi.',False),
('SC02','Charger tetap terhubung listrik','Sambungan tanpa kabel ada di sisi ponsel.',False),
('SC03','Kumparan pemancar','Arus bolak-balik → medan magnet berubah',True),
('SC04','Kumparan penerima','Medan berubah → tegangan induksi',True),
('SC05','AC → penyearah → DC','Daya diatur sebelum masuk ke baterai.',True),
('SC06','Energi disimpan secara kimia','Bukan elektron yang melompat dari charger.',True),
('SC07','Magnet menjaga posisi','Energi tetap berasal dari listrik charger.',True),
('SC08','Sebagian energi menjadi panas','Posisi dan jarak memengaruhi transfer.',True),
('SC09','Energi lewat medan magnet','Lalu disimpan di baterai iPhone.',False)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x):(OUT/n).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
def coll(n,parent=None):
    c=bpy.data.collections.new(n);(parent.children if parent else bpy.context.scene.collection.children).link(c);return c
def empty(n,loc,c,parent=None):
    o=bpy.data.objects.new(n,None);c.objects.link(o);o.location=loc;o.parent=parent;o.empty_display_size=30;return o
def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(n,h):
    rgb=tuple(int(h[i:i+2],16)/255 for i in [0,2,4]);m=bpy.data.materials.new(n);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*[linear(v) for v in rgb],1);em.inputs['Strength'].default_value=1
    o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(em.outputs[0],o.inputs['Surface']);return m
def polygon(n,pts,z,m,c,parent=None):
    me=bpy.data.meshes.new(n+'_Mesh');me.from_pydata([(x,y,z) for x,y in pts],[],[list(range(len(pts)))]);me.update()
    ob=bpy.data.objects.new(n,me);c.objects.link(ob);ob.parent=parent;me.materials.append(m);return ob
def rr(n,x,y,w,h,r,z,m,c,parent=None):
    r=min(r,w/2,h/2);pts=[]
    if r<=0:return polygon(n,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],z,m,c,parent)
    for cx,cy,start in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)]:
        for j in range(9):
            a=math.radians(start+j*90/8);pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return polygon(n,pts,z,m,c,parent)
def txt(n,body,loc,size,m,c,parent=None,align='LEFT',bold=False):
    d=bpy.data.curves.new(n+'_Font','FONT');d.body=body;d.size=size;d.align_x=align
    if 'BASELINE' in [e.identifier for e in d.bl_rna.properties['align_y'].enum_items]:d.align_y='BASELINE'
    d.font=bpy.data.fonts.get('UI_Semibold' if bold else 'UI_Regular') or bpy.data.fonts[0]
    o=bpy.data.objects.new(n,d);c.objects.link(o);o.parent=parent;o.location=loc;d.materials.append(m);return o
def drv(o,expr,keys):
    for axis in range(3):
        fc=o.driver_add('scale',axis);fc.driver.type='SCRIPTED';fc.driver.expression=expr
        for name,key in keys.items():
            v=fc.driver.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=bpy.data.objects['UI_Master'];v.targets[0].data_path='["'+key+'"]'
def setprops(**kwargs):
    r=bpy.data.objects['UI_Master']
    for k,v in kwargs.items():r[k]=v
    r.update_tag();bpy.context.view_layer.update()
def camera(width,height,center=None,span=None):
    s=bpy.context.scene;cam=bpy.data.objects['CAM_UI_Ortho'];cam.location=(*(center or (width/2,height/2)),100)
    cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=span or max(width,height);s.camera=cam
    s.render.resolution_x=width;s.render.resolution_y=height;s.render.resolution_percentage=100;bpy.context.view_layer.update()
def preview_objects(on):
    for o in bpy.data.collections['PREVIEW_UI_Studio'].objects:
        if o.type=='CAMERA':continue
        o.hide_render=not on
def reset_layout():
    bpy.data.objects['UI_IconRoot'].location=(540,740,2);bpy.data.objects['UI_StatusRoot'].location=(540,500,2)
    for i in range(1,10):bpy.data.objects[f'UI_SC{i:02d}_Root'].location=(0,0,0)
def render(path):
    bpy.context.scene.render.filepath=str(path);bpy.context.view_layer.update();bpy.ops.render.render(write_still=True);print('UI_RENDER',str(path),flush=True)
def board():
    reset_layout();setprops(show_icon=1,show_status=1,show_label=1,charging_active=1,scene_index=1);preview_objects(True)
    for o in bpy.data.collections['PREVIEW_UI_Studio'].objects:
        if o.type!='CAMERA':o.hide_render=o.name not in ['PREVIEW_UI_BoardBG','PREVIEW_UI_BoardTitle','PREVIEW_UI_IconNote','PREVIEW_UI_StatusNote']
    camera(1080,960);bpy.context.scene.render.film_transparent=False

if MODE=='build':
    if FILE.exists():raise RuntimeError('UI asset exists; use --export/--validate')
    dump('sources_before.json',{str(p):sha(p) for p in SOURCES})
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='NONE'
    asset=coll('UI_CHARGE');icon=coll('UI_CHARGE_Icon',asset);status=coll('UI_CHARGE_Status',asset);labels=coll('UI_CHARGE_Labels',asset);anchors=coll('UI_CHARGE_Anchors',asset);studio=coll('PREVIEW_UI_Studio')
    for name,p in [('UI_Regular',Path('C:/Windows/Fonts/segoeui.ttf')),('UI_Semibold',Path('C:/Windows/Fonts/seguisb.ttf'))]:
        f=bpy.data.fonts.load(str(p));f.name=name
    navy=material('UI_Navy','0D1724');card=material('UI_Card','132333');white=material('UI_White','F2F6F9');muted=material('UI_Muted','A6B9C7');mint=material('UI_Mint','6BE7B4')
    root=empty('UI_Master',(0,0,0),asset)
    for key,val,lo,hi in [('show_icon',1.,0,1),('show_status',1.,0,1),('show_label',1.,0,1),('charging_active',1.,0,1),('scene_index',1,1,9)]:
        root[key]=val;root.id_properties_ui(key).update(min=lo,max=hi,description='UI asset visibility/state; scene_index selects label SC01–SC09')
    root['coordinate_space']='Pixels; 1080×1920 target. Not meters or phone CAD.';root['timing']='No VO word alignment, subtitle timings or final scene timing implied'
    ir=empty('UI_IconRoot',(540,740,2),icon,root);drv(ir,'s',{'s':'show_icon'})
    rr('UI_BatteryOutline',-120,-60,240,120,18,0,white,icon,ir)
    rr('UI_BatteryInterior',-108,-48,216,96,10,1,navy,icon,ir)
    rr('UI_BatteryTab',120,-24,16,48,6,0,white,icon,ir)
    br=empty('UI_BoltRoot',(0,0,2),icon,ir);drv(br,'c',{'c':'charging_active'})
    polygon('UI_ChargingBolt',[(12,49),(-34,-5),(-7,-5),(-20,-49),(37,14),(9,14)],0,mint,icon,br)
    sr=empty('UI_StatusRoot',(540,500,2),status,root);drv(sr,'s*c',{'s':'show_status','c':'charging_active'})
    rr('UI_StatusPill',-300,-56,600,112,56,0,card,status,sr)
    rr('UI_StatusDot',-246,-12,24,24,12,1,mint,status,sr)
    txt('UI_StatusText','MENGISI DAYA',(12,-16,1),44,white,status,sr,'CENTER',True)
    for index,(id,title,sub,concept) in enumerate(LABELS,1):
        r=empty('UI_'+id+'_Root',(0,0,0),labels,root);drv(r,f's if i=={index} else 0',{'s':'show_label','i':'scene_index'})
        r['scene_id']=id;r['timing_verified']=False
        rr('UI_'+id+'_Panel',110,50,780,220,24,0,card,labels,r)
        rr('UI_'+id+'_Accent',110,70,8,180,4,1,mint,labels,r)
        if concept:txt('UI_'+id+'_Concept','ILUSTRASI KONSEP',(150,235,2),20,mint,labels,r,bold=True)
        title_ob=txt('UI_'+id+'_Title',title,(150,172,2),44,white,labels,r,bold=True)
        sub_ob=txt('UI_'+id+'_Subtitle',sub,(150,112,2),28,muted,labels,r)
        bpy.context.view_layer.update()
        # Fit to the same safe width; no content-specific hand-wavy clipping claims.
        for ob,minsize in [(title_ob,36),(sub_ob,25)]:
            while ob.dimensions.x>700 and ob.data.size>minsize:ob.data.size-=1;bpy.context.view_layer.update()
    for name,loc in [('ANCHOR_UI_LabelOrigin',(0,0,0)),('ANCHOR_UI_SafeLeft',(110,50,0)),('ANCHOR_UI_SafeRight',(890,270,0)),('ANCHOR_UI_Icon',(540,740,2)),('ANCHOR_UI_Status',(540,500,2))]:empty(name,loc,anchors,root)
    asset.asset_mark();asset.asset_data.description='Generic charging icon idle/on, controlled status pill, 9 Indonesian label cards; RGBA overlays for CapCut. Pixel coordinates, no subtitle timing.'
    rr('PREVIEW_UI_BoardBG',0,0,1080,1920,0,-10,navy,studio)
    txt('PREVIEW_UI_BoardTitle','UI_CHARGE / PAKET OVERLAY',(540,890,0),36,white,studio,align='CENTER',bold=True)
    txt('PREVIEW_UI_IconNote','Ikon generik / tanpa persentase',(540,640,0),26,muted,studio,align='CENTER')
    txt('PREVIEW_UI_StatusNote','Status tampil hanya saat charging aktif',(540,400,0),26,muted,studio,align='CENTER')
    rr('PREVIEW_UI_VerticalBG',0,0,1080,1920,0,-10,navy,studio)
    txt('PREVIEW_UI_VerticalTitle','PRATINJAU PENEMPATAN',(540,1800,0),36,white,studio,align='CENTER',bold=True)
    txt('PREVIEW_UI_VerticalNote','Contoh layout / timing VO belum dikunci',(540,260,0),26,muted,studio,align='CENTER')
    # Reuse the previously accepted FX preview as background, not re-render/rebuild FX.
    img=bpy.data.images.load(str(FX_IMAGE),check_existing=True);img.pack();im=bpy.data.materials.new('PREVIEW_UI_FXImage');im.use_nodes=True;n=im.node_tree.nodes;n.clear()
    tex=n.new('ShaderNodeTexImage');tex.image=img;em=n.new('ShaderNodeEmission');o=n.new('ShaderNodeOutputMaterial');im.node_tree.links.new(tex.outputs['Color'],em.inputs['Color']);im.node_tree.links.new(em.outputs[0],o.inputs['Surface'])
    ob=polygon('PREVIEW_UI_FXReference',[(90,620),(990,620),(990,1520),(90,1520)],-1,im,studio)
    uv=ob.data.uv_layers.new(name='UVMap')
    for lp,co in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):lp.uv=co
    cd=bpy.data.cameras.new('CAM_UI_Ortho');cd.type='ORTHO';cd.clip_start=.1;cd.clip_end=1000;cam=bpy.data.objects.new('CAM_UI_Ortho',cd);studio.objects.link(cam)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
    s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
    world=bpy.data.worlds.new('UI_TransparentWorld');s.world=world;world.use_nodes=True;next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=0
    s.render.fps=30;s.frame_start=s.frame_end=1
    board();bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(FILE));s.render.resolution_percentage=50;render(PRE/'ui_blocking.png')
else:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    if MODE=='export':
        preview_objects(False);s=bpy.context.scene;s.render.film_transparent=True
        for i,(id,*_) in enumerate(LABELS,1):
            reset_layout();setprops(show_icon=0,show_status=0,show_label=1,scene_index=i,charging_active=1);camera(1080,320);render(PNG/(id+'_label.png'))
        for active,name in [(0,'battery_idle'),(1,'battery_charging')]:
            reset_layout();setprops(show_icon=1,show_status=0,show_label=0,charging_active=active);camera(512,512,(540,740),320);render(PNG/(name+'.png'))
        reset_layout();setprops(show_icon=0,show_status=1,show_label=0,charging_active=1);camera(1440,360,(540,500),720);render(PNG/'charging_status.png')
        board();render(PRE/'ui_asset_board.png')
        # Vertical layout: keep visible label pixels inside x=110..890 and top y=1330..1550.
        preview_objects(True)
        for o in bpy.data.collections['PREVIEW_UI_Studio'].objects:
            if o.type!='CAMERA':o.hide_render=o.name not in ['PREVIEW_UI_VerticalBG','PREVIEW_UI_VerticalTitle','PREVIEW_UI_VerticalNote','PREVIEW_UI_FXReference']
        setprops(show_icon=.4,show_status=.65,show_label=1,charging_active=1,scene_index=4)
        bpy.data.objects['UI_IconRoot'].location=(820,1620,2);bpy.data.objects['UI_StatusRoot'].location=(410,1620,2)
        for i in range(1,10):bpy.data.objects[f'UI_SC{i:02d}_Root'].location=(0,320,0)
        camera(1080,1920);s.render.film_transparent=False;render(PRE/'ui_vertical_mockup.png')
        board();bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(FILE))

if MODE in ['export','validate']:
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False);bpy.context.view_layer.update();root=bpy.data.objects['UI_Master'];asset=bpy.data.collections['UI_CHARGE'];objs=list(asset.all_objects);errors=[]
    previews=[]
    expected={**{id+'_label.png':(1080,320) for id,*_ in LABELS},'battery_idle.png':(512,512),'battery_charging.png':(512,512),'charging_status.png':(1440,360)}
    for name,dims in expected.items():
        p=PNG/name;d=p.read_bytes() if p.exists() else b'';size=struct.unpack('>II',d[16:24]) if d[:8]==b'\x89PNG\r\n\x1a\n' else None
        previews.append(dict(path=str(p),dimensions=size,color_type=d[25] if len(d)>25 else None,expected=list(dims)))
        if size!=dims or (len(d)>25 and d[25]!=6):errors.append('PNG format '+name)
    tests=[]
    for active in [0,1,0,1]:
        setprops(charging_active=active,show_icon=1,show_status=1,show_label=1);dg=bpy.context.evaluated_depsgraph_get()
        bolt=list(bpy.data.objects['UI_BoltRoot'].evaluated_get(dg).scale);status=list(bpy.data.objects['UI_StatusRoot'].evaluated_get(dg).scale)
        tests.append(dict(active=active,bolt=bolt,status=status,pass_=all(abs(v-active)<1e-6 for v in bolt+status)))
    selection=[];safe=[];reset_layout()
    for i,(id,*_) in enumerate(LABELS,1):
        setprops(scene_index=i,show_label=1);dg=bpy.context.evaluated_depsgraph_get()
        visible=[j for j in range(1,10) if bpy.data.objects[f'UI_SC{j:02d}_Root'].evaluated_get(dg).scale.x>.5];selection.append(dict(selected=i,visible=visible))
        for o in bpy.data.objects[f'UI_{id}_Root'].children:
            ev=o.evaluated_get(dg)
            if o.type not in ['MESH','FONT']:continue
            pts=[ev.matrix_world@Vector(c) for c in ev.bound_box]
            if any(v.x<109.9 or v.x>890.1 or v.y<49.9 or v.y>270.1 for v in pts):safe.append(o.name)
    fontdeps=[dict(name=f.name,path=f.filepath,packed=bool(getattr(f,'packed_file',None) or getattr(f,'packed_files',[])),exists=Path(bpy.path.abspath(f.filepath)).exists()) for f in bpy.data.fonts if f.filepath and f.filepath!='<builtin>']
    before=json.loads((OUT/'sources_before.json').read_text());after={str(p):sha(p) for p in SOURCES}
    if not all(t['pass_'] for t in tests):errors.append('Charging state gating')
    if not all(t['visible']==[t['selected']] for t in selection):errors.append('Scene selection')
    if safe:errors.append('Label safe bounds')
    if before!=after:errors.append('Source changed')
    if not all(f['packed'] or f['exists'] for f in fontdeps):errors.append('Font dependency')
    if any(o.name!='UI_Master' and o.parent is None for o in objs):errors.append('Hierarchy')
    if any(o.animation_data and o.animation_data.action for o in objs):errors.append('Unexpected timed animation')
    report=dict(passed=not errors,errors=errors,blender_version=bpy.app.version_string,reopened=True,asset_objects=len(objs),label_count=9,overlay_count=len(previews),coordinate_space='pixel-space vectors, 2D open faces by design; not meter-space geometry',controls=['show_icon','show_status','show_label','charging_active','scene_index'],charging_tests=tests,label_selection_tests=selection,label_safe_bounds_issues=safe,font_dependencies=fontdeps,source_hashes_before=before,source_hashes_after=after,sources_unchanged=before==after,overlays=previews,visual_review='pending',timing='No word/scene alignment or SRT created',scope='UI_CHARGE only; no final movie assembly, no battery percentage or fabricated measured values')
    dump('validation.json',report);dump('labels.json',dict(labels=[dict(id=id,title=t,subtitle=su,conceptual=co,png=str(PNG/(id+'_label.png')),timing_verified=False) for id,t,su,co in LABELS],placement=dict(canvas=[1080,320],visible_panel=[110,50,780,220],vertical_mockup_label_origin_bottom_left=[0,320],note='PNG is not a subtitle file; place after VO alignment.')))
    dump('asset_manifest.json',dict(schema_version='1.0',project='iPhone Wireless Charging',assets=[dict(id='UI_CHARGE',path=str(FILE),phase='6 — seventh asset group, UI only',status='data_validated' if not errors else 'needs_review',collection='UI_CHARGE',dependencies=[],anchors=['ANCHOR_UI_LabelOrigin','ANCHOR_UI_Icon','ANCHOR_UI_Status'],controls=report['controls'],source_sha256=sha(FILE))]));print('UI_VALIDATION',json.dumps(report),flush=True)
    if errors:raise RuntimeError(str(errors))
