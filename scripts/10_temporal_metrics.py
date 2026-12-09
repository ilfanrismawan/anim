"""Native PNG temporal diagnostics; statistics are diagnostics, not a perceptual quality score."""
from pathlib import Path
import json,numpy as np
from PIL import Image
B=Path(__file__).resolve().parents[1];ROOT=B/'previews/temporal_qa'
def regression_noise(tag,frames,roi,alpha_name='UI_Icon_05_Tile'):
 states=json.loads((ROOT/tag/'observed_states.json').read_text());stack=np.stack([np.asarray(Image.open(ROOT/tag/f'{f:04d}.png').convert('RGB').crop(roi),dtype=np.float64) for f in frames]);alpha=np.array([states[str(f)]['ui_visible'][alpha_name] for f in frames]);X=np.column_stack([np.ones(len(frames)),alpha]);flat=stack.reshape(len(frames),-1);fit=X@np.linalg.lstsq(X,flat,rcond=None)[0];return {'roi_xyxy':list(roi),'frames':list(frames),'alpha':alpha.tolist(),'residual_rms_0_255':float(np.sqrt(np.mean((flat-fit)**2))),'method':'Per-pixel RGB linear regression against recorded icon opacity, over a stationary clock-tile patch. Residual includes sampling noise and nonlinear display blending; not a universal flicker metric.'}
def main():
 result={};tag='before_shot04_approach_32';frames=list(range(918,934));arr=[np.asarray(Image.open(ROOT/tag/f'{f:04d}.png').crop((550,250,950,600)),dtype=np.float32) for f in frames];diff=[float(np.abs(b-a).mean()) for a,b in zip(arr,arr[1:])];result['static_electrode_roi']={'roi_xyxy':[550,250,950,600],'consecutive_mean_abs_rgb_differences':diff,'maximum_mean_difference_0_255':max(diff),'interpretation':'Stable electrode region, excluding moving finger and local field response. Tiny values distinguish thumbnail aliasing from actual native-resolution flicker.'}
 frames=list(range(1269,1277));roi=(695,974,740,986)
 for tag in ['before_shot06_open_32','after_shot06_open_64']:
  if all((ROOT/tag/f'{f:04d}.png').is_file() for f in frames):result[tag]=regression_noise(tag,frames,roi)
 if all(tag in result for tag in ['before_shot06_open_32','after_shot06_open_64']):result['ui_residual_reduction_percent']=100*(1-result['after_shot06_open_64']['residual_rms_0_255']/result['before_shot06_open_32']['residual_rms_0_255'])
 for tag in ['before_shot06_press_32','before_shot06_open_32']:
  path=ROOT/tag/'observed_states.json'
  if path.exists():
   s=json.loads(path.read_text());result[tag+'_events']={f:{k:s[f]['ui'][k] for k in ['state','open_progress','press_progress','app_id']} for f in s if int(f) in [1227,1229,1232,1254,1260,1269,1276,1290,1291]}
 (B/'reports/temporal_qa/temporal_diagnostics.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
