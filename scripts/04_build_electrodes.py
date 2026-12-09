"""Task 04 builder. Existing assets are read-only inputs.
blender -b --python scripts/04_build_electrodes.py [-- --final]
Default renders low-resolution proofs; --final saves the new asset and final images.
Conceptual split-level diamond sensor: not an Apple layout or physical simulation.
"""
import bpy,json,hashlib,math,sys,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
import argparse
parser=argparse.ArgumentParser(description='Build a conceptual split-level electrode sensor');parser.add_argument('--final',action='store_true');parser.add_argument('--reuse-previews',action='store_true');parser.add_argument('--tx-count',type=int,default=12);parser.add_argument('--rx-count',type=int,default=20);options=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);assert 8<=options.tx_count<=24 and 12<=options.rx_count<=40,'Supported readable range: 8..24 TX, 12..40 RX'
BASE=Path(__file__).resolve().parents[1];MP=BASE/'asset_manifest.json';manifest=json.loads(MP.read_text());FINAL=options.final
files=[BASE/'assets/01_existing_iphone_prepared.blend',BASE/'assets/02_human_hand.blend',BASE/manifest['touchscreen_layers']['file'],Path(manifest['source']['path'])]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p):sha(p) for p in files}
bpy.ops.wm.open_mainfile(filepath=str(files[2]));scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();layerinfo=manifest['touchscreen_layers'];screenroot=bpy.data.objects[layerinfo['assembly_root']];explode=bpy.data.objects[layerinfo['explode_controller']]
sensor=bpy.data.objects[next(s['name'] for s in layerinfo['layers'] if s['material']=='MAT_TouchSensor')];source_refs=bpy.data.collections['SENSOR_IntegrationPoints'];anchor=next((o for o in source_refs.objects if o.name.endswith('_Center')),None)
if anchor is None:
 anchor=bpy.data.objects.new('ELECTRODE_SensorAdapter',None);scene.collection.objects.link(anchor);anchor.parent=sensor;anchor.location.z=-sensor.modifiers[0].thickness/2
# Actual evaluated bounds: source modifiers remain untouched.
ev=sensor.evaluated_get(dg);me=ev.to_mesh();vs=[sensor.matrix_world.inverted()@(ev.matrix_world@v.co) for v in me.vertices];ev.to_mesh_clear();w=max(v.x for v in vs)-min(v.x for v in vs);h=max(v.y for v in vs)-min(v.y for v in vs);st=max(v.z for v in vs)-min(v.z for v in vs)
assert abs(w-layerinfo['screen_dimensions']['width'])<1e-5
footprint=[[v.co.x,v.co.y] for v in sensor.data.vertices];nTX=options.tx_count;nRX=options.rx_count

def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
source_meshes={o.name:meshhash(o) for o in bpy.data.objects if o.type=='MESH'}
source_materials={o.name:[m.name if m else None for m in o.data.materials] for o in bpy.data.objects if o.type=='MESH'}
# Hide old Task 03 studio/captions in this new file only; source material assignments remain intact.
for cname in ['PREVIEW_TouchscreenStudio','SCREEN_EducationalLabels']:
 if cname in bpy.data.collections:bpy.data.collections[cname].hide_render=True
asset=bpy.data.collections.new('ASSET_CapacitiveElectrodes');scene.collection.children.link(asset);cols={}
for suffix in ['Substrate','TX','RX','Insulation','Traces','Integration','Controls']:
 c=bpy.data.collections.new('ELECTRODE_'+suffix);asset.children.link(c);cols[suffix]=c
studio=bpy.data.collections.new('PREVIEW_04_Studio');scene.collection.children.link(studio)
def empty(name,parent=None,col=None):
 o=bpy.data.objects.new(name,None);(col or cols['Integration']).objects.link(o);o.parent=parent;o.empty_display_size=w*.018;return o
root=empty('ELECTRODE_AssemblyRoot',anchor);root['capacitive_electrode_asset']=True
ctrl=empty('ELECTRODE_AnimationControl',root,cols['Controls'])
props={'show_grid':1.,'tx_visibility':1.,'rx_visibility':1.,'grid_highlight':0.,'touch_x':.5,'touch_y':.5,'touch_strength':0.,'sensor_detail_level':1,'focus_node':-1,'grid_opacity':.16,'educational_contrast':0.,'separation_exaggeration':1.,'thickness_exaggeration':1.,'show_annotations':True,'touch_radius':w/nTX*1.8}
for key,val in props.items():ctrl[key]=val
for key in ['show_grid','tx_visibility','rx_visibility','grid_highlight','touch_x','touch_y','touch_strength','grid_opacity','educational_contrast']:ctrl.id_properties_ui(key).update(min=0.,max=1.)
ctrl.id_properties_ui('sensor_detail_level').update(min=0,max=2)
ctrl.id_properties_ui('focus_node').update(min=-1,max=nTX*nRX-1,description='-1 full sensor; non-negative isolates one TX/RX pair for educational inspection')
for key in ['separation_exaggeration','thickness_exaggeration']:ctrl.id_properties_ui(key).update(min=1.,max=80.,description='Educational macro exaggeration only; default 1 fits the existing sensor')
for fam,count in [('tx',nTX),('rx',nRX)]:
 for i in range(count):key=f'{fam}_{i:02d}_highlight';ctrl[key]=0.;ctrl.id_properties_ui(key).update(min=0.,max=1.)

def driver(target,path,index=None,expression='',variables=()):
 f=target.driver_add(path) if index is None else target.driver_add(path,index);d=f.driver;d.type='SCRIPTED'
 for name,key in variables:
  v=d.variables.new();v.name=name;v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]'
 d.expression=expression;return f

def newmat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();return m

def channelmat(name,color,highlight):
 m=newmat(name);ns=m.node_tree.nodes;L=m.node_tree.links;p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Metallic'].default_value=.28;p.inputs['Roughness'].default_value=.32;p.inputs['Transmission Weight'].default_value=.12
 info=ns.new('ShaderNodeObjectInfo');split=ns.new('ShaderNodeSeparateColor');L.new(info.outputs['Color'],split.inputs[0]);a=ns.new('ShaderNodeMixRGB');a.inputs[1].default_value=(.065,.085,.095,1);a.inputs[2].default_value=(*color,1);L.new(split.outputs[1],a.inputs[0]);b=ns.new('ShaderNodeMixRGB');L.new(a.outputs[0],b.inputs[1]);b.inputs[2].default_value=(*highlight,1);L.new(split.outputs[0],b.inputs[0]);L.new(b.outputs[0],p.inputs['Base Color']);L.new(b.outputs[0],p.inputs['Emission Color']);mul=ns.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.22;L.new(split.outputs[0],mul.inputs[0]);L.new(mul.outputs[0],p.inputs['Emission Strength'])
 tr=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader');out=ns.new('ShaderNodeOutputMaterial');L.new(info.outputs['Alpha'],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0]);m['purpose']='Shared per-channel Object Info color/alpha; no individual material copies';return m
TXmat=channelmat('MAT_Electrode_TX',(.055,.42,.58),(.12,.72,.90));RXmat=channelmat('MAT_Electrode_RX',(.66,.29,.055),(.95,.57,.12))
inactive=newmat('MAT_Electrode_Inactive');p=inactive.node_tree.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.04,.06,.075,1);p.inputs['Roughness'].default_value=.65;out=inactive.node_tree.nodes.new('ShaderNodeOutputMaterial');inactive.node_tree.links.new(p.outputs[0],out.inputs[0])
insmat=newmat('MAT_Electrode_Insulator');ns=insmat.node_tree.nodes;L=insmat.node_tree.links;p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.40,.35,.47,1);p.inputs['Roughness'].default_value=.21;p.inputs['Transmission Weight'].default_value=.62;p.inputs['IOR'].default_value=1.42;tr=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62;L.new(tr.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);out=ns.new('ShaderNodeOutputMaterial');L.new(mix.outputs[0],out.inputs[0])
# Shared functional planes: no constraint plus parent duplication.
sep=st*.55;conduct=st*.06;txplane=empty('ELECTRODE_TX_Plane',root);rxplane=empty('ELECTRODE_RX_Plane',root)
for plane,sign in [(txplane,-1),(rxplane,1)]:driver(plane,'location',2,expression=f'{sign*sep/2}*max(s,1)',variables=[('s','separation_exaggeration')])

def polygon_object(name,points,col,parent,mat):
 points=[(float(x),float(y)) for x,y in points];clean=[]
 for p in points:
  if not clean or math.dist(p,clean[-1])>1e-9:clean.append(p)
 if math.dist(clean[0],clean[-1])<1e-9:clean.pop()
 area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(clean,clean[1:]+clean[:1]))
 if area<0:clean.reverse()
 me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata([(x,y,0) for x,y in clean],[],[list(range(len(clean)))]);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=parent;o.data.materials.append(mat);return o
reference=polygon_object('ELECTRODE_ReferenceSurface',footprint,cols['Substrate'],root,inactive);reference.hide_render=True;reference.hide_set(True);reference.display_type='WIRE';reference['source']=sensor.name;reference['not_a_visible_layer']=True
xs=[(-.40+ .80*i/(nTX-1))*w for i in range(nTX)];ys=[(-.42+.84*j/(nRX-1))*h for j in range(nRX)];px=xs[1]-xs[0];py=ys[1]-ys[0];neck=.075*min(px,py);wire=.008*min(px,py);port_tx=-h*.47;port_rx=-h*.465

def profile_values(centers,half_long,half_cross,a,b,extra=()):
 values={a,b,*extra}
 for c in centers:
  for v in [c-half_long,c-half_long*(1-neck/(2*half_cross)),c,c+half_long*(1-neck/(2*half_cross)),c+half_long]:
   if a<v<b:values.add(v)
 return sorted(values)
def width_at(u,centers,hl,hc):return max([neck/2]+[hc*max(0.,1-abs(u-c)/hl) for c in centers])
channels={'TX':[],'RX':[]};polygons={}
for i,x in enumerate(xs):
 centers=[(a+b)/2 for a,b in zip(ys,ys[1:])];upper=ys[-1]+py*.35;u0=ys[0]-py*.32;u1=ys[0]-py*.22;values=profile_values(centers,py*.48,px*.48,port_tx,upper,[u0,u1])
 def width(y):
  base=width_at(y,centers,py*.48,px*.48)
  if y<u1:base=wire/2+(neck-wire)/2*max(0.,min(1.,(y-u0)/(u1-u0)))
  return base
 pts=[(x-width(y),y) for y in values]+[(x+width(y),y) for y in reversed(values)]
 o=polygon_object(f'ELECTRODE_TX_{i:02d}',pts,cols['TX'],txplane,TXmat);channels['TX'].append(o);polygons[o.name]=[[v.co.x,v.co.y] for v in o.data.vertices]
for j,y in enumerate(ys):
 centers=[(a+b)/2 for a,b in zip(xs,xs[1:])];a=xs[0]-px*.35;b=xs[-1]+px*.35;values=profile_values(centers,px*.48,py*.48,a,b);lane=-w*(.445+.0285*j/(nRX-1))
 lower=[(x,y-width_at(x,centers,px*.48,py*.48)) for x in values];upper=[(x,y+width_at(x,centers,px*.48,py*.48)) for x in reversed(values)]
 pts=[(lane-wire/2,port_rx),(lane+wire/2,port_rx),(lane+wire/2,y-wire/2),(a,y-wire/2)]+lower+upper+[(a,y+wire/2),(lane-wire/2,y+wire/2)]
 o=polygon_object(f'ELECTRODE_RX_{j:02d}',pts,cols['RX'],rxplane,RXmat);channels['RX'].append(o);polygons[o.name]=[[v.co.x,v.co.y] for v in o.data.vertices]
for family,obs in channels.items():
 for i,o in enumerate(obs):
  cols['Traces'].objects.link(o);o['electrical_family']=family;o['channel_index']=i;o['conductive_trace_integrated']=True;o['local_polygon']=json.dumps(polygons[o.name])
  sol=o.modifiers.new('Conductive film thickness','SOLIDIFY');sol.offset=0.;driver(sol,'thickness',expression=f'min({conduct}*max(t,1),{sep}*max(s,1)*0.35)',variables=[('t','thickness_exaggeration'),('s','separation_exaggeration')]);driver(sol,'show_render',expression='d>=1',variables=[('d','sensor_detail_level')]);driver(sol,'show_viewport',expression='d>=1',variables=[('d','sensor_detail_level')])
  bevel=o.modifiers.new('Macro polished film edge','BEVEL');bevel.width=conduct*.18;bevel.segments=2;driver(bevel,'show_render',expression='d>=2',variables=[('d','sensor_detail_level')]);driver(bevel,'show_viewport',expression='d>=2',variables=[('d','sensor_detail_level')])
  focus_expr='g<=0 or (f>=0 and '+(f'floor(f/{nRX})!={i}' if family=='TX' else f'f%{nRX}!={i}')+')'
  driver(o,'hide_render',expression=focus_expr,variables=[('f','focus_node'),('g','show_grid')]);driver(o,'hide_viewport',expression=focus_expr,variables=[('f','focus_node'),('g','show_grid')])
  variables=[('m',f'{family.lower()}_{i:02d}_highlight'),('g','grid_highlight')];driver(o,'color',0,'max(m,g)',variables);driver(o,'color',1,'e',[('e','educational_contrast')]);o.color[2]=0.
  driver(o,'color',3,'max(0,min(1,s*v*max(o,0.94*max(m,g))))',[('s','show_grid'),('v',family.lower()+'_visibility'),('o','grid_opacity'),('m',f'{family.lower()}_{i:02d}_highlight'),('g','grid_highlight')])
# Connector references terminate actual coherent conductors; no controller chip.
connector=empty('ELECTRODE_ControllerConnector',root);connector.location=(0,port_rx,0);connector.empty_display_type='CUBE';connector.empty_display_size=w*.045;connector['description']='Conceptual connector region: separate TX and RX banks, not a controller chip'
for family,obs in channels.items():
 for i,o in enumerate(obs):
  ref=empty(f'PORT_{family}{i:02d}',txplane if family=='TX' else rxplane);ref.location=(xs[i],port_tx,0) if family=='TX' else (-w*(.445+.0285*i/(nRX-1)),port_rx,0);ref['channel']=o.name;ref['electrical_family']=family
# Logical 240-node matrix and a single batched visual marker mesh.
nodeinfo=[];marker_vs=[];marker_fs=[];NSEG=16;radius=min(px,py)*.19
for i,x in enumerate(xs):
 for j,y in enumerate(ys):
  name=f'NODE_TX{i:02d}_RX{j:02d}';ob=empty(name,root);ob.location=(x,y,0);ob.empty_display_size=min(px,py)*.055;ob['unique_id']=name;ob['tx_channel']=channels['TX'][i].name;ob['rx_channel']=channels['RX'][j].name;ob['local_coordinate']=[x,y,0.];ob['nominal_visual_highlight_weight']=0.;ob['touch_proximity_visualization_weight']=0.;ob.id_properties_ui('nominal_visual_highlight_weight').update(min=0.,max=1.)
  start=len(marker_vs)
  for k in range(NSEG):a=k*math.tau/NSEG;marker_vs.append((x+radius*math.cos(a),y+radius*math.sin(a),0))
  marker_fs.append(tuple(range(start,start+NSEG)));nodeinfo.append({'id':name,'tx_index':i,'rx_index':j,'tx_channel':channels['TX'][i].name,'rx_channel':channels['RX'][j].name,'local_coordinate':[x,y,0.],'marker_start':start,'marker_count':NSEG})
me=bpy.data.meshes.new('ELECTRODE_NodeHighlightMesh');me.from_pydata(marker_vs,[],marker_fs);me.update();me.attributes.new(name='nominal_weight',type='FLOAT',domain='POINT');markers=bpy.data.objects.new('ELECTRODE_NodeHighlights',me);cols['Integration'].objects.link(markers);markers.parent=rxplane;driver(markers,'location',2,expression=f'min({conduct}*max(t,1),{sep}*max(s,1)*0.35)',variables=[('t','thickness_exaggeration'),('s','separation_exaggeration')]);markers['purpose']='Non-conductive explanatory highlights; not sensor material or field effects';driver(markers,'hide_render',expression='s<=0',variables=[('s','show_grid')]);driver(markers,'hide_viewport',expression='s<=0',variables=[('s','show_grid')])
highmat=newmat('MAT_Electrode_Highlight');ns=highmat.node_tree.nodes;L=highmat.node_tree.links;attr=ns.new('ShaderNodeAttribute');attr.attribute_name='nominal_weight';tex=ns.new('ShaderNodeTexCoord');target=ns.new('ShaderNodeCombineXYZ');driver(target.inputs['X'],'default_value',expression=f'(x-0.5)*{w}',variables=[('x','touch_x')]);driver(target.inputs['Y'],'default_value',expression=f'(y-0.5)*{h}',variables=[('y','touch_y')]);distance=ns.new('ShaderNodeVectorMath');distance.operation='DISTANCE';L.new(tex.outputs['Object'],distance.inputs[0]);L.new(target.outputs[0],distance.inputs[1]);falloff=ns.new('ShaderNodeMapRange');falloff.interpolation_type='SMOOTHSTEP';falloff.clamp=True;falloff.inputs['From Min'].default_value=0.;falloff.inputs['To Min'].default_value=1.;falloff.inputs['To Max'].default_value=0.;driver(falloff.inputs['From Max'],'default_value',expression='r',variables=[('r','touch_radius')]);L.new(distance.outputs['Value'],falloff.inputs['Value']);strength=ns.new('ShaderNodeMath');strength.operation='MULTIPLY';L.new(falloff.outputs[0],strength.inputs[0]);driver(strength.inputs[1],'default_value',expression='s',variables=[('s','touch_strength')]);maximum=ns.new('ShaderNodeMath');maximum.operation='MAXIMUM';L.new(attr.outputs['Fac'],maximum.inputs[0]);L.new(strength.outputs[0],maximum.inputs[1]);visibility=ns.new('ShaderNodeMath');visibility.operation='MULTIPLY';L.new(maximum.outputs[0],visibility.inputs[0]);driver(visibility.inputs[1],'default_value',expression='s',variables=[('s','show_grid')]);p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.015,.28,.20,1);p.inputs['Roughness'].default_value=.4;p.inputs['Emission Color'].default_value=(.025,.55,.40,1);p.inputs['Emission Strength'].default_value=.45;tr=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader');L.new(visibility.outputs[0],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);out=ns.new('ShaderNodeOutputMaterial');L.new(mix.outputs[0],out.inputs[0]);markers.data.materials.append(highmat)
# Dielectric crossing windows are explanatory pieces of the existing substrate,
# not another full-screen layer. Only detail 2 educational macro makes them visible.
ivs=[];ifs=[];pad=neck*1.65;gap=sep-conduct
for node in nodeinfo:
 x,y,_=node['local_coordinate'];k=len(ivs)
 for z in [-gap/2,gap/2]:
  ivs.extend([(x-pad,y-pad,z),(x+pad,y-pad,z),(x+pad,y+pad,z),(x-pad,y+pad,z)])
 for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:ifs.append(tuple(k+i for i in face))
me=bpy.data.meshes.new('InsulationWindowsMesh');me.from_pydata(ivs,[],ifs);me.update();ins=bpy.data.objects.new('ELECTRODE_InsulationWindows',me);cols['Insulation'].objects.link(ins);ins.parent=root;me.materials.append(insmat);driver(ins,'scale',2,expression=f'({sep}*max(s,1)-min({conduct}*max(t,1),{sep}*max(s,1)*0.35))/{gap}',variables=[('s','separation_exaggeration'),('t','thickness_exaggeration')]);driver(ins,'hide_render',expression='not (d>=2 and g>0 and e>0.5)',variables=[('d','sensor_detail_level'),('g','show_grid'),('e','educational_contrast')]);driver(ins,'hide_viewport',expression='not (d>=2 and g>0 and e>0.5)',variables=[('d','sensor_detail_level'),('g','show_grid'),('e','educational_contrast')]);ins['dielectric_source']=sensor.name;ins['purpose']='Local explanatory dielectric windows at crossings, existing substrate supplies continuous isolation'
# Optional macro filter on the batched dielectric windows; no duplicated meshes.
attr=me.attributes.new(name='node_id',type='INT',domain='FACE')
for i,value in enumerate(attr.data):value.value=i//6
ng=bpy.data.node_groups.new('ELECTRODE_DielectricFocusFilter','GeometryNodeTree');ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
ns=ng.nodes;L=ng.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');a=ns.new('GeometryNodeInputNamedAttribute');a.data_type='INT';a.inputs['Name'].default_value='node_id';same=ns.new('ShaderNodeMath');same.operation='COMPARE';same.inputs[2].default_value=.1;L.new(a.outputs['Attribute'],same.inputs[0]);driver(same.inputs[1],'default_value',expression='f',variables=[('f','focus_node')]);inv=ns.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;L.new(same.outputs[0],inv.inputs[1]);active=ns.new('ShaderNodeMath');active.operation='GREATER_THAN';active.inputs[1].default_value=-.5;driver(active.inputs[0],'default_value',expression='f',variables=[('f','focus_node')]);sel=ns.new('ShaderNodeMath');sel.operation='MULTIPLY';L.new(inv.outputs[0],sel.inputs[0]);L.new(active.outputs[0],sel.inputs[1]);delete=ns.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL';L.new(inp.outputs[0],delete.inputs['Geometry']);L.new(sel.outputs[0],delete.inputs['Selection']);L.new(delete.outputs[0],out.inputs[0]);mod=ins.modifiers.new('Optional focus-node isolation','NODES');mod.node_group=ng
# Root config supports external scripts and manifest mapping without material-name coupling.
cfg={'control_object':ctrl.name,'width':w,'height':h,'sensor_thickness':st,'base_plane_separation':sep,'conductor_thickness':conduct,'tx_count':nTX,'rx_count':nRX,'tx_pitch':px,'rx_pitch':py,'tx_objects':[o.name for o in channels['TX']],'rx_objects':[o.name for o in channels['RX']],'nodes':nodeinfo,'highlight_object':markers.name,'sensor_object':sensor.name,'attachment_object':anchor.name,'screen_root':screenroot.name,'explode_controller':explode.name,'source_footprint':footprint,'polygons':polygons,'dependency_sha256':hashes,'source_mesh_hashes':source_meshes,'source_material_slots':source_materials,'insulation_object':ins.name,'reference_surface':reference.name};root['electrode_spec']=json.dumps(cfg)
# Load reusable control functions. Native shader drivers handle touch controls after reload.
spec=importlib.util.spec_from_file_location('electrode_controls',BASE/'scripts/04_electrode_controls.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
# Optional studio outline of the ORIGINAL footprint; no duplicate substrate slab.
cu=bpy.data.curves.new('PREVIEW_04_FootprintOutline','CURVE');cu.dimensions='3D';cu.bevel_depth=w*.001;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(footprint)-1)
for p,xy in zip(sp.points,footprint):p.co=(xy[0],xy[1],0,1)
sp.use_cyclic_u=True;outline=bpy.data.objects.new('PREVIEW_04_FootprintOutline',cu);studio.objects.link(outline);outline.parent=root;cu.materials.append(inactive)
# New studio cameras and lights; original lights remain in their hidden studio collection.
def aim(ob,target,up=(0,1,0)):
 back=(ob.location-Vector(target)).normalized();r=Vector(up).cross(back).normalized();u=back.cross(r);ob.rotation_euler=Matrix((r,u,back)).transposed().to_euler()
def cam(name,pos,target,scale,ortho=True,up=(0,1,0)):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=Vector(pos);aim(o,target,up);d.type='ORTHO' if ortho else 'PERSP';d.ortho_scale=scale;d.lens=48;d.sensor_fit='AUTO' if ortho else 'HORIZONTAL';d.clip_start=.0001;d.clip_end=h*100;return o
bpy.context.view_layer.update();origin=root.matrix_world.translation.copy()
fullcam=cam('PREVIEW_04_GridCamera',origin+Vector((0,0,h*2)),origin,h*1.28)
intcam=cam('PREVIEW_04_IntegratedCamera',Vector((h*.6,-h*.4,h*2)),Vector((0,0,0)),h*1.2,False)
expcam=cam('PREVIEW_04_ExplodedCamera',Vector((h*1.8,-h*1.6,h*2)),Vector((0,0,h*.35)),h*1.8,False)
center_node=nodeinfo[(nTX//2)*nRX+nRX//2];macrocenter=root.matrix_world@Vector(center_node['local_coordinate']);macrocam=cam('PREVIEW_04_CrossingCamera',macrocenter+Vector((px*2,-py*1.8,px*2.4)),macrocenter,py*2.5,True,(0,0,1))
nodecam=cam('PREVIEW_04_NodeCamera',macrocenter+Vector((0,0,h*2)),macrocenter,py*9)
for name,pos,power,size in [('Key',(-h,-h,h*1.5),700,h),('Fill',(h,h*.5,h),300,h*1.4),('Rim',(-h*.7,h,h*.5),500,h*.8)]:
 d=bpy.data.lights.new('PREVIEW_04_'+name,'AREA');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=pos;aim(o,(0,0,0));d.energy=power;d.shape='DISK';d.size=size
world=bpy.data.worlds.new('PREVIEW_04_World');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.045,.063,.085,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.45;scene.world=world
hudmat=newmat('PREVIEW_04_AnnotationMaterial');p=hudmat.node_tree.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.72,.84,.88,1);p.inputs['Emission Color'].default_value=(.72,.84,.88,1);p.inputs['Emission Strength'].default_value=.8;out=hudmat.node_tree.nodes.new('ShaderNodeOutputMaterial');hudmat.node_tree.links.new(p.outputs[0],out.inputs[0]);huds=[]
for title in ['Title','Subtitle','Footer']:
 d=bpy.data.curves.new('PREVIEW_04_'+title,'FONT');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);d.materials.append(hudmat);driver(o,'hide_render',expression='not s',variables=[('s','show_annotations')]);huds.append(o)
# Camera-attached annotation backplates keep technical captions clear of macro geometry.
backs=[]
for i in range(2):
 me=bpy.data.meshes.new('PREVIEW_04_CaptionBacking');me.from_pydata([(0,0,0)]*4,[],[(0,1,2,3)]);me.update();ob=bpy.data.objects.new('PREVIEW_04_CaptionBacking',me);studio.objects.link(ob);me.materials.append(inactive);driver(ob,'hide_render',expression='not s',variables=[('s','show_annotations')]);backs.append(ob)
scene.render.engine='CYCLES' ;scene.cycles.samples=16 if FINAL else 8;scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.06;scene.cycles.adaptive_min_samples=4;scene.cycles.max_bounces=12;scene.cycles.transmission_bounces=10;scene.cycles.transparent_max_bounces=12;scene.render.resolution_x=630 if FINAL else 270;scene.render.resolution_y=1120 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
proof=BASE/'previews' if FINAL else BASE/'_build/electrode_proofs';proof.mkdir(parents=True,exist_ok=True)
phone_names={o['name'] for o in manifest['original_inventory'] if o['type']=='MESH'};source_visible=[bpy.data.objects[n] for n in source_meshes if n in phone_names or n in layerinfo['front_to_back_order']]

def refresh():ctrl.update_tag();explode.update_tag();bpy.context.view_layer.update()
def visibility(integrated):
 for o in source_visible:o.hide_render=not integrated
 outline.hide_render=integrated


def fit_perspective(cam):
 obs=source_visible+[o for v in channels.values() for o in v];points=[]
 for o in obs:
  if o.hide_render:continue
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());points.extend(ev.matrix_world@Vector(p) for p in ev.bound_box)
 center=sum(points,Vector())/len(points);rot=cam.matrix_world.to_3x3();local=[rot.transposed()@(p-center) for p in points];tx=cam.data.sensor_width/(2*cam.data.lens);ty=tx*(16/9);distance=max(max(p.z+abs(p.x)/tx*1.20,p.z+abs(p.y)/ty*1.26) for p in local)+h*.12;cam.location=center+rot.col[2]*distance;bpy.context.view_layer.update()

def captions(cam,title,subtitle):
 depth=h*.5
 if cam.data.type=='ORTHO':height=cam.data.ortho_scale;width=height*9/16
 else:width=depth*cam.data.sensor_width/cam.data.lens;height=width*16/9
 for i,(o,text) in enumerate(zip(huds,[title,subtitle,'Conceptual geometry | colors and highlights are explanatory'])):
  o.parent=cam;o.location=(-width*.44,height*[.455,.413,-.47][i],-depth);o.rotation_euler=(0,0,0);o.data.size=height*[.025,.014,.0105][i];o.data.body=text
 for ob,(a,b) in zip(backs,[(.393,.5),(-.5,-.445)]):
  ob.parent=cam;ob.location=(0,0,-depth-.0001);ob.rotation_euler=(0,0,0)
  for vertex,xy in zip(ob.data.vertices,[(-width*.5,height*a),(width*.5,height*a),(width*.5,height*b),(-width*.5,height*b)]):vertex.co=(xy[0],xy[1],0)
  ob.data.update()

def render(name,cam,title,subtitle,integrated=False):
 visibility(integrated);refresh();scene.camera=cam
 if cam.data.type=='PERSP':fit_perspective(cam)
 captions(cam,title,subtitle);scene.render.filepath=str(proof/(name+'.png'));print('RENDER_START',name,flush=True)
 if '--reuse-previews' not in sys.argv:bpy.ops.render.render(write_still=True)

def neutral_tech():
 api.reset_highlights();ctrl['tx_visibility']=1.;ctrl['rx_visibility']=1.;ctrl['grid_opacity']=.48;ctrl['educational_contrast']=1.;ctrl['sensor_detail_level']=1;ctrl['focus_node']=-1;explode['layer_opacity']=1.;ctrl['separation_exaggeration']=1.;ctrl['thickness_exaggeration']=1.;explode['explode_factor']=0.;explode['show_labels']=False;refresh()
# Programmatic validation before previews; see reusable validator for geometry/connectivity tests.
spec=importlib.util.spec_from_file_location('electrode_validator',BASE/'scripts/04_validate_electrodes.py');validator=importlib.util.module_from_spec(spec);spec.loader.exec_module(validator);validation=validator.validate_electrodes(False)
neutral_tech();render('04_full_grid',fullcam,'MUTUAL CAPACITANCE / SENSOR',f'{nTX} TX channels | {nRX} RX channels | {nTX*nRX} sensing regions')
neutral_tech();ctrl['rx_visibility']=.25;api.highlight_tx(3,1.);api.highlight_tx(min(nTX-1,2*nTX//3),.9);render('04_tx_highlight',fullcam,'TX / TRANSMITTER CHANNELS','Independent channel emphasis | shared shader materials')
neutral_tech();ctrl['tx_visibility']=.25
for i in sorted({nRX//5,nRX//2,nRX*4//5}):api.highlight_rx(i,1.)
render('04_rx_highlight',fullcam,'RX / RECEIVER CHANNELS','Orthogonal channels | isolated from TX conductors')
neutral_tech();ctrl['grid_opacity']=.27;api.highlight_node(nTX//2,nRX//2,1.);render('04_node_highlight',nodecam,'ONE SENSING REGION',f'NODE_TX{nTX//2:02d}_RX{nRX//2:02d} | visual annotation')
neutral_tech();ctrl['grid_opacity']=.85;explode['layer_opacity']=.38;render('04_screen_integration',intcam,'SENSOR / SCREEN INTEGRATION','Inspection opacity | original screen layers retained',True)
neutral_tech();explode['explode_factor']=1.;ctrl['grid_opacity']=.82;explode['layer_opacity']=.65;api.highlight_tx(nTX//2,.65);api.highlight_rx(nRX//2,.65);render('04_exploded_integration',expcam,'SENSOR / EXPLODED ASSEMBLY','Grid follows the original sensor attachment transform',True)
neutral_tech();ctrl['sensor_detail_level']=2;ctrl['separation_exaggeration']=20.;ctrl['thickness_exaggeration']=5.;ctrl['grid_opacity']=.85;ctrl['focus_node']=(nTX//2)*nRX+nRX//2;render('04_insulation_macro',macrocam,'INSULATED CROSSING / MACRO','TX cyan / RX amber / violet dielectric | spacing 20x')
# Save neutral assembled state with subtle opacity, unmodified source shader assignments.
api.reset_highlights()
for k,val in props.items():ctrl[k]=val
explode['explode_factor']=0.;explode['show_labels']=False;explode['layer_opacity']=1.;refresh();visibility(True);scene.camera=intcam;captions(intcam,'SENSOR / SCREEN INTEGRATION','Neutral assembled state | subtle conceptual electrodes')
notes=bpy.data.texts.new('04_README');notes.write(f'Conceptual split-level mutual-capacitance diamond sensor, not an exact Apple layout. {nTX} vertical TX / {nRX} horizontal RX define {nTX*nRX} logical interaction regions. Diamonds and leads are single continuous planar channel polygons. TX/RX conductive planes are separated inside the existing SCREEN_TouchSensor dielectric; no additional visible screen slab is created. Conservative active inset retains the complete matrix below the camera notch. No proprietary pitch/material/thickness is claimed.\nNative drivers support keyframed show_grid, channel visibility, global and individual channel highlights, touch_x/y/strength, opacity, contrast, detail and plane spacing. Native node shader falloff updates on animated touch controls after reload. For keyframed per-node manual properties run the embedded 04_electrode_controls.py then install_handlers(), or call update_visualization() from a future frame loop. No automatic script execution is required or enabled.\nget_nearest_sensor_nodes and set_touch_visualization use local source units; controller touch_x/y use normalized full-screen bounds. The highlight mesh is an annotation, not another conductor, current, light source in real hardware, or an electric-field simulation.\nDetail 0: planar conductors; 1: thin solid films; 2: bevels and explanatory dielectric windows. For the macro preview only, vertical spacing and film thickness are exaggerated. Continuous dielectric is provided by the ORIGINAL sensor substrate, not just the local windows. Integrated traces are additionally linked into ELECTRODE_Traces, with no duplicate geometry. Connector Empty is not a controller chip.\nScientific reference: https://onlinedocs.microchip.com/oxy/GUID-A8A0085D-58D1-4E41-A07D-B93BFDE11AFE-en-US-4/GUID-2894ED8D-3D42-4872-A6A4-FCED04F0513B.html\n')
for fname in ['04_build_electrodes.py','04_electrode_controls.py','04_validate_electrodes.py']:
 text=bpy.data.texts.new(fname);text.write((BASE/'scripts'/fname).read_text())
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/04_capacitive_electrodes.blend'));validation=validator.validate_electrodes(False)
 manifest['capacitive_electrodes']={'file':'assets/04_capacitive_electrodes.blend','blender_version':bpy.app.version_string,'collection':asset.name,'subcollections':[c.name for c in cols.values()],'root_object':root.name,'control_object':ctrl.name,'tx_count':nTX,'rx_count':nRX,'sensor_node_count':len(nodeinfo),'sensor_dimensions':{'width':w,'height':h,'substrate_thickness':st,'units':'preserved source Blender units; uncalibrated'},'tx_objects':cfg['tx_objects'],'rx_objects':cfg['rx_objects'],'nodes':nodeinfo,'node_coordinate_mapping':{'local':'screen-aligned source units relative to ELECTRODE_AssemblyRoot','world_derivation':'root.matrix_world @ Vector(node.local_coordinate)','normalized_touch':'touch_x=(x/width)+0.5; touch_y=(y/height)+0.5'},'pitch':{'tx':px,'rx':py,'interpretation':'illustrative, not an Apple sensor pitch'},'integration':{'sensor':sensor.name,'anchor':anchor.name,'root_parent':root.parent.name,'matrix_local':[list(r) for r in root.matrix_local],'matrix_world_assembled':[list(r) for r in root.matrix_world],'no_double_transform':True,'planes':{'TX':-sep/2,'RX':sep/2},'conductive_thickness':conduct,'dielectric_gap':sep-conduct},'connector_reference':connector.name,'controls':{k:ctrl[k] for k in props},'control_module':'scripts/04_electrode_controls.py','scripts':['scripts/04_build_electrodes.py','scripts/04_electrode_controls.py','scripts/04_validate_electrodes.py'],'dependencies':{'sha256':hashes,'screen_asset':str(files[2]),'source_geometry_hashes':source_meshes,'new_textures':'none; procedural shared materials'},'scientific_reference':'https://onlinedocs.microchip.com/oxy/GUID-A8A0085D-58D1-4E41-A07D-B93BFDE11AFE-en-US-4/GUID-2894ED8D-3D42-4872-A6A4-FCED04F0513B.html','known_limitations':['Conceptual split-level geometry and visual weights, not Apple manufacturing data or an electrostatic simulation.','Full 12x20 matrix is conservatively inset below the notch; it does not imply the real inactive-border width.','Connector banks and traces are conceptual and omit real flex routing/controller hardware.','Macro spacing/thickness are intentionally exaggerated; default 1 fits the existing sensor. Conductive thickness is automatically capped to preserve a positive dielectric gap.','Keyframed per-node nominal properties require the provided deterministic update function or installed frame handler; native touch and channel shader controls do not.'],'validation':validation,'preview_resolution':[scene.render.resolution_x,scene.render.resolution_y],'previews':['previews/'+n+'.png' for n in ['04_full_grid','04_tx_highlight','04_rx_highlight','04_node_highlight','04_screen_integration','04_exploded_integration','04_insulation_macro']]};MP.write_text(json.dumps(manifest,indent=2))
assert all(sha(Path(p))==v for p,v in hashes.items());print('TASK04_BUILD_COMPLETE',nTX,nRX,len(nodeinfo),flush=True)


