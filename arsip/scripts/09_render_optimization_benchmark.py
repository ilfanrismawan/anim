"""Contended full render must be stopped. Seven shots x measured presets only."""
import bpy,json,time,csv,sys,importlib.util,ctypes,os,hashlib
from pathlib import Path
B=Path('D:/Anim');SOURCE=B/'scenes/09_final_animation_clean.blend';FRAMES=[163,435,688,937,1149,1269,1686]
def load(name):
 sp=importlib.util.spec_from_file_location('bench_'+name,B/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def rss():
 class P(ctypes.Structure):_fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong)]+[(n,ctypes.c_size_t) for n in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage','PrivateUsage']]
 p=P();p.cb=ctypes.sizeof(p);ctypes.windll.kernel32.GetCurrentProcess.restype=ctypes.c_void_p;ctypes.windll.psapi.GetProcessMemoryInfo.argtypes=[ctypes.c_void_p,ctypes.POINTER(P),ctypes.c_ulong];ok=ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(),ctypes.byref(p),p.cb);return {'rss_mb':p.WorkingSetSize/1048576,'peak_rss_mb':p.PeakWorkingSetSize/1048576,'process_page_faults':p.PageFaultCount}

def run(case):
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE));s=bpy.context.scene;a=load('09_assemble_scene');opt=load('09_optimized_runtime');a.initialize();details=[]
 if case in ['E_simplified','F_optimized']:details=opt.simplify_materials(True)
 if case=='F_optimized':opt.initialize()
 else:a.initialize()
 if case=='A_original':s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16
 elif case=='D_540':s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16
 else:s.render.engine=opt.eevee_engine();s.eevee.taa_render_samples=32 if case in ['B_eevee32','F_optimized'] else 16;s.eevee.use_raytracing=False
 s.render.resolution_x=540 if case=='D_540' else 1080;s.render.resolution_y=960 if case=='D_540' else 1920;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=40;s.render.use_sequencer=False
 if case in ['E_simplified','F_optimized']:s.render.use_simplify=True;s.render.simplify_subdivision_render=1;s.render.use_motion_blur=False
 folder=B/'previews/render_comparison'/case;folder.mkdir(exist_ok=True);rows=[]
 for shot,f in enumerate(FRAMES,1):
  path=folder/f'shot_{shot:02d}_{f:04d}.png';start=time.perf_counter();s.frame_set(f);eval_seconds=time.perf_counter()-start;before=rss();s.render.filepath=str(path);start=time.perf_counter();cpu_start=time.process_time();bpy.ops.render.render(write_still=True);render_seconds=time.perf_counter()-start;cpu_seconds=time.process_time()-cpu_start;after=rss()
  if case=='B_eevee32' and shot==1:
   import gpu
   gpu_data={}
   for getter in ['renderer_get','vendor_get','version_get','device_type_get','backend_type_get']:
    try:gpu_data[getter]=getattr(gpu.platform,getter)()
    except Exception as error:gpu_data[getter]=str(error)
   gpu_data['preference_backend']=str(getattr(bpy.context.preferences.system,'gpu_backend','not exposed'));(B/'reports/render_eevee_device.json').write_text(json.dumps(gpu_data,indent=2))
  row={'case':case,'shot':shot,'frame':f,'engine':s.render.engine,'width':s.render.resolution_x,'height':s.render.resolution_y,'samples':s.cycles.samples if s.render.engine=='CYCLES' else s.eevee.taa_render_samples,'evaluation_seconds':eval_seconds,'render_seconds':render_seconds,'cpu_seconds':cpu_seconds,'effective_cpu_cores':cpu_seconds/render_seconds,'total_seconds':eval_seconds+render_seconds,'rss_mb':after['rss_mb'],'peak_rss_mb':after['peak_rss_mb'],'page_faults_delta':after['process_page_faults']-before['process_page_faults'],'image':str(path),'quality_review':'pending visual inspection'};rows.append(row);(B/f'reports/render_benchmark_{case}.json').write_text(json.dumps(rows,indent=2));print('BENCH_RESULT',json.dumps(row),flush=True)
  allrows=[]
  for report in sorted((B/'reports').glob('render_benchmark_*.json')):allrows.extend(json.loads(report.read_text()))
  with (B/'reports/render_benchmark.csv').open('w',newline='') as stream:
   writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader();writer.writerows(allrows)
 if case=='F_optimized':
  s.frame_set(1);opt.apply_preset('FINAL');s['show_editorial_overlay']=False;s['optimized_render_presets']=json.dumps(opt.PRESETS);s['optimization_source_file']=str(SOURCE);s['optimization_source_sha256']=hashlib.sha256(SOURCE.read_bytes()).hexdigest();s['optimization_profile']='Eevee32, local thin-glass and depth-writing UI material adapters, unchanged scientific dependency ordering with cached specifications and corrected UI depth precision.';text=bpy.data.texts.new('09_optimized_runtime.py');text.write((B/'scripts/09_optimized_runtime.py').read_text());text=bpy.data.texts.new('OPTIMIZATION_README');text.write('Run external scripts/09_optimized_runtime.py after reopening. Do not initialize original production callbacks at the same time. Original source assets/scripts are unchanged. Only local material copies provide faster thin-glass/transparency and depth-correct UI approximation. Original event track, timing, camera rigs, mesh coordinates and armature rest data are retained. No full render started.');bpy.ops.wm.save_as_mainfile(filepath=str(B/'scenes/09_final_animation_optimized.blend'))
 print('BENCH_CASE_COMPLETE',case,flush=True)
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1])
