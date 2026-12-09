"""Save the non-destructive adapter while retaining unused original shader datablocks."""
import bpy,json,hashlib,importlib.util
from pathlib import Path
B=Path(__file__).resolve().parents[1];source=B/'scenes/09_final_animation_clean.blend';bpy.ops.wm.open_mainfile(filepath=str(source))
original_materials=sorted(m.name for m in bpy.data.materials)
for m in bpy.data.materials:m.use_fake_user=True
sp=importlib.util.spec_from_file_location('final_runtime',B/'scripts/09_optimized_runtime.py');opt=importlib.util.module_from_spec(sp);sp.loader.exec_module(opt);opt.simplify_materials(True);opt.initialize();opt.apply_preset('FINAL');s=bpy.context.scene;s.frame_set(1);s['show_editorial_overlay']=False;s['optimized_render_presets']=json.dumps(opt.PRESETS);s['optimization_source_file']=str(source);s['optimization_source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest();s['original_materials_preserved']=json.dumps(original_materials);s['optimization_profile']='Eevee32, local shader adapters, unchanged source scientific/UI evaluator, read-only specification cache, adaptive near clip.'
for name,body in [('09_optimized_runtime.py',(B/'scripts/09_optimized_runtime.py').read_text()),('OPTIMIZATION_README','After reopening run scripts/09_optimized_runtime.py once, or use scripts/09_render_optimized_shots.py. FINAL1080x1920/30fps/32 samples. DRAFT360x640/16, PREVIEW540x960/32. Only local OPT_ shader copies are assigned; original shaders retained with fake users. Original source evaluator ordering is preserved. Near clip is adapted for UI depth precision. No full animation render is running. See reports/render_optimization.md.')]:
 text=bpy.data.texts.get(name) or bpy.data.texts.new(name);text.clear();text.write(body)
bpy.ops.wm.save_as_mainfile(filepath=str(B/'scenes/09_final_animation_optimized.blend'));print('FINALIZED_OPTIMIZED',len(original_materials),len(bpy.data.materials),flush=True)
