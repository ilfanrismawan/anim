"""Task 06: standalone conceptual controller, reusing all earlier assets.
blender -b --python scripts/06_build_touch_controller.py [-- --final]
"""
import bpy,json,math,hashlib,sys,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];MP=BASE/'asset_manifest.json';manifest=json.loads(MP.read_text());FINAL='--final' in sys.argv
source=BASE/manifest['electric_field_fx']['file'];dep=[BASE/f'assets/{f}' for f in ['01_existing_iphone_prepared.blend','02_human_hand.blend','03_touchscreen_layers.blend','04_capacitive_electrodes.blend','05_electric_field_fx.blend']]+[BASE/'assets/02_hand_phone_alignment.blend',Path(manifest['source']['path'])]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p):sha(p) for p in dep};bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
spec=importlib.util.spec_from_file_location('adapter06',BASE/'scripts/06_sensor_adapter.py');ad=importlib.util.module_from_spec(spec);spec.loader.exec_module(ad);f,fc,g,gc=ad.source_bindings();eroot=g.asset_root();ec=g.controller();nTX=gc['tx_count'];nRX=gc['rx_count'];assert (nTX,nRX)==(12,20),'PCB template expects inspected 12x20 matrix';w=gc['width'];h=gc['height'];bw=w*.42;bh=w*.62;cw=w*.16;ch=cw*.86;bt=bw*.035;ct=cw*.14;top=bt/2

def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
def graphhash(m):return hashlib.sha256(repr(([(n.name,n.bl_idname) for n in m.node_tree.nodes],[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])).encode()).hexdigest() if m.node_tree else ''
def armhash(o):return hashlib.sha256(repr([(b.name,b.parent.name if b.parent else None,[list(r) for r in b.matrix_local],tuple(b.head_local),tuple(b.tail_local)) for b in o.data.bones]).encode()).hexdigest()
source_meshes={o.name:meshhash(o) for o in bpy.data.objects if o.type=='MESH'};source_graphs={m.name:graphhash(m) for m in bpy.data.materials};source_arms={o.name:armhash(o) for o in bpy.data.objects if o.type=='ARMATURE'};source_parents={o.name:o.parent.name if o.parent else None for o in bpy.data.objects};base_high={k:ec[k] for k in ec.keys() if k.startswith(('tx_','rx_')) and k.endswith('_highlight')}
asset=bpy.data.collections.new('ASSET_TouchController');scene.collection.children.link(asset);cols={}
for name in ['IC','PCB','Connections','SignalVisualization','Baseline','ResponseMatrix','PositionEstimator','Controls','Debug']:
 c=bpy.data.collections.new('CONTROLLER_'+name);asset.children.link(c);cols[name]=c
studio=bpy.data.collections.new('PREVIEW_06_Cameras');scene.collection.children.link(studio)
def empty(name,parent=None,col=None):
 o=bpy.data.objects.new(name,None);(col or cols['Controls']).objects.link(o);o.parent=parent;o.empty_display_size=bw*.04;return o
root=empty('TOUCH_ControllerRoot');root['touch_controller_asset']=True;root.matrix_world=eroot.matrix_world.copy();root.matrix_world.translation=eroot.matrix_world@Vector((0,-h*.70,.13));ctrl=empty('TOUCH_ProcessingControl',root)
props={'processing_stage':6,'signal_visibility':1.,'tx_excitation':1.,'rx_measurement':1.,'baseline_comparison':1.,'matrix_visibility':1.,'coordinate_visibility':1.,'signal_progress':.55,'show_debug':False,'manual_touch_x':.5,'manual_touch_y':.5,'tracking_mode':'FROM_SENSOR','selected_tx_channel':nTX//2,'selected_rx_channel':nRX//2,'TX_Path_Visibility':1.,'RX_Path_Visibility':1.,'Signal_Pulse_Progress':0.,'tx_excitation_visibility':1.,'rx_measurement_visibility':1.,'tx_signal_progress':0.,'rx_signal_progress':0.,'measurement_response':1.,'manual_distance':f.config()['near_distance'],'manual_touch_strength':1.,'minimum_node_change':.005,'minimum_total_change':.08,'event_window_start':1,'event_window_end':150,'response_visualization_enabled':True,'inactive_path_opacity':.08,'controller_explode':0.,'show_annotations':True}
for k,v in props.items():ctrl[k]=v
for k in ['signal_visibility','tx_excitation','rx_measurement','baseline_comparison','matrix_visibility','coordinate_visibility','signal_progress','manual_touch_x','manual_touch_y','TX_Path_Visibility','RX_Path_Visibility','Signal_Pulse_Progress','tx_excitation_visibility','rx_measurement_visibility','tx_signal_progress','rx_signal_progress','measurement_response','manual_touch_strength','inactive_path_opacity','controller_explode']:ctrl.id_properties_ui(k).update(min=0.,max=1.)
ctrl.id_properties_ui('processing_stage').update(min=0,max=6);ctrl.id_properties_ui('selected_tx_channel').update(min=0,max=nTX-1);ctrl.id_properties_ui('selected_rx_channel').update(min=0,max=nRX-1)
def mat(name,color,metal=0.,rough=.5,emit=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();out=ns.new('ShaderNodeOutputMaterial')
 if emit:p=ns.new('ShaderNodeEmission');p.inputs['Color'].default_value=(*color,1);p.inputs['Strength'].default_value=.9
 else:p=ns.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 tr=ns.new('ShaderNodeBsdfTransparent');info=ns.new('ShaderNodeObjectInfo');mix=ns.new('ShaderNodeMixShader');m.node_tree.links.new(info.outputs['Alpha'],mix.inputs[0]);m.node_tree.links.new(tr.outputs[0],mix.inputs[1]);m.node_tree.links.new(p.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs[0]);return m
black=mat('MAT_ControllerGraphite',(.025,.033,.040),.12,.46);capmat=mat('MAT_ControllerTop',(.036,.046,.055),.12,.43);gold=mat('MAT_ControllerContacts',(.53,.31,.085),.78,.28);mask=mat('MAT_ControllerSoldermask',(.018,.12,.10),.08,.42);ceramic=mat('MAT_ControllerCeramic',(.36,.32,.22),.05,.51);ink=mat('MAT_ControllerMarking',(.58,.65,.66),.04,.55);panelmat=mat('MAT_ControllerPanel',(.008,.016,.025),emit=True);textmat=mat('MAT_ControllerText',(.66,.80,.86),emit=True);muted=mat('MAT_ControllerReference',(.16,.26,.32),emit=True);cyan=mat('MAT_ControllerTX',(.07,.57,.73),emit=True);amber=mat('MAT_ControllerRX',(.78,.38,.07),emit=True);green=mat('MAT_ControllerCoordinate',(.08,.68,.46),emit=True)
def boxmesh(name,boxes,col,parent,material,bevel=0.):
 vs=[];fs=[]
 for loc,size in boxes:
  x,y,z=loc;dx,dy,dz=[v/2 for v in size];i=len(vs);vs += [(x-dx,y-dy,z-dz),(x+dx,y-dy,z-dz),(x+dx,y+dy,z-dz),(x-dx,y+dy,z-dz),(x-dx,y-dy,z+dz),(x+dx,y-dy,z+dz),(x+dx,y+dy,z+dz),(x-dx,y+dy,z+dz)];fs += [tuple(i+k for k in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
 me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=parent;me.materials.append(material)
 if bevel:mod=o.modifiers.new('Subtle manufactured edge','BEVEL');mod.width=bevel;mod.segments=3;mod=o.modifiers.new('Weighted macro normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
pcb=boxmesh('TOUCH_PCB_Substrate',[((0,0,0),(bw,bh,bt))],cols['PCB'],root,mask,bw*.015)
ic=empty('TOUCH_IC_AssemblyRoot',root,cols['IC']);d=ic.driver_add('location',2).driver;v=d.variables.new();v.name='e';v.targets[0].id=ctrl;v.targets[0].data_path='["controller_explode"]';d.expression=f'e*{bw*.23}'
body=boxmesh('TOUCH_IC_Body',[((0,0,top+.006+ct/2),(cw,ch,ct))],cols['IC'],ic,black,cw*.02);boxmesh('TOUCH_IC_TopSurface',[((0,0,top+.006+ct+.0008),(cw*.95,ch*.95,.0016))],cols['IC'],ic,capmat,cw*.007)
contacts=[];pinpos=[]
for side in range(4):
 for j in range(12):
  t=-.42+.84*j/11;x,y=(-cw/2,t*ch) if side==0 else (t*cw,ch/2) if side==1 else (cw/2,-t*ch) if side==2 else (-t*cw,-ch/2);size=(cw*.075,cw*.040,.003) if side in [0,2] else (cw*.040,cw*.075,.003);contacts.append(((x,y,top+.0045),size));pinpos.append((x,y,top+.0045))
boxmesh('TOUCH_IC_Contacts',contacts,cols['IC'],ic,gold,.0006);boxmesh('TOUCH_PCB_Contacts',[((pos[0],pos[1],top+.0015),size) for pos,size in contacts],cols['PCB'],root,gold,.0005)
def text(name,body,pos,size,parent,col,material=textmat,align='LEFT'):
 d=bpy.data.curves.new(name+'_Font','FONT');d.body=body;d.size=size;d.align_x=align;d.space_line=1.15;o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=parent;o.location=pos;d.materials.append(material)
 for key in ['visible_glossy','visible_diffuse','visible_shadow']:
  if hasattr(o,key):setattr(o,key,False)
 return o
text('TOUCH_IC_Marking','TOUCH\nCONTROLLER',(0,.025,top+.006+ct+.0017),cw*.102,ic,cols['IC'],ink,'CENTER')
for j,(x,y) in enumerate([(-bw*.30,-bh*.20),(bw*.30,-bh*.20),(-bw*.26,-bh*.35),(bw*.26,-bh*.35)]):
 boxmesh(f'TOUCH_Support_{j:02d}',[((x,y,top+.012),(bw*.12,bh*.07,.024))],cols['PCB'],root,ceramic if j%2 else black,.003);boxmesh(f'TOUCH_SupportContacts_{j:02d}',[((x-bw*.05,y,top+.008),(bw*.025,bh*.075,.016)),((x+bw*.05,y,top+.008),(bw*.025,bh*.075,.016))],cols['PCB'],root,gold,.001)
conn_y=bh*.33;padz=top+.003;connector=empty('TOUCH_ControllerConnector',root,cols['Connections']);connector.location=(0,conn_y,padz);connector['compatible_source']='ELECTRODE_ControllerConnector'
boxmesh('TOUCH_PCB_Connector',[((0,bh*.43,top+.025),(bw*.94,bh*.105,.050))],cols['PCB'],root,black,.005)
pad_positions=[];pin_indices=[]
for i in range(nTX):pad_positions.append((bw*(-.45+.26*i/(nTX-1)),conn_y,padz));pin_indices.append(i)
for k in range(nRX):
 x=bw*(-.08+.30*k/11) if k<12 else bw*(.27+.18*(k-12)/7);pad_positions.append((x,conn_y,padz));pin_indices.append(12+k if k<12 else 24+k-12)
boxmesh('TOUCH_PCB_ConnectorContacts',[(p,(bw*.010,bh*.10,.004)) for p in pad_positions],cols['PCB'],root,gold,.0006)
def polycurve(name,points,parent,col,material,radius):
 d=bpy.data.curves.new(name+'_Data','CURVE');d.dimensions='3D';d.bevel_depth=radius;d.bevel_resolution=2;s=d.splines.new('POLY');s.points.add(len(points)-1)
 for p,co in zip(s.points,points):p.co=(*co,1)
 o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=parent;d.materials.append(material);return o
trace_data=bpy.data.curves.new('TOUCH_PCB_Traces_Data','CURVE');trace_data.dimensions='3D';trace_data.bevel_depth=bw*.0015;trace_data.bevel_resolution=2;trace_routes=[]
for slot,pad in enumerate(pad_positions):
 target=Vector(pinpos[pin_indices[slot]]);start=Vector(pad);start.y-=bh*.05;start.z=top+.002;target.z=top+.002;points=[start,Vector((start.x,target.y,start.z)),target] if slot<12 or slot>=24 else [start,start.lerp(target,.5),target];s=trace_data.splines.new('POLY');s.points.add(len(points)-1)
 for point,co in zip(s.points,points):point.co=(*co,1)
 trace_routes.append([list(p) for p in points])
traces=bpy.data.objects.new('TOUCH_PCB_Traces',trace_data);cols['PCB'].objects.link(traces);traces.parent=root;trace_data.materials.append(gold)
paths=[]
def flex(name,material):
 d=bpy.data.curves.new(name+'_Data','CURVE');d.dimensions='3D';d.resolution_u=20;d.render_resolution_u=32;d.bevel_depth=bw*.002;d.bevel_resolution=2;s=d.splines.new('BEZIER');s.bezier_points.add(2)
 for p in s.bezier_points:p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,d);cols['Connections'].objects.link(o);o.parent=root;d.materials.append(material);return o
for family,channels in [('TX',gc['tx_objects']),('RX',gc['rx_objects'])]:
 for index,channel in enumerate(channels):
  port=next(o for o in bpy.data.objects if o.type=='EMPTY' and o.get('channel')==channel and o.get('electrical_family')==family);slot=index if family=='TX' else nTX+nRX-1-index;ob=flex(f'TOUCH_{family}Path_{index:02d}',cyan if family=='TX' else amber);paths.append({'object':ob.name,'family':family,'index':index,'source_channel':channel,'source_port':port.name,'connector_local':list(pad_positions[slot]),'connector_slot':slot,'ic_pin':pin_indices[slot]})
pulses={family:flex('TOUCH_'+family+'TimingWindow',cyan if family=='TX' else amber).name for family in ['TX','RX']}
# Diagnostic display is a new visualization of the original node values, not new sensor nodes.
P=bw*1.80;H=P*16/9;panel=empty('TOUCH_ProcessingPanelRoot',root,cols['SignalVisualization']);panel.location=(bw*3.2,0,top+.15)
boxmesh('TOUCH_DiagnosticPanel',[((0,0,-.005),(P,H,.009))],cols['SignalVisualization'],panel,panelmat,.015)
text('TOUCH_DiagnosticTitle','TOUCH CONTROLLER',(-P*.44,H*.445,.001),P*.047,panel,cols['SignalVisualization']);stage_text=text('TOUCH_MeasurementStage','',(-P*.44,H*.396,.001),P*.026,panel,cols['SignalVisualization']);selection_text=text('TOUCH_ChannelSelection','',(-P*.44,H*.357,.001),P*.024,panel,cols['SignalVisualization'])
wavewidth=P*.84;waveheight=H*.024;txgroup=empty('TOUCH_TXExcitation',panel,cols['SignalVisualization']);txgroup.location.y=H*.286;rxgroup=empty('TOUCH_RXMeasurement',panel,cols['SignalVisualization']);rxgroup.location.y=H*.225
wave_tx=polycurve('TOUCH_TXWaveform',[(0,0,0)]*97,txgroup,cols['SignalVisualization'],cyan,P*.0016);wave_base=polycurve('TOUCH_RXBaselineWaveform',[(0,0,0)]*97,rxgroup,cols['SignalVisualization'],muted,P*.0013);wave_rx=polycurve('TOUCH_RXCurrentWaveform',[(0,0,.001)]*97,rxgroup,cols['SignalVisualization'],amber,P*.0016)
text('TOUCH_TXLabel','TX DRIVE',(-P*.44,H*.322,.001),P*.022,panel,cols['SignalVisualization'],cyan);text('TOUCH_RXLabel','RX SELECTED SLOT',(-P*.44,H*.259,.001),P*.022,panel,cols['SignalVisualization'],amber)
comparator=empty('TOUCH_BaselineComparator',panel,cols['Baseline']);bars={}
for key,y,material in [('baseline',H*.168,muted),('current',H*.133,cyan),('change',H*.098,amber)]:
 text('TOUCH_'+key.title()+'Label',key.upper(),(-P*.44,y,.003),P*.025,comparator,cols['Baseline']);fill=boxmesh('TOUCH_'+key.title()+'Bar',[((P*.215,0,0),(P*.43,H*.013,.001))],cols['Baseline'],comparator,material);fill.location=(-P*.01,y,0);val=text('TOUCH_'+key.title()+'Value','',(P*.44,y-H*.003,.003),P*.023,comparator,cols['Baseline'],align='RIGHT');bars[key]={'fill':fill.name,'value':val.name}
mw=P*.43;mh=mw*nRX/nTX;my=-H*.148;mx0=-mw/2;my0=my-mh/2;mwcell=mw/nTX;mhcell=mh/nRX;basez=.008;gain=H*.055
matrixmat=bpy.data.materials.new('MAT_ControllerResponse');matrixmat.use_nodes=True;ns=matrixmat.node_tree.nodes;ns.clear();a=ns.new('ShaderNodeAttribute');a.attribute_name='response_value';ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.015,.034,.047,1);ramp.color_ramp.elements[1].position=.65;ramp.color_ramp.elements[1].color=(.10,.72,.51,1);em=ns.new('ShaderNodeEmission');out=ns.new('ShaderNodeOutputMaterial');matrixmat.node_tree.links.new(a.outputs['Fac'],ramp.inputs[0]);matrixmat.node_tree.links.new(ramp.outputs[0],em.inputs['Color']);matrixmat.node_tree.links.new(em.outputs[0],out.inputs[0])
boxes=[]
for node in gc['nodes']:
 x=mx0+(node['tx_index']+.5)*mwcell;y=my0+(node['rx_index']+.5)*mhcell;boxes.append(((x,y,basez/2),(mwcell*.88,mhcell*.88,basez)))
matrix=boxmesh('TOUCH_ResponseMatrix',boxes,cols['ResponseMatrix'],panel,matrixmat);matrix.data.attributes.new(name='response_value',type='FLOAT',domain='POINT');caption=text('TOUCH_ResponseMatrixCaption','',(-P*.44,H*.058,.004),P*.022,panel,cols['ResponseMatrix'])
estimator=empty('TOUCH_PositionEstimator',panel,cols['PositionEstimator']);coordtext=text('TOUCH_CoordinateReadout','',(-P*.44,-H*.407,.003),P*.040,estimator,cols['PositionEstimator']);text('TOUCH_EstimatorMethod','CONCEPTUAL POSITION ESTIMATION',(-P*.44,-H*.441,.003),P*.021,estimator,cols['PositionEstimator']);eventtext=text('TOUCH_EventReadout','',(-P*.44,-H*.480,.003),P*.028,estimator,cols['PositionEstimator']);event=empty('TOUCH_OutputEvent',root,cols['PositionEstimator']);text('TOUCH_NormalizedScope','NORMALIZED EDUCATIONAL MODEL',(-P*.44,-H*.370,.003),P*.018,panel,cols['PositionEstimator'],muted)
def ring(name,parent,col,radius,material):
 pts=[]
 for k in range(65):a=k*math.tau/64;pts.append((radius*math.cos(a),radius*math.sin(a),0))
 return polycurve(name,pts,parent,col,material,radius*.11)
marker=ring('TOUCH_EstimatedPositionMarker',root,cols['PositionEstimator'],min(gc['tx_pitch'],gc['rx_pitch'])*.20,green);mmarker=ring('TOUCH_MatrixCentroidMarker',panel,cols['PositionEstimator'],mwcell*.33,green);debug=text('TOUCH_DebugReadout','',(-P*.44,-H*.33,.003),P*.017,panel,cols['Debug'],amber)
def aim(o,target,up=(0,1,0)):
 b=(o.location-Vector(target)).normalized();r=Vector(up).cross(b).normalized();u=b.cross(r);o.rotation_euler=Matrix((r,u,b)).transposed().to_euler()
def camera(name,target,direction,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.parent=root;o.location=Vector(target)+Vector(direction).normalized()*(h*6);aim(o,target);d.type='ORTHO';d.sensor_fit='AUTO';d.ortho_scale=scale;d.clip_start=.0001;d.clip_end=h*100;return o
hero=camera('CAM_Controller_Hero',(0,0,top),(.3,-.7,1.5),max(bh*1.5,bw/(9/16)*1.2));macro=camera('CAM_Controller_Macro',(0,0,top+ct),(.25,-.6,1.3),cw*2.4);flow=camera('CAM_SignalFlow',(0,h*.55,.25),(.5,-.18,1.3),h*1.75);matrixcam=camera('CAM_ResponseMatrix',tuple(panel.location),(0,0,1),H*1.09)
R=eroot.matrix_world;targetworld=R@Vector((0,0,.02));targetlocal=root.matrix_world.inverted()@targetworld;coordcam=camera('CAM_CoordinateResult',targetlocal,(0,0,1),h*1.22)
hudtitle=text('PREVIEW_06_Title','',(0,0,0),.02,hero,cols['SignalVisualization']);hudsub=text('PREVIEW_06_Subtitle','',(0,0,0),.02,hero,cols['SignalVisualization']);hudvalue=text('PREVIEW_06_Value','',(0,0,0),.02,hero,cols['SignalVisualization']);hpanel=boxmesh('PREVIEW_06_Header',[((0,0,0),(1,1,.001)),((0,-1,0),(1,1,.001))],cols['SignalVisualization'],hero,panelmat);hpanel.data.clear_geometry();hpanel.data.from_pydata([(0,0,0)]*8,[],[(0,1,2,3),(4,5,6,7)]);hpanel.data.update()
for ob in [hudtitle,hudsub,hudvalue,hpanel]:
 for key in ['visible_glossy','visible_transmission','visible_diffuse','visible_shadow']:
  if hasattr(ob,key):setattr(ob,key,False)
roles={'hero':hero.name,'macro':macro.name,'flow':flow.name,'matrix':matrixcam.name,'coordinate':coordcam.name}
cfg={'control_object':ctrl.name,'default_controls':props,'width':w,'height':h,'board_width':bw,'board_height':bh,'tx_count':nTX,'rx_count':nRX,'nodes':gc['nodes'],'electrode_root':eroot.name,'electrode_control':ec.name,'sensor_connector':manifest['capacitive_electrodes']['connector_reference'],'controller_connector':connector.name,'source_channel_highlights':base_high,'paths':paths,'pcb_routes':trace_routes,'pulse_objects':pulses,'wave_tx':wave_tx.name,'wave_rx':wave_rx.name,'wave_baseline':wave_base.name,'wave_width':wavewidth,'wave_height':waveheight,'bars':bars,'matrix_object':matrix.name,'matrix_base_z':basez,'matrix_height_gain':gain,'matrix_marker':mmarker.name,'matrix_width':mw,'matrix_height':mh,'matrix_x0':mx0+mwcell/2,'matrix_y0':my0+mhcell/2,'node_bounds':[min(n['local_coordinate'][0] for n in gc['nodes']),max(n['local_coordinate'][0] for n in gc['nodes']),min(n['local_coordinate'][1] for n in gc['nodes']),max(n['local_coordinate'][1] for n in gc['nodes'])],'position_marker':marker.name,'marker_clearance':min(gc['tx_pitch'],gc['rx_pitch'])*.04,'event_object':event.name,'stage_text':stage_text.name,'selection_text':selection_text.name,'coordinate_text':coordtext.name,'event_text':eventtext.name,'matrix_caption':caption.name,'debug_text':debug.name,'panel_root':panel.name,'cameras':roles,'hud_objects':[o.name for o in [hudtitle,hudsub,hudvalue,hpanel]],'hud_title':hudtitle.name,'hud_subtitle':hudsub.name,'hud_value':hudvalue.name,'hud_panel':hpanel.name,'dependency_sha256':hashes,'source_meshes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_arms,'source_parents':source_parents};root['controller_spec']=json.dumps(cfg)
spec=importlib.util.spec_from_file_location('controls06',BASE/'scripts/06_animation_controls.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api);api._ADAPTER=ad
f.initialize();f.control()['field_visibility']=0.;f.control()['show_coupling_indicator']=False;f.control()['show_captions']=False;f.control()['show_sensor_heatmap']=True;f.update_field();scene.camera=hero;api.initialize()
phone_names={o['name'] for o in manifest['original_inventory'] if o['type']=='MESH'};layer_names=set(manifest['touchscreen_layers']['front_to_back_order']);grid_names=set(gc['tx_objects']+gc['rx_objects']+[gc['highlight_object']]);hand_names={o.name for o in bpy.data.collections[manifest['hand']['collection']].objects if o.type=='MESH'};source_display=phone_names|layer_names|grid_names|hand_names
scene.render.engine='CYCLES';scene.cycles.samples=8 if FINAL else 4;scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.08;scene.cycles.adaptive_min_samples=4;scene.cycles.max_bounces=10;scene.cycles.transmission_bounces=8;scene.cycles.transparent_max_bounces=10;scene.render.resolution_x=540 if FINAL else 270;scene.render.resolution_y=960 if FINAL else 480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.fps=30;scene.view_settings.view_transform='AgX'
proof=BASE/'previews' if FINAL else BASE/'_build/controller_proofs';proof.mkdir(parents=True,exist_ok=True)
def visibility(integrated,diagnostics=False,hand=True):
 for name in source_display:bpy.data.objects[name].hide_render=not integrated or (name in hand_names and not hand)
 for ob in panel.children_recursive:ob.hide_render=not diagnostics
 panel.hide_render=not diagnostics
 for obj in [marker,mmarker]:obj.hide_render=not integrated if obj==marker else not diagnostics

def render(name,cam,stage,near=True,integrated=False,diagnostics=False,hand=True):
 ctrl['processing_stage']=stage;ctrl['show_debug']=False;ctrl['matrix_visibility']=1.;ctrl['coordinate_visibility']=1.;ctrl['baseline_comparison']=1.;ctrl['signal_progress']=.6;ctrl['response_visualization_enabled']=True
 targetnode=gc['nodes'][nTX//2*nRX+nRX//2];x,y,_=targetnode['local_coordinate'];api.set_manual_touch(x/w+.5,y/h+.5,f.config()['near_distance'] if near else f.config()['far_distance']);scene.camera=cam;api.update_measurements();visibility(integrated,diagnostics,hand)
 if integrated:bpy.data.objects[fc['explode_controller']]['layer_opacity']=.3;ec['educational_contrast']=1.;ec['grid_opacity']=.5;ec.update_tag();bpy.data.objects[fc['explode_controller']].update_tag()
 bpy.context.view_layer.update();api.update_measurements();scene.render.filepath=str(proof/(name+'.png'));print('RENDER_START',name,flush=True)
 if '--reuse-previews' not in sys.argv:bpy.ops.render.render(write_still=True)
render('06_controller_hero',hero,0,False);render('06_controller_macro',macro,0,False);render('06_tx_excitation',matrixcam,1,False,diagnostics=True);render('06_rx_measurement',matrixcam,2,diagnostics=True);render('06_baseline_comparison',matrixcam,3,diagnostics=True);render('06_response_matrix',matrixcam,4,diagnostics=True);render('06_touch_coordinate',coordcam,5,integrated=True,hand=False)
integ=ad.load_module('05_field_integration');integ.bind_api(f);targetnode=gc['nodes'][nTX//2*nRX+nRX//2];integ.set_preview_finger(*targetnode['local_coordinate'][:2],f.config()['near_distance']);api.set_tracking_mode('FROM_SENSOR');ctrl['processing_stage']=6;scene.camera=flow;api.update_measurements();visibility(True,False,True);bpy.context.view_layer.update();api.update_measurements();scene.render.filepath=str(proof/'06_full_integration.png');print('RENDER_START 06_full_integration',flush=True)
if '--reuse-previews' not in sys.argv:bpy.ops.render.render(write_still=True)
integ.remove_preview_motion();api.remove_handlers();visibility(True,True,True)
for key,value in props.items():ctrl[key]=value
ctrl['processing_stage']=6;api.set_tracking_mode('FROM_SENSOR');scene.camera=hero;api.initialize();api.update_measurements()
notes=bpy.data.texts.new('06_README');notes.write('CONCEPTUAL TOUCH CONTROLLER\nGeneric fictional package/PCB, not Apple hardware, layout, firmware, scanning schedule or manufacturing geometry. All dimensions inherit uncalibrated source units. Existing studio lighting/world are reused.\nDATA: actual Task 05 node_weights and sensor_response_gain, with Task 04 IDs. Baseline=1; current=1-0.65*node_response*measurement_response; positive change=baseline-current. No real capacitance, voltage or frequency values. Subtraction is only the displayed comparison, not the complete hardware algorithm.\nESTIMATOR: weighted centroid of meaningful positive node changes, with node and total activation thresholds. Normalized display X=x/width+0.5, Y=y/height+0.5. No temporal filter, hidden state, Apple algorithm or hardware-accuracy claim.\nMATRIX: one batched visualization mesh maps all 240 original node IDs. Columns=TX, rows=RX; API matrix=TX-major [12][20]. The diagram represents a completed scan buffer; the highlighted TX/RX pair is one timing slot, not simultaneous acquisition of all RX channels. Pulsing curve windows indicate timing, not electrons.\nEVENTS: explicit presentation window gated by a valid centroid. BEGIN at window start, MOVE within, END the next frame, otherwise NO_TOUCH. This stateless preview schedule is not a production edge detector or OS input driver.\nINITIALIZE: run 06_animation_controls.py after reopening, or import and call initialize(). Call update_measurements() after direct manual-property edits. Frame callbacks refresh automatically in headless and timeline use.\nTEST: scenes/06_signal_processing_test.blend contains temporary new control actions only, 180 frames at 30fps. Existing hand rig/rest bones/parenting/source actions are preserved; the Task 05 disposable hand-motion helper is reused.\n')
for name in ['06_build_touch_controller.py','06_sensor_adapter.py','06_signal_processing.py','06_animation_controls.py','06_validate_controller.py']:
 t=bpy.data.texts.new(name);t.write((BASE/'scripts'/name).read_text())
if FINAL:
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'assets/06_touch_controller.blend'))
 motion=integ.create_preview_motion();motion.animation_data_clear();x,y=gc['nodes'][nTX//2*nRX+nRX//2]['local_coordinate'][:2];p2=(x+gc['tx_pitch']*.65,y+gc['rx_pitch']*.35);far=f.config()['far_distance'];near=f.config()['near_distance']
 for frame,xx,yy,d in [(1,x,y,far),(30,x,y,far),(60,x,y,near),(90,x,y,near),(120,x,y,near),(135,*p2,near),(150,*p2,near),(180,*p2,far)]:motion.location=integ.target_motion_location(xx,yy,d);motion.keyframe_insert(data_path='location',frame=frame,group='Task06 disposable hand input')
 motion.animation_data.action.name='06_TEST_ExistingHandInput';c=ctrl;c.animation_data_clear()
 for frame,stage in [(1,0),(31,1),(45,2),(55,3),(61,4),(91,5),(121,6),(151,3),(180,0)]:c['processing_stage']=stage;c.keyframe_insert(data_path='["processing_stage"]',frame=frame,group='Conceptual processing stages')
 for frame,alpha,coords in [(1,0.,0.),(60,0.,0.),(75,1.,0.),(90,1.,0.),(105,1.,1.),(150,1.,1.),(180,0.,0.)]:c['matrix_visibility']=alpha;c['coordinate_visibility']=coords;c.keyframe_insert(data_path='["matrix_visibility"]',frame=frame);c.keyframe_insert(data_path='["coordinate_visibility"]',frame=frame)
 for frame,val in [(1,0.),(180,1.)]:c['signal_progress']=val;c.keyframe_insert(data_path='["signal_progress"]',frame=frame)
 for ob in [motion,c]:
  act=ob.animation_data.action;curves=act.fcurves if hasattr(act,'fcurves') else act.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves
  for curve in curves:
   for kp in curve.keyframe_points:kp.interpolation='CONSTANT' if 'processing_stage' in curve.data_path else 'LINEAR' if 'signal_progress' in curve.data_path else 'BEZIER';kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
 c['event_window_start']=121;c['event_window_end']=150;c['tracking_mode']='FROM_SENSOR';f.set_tracking_mode('FOLLOW_FINGER');scene.frame_start=1;scene.frame_end=180;scene.frame_set(1);scene.camera=matrixcam;visibility(False,True,False);api.initialize();api.update_measurements()
 try:scene.render.engine='INVALID_PROBE'
 except TypeError as e:
  import re
  scene.render.engine=next(x for x in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in x)
 scene.render.resolution_x=270;scene.render.resolution_y=480
 if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=32
 bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'scenes/06_signal_processing_test.blend'))
 manifest['touch_controller']={'file':'assets/06_touch_controller.blend','test_scene':'scenes/06_signal_processing_test.blend','blender_version':bpy.app.version_string,'collection':asset.name,'collections':[c.name for c in cols.values()],'root':root.name,'control':ctrl.name,'control_properties':list(props),'tx_count':nTX,'rx_count':nRX,'response_matrix_shape_tx_major':[nTX,nRX],'matrix_render_layout':'12 TX columns x 20 RX rows','interface_mapping':paths,'connectors':{'sensor':cfg['sensor_connector'],'controller':connector.name},'baseline_convention':'baseline=1; current=1-0.65*normalized_response*measurement_response; positive change=baseline-current','estimator':{'method':'weighted centroid of meaningful existing-node deltas','node_threshold':props['minimum_node_change'],'minimum_total':props['minimum_total_change'],'normalization':'x/width+0.5, y/height+0.5','temporal_filter':'none; stateless spatial estimate'},'event_interface':{'object':event.name,'states':['NO_TOUCH','TOUCH_BEGIN','TOUCH_MOVE','TOUCH_END'],'model':'explicit frame window gated by valid centroid; not an OS driver'},'dependencies':{'sha256':hashes,'source_field':str(source),'source_meshes':source_meshes,'source_material_graphs':source_graphs,'source_armatures':source_arms,'source_parents':source_parents},'cameras':roles,'scripts':['scripts/'+n for n in ['06_build_touch_controller.py','06_sensor_adapter.py','06_signal_processing.py','06_animation_controls.py','06_validate_controller.py']],'previews':['previews/'+n+'.png' for n in ['06_controller_hero','06_controller_macro','06_tx_excitation','06_rx_measurement','06_baseline_comparison','06_response_matrix','06_touch_coordinate','06_full_integration']],'animation':{'output':'previews/06_signal_processing_test.mp4','sequence':'_build/controller_animation_frames','frames':180,'fps':30,'resolution':[270,480]},'reinitialization':'Run 06_animation_controls.py after reopening; initialize() is idempotent. update_measurements() refreshes direct manual edits; timeline callbacks refresh automatically.','known_limitations':['Generic fictional package/board, not Apple hardware or manufacturing geometry.','Normalized schematic waveforms and baseline convention, without actual electrical specifications.','Matrix values derive from Task 05 explanatory responses, not hardware measurements.','Weighted centroid is educational, with discretization/boundary bias; errors are relative to this model only.','Touch events use a scheduled preview window gated by validity, not a production edge detector.','Explanatory connection heights and package explosion are not production flex routing.']};MP.write_text(json.dumps(manifest,indent=2))
assert all(sha(Path(p))==v for p,v in hashes.items());print('TASK06_BUILD_COMPLETE',flush=True)
