"""Task 03, conceptual capacitive OLED assembly using the real screen polygon.
blender -b --python scripts/03_build_touchscreen_layers.py [-- --final]
Default: low-resolution proofs only. --final saves the new blend and four final images.
No source mesh editing, proprietary dimensions, UI, electrodes, fields or animation.
"""
import bpy,json,math,hashlib,sys,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];mp=BASE/'asset_manifest.json';manifest=json.loads(mp.read_text());FINAL='--final' in sys.argv
phone=BASE/'assets/01_existing_iphone_prepared.blend';hand=BASE/'assets/02_human_hand.blend';source=Path(manifest['source']['path'])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={str(p):sha(p) for p in [phone,hand,source]}
# Inspect actual completed hand contact without importing any hand into the new asset.
bpy.ops.wm.open_mainfile(filepath=str(hand));hc=bpy.data.objects.get(manifest['hand']['fingertip_contact_object']);assert hc
hand_info={'file':str(hand),'rig':manifest['hand']['rig_object'],'contact_object':hc.name,'contact_parent':hc.parent.name,'contact_parent_type':hc.parent_type,'matrix_world':[list(r) for r in hc.matrix_world]}
bpy.ops.wm.open_mainfile(filepath=str(phone));sg=manifest['screen_geometry'];body=bpy.data.objects.get(sg['object'])
if not body:body=next(o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name==sg['material'] for m in o.data.materials))
frame=bpy.data.objects['SCREEN_Center'].matrix_world.copy();face=body.data.polygons[sg['polygon_index']]
assert body.data.materials[face.material_index].name==sg['material']
outline=[frame.inverted()@(body.matrix_world@body.data.vertices[i].co) for i in face.vertices]
plane_residual=max(abs(v.z) for v in outline);outline=[Vector((v.x,v.y,0)) for v in outline]
area=sum(a.x*b.y-b.x*a.y for a,b in zip(outline,outline[1:]+outline[:1]))/2
if area<0:outline.reverse()
w=max(v.x for v in outline)-min(v.x for v in outline);h=max(v.y for v in outline)-min(v.y for v in outline)
assert abs(w-manifest['screen_dimensions']['width'])<1e-5 and abs(h-manifest['screen_dimensions']['height'])<1e-5
phone_collection=body.users_collection[0].name;bodyname=body.name;faceidx=face.index
# Hash exactly as Task 01, including UVs and material slot bindings.
def meshhash(o):
 me=o.data
 return hashlib.sha256(repr(([tuple(v.co) for v in me.vertices],[(tuple(p.vertices),p.material_index) for p in me.polygons],[[tuple(x.uv) for x in l.data] for l in me.uv_layers],[x.name if x else None for x in me.materials])).encode()).hexdigest()
bodyhash=meshhash(body)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.unit_settings.system=manifest['units']['system'];scene.unit_settings.scale_length=manifest['units']['scale_length']
asset=bpy.data.collections.new('ASSET_TouchscreenLayers');scene.collection.children.link(asset)
oled=bpy.data.collections.new('SCREEN_OLED');asset.children.link(oled)
sensorrefs=bpy.data.collections.new('SENSOR_IntegrationPoints');asset.children.link(sensorrefs)
labels=bpy.data.collections.new('SCREEN_EducationalLabels');asset.children.link(labels)
studio=bpy.data.collections.new('PREVIEW_TouchscreenStudio');scene.collection.children.link(studio)
def empty(name,parent=None,collection=asset):
 o=bpy.data.objects.new(name,None);collection.objects.link(o);o.parent=parent;o.empty_display_size=w*.06;return o
root=empty('SCREEN_AssemblyRoot');root.matrix_world=frame;root['scientific_scope']='Conceptual modern capacitive OLED. Five functional regions are separated for teaching; real devices can integrate touch into the OLED stack. Not an Apple manufacturing diagram.'
control=empty('SCREEN_ExplodeControl',root)
for key,val in [('explode_factor',0.),('explode_distance',h*.14),('show_labels',False),('layer_opacity',1.),('preview_section_enabled',False)]:control[key]=val
for k in ['explode_factor','layer_opacity']:control.id_properties_ui(k).update(min=0.,max=1.)
control.id_properties_ui('explode_distance').update(min=0.,max=h,description='Illustrative separation per functional region in source Blender units; not physical layer spacing')
control['notes']='All movement is root-local +Z. OLED emission/substrate remain a subassembly. No animation keyframes are created.'

def driver(target,path,index=None,expression='',props=()):
 f=target.driver_add(path) if index is None else target.driver_add(path,index);d=f.driver;d.type='SCRIPTED'
 for variable,prop in props:
  v=d.variables.new();v.name=variable;v.targets[0].id=control;v.targets[0].data_path='["'+prop+'"]'
 d.expression=expression;return f

def zdriver(ob,base,rank):driver(ob,'location',2,f'{base}+{rank}*max(d,0)*(min(max(f,0),1)**2)*(3-2*min(max(f,0),1))',[('d','explode_distance'),('f','explode_factor')])

def mat(name,col,rough,trans=0.,ior=1.45,emission=0.):
 m=bpy.data.materials.new(name);m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Transmission Weight'].default_value=trans;p.inputs['IOR'].default_value=ior
 if emission:p.inputs['Emission Color'].default_value=(.12,.16,.19,1);p.inputs['Emission Strength'].default_value=emission
 tr=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader');out=ns.new('ShaderNodeOutputMaterial');m.node_tree.links.new(tr.outputs[0],mix.inputs[1]);m.node_tree.links.new(p.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs['Surface']);driver(mix.inputs[0],'default_value',expression='min(max(o,0),1)',props=[('o','layer_opacity')]);m.diffuse_color=(*col,1);return m
materials={
 'cover':mat('MAT_CoverGlass',(.91,.96,.98),.075,.98,1.46),
 'sensor':mat('MAT_TouchSensor',(.31,.70,.73),.10,.94,1.42),
 'bond':mat('MAT_OpticalBonding',(.92,.97,.96),.055,.98,1.34),
 'oled':mat('MAT_OLED',(.008,.014,.019),.34,emission=.035),
 'substrate':mat('MAT_OLED_Substrate',(.043,.055,.068),.48),
 'backing':mat('MAT_DisplayBacking',(.045,.055,.066),.65),
 'edge':mat('MAT_CoverGlass_Edge',(.55,.77,.79),.10,.93,1.46)}
# New editable base polygons, Solidify thickness and small inward bevels; no applied transforms.
layer_specs=[];top=0.
data=[('SCREEN_CoverGlass',.006,'cover',5,'A  COVER GLASS'),('SCREEN_TouchSensor',.001,'sensor',4,'B  TOUCH SENSOR'),('SCREEN_OpticalBonding',.0015,'bond',3,'C  OPTICAL BONDING'),('SCREEN_OLED_Emission',.00075,'oled',2,'D  OLED DISPLAY STACK'),('SCREEN_OLED_Substrate',.0015,'substrate',2,None),('SCREEN_DisplayBacking',.003,'backing',1,'E  DISPLAY BACKING')]
oledroot=empty('SCREEN_OLED_Root',root,oled);zdriver(oledroot,0,2)
layerobs=[]
for name,tratio,mkey,rank,label in data:
 thickness=h*tratio;me=bpy.data.meshes.new(name+'_Footprint');me.from_pydata(outline,[],[list(range(len(outline)))]);me.update();ob=bpy.data.objects.new(name,me);(oled if mkey in ['oled','substrate'] else asset).objects.link(ob);ob.parent=oledroot if mkey in ['oled','substrate'] else root;ob.data.materials.append(materials[mkey])
 if mkey=='cover':ob.data.materials.append(materials['edge'])
 sol=ob.modifiers.new('Editable conceptual thickness','SOLIDIFY');sol.thickness=thickness;sol.offset=-1.;sol.use_even_offset=True
 if mkey=='cover':sol.material_offset_rim=1
 bevel=ob.modifiers.new('Polished micro edge','BEVEL');bevel.width=min(thickness*.18,w*.00065);bevel.segments=3;bevel.limit_method='ANGLE';bevel.angle_limit=.35
 if mkey in ['oled','substrate']:ob.location.z=top
 else:zdriver(ob,top,rank)
 ob['rest_front_z']=top;ob['conceptual_thickness']=thickness;ob['explode_rank']=rank;ob['footprint_source']=bodyname+': polygon '+str(faceidx)
 layer_specs.append({'name':name,'rest_top':top,'thickness':thickness,'explode_rank':rank,'material':materials[mkey].name,'label':label});layerobs.append(ob);top-=thickness
# Actual sensor midpoint; all references are children of the sensor, including future grids.
sensor=bpy.data.objects['SCREEN_TouchSensor'];sensor_thickness=layer_specs[1]['thickness']
for short,xy in [('Center',(0,0))]+[(k,(v[0],v[1])) for k,v in manifest['screen_corners'].items()]:
 ob=empty('SENSOR_'+short,sensor,sensorrefs);ob.location=(xy[0],xy[1],-sensor_thickness/2);ob['plane']='sensor midplane';ob['units']='source Blender units'
normal=empty('SENSOR_Normal',sensor,sensorrefs);normal.location.z=-sensor_thickness/2;normal.empty_display_type='SINGLE_ARROW';normal['direction']=[0,0,1]
# Append only the prepared phone and its reference hierarchy into a preview collection.
with bpy.data.libraries.load(str(phone),link=False) as (src,dst):dst.collections=[phone_collection,'TOUCHSCREEN_Reference']
phonepreview=bpy.data.collections.new('PREVIEW_ExistingPhone');scene.collection.children.link(phonepreview)
for c in dst.collections:
 if c:phonepreview.children.link(c)
body=bpy.data.objects[bodyname]
# Preview-only, reversible face mask. Source mesh/UV/material datablock remains unchanged.
ng=bpy.data.node_groups.new('PREVIEW_Only_OriginalDisplayMask','GeometryNodeTree');ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
inp=ng.nodes.new('NodeGroupInput');out=ng.nodes.new('NodeGroupOutput');idx=ng.nodes.new('GeometryNodeInputIndex');compare=ng.nodes.new('ShaderNodeMath');compare.operation='COMPARE';compare.inputs[1].default_value=faceidx;compare.inputs[2].default_value=.1;delete=ng.nodes.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ONLY_FACE'
ng.links.new(inp.outputs['Geometry'],delete.inputs['Geometry']);ng.links.new(idx.outputs['Index'],compare.inputs[0]);ng.links.new(compare.outputs[0],delete.inputs['Selection']);ng.links.new(delete.outputs['Geometry'],out.inputs['Geometry']);mod=body.modifiers.new('PREVIEW_ONLY_hide_original_wallpaper_face','NODES');mod.node_group=ng
assert meshhash(body)==bodyhash
# Reversible preview section, after Solidify and before the final bevel.
cut_y=-h*.24
bpy.ops.mesh.primitive_cube_add(size=1);cutter=bpy.context.object
for c in list(cutter.users_collection):c.objects.unlink(cutter)
studio.objects.link(cutter);cutter.name='PREVIEW_SectionVolume';cutter.parent=root;cutter.location=(0,(cut_y+h*2)/2,h);cutter.scale=(w*4,h*2-cut_y,h*8);cutter.hide_render=True;cutter.display_type='WIRE';cutter.hide_set(True)
for ob in layerobs:
 bo=ob.modifiers.new('PREVIEW_ONLY_reversible_section','BOOLEAN');bo.operation='INTERSECT';bo.solver='EXACT';bo.object=cutter
 driver(bo,'show_render',expression='s',props=[('s','preview_section_enabled')]);driver(bo,'show_viewport',expression='s',props=[('s','preview_section_enabled')])
# Studio cameras.
def aim(ob,target,up=(0,1,0)):
 back=(ob.location-Vector(target)).normalized();r=Vector(up).cross(back).normalized();u=back.cross(r);ob.rotation_euler=Matrix((r,u,back)).transposed().to_euler()
def camera(name,pos,target,scale,up=(0,1,0)):
 d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);studio.objects.link(ob);ob.location=Vector(pos);aim(ob,target,up);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=h*100;return ob
cam_a=camera('PREVIEW_03_Assembled',(h*.8,-h*.6,h*2.8),(0,0,0),h*1.24)
cam_e=camera('PREVIEW_03_Exploded',(h*1.8,-h*1.6,h*2.0),(.4,0,h*.35),h*1.8)
cam_m=camera('PREVIEW_03_Macro',(w*.42,-h*1.9,h*.48),(w*.42,cut_y,.17),h*.30,(0,0,1))
for name,pos,energy,size in [('Key',(-h,-h,h*.9),650,h*.9),('Fill',(h,h*.7,h*.8),180,h),('Edge',(-h*.5,h,h*.5),450,h*.8)]:
 d=bpy.data.lights.new('PREVIEW_03_'+name,'AREA');ob=bpy.data.objects.new(d.name,d);studio.objects.link(ob);ob.location=pos;aim(ob,(0,0,h*.3));d.energy=energy;d.shape='DISK';d.size=size
world=bpy.data.worlds.new('PREVIEW_03_StudioWorld');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.055,.073,.098,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.3;scene.world=world
# Labels are educational annotations, not parts of the hardware.
labelmat=bpy.data.materials.new('MAT_EducationalLabel');labelmat.use_nodes=True;lp=next(n for n in labelmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');lp.inputs['Base Color'].default_value=(.7,.86,.91,1);lp.inputs['Roughness'].default_value=.7;lp.inputs['Emission Color'].default_value=(.7,.86,.91,1);lp.inputs['Emission Strength'].default_value=.65
labelobs=[]
for spec in layer_specs:
 if not spec['label']:continue
 parent=bpy.data.objects[spec['name']];text=bpy.data.curves.new('Annotation','FONT');text.body=spec['label'];text.size=w*.055;text.extrude=0;text.space_character=1.08;ob=bpy.data.objects.new('LABEL_'+spec['name'].replace('SCREEN_',''),text);labels.objects.link(ob);ob.parent=parent;ob.location=(w*.76,(spec['explode_rank']-3)*h*.09,.01);text.materials.append(labelmat);con=ob.constraints.new('COPY_ROTATION');con.target=cam_e
 driver(ob,'hide_render',expression='not (s and f>0.08)',props=[('s','show_labels'),('f','explode_factor')]);driver(ob,'hide_viewport',expression='not (s and f>0.08)',props=[('s','show_labels'),('f','explode_factor')]);labelobs.append(ob)
 curve=bpy.data.curves.new('LayerLeader','CURVE');curve.dimensions='3D';curve.bevel_depth=w*.0009;curve.bevel_resolution=2;sp=curve.splines.new('POLY');sp.points.add(1)
 for p,v in zip(sp.points,[(w*.50,(spec['explode_rank']-3)*h*.09,.005,1),(w*.72,(spec['explode_rank']-3)*h*.09,.005,1)]):p.co=v
 leader=bpy.data.objects.new(ob.name+'_Leader',curve);labels.objects.link(leader);leader.parent=parent;curve.materials.append(labelmat);driver(leader,'hide_render',expression='not (s and f>0.08)',props=[('s','show_labels'),('f','explode_factor')])
# Annotation cards sit just in front of the glyphs' projected anchors; they are
# educational graphics rather than hardware. This keeps callouts readable through glass.
cardmat=bpy.data.materials.new('MAT_AnnotationCard');cardmat.use_nodes=True
cp=next(n for n in cardmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');cp.inputs['Base Color'].default_value=(.009,.016,.023,1);cp.inputs['Roughness'].default_value=1.;cp.inputs['Emission Color'].default_value=(.009,.016,.023,1);cp.inputs['Emission Strength'].default_value=.7
for textob in labelobs:
 textob.visible_shadow=False;width=len(textob.data.body)*textob.data.size*.58
 me=bpy.data.meshes.new(textob.name+'_CardMesh');me.from_pydata([(-.025,-.03,-.004),(width+.035,-.03,-.004),(width+.035,textob.data.size*.9,-.004),(-.025,textob.data.size*.9,-.004)],[],[(0,1,2,3)]);me.update()
 card=bpy.data.objects.new(textob.name+'_Card',me);labels.objects.link(card);card.parent=textob;me.materials.append(cardmat);card.visible_shadow=False
 driver(card,'hide_render',expression='not (s and f>0.08)',props=[('s','show_labels'),('f','explode_factor')])
# A preview-only section light brings out the transparent cut edges.
d=bpy.data.lights.new('PREVIEW_03_SectionFill','AREA');ob=bpy.data.objects.new(d.name,d);studio.objects.link(ob);ob.location=(w*.4,-h*1.1,h*.4);aim(ob,(w*.4,cut_y,.2));d.energy=160;d.size=h*.5
driver(ob,'hide_render',expression='not s',props=[('s','preview_section_enabled')])
# Metadata stored inside the reusable blend, allowing validation without external assumptions.
cfg={'layers':layer_specs,'footprint':[list(v) for v in outline],'source_plane_residual':plane_residual,'dependency_sha256':hashes,'phone_body_object':bodyname,'source_body_mesh_hash':bodyhash,'material_names':[m.name for m in materials.values()]};root['assembly_spec']=json.dumps(cfg)
notes=bpy.data.texts.new('03_README');notes.write(root['scientific_scope']+'\nThicknesses are illustrative ratios of the measured source footprint; units remain uncalibrated. Front surface is SCREEN_CoverGlass local Z=0. Extracted outline retains all rounded corners and the actual camera notch.\nExplode controller smoothsteps 0..1, local +Z only. OLED sublayers move together. Sensor references follow the sensor midpoint. layer_opacity affects every layer via transparent/Principled mix.\nPreview phone is an appended working copy. Its original wallpaper face is hidden by a reversible Geometry Nodes modifier; mesh/UV/material data is unchanged. Disable PREVIEW_ONLY_hide_original_wallpaper_face to restore it. Preview section booleans default OFF. Original phone/hand blend files are never saved.\nScientific reference: https://global.samsungdisplay.com/31445\nNo electrodes, fields, home screen UI, pixels or timeline animation.\n')
for fname in ['03_build_touchscreen_layers.py','03_validate_touchscreen_layers.py']:
 text=bpy.data.texts.new(fname);text.write((BASE/'scripts'/fname).read_text())
scene.render.engine='CYCLES';scene.cycles.samples=24 if FINAL else 12;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.05;scene.cycles.adaptive_min_samples=4;scene.cycles.use_denoising=True;scene.cycles.max_bounces=16;scene.cycles.transmission_bounces=12;scene.cycles.transparent_max_bounces=12;scene.render.resolution_x=720 if FINAL else 270;scene.render.resolution_y=1280 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
proof=BASE/'previews' if FINAL else BASE/'_build/touchscreen_proofs';proof.mkdir(parents=True,exist_ok=True)
# Camera-attached captions, separated from reusable hardware collection.
huds=[]
for name in ['Title','Subtitle','Footer']:
 d=bpy.data.curves.new('Caption_'+name,'FONT');ob=bpy.data.objects.new('PREVIEW_03_'+name,d);studio.objects.link(ob);d.materials.append(labelmat);huds.append(ob)
def refresh():control.update_tag();scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
def fit_camera(cam):
 points=[]
 for ob in list(phonepreview.all_objects)+layerobs+labelobs:
  if ob.type not in ['MESH','FONT'] or ob.hide_render:continue
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());points.extend(ev.matrix_world@Vector(c) for c in ev.bound_box)
 inv=cam.matrix_world.inverted();q=[inv@p for p in points];lo=[min(p[i] for p in q) for i in [0,1]];hi=[max(p[i] for p in q) for i in [0,1]];rot=cam.matrix_world.to_3x3();cam.location+=rot@Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,0));cam.data.ortho_scale=max((hi[1]-lo[1])*1.25,(hi[0]-lo[0])/(9/16)*1.14);bpy.context.view_layer.update()
def render(cam,factor,name,title,subtitle,section=False):
 control['explode_factor']=factor;control['preview_section_enabled']=section;control['show_labels']=not section and factor>.08;refresh();scene.camera=cam
 for ob in labelobs:
  ob.constraints[0].target=cam
  rank=bpy.data.objects[ob.parent.name]['explode_rank'];push=root.matrix_world.to_3x3().inverted()@(cam.matrix_world.to_3x3().col[2]*(h*1.6));ob.location=Vector((w*.76,(rank-3)*h*.09,.01))+push
 bpy.context.view_layer.update()
 if not section:fit_camera(cam)
 for i,(ob,text) in enumerate(zip(huds,[title,subtitle,'Conceptual OLED assembly | illustrative thickness and spacing'])):
  ob.parent=cam;ob.rotation_euler=(0,0,0);scale=cam.data.ortho_scale;ob.data.body=text;ob.data.size=scale*([.025,.014,.011][i]);ob.location=(-scale*(9/16)*.44,scale*([.455,.415,-.47][i]),-h*.7)
 scene.render.filepath=str(proof/(name+'.png'))
 if '--reuse-previews' not in sys.argv:
  print('RENDER_START',name,flush=True);bpy.ops.render.render(write_still=True)
# Validate the live scene BEFORE saving or final rendering.
spec=importlib.util.spec_from_file_location('validate_touchscreen',BASE/'scripts/03_validate_touchscreen_layers.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);validation=v.validate_layers(False)
render(cam_a,0.,'03_assembled','TOUCHSCREEN / ASSEMBLED','Measured source footprint | neutral OLED display')
render(cam_e,.5,'03_exploded_half','TOUCHSCREEN / HALF EXPLODED','Explode factor 0.5 | functional regions separated')
render(cam_e,1.,'03_exploded_full','TOUCHSCREEN / FULL EXPLODED','Explode factor 1.0 | no electrode network yet')
render(cam_m,.15,'03_macro_cutaway','MACRO / EDGE SECTION','Reversible preview cut | enlarged separation',True)
# Save reusable asset in assembled mode with no destructive section active.
control['explode_factor']=0.;control['show_labels']=False;control['preview_section_enabled']=False;refresh();scene.camera=cam_a
for ob in labelobs:
 ob.constraints[0].target=cam_a
 rank=ob.parent['explode_rank'];push=root.matrix_world.to_3x3().inverted()@(cam_a.matrix_world.to_3x3().col[2]*(h*1.6));ob.location=Vector((w*.76,(rank-3)*h*.09,.01))+push
# Default HUD matches assembled camera rather than the last macro render.
for i,(ob,text) in enumerate(zip(huds,['TOUCHSCREEN / ASSEMBLED','Measured source footprint | neutral OLED display','Conceptual OLED assembly | illustrative thickness and spacing'])):
 ob.parent=cam_a;ob.rotation_euler=(0,0,0);scale=cam_a.data.ortho_scale;ob.data.body=text;ob.data.size=scale*([.025,.014,.011][i]);ob.location=(-scale*(9/16)*.44,scale*([.455,.415,-.47][i]),-h*.7)
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/03_touchscreen_layers.blend'))
 validation=v.validate_layers(False)
 manifest['touchscreen_layers']={'file':'assets/03_touchscreen_layers.blend','blender_version':bpy.app.version_string,'asset_collection':asset.name,'collections':[asset.name,oled.name,sensorrefs.name,labels.name],'assembly_root':root.name,'coordinate_system':{'X':'screen width','Y':'screen height','Z':'outward normal','matrix_world':[list(r) for r in root.matrix_world]},'screen_dimensions':{'width':w,'height':h,'units':'unchanged, uncalibrated source Blender units'},'footprint':{'method':'Exact extraction of existing image-textured display polygon, flattened within floating-point tolerance','source_object':bodyname,'source_polygon_index':faceidx,'vertices':[list(v) for v in outline],'notch_preserved':True,'rounded_corners_preserved':True,'plane_residual':plane_residual},'front_to_back_order':[s['name'] for s in layer_specs],'layers':[{**s,'matrix_local_assembled':[list(r) for r in bpy.data.objects[s['name']].matrix_local]} for s in layer_specs],'explode_controller':control.name,'explode_properties':{k:control[k] for k in ['explode_factor','explode_distance','show_labels','layer_opacity','preview_section_enabled']},'explode_behavior':'smoothstep(explode_factor) * explode_distance * rank, root local +Z; OLED sublayers move together','sensor_integration_points':{o.name:{'parent':o.parent.name,'matrix_local':[list(r) for r in o.matrix_local]} for o in sensorrefs.objects},'scientific_scope':root['scientific_scope'],'scientific_reference':'https://global.samsungdisplay.com/31445','thickness_policy':'Illustrative ratios of actual measured footprint; no proprietary layer dimensions claimed','hand_contact_inspection':hand_info,'dependencies':{'files_sha256':hashes,'phone_preview':'Appended working copy with reversible GN source-display mask; original mesh/UV/material datablock unchanged','textures':'Existing phone image remains packed; new materials are procedural and texture-free'},'validation':validation,'preview_engine':scene.render.engine,'preview_resolution':[scene.render.resolution_x,scene.render.resolution_y],'previews':['previews/'+n+'.png' for n in ['03_assembled','03_exploded_half','03_exploded_full','03_macro_cutaway']]}
 mp.write_text(json.dumps(manifest,indent=2));(BASE/'_build/touchscreen_validation.json').write_text(json.dumps(validation,indent=2))
assert all(sha(Path(p))==value for p,value in hashes.items());print('TASK03_COMPLETE',w,h,len(outline),validation['passed'])




