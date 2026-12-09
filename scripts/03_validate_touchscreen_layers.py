"""Validate Task 03. blender -b assets/03_touchscreen_layers.blend --python this_file.py"""
import bpy,json,hashlib,bmesh
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parents[1]

def validate_layers(update_manifest=False):
 root=bpy.data.objects['SCREEN_AssemblyRoot'];ctrl=bpy.data.objects['SCREEN_ExplodeControl'];cfg=json.loads(root['assembly_spec']);outline=cfg['footprint'];layers=cfg['layers'];report={}
 old=ctrl['explode_factor'];old_labels=ctrl['show_labels'];section=ctrl['preview_section_enabled'];ctrl['preview_section_enabled']=False
 def refresh():ctrl.update_tag();bpy.context.scene.frame_set(bpy.context.scene.frame_current);bpy.context.view_layer.update()
 refresh()
 required=['SCREEN_CoverGlass','SCREEN_TouchSensor','SCREEN_OpticalBonding','SCREEN_OLED_Emission','SCREEN_OLED_Substrate','SCREEN_DisplayBacking']
 assert all(n in bpy.data.objects for n in required)
 assert all(c in bpy.data.collections for c in ['ASSET_TouchscreenLayers','SCREEN_OLED','SENSOR_IntegrationPoints'])
 n=len(outline);max_xy_error=0
 for spec in layers:
  ob=bpy.data.objects[spec['name']];assert ob.type=='MESH' and len(ob.data.vertices)==n
  max_xy_error=max(max_xy_error,max((Vector((v.co.x,v.co.y))-Vector(p[:2])).length for v,p in zip(ob.data.vertices,outline)))
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();bm=bmesh.new();bm.from_mesh(mesh)
  assert all(e.is_manifold for e in bm.edges),ob.name
  bm.free();ev.to_mesh_clear()
 assert max_xy_error<1e-6
 tests=[]
 for factor in [0.,.5,1.]:
  ctrl['explode_factor']=factor;refresh();bounds=[]
  for spec in layers:
   ob=bpy.data.objects[spec['name']];local=root.matrix_world.inverted()@ob.matrix_world;top=(local@Vector((0,0,0))).z;bottom=top-spec['thickness'];expected=spec['rest_top']+spec['explode_rank']*ctrl['explode_distance']*(factor*factor*(3-2*factor))
   assert abs(top-expected)<1e-5,(ob.name,top,expected)
   assert abs((local@Vector((0,0,0))).x)<1e-6 and abs((local@Vector((0,0,0))).y)<1e-6
   bounds.append({'object':ob.name,'top':top,'bottom':bottom})
  gaps=[bounds[i]['bottom']-bounds[i+1]['top'] for i in range(len(bounds)-1)]
  assert min(gaps)>-1e-5
  if factor==0:assert max(abs(g) for g in gaps)<1e-5
  for name in ['SENSOR_Center','SENSOR_TopLeft','SENSOR_TopRight','SENSOR_BottomLeft','SENSOR_BottomRight']:
   ref=bpy.data.objects[name];assert ref.parent==bpy.data.objects['SCREEN_TouchSensor'];assert abs(ref.location.z+layers[1]['thickness']/2)<1e-6
  tests.append({'explode_factor':factor,'layer_bounds_root_local':bounds,'adjacent_gaps':gaps})
 # Drivers for opacity and labels evaluate in the actual saved scene.
 opacity=ctrl['layer_opacity'];ctrl['layer_opacity']=.37;refresh()
 for mat in [bpy.data.materials[n] for n in cfg['material_names']]:
  mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_SHADER');assert abs(mix.inputs[0].default_value-.37)<1e-5
 ctrl['layer_opacity']=opacity;ctrl['explode_factor']=1.;ctrl['show_labels']=True;refresh();assert not bpy.data.objects['LABEL_CoverGlass'].hide_render
 ctrl['show_labels']=False;refresh();assert bpy.data.objects['LABEL_CoverGlass'].hide_render
 ctrl['explode_factor']=old;ctrl['show_labels']=old_labels;ctrl['preview_section_enabled']=section;refresh()
 for p,h in cfg['dependency_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 # The appended preview copy retains source mesh/UV/material data; only a reversible modifier masks the source wallpaper face.
 body=bpy.data.objects[cfg['phone_body_object']]
 def meshhash(o):
  me=o.data
  return hashlib.sha256(repr(([tuple(v.co) for v in me.vertices],[(tuple(p.vertices),p.material_index) for p in me.polygons],[[tuple(x.uv) for x in l.data] for l in me.uv_layers],[x.name if x else None for x in me.materials])).encode()).hexdigest()
 assert meshhash(body)==cfg['source_body_mesh_hash']
 for mat in [bpy.data.materials[n] for n in cfg['material_names']]:
  output=next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);assert output.inputs['Surface'].is_linked
  image_checks=[]
 for image in bpy.data.images:
  if image.source=='FILE':
   available=bool(image.packed_file) or Path(bpy.path.abspath(image.filepath)).exists();assert available,image.name
   image_checks.append({'name':image.name,'packed':bool(image.packed_file),'available':available})
 report={'image_dependencies':image_checks,'passed':True,'footprint_max_xy_error':max_xy_error,'glass_front_surface_plane_residual':cfg['source_plane_residual'],'closed_manifold_layer_meshes':True,'assembled_adjacent_gaps_zero':True,'controller_tests':tests,'opacity_driver_test_passed':True,'label_toggle_test_passed':True,'sensor_reference_points_follow_sensor':True,'phone_preview_source_mesh_uv_materials_unchanged':True,'dependency_hashes_unchanged':True,'validation_scope':'Exact extracted footprint and Z intervals; reversible educational slabs fit the active-display aperture. Thicknesses and gaps are illustrative, not manufacturing measurements.'}
 if update_manifest:
  mp=BASE/'asset_manifest.json';manifest=json.loads(mp.read_text());manifest['touchscreen_layers']['validation']=report;mp.write_text(json.dumps(manifest,indent=2))
 return report

if __name__=='__main__':
 if 'SCREEN_AssemblyRoot' not in bpy.data.objects:bpy.ops.wm.open_mainfile(filepath=str(BASE/'assets/03_touchscreen_layers.blend'))
 r=validate_layers(True);(BASE/'_build/touchscreen_validation.json').write_text(json.dumps(r,indent=2));print('TASK03_VALIDATION_PASSED',json.dumps(r))


