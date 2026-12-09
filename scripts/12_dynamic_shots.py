"""Additional camera-only inserts. Render exactly one clip; never the full film.

Existing phone, hand, shaders, scientific state and UI are evaluated by the
approved Task10 runtime. New camera data live only in the Task12 working copy.
Each finished clip must be saved to CapCut before the next final clip starts.
"""
from pathlib import Path
import bpy,sys,json,importlib.util,time,hashlib,math,subprocess,os
from mathutils import Vector,Matrix
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';P=B/'previews/12_dynamic';OUT=B/'renders/12_dynamic';EX=B/'exports/12_dynamic'
for p in [R,P,OUT,EX]:p.mkdir(parents=True,exist_ok=True)
SOURCE=B/'scenes/10_final_animation_temporal_qa.blend'
PLAN=[
 dict(id='A_fingertip',first=82,last=123,source_first=82,mode='finger',direction=[-.85,.65,1.6],end_direction=[-.65,.8,1.6],purpose='Hook: why a finger is detected; alternate macro approach'),
 dict(id='B_glass_side',revision=2,first=328,last=366,source_first=328,mode='layers',direction=[-1.7,-1.1,.8],end_direction=[-1.45,-1.25,.95],purpose='Behind the glass: side view separates existing layers, framed along screen height for portrait'),
 dict(id='C_sensor_layer',revision=2,first=424,last=468,source_first=424,mode='sensor',direction=[.75,-1.2,1.1],end_direction=[.45,-1.1,1.3],purpose='Reveal the existing sensor film by hiding only the occluding cover glass in this independent cutaway shot'),
 dict(id='D_crossing',first=622,last=666,source_first=622,mode='grid',direction=[-.3,-.4,1.8],end_direction=[.15,-.3,1.8],purpose='Electrode network: visible TX/RX crossings'),
 dict(id='E_field_side',first=841,last=885,source_first=841,mode='field',direction=[-1.4,.3,.85],end_direction=[-1.1,.45,1.05],purpose='Conductive finger and local capacitive coupling; field curves are illustrative, not sparks'),
 dict(id='F_measurement',revision=2,first=1093,last=1137,source_first=1093,mode='matrix',direction=[-.12,-.12,1.8],end_direction=[.08,-.08,1.8],purpose='Macro of the existing relative response matrix: isolate the localized sensor response without diagnostic labels or invented readings'),
 dict(id='G_app_detail',first=1303,last=1347,source_first=1303,mode='ui',direction=[-.15,.15,1.8],end_direction=[.12,.1,1.8],purpose='Actual app response after the original valid tap'),
 dict(id='H_recap_field',first=1396,last=1440,source_first=841,mode='field',direction=[-.95,-.3,1.15],end_direction=[-.55,-.15,1.25],purpose='Narration recap: illustrative replay of the same original coupling event, beginning before the field lines fade'),
 dict(id='I_recap_controller',first=1465,last=1509,source_first=1100,mode='panel',direction=[.18,.1,1.8],end_direction=[-.08,.12,1.8],purpose='Narration recap: same existing controller event, not a second tap'),
 dict(id='J_closing_orbit',first=1612,last=1701,source_first=1612,mode='phone',direction=[-.65,-.45,1.8],end_direction=[.4,-.35,1.8],purpose='Closing hold becomes a restrained product orbit'),
 dict(id='K_closing_ui',first=1711,last=1800,source_first=1711,mode='ui',direction=[.25,.18,1.9],end_direction=[-.15,.1,1.9],purpose='Final macro of the real open app, with a slow camera drift'),
]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2),encoding='utf-8');os.replace(tmp,path)
def load():
 sp=importlib.util.spec_from_file_location('dynamic12_qa',B/'scripts/10_temporal_qa_runtime.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def setup():
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE));rt=load();rt.initialize();rt.apply_preset('FINAL',32);s=bpy.context.scene;s['show_editorial_overlay']=False;cfg=rt.source().config()
 col=bpy.data.collections.new('DYNAMIC12_Cameras');s.collection.children.link(col)
 cam=bpy.data.objects[cfg['shot_cameras'][0]].copy();cam.data=cam.data.copy();cam.name='CAM12_DynamicInsert';col.objects.link(cam);cam.parent=None;cam.animation_data_clear()
 for c in list(cam.constraints):cam.constraints.remove(c)
 cam.data.dof.use_dof=False;cam.data.clip_end=400
 # Offline evaluation is explicit. Render's internal frame update must not
 # reactivate the source shot camera via handlers or camera-bound markers.
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post,bpy.app.handlers.render_pre]:
  for fn in list(handlers):
   if fn.__name__.startswith(('_production_','_optimized_','_temporalqa_','_cinematic_','_field_fx_','_touch_processing_','_ui_frame_')):handlers.remove(fn)
 for marker in s.timeline_markers:marker.camera=None
 return rt,cfg,cam
def evaluate(rt,cfg,cam,shot,frame):
 sf=shot['source_first']+frame-shot['first'];s=bpy.context.scene;s.frame_set(sf);result=rt.evaluate_frame(sf);u=rt.source().load('09_animate_cameras').utilities();R0=bpy.data.objects[cfg['screen_reference']].matrix_world
 screen_rotation=R0.to_quaternion();w,h=cfg['screen_width'],cfg['screen_height'];mode=shot['mode'];width=None;height=None
 if mode=='phone':pts=u.evaluated_points([bpy.data.objects[n] for n in cfg['phone_objects']]);margin=1.22
 elif mode=='layers':pts=u.evaluated_points([bpy.data.objects[n] for n in cfg['layers']+cfg['phone_objects']]);margin=1.18
 elif mode=='sensor':
  bpy.data.objects['SCREEN_CoverGlass'].hide_render=True
  ob=bpy.data.objects['SCREEN_TouchSensor'];pts=u.evaluated_points([ob]);margin=1.12
 elif mode=='panel':pts=u.evaluated_points([bpy.data.objects['TOUCH_DiagnosticPanel']]);margin=1.12
 elif mode=='matrix':
  # Shot-only visibility: keep the actual response mesh and its panel, without
  # clipped diagnostic text or peripheral charts in this macro composition.
  for ob in bpy.data.objects:
   if ob.name.startswith('TOUCH_') and ob.name not in {'TOUCH_ResponseMatrix','TOUCH_DiagnosticPanel','TOUCH_MatrixCentroidMarker'}:ob.hide_render=True
  pts=u.evaluated_points([bpy.data.objects['TOUCH_ResponseMatrix']]);margin=1.14
 elif mode=='ui':center=R0@Vector((0,h*.12,.025));width=w*.92;height=h*.66;margin=1.15
 elif mode=='grid':center=R0@Vector((cfg['touch_target'][0]*.5,cfg['touch_target'][1]*.4,.06));width=w*.5;height=h*.36;margin=1.15
 else:
  center=R0@Vector((cfg['touch_target'][0],cfg['touch_target'][1],.08));width=w*(.52 if mode=='finger' else .68);height=width*1.45;margin=1.17
 if width is not None:
  pts=[center+screen_rotation@Vector((x*width/2,y*height/2,z*w*.04)) for x in [-1,1] for y in [-1,1] for z in [-1,1]]
 center=u.bounds_center(pts);t=(frame-shot['first'])/max(1,shot['last']-shot['first']);t=t*t*(3-2*t);back=(screen_rotation@Vector(shot['direction']).lerp(Vector(shot['end_direction']),t)).normalized();up=screen_rotation@Vector((0,1,0));right=up.cross(back).normalized();vertical=back.cross(right);mat=Matrix((right,vertical,back)).transposed().to_4x4();mat.translation=center+back*20;cam.matrix_world=mat;cam.data.type='PERSP';cam.data.lens=52;s.camera=cam;bpy.context.view_layer.update();u.frame_points(cam,pts,margin,s);bpy.context.view_layer.update();cam.data.clip_start=max(.01,min(1.,(cam.matrix_world.translation-center).length*.1))
 for n in cfg['labels'].values():assert bpy.data.objects[n].hide_render
 return {'timeline_frame':frame,'source_frame':sf,'camera':list(cam.matrix_world.translation),'target':list(center),'shot_state':result['trajectory']['shot']}
def main():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];index=args.index('--shot') if '--shot' in args else -1
 if index<0:raise SystemExit('An explicit --shot ID is required; full-film rendering is not supported.')
 shot=next(x for x in PLAN if x['id']==args[index+1]);motion_preview='--motion-preview' in args;preview='--preview' in args or motion_preview;rt,cfg,cam=setup();s=bpy.context.scene
 write(R/'shot_plan.json',{'source':str(SOURCE),'source_sha256':sha(SOURCE),'resolution':[1080,1920],'fps':30,'samples':32,'policy':'Insert-only cameras; preserve sources, voice timing, subtitles and full existing base edit. Every final clip goes to CapCut before starting the next. No full-film Blender render.','shots':PLAN})
 if not preview:
  previous=PLAN.index(shot)-1
  gate_override='--render-only-user-request' in args
  if gate_override:
   write(R/(shot['id']+'_render_only_request.json'),{'user_request':'lanjut render','scope':'Render this one independent clip only; no CapCut import is claimed. Existing pending insert B remains pending.','shot':shot['id'],'next_action':'Upload and edit this clip in CapCut after rendering; do not start another shot automatically.'})
  previous_saved=previous<0 or (R/(PLAN[previous]['id']+'_capcut_saved.json')).is_file()
  previous_ui_verified=previous>=0 and (R/(PLAN[previous]['id']+'_capcut_ui_inserted.json')).is_file()
  if previous>=0 and not (previous_saved or previous_ui_verified) and not gate_override:raise RuntimeError('Previous insert must be saved or visibly verified in the active CapCut editor before rendering the next clip.')
 frames=range(shot['first'],shot['last']+1) if motion_preview or not preview else sorted(set([shot['first'],(shot['first']+shot['last'])//2,shot['last']]))
 folder=(P if preview else OUT)/(shot['id']+('_r'+str(shot['revision']) if shot.get('revision') else '')+('_motion' if motion_preview else ''));folder.mkdir(exist_ok=True);s.render.resolution_percentage=20 if motion_preview else 33 if preview else 100
 # The approved frame handler is not invoked during render; original frame-setting
 # happens before the insert camera is installed, preserving scientific dependency order.
 rows=[];started=time.time()
 for frame in frames:
  path=folder/f'{frame:04d}.png';state=evaluate(rt,cfg,cam,shot,frame);t=time.time()
  if preview or not path.is_file():s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  assert s.camera==cam,'Source camera unexpectedly replaced the insert camera'
  state.update(seconds=time.time()-t,file=str(path));rows.append(state);write(R/'status.json',{'status':'preview' if preview else 'rendering','shot':shot['id'],'frame':frame,'last':shot['last'],'elapsed_seconds':time.time()-started});print('DYNAMIC12_FRAME',json.dumps(state),flush=True)
 write(folder/'frames.json',rows)
 if preview:return
 s['dynamic12_insert_plan']=json.dumps(PLAN);s['dynamic12_source_sha256']=sha(SOURCE);s.render.resolution_percentage=100;bpy.ops.wm.save_as_mainfile(filepath=str(B/'scenes/12_dynamic_shots_working.blend'))
 ff=B/'_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';file=EX/(shot['id']+'.mp4');count=shot['last']-shot['first']+1
 subprocess.run([str(ff),'-hide_banner','-loglevel','error','-y','-framerate','30','-start_number',str(shot['first']),'-i',str(folder/'%04d.png'),'-frames:v',str(count),'-an','-c:v','libx264','-preset','medium','-crf','12','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(file)],check=True)
 check=subprocess.run([str(ff),'-hide_banner','-loglevel','error','-i',str(file),'-f','null','-','-progress','pipe:1'],check=True,capture_output=True,text=True);progress=dict(x.split('=',1) for x in check.stdout.splitlines() if '=' in x);assert int(progress['frame'])==count and not check.stderr.strip()
 write(R/(shot['id']+'_rendered.json'),{'shot':shot,'file':str(file),'bytes':file.stat().st_size,'sha256':sha(file),'frames':count,'source_sha256':sha(SOURCE),'next_action':'Upload this clip and save it into the existing CapCut draft before the next render.'});write(R/'status.json',{'status':'awaiting_capcut_save','shot':shot['id'],'file':str(file)})
if __name__=='__main__':main()


