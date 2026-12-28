"""Validate bounded QA state/geometry preservation without rendering."""
import bpy,json,hashlib,importlib.util
from pathlib import Path
B=Path(__file__).resolve().parents[1]
def load(name):
 sp=importlib.util.spec_from_file_location('qa_validate_'+name,B/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
FRAMES=[1,224,338,349,515,753,754,918,922,933,947,1005,1149,1227,1229,1232,1254,1260,1265,1269,1272,1290,1291,1686,933,1]
def snapshot(filename,runtime):
 bpy.ops.wm.open_mainfile(filepath=str(B/'scenes'/filename));m=load(runtime);m.initialize();v=load('09_validate_optimization');a=m.source();cfg=a.config();states=[]
 for f in FRAMES:
  bpy.context.scene.frame_set(f);result=m.evaluate_frame(f);states.append(json.loads(json.dumps(result,default=lambda x:list(x))));print('QA_VALIDATE_FRAME',runtime,f,flush=True)
 geometry=v.hashed_geometry();field=a.load('09_integrate_scientific_fx').api().adapter().field_api().config();style_curves=[];control_geometry={}
 for key in ['baseline_object','dimmed_object']:
  obj=bpy.data.objects[field[key]];style_curves.append('CURVE:'+obj.data.name);control_geometry[obj.name]=[[[list(p.co),list(p.handle_left),list(p.handle_right),p.radius] for p in spline.bezier_points] for spline in obj.data.splines]
 for key in style_curves:geometry.pop(key,None)
 return {'states':states,'metadata':v.metadata(),'geometry_except_intentional_field_width':geometry,'field_control_geometry':control_geometry,'timeline':[bpy.context.scene.frame_start,bpy.context.scene.frame_end,bpy.context.scene.render.fps]}
def main():
 a=snapshot('09_final_animation_optimized.blend','09_optimized_runtime');b=snapshot('10_final_animation_temporal_qa.blend','10_temporal_qa_runtime');v=load('09_validate_optimization');b['metadata']['source_materials']={k:value for k,value in b['metadata']['source_materials'].items() if k in a['metadata']['source_materials']};errors=v.compare(a,b);hashes=json.loads((B/'reports/temporal_qa/source_hashes_before.json').read_text());changed={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p,h in hashes.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h};result={'passed':not errors and not changed,'comparison_errors':errors,'changed_source_or_benchmark_files':changed,'protected_files':len(hashes),'frames_in_order':FRAMES,'intentional_differences':'Shot4 presentation-only bevel multiplier1.6 and field material emission1.5; source curve control points, handle positions and per-point radii are compared exactly within 1e-4, together with scientific states, UI states, camera movement, mesh/UV data, root specs, hierarchy and actions.'};(B/'reports/temporal_qa/preservation_validation.json').write_text(json.dumps(result,indent=2));print('QA_VALIDATION_RESULT',json.dumps(result),flush=True)
if __name__=='__main__':main()
