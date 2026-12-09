"""Task 04 validator. blender -b assets/04_capacitive_electrodes.blend --python this_file.py"""
import bpy,json,math,hashlib,importlib.util,bmesh,struct
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parents[1]
def _load_api():
 s=importlib.util.spec_from_file_location('validation_electrode_controls',BASE/'scripts/04_electrode_controls.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def point_distance(p,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];t=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/max(dx*dx+dy*dy,1e-30)));return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def inside(p,poly):
 if min(point_distance(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))<1e-9:return True
 flag=False;x,y=p
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:flag=not flag
 return flag

def segments_intersect(a,b,c,d):
 if max(a[0],b[0])+1e-10<min(c[0],d[0]) or max(c[0],d[0])+1e-10<min(a[0],b[0]) or max(a[1],b[1])+1e-10<min(c[1],d[1]) or max(c[1],d[1])+1e-10<min(a[1],b[1]):return False
 def cross(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
 x,y,z,w=cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
 if x*y<0 and z*w<0:return True
 return any(abs(k)<1e-12 and point_distance(p,u,v)<1e-9 for k,p,u,v in [(x,c,a,b),(y,d,a,b),(z,a,c,d),(w,b,c,d)])
def overlap(a,b):
 ba=[min(p[0] for p in a),max(p[0] for p in a),min(p[1] for p in a),max(p[1] for p in a)];bb=[min(p[0] for p in b),max(p[0] for p in b),min(p[1] for p in b),max(p[1] for p in b)]
 if ba[1]<bb[0] or bb[1]<ba[0] or ba[3]<bb[2] or bb[3]<ba[2]:return False
 for aa,ab in zip(a,a[1:]+a[:1]):
  for bc,bd in zip(b,b[1:]+b[:1]):
   if segments_intersect(aa,ab,bc,bd):return True
 return inside(a[0],b) or inside(b[0],a)

def meshhash(o):
 m=o.data;return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()

def validate_electrodes(update_manifest=False):
 api=_load_api();root=api.asset_root();cfg=api.config();ctrl=api.controller();explode=bpy.data.objects[cfg['explode_controller']];saved={k:ctrl[k] for k in ctrl.keys()};oldfactor=explode['explode_factor'];oldframe=bpy.context.scene.frame_current
 collections=['ASSET_CapacitiveElectrodes']+['ELECTRODE_'+x for x in ['Substrate','TX','RX','Insulation','Traces','Integration','Controls']]
 assert all(n in bpy.data.collections for n in collections)
 assert root.parent==bpy.data.objects[cfg['attachment_object']]
 assert root.matrix_local==root.matrix_local.Identity(4)
 assert len(cfg['tx_objects'])==cfg['tx_count'] and len(cfg['rx_objects'])==cfg['rx_count']
 assert len(cfg['nodes'])==cfg['tx_count']*cfg['rx_count'] and len({n['id'] for n in cfg['nodes']})==len(cfg['nodes'])
 assert all(bpy.data.objects[n['id']].type=='EMPTY' and bpy.data.objects[n['id']].parent==root for n in cfg['nodes'])
 ctrl['sensor_detail_level']=1;ctrl['separation_exaggeration']=1.;ctrl['thickness_exaggeration']=1.;ctrl.update_tag();bpy.context.view_layer.update()
 margin=1e9;totalverts=0
 for family in ['tx','rx']:
  obs=[bpy.data.objects[n] for n in cfg[family+'_objects']]
  for ob in obs:
   p=cfg['polygons'][ob.name];assert len(ob.data.polygons)==1,ob.name
   # Single ordered outline and one filled face: no disconnected diamonds or routing islands.
   assert len(ob.data.edges)==len(ob.data.vertices)
   for i,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
    for q in [a,[(a[0]+b[0])/2,(a[1]+b[1])/2]]:
     assert inside(q,cfg['source_footprint']),(ob.name,q)
     margin=min(margin,min(point_distance(q,c,d) for c,d in zip(cfg['source_footprint'],cfg['source_footprint'][1:]+cfg['source_footprint'][:1])))
   ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges),ob.name;totalverts+=len(me.vertices);bm.free();ev.to_mesh_clear()
  for i,a in enumerate(obs):
   for b in obs[i+1:]:assert not overlap(cfg['polygons'][a.name],cfg['polygons'][b.name]),('same-network short',a.name,b.name)
 assert cfg['base_plane_separation']>cfg['conductor_thickness']
 assert cfg['base_plane_separation']/2+cfg['conductor_thickness']/2<cfg['sensor_thickness']/2
 # Extreme thickness requests must still retain electrical separation.
 ctrl['thickness_exaggeration']=80.;ctrl['separation_exaggeration']=1.;ctrl.update_tag();bpy.context.view_layer.update()
 actual=bpy.data.objects[cfg['tx_objects'][0]].modifiers[0].thickness;assert actual<cfg['base_plane_separation']
 extreme_gap=cfg['base_plane_separation']-actual
 ctrl['thickness_exaggeration']=1.;ctrl.update_tag();bpy.context.view_layer.update()
 detail_counts=[]
 for detail in [0,1,2]:
  ctrl['sensor_detail_level']=detail;ctrl.update_tag();bpy.context.view_layer.update();ev=bpy.data.objects[cfg['tx_objects'][0]].evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();detail_counts.append(len(me.vertices));ev.to_mesh_clear()
 assert detail_counts[0]<detail_counts[1]<detail_counts[2]
 ctrl['sensor_detail_level']=1;ctrl.update_tag();bpy.context.view_layer.update()
 state_tests=[]
 for f in [0.,.5,1.]:
  explode['explode_factor']=f;explode.update_tag();bpy.context.view_layer.update();anchor=bpy.data.objects[cfg['attachment_object']];err=max(abs(root.matrix_world[i][j]-anchor.matrix_world[i][j]) for i in range(4) for j in range(4));assert err<1e-6
  ob=bpy.data.objects[cfg['nodes'][0]['id']];expected=root.matrix_world@Vector(cfg['nodes'][0]['local_coordinate']);assert (ob.matrix_world.translation-expected).length<1e-5
  state_tests.append({'explode_factor':f,'root_anchor_matrix_error':err,'root_world_translation':list(root.matrix_world.translation)})
 # TX-only, RX-only, independent channels, node response, proximity and reset.
 api.reset_highlights();ctrl['show_grid']=1.;ctrl['grid_opacity']=.5
 for tx,rx in [(1.,0.),(0.,1.)]:
  ctrl['tx_visibility']=tx;ctrl['rx_visibility']=rx;ctrl.update_tag();bpy.context.view_layer.update()
  for key,val in [('tx',tx),('rx',rx)]:assert all(abs(bpy.data.objects[n].color[3]-.5*val)<1e-5 for n in cfg[key+'_objects'])
 ctrl['show_grid']=0.;ctrl.update_tag();bpy.context.view_layer.update();assert all(bpy.data.objects[n].hide_render for n in cfg['tx_objects']+cfg['rx_objects']);ctrl['show_grid']=1.
 ctrl['tx_visibility']=1.;ctrl['rx_visibility']=1.;api.highlight_tx(2,.8);api.highlight_rx(3,.7)
 assert abs(bpy.data.objects[cfg['tx_objects'][2]].color[0]-.8)<1e-5
 assert abs(bpy.data.objects[cfg['rx_objects'][3]].color[0]-.7)<1e-5
 node=cfg['nodes'][len(cfg['nodes'])//2+cfg['rx_count']//2];api.highlight_node(node['tx_index'],node['rx_index'],1.);attribute=bpy.data.objects[cfg['highlight_object']].data.attributes['nominal_weight'];assert attribute.data[node['marker_start']].value==1.
 api.reset_highlights();near=api.set_touch_visualization(*node['local_coordinate'][:2],1.);weights=[n['touch_proximity_visualization_weight'] for n in near];assert len([x for x in weights if x>0])>1;assert max(weights)>.999
 ordered=api.get_nearest_sensor_nodes(*node['local_coordinate'][:2],ctrl['touch_radius']);assert ordered==sorted(ordered,key=lambda n:(n['distance'],n['id']))
 api.reset_highlights();assert all(ob['nominal_visual_highlight_weight']==0 and ob['touch_proximity_visualization_weight']==0 for ob in api._node_objects())
 # All generated meshes lie in the sensor's X/Y footprint; existing meshes/UVs/material slots unchanged.
 for name,digest in cfg['source_mesh_hashes'].items():assert meshhash(bpy.data.objects[name])==digest,name
 for name,slots in cfg['source_material_slots'].items():assert [m.name if m else None for m in bpy.data.objects[name].data.materials]==slots
 for path,digest in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
 for k,val in saved.items():ctrl[k]=val
 explode['explode_factor']=oldfactor;explode.update_tag();api.reset_highlights()
 # Restore saved control state after neutral tests; no source animation data is changed.
 for k,val in saved.items():ctrl[k]=val
 api.update_visualization();bpy.context.scene.frame_set(oldframe);bpy.context.view_layer.update()
 result={'passed':True,'tx_count':cfg['tx_count'],'rx_count':cfg['rx_count'],'node_count':len(cfg['nodes']),'channel_conductors_single_connected_polygon':True,'solid_film_meshes_closed_manifold':True,'same_family_polygon_intersections':0,'tx_rx_dielectric_gap':cfg['base_plane_separation']-cfg['conductor_thickness'],'minimum_conductor_footprint_margin':margin,'evaluated_conductor_vertices_detail_1':totalverts,'integration_tests':state_tests,'tx_only_rx_only_visibility_tests':True,'global_grid_visibility_test':True,'independent_channel_highlights':True,'single_node_highlight_test':True,'touch_falloff_nonzero_node_count':len([x for x in weights if x>0]),'proximity_distance_sort_test':True,'reset_test':True,'existing_mesh_uv_material_assignments_unchanged':True,'dependency_hashes_unchanged':True,'thickness_extreme_request_gap':extreme_gap,'detail_level_vertex_counts_first_tx':detail_counts,'logical_nodes_are_lightweight_empties':True,'scope':'Geometric connectivity/isolation and explanatory shader weights, not electrical simulation or an Apple design verification'}
 if update_manifest:
  mp=BASE/'asset_manifest.json';m=json.loads(mp.read_text());entry=m['capacitive_electrodes'];paths=[entry['file']]+entry['scripts']+entry['previews'];outputs={}
  for name in paths:
   p=BASE/name;assert p.is_file() and p.stat().st_size>0,name;outputs[name]={'bytes':p.stat().st_size}
   if p.suffix=='.png':outputs[name]['resolution']=list(struct.unpack('>II',p.read_bytes()[16:24]))
  result['outputs']=outputs;entry['validation']=result;mp.write_text(json.dumps(m,indent=2))
 return result

if __name__=='__main__':
 if not any(o.get('capacitive_electrode_asset',False) for o in bpy.data.objects):bpy.ops.wm.open_mainfile(filepath=str(BASE/'assets/04_capacitive_electrodes.blend'))
 result=validate_electrodes(True);(BASE/'_build/electrode_validation.json').write_text(json.dumps(result,indent=2));print('TASK04_VALIDATION_PASSED',json.dumps(result))
