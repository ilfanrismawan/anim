"""Chapter-level camera review around the existing grid insert; no rendering."""
from pathlib import Path
import json,subprocess,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';S=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
common={'focal_target':'Existing TOUCH_ResponseMatrix mesh and localized response patch','geometry_visibility_strategy':'Reuse chapter-five collection visibility; frame only the existing response-matrix mesh, preserving all original controller evaluation.','scientific_disclaimer':'Green intensity depicts the existing normalized educational response, not measured Apple hardware data.','reveal_technique':'none','transition_intent':'Cut in CapCut with shared screen orientation; preserve narration time and all source event evaluation.','orientation_anchor':'The same response matrix retains its row and column orientation.'}
shots=[]
for data in [
 {'id':'measurement_context_before','start_frame':1,'end_frame':87,'source_first':1006,'source_last':1092,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Establish the existing controller measurement panel and comparison.','camera_angle_reason':'Front view establishes how the network spans the screen.','camera_movement_reason':'Hold orientation before the closer view.'},
 {'id':'F_measurement','start_frame':88,'end_frame':132,'source_first':1093,'source_last':1137,'shot_size':'extreme macro','angle_family':'shallow oblique','camera_move':'short oblique sweep','new_information':'Isolate the localized response patch among the 12 by 20 existing matrix cells, making its position legible.','camera_angle_reason':'A near-front macro removes tiny diagnostic readouts from the composition and exposes the cell pattern.','camera_movement_reason':'A restrained lateral drift gives the existing raised cells depth without altering their response.'},
 {'id':'measurement_context_after','start_frame':133,'end_frame':197,'source_first':1138,'source_last':1202,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Return to the existing controller position-estimation context before UI response.','camera_angle_reason':'Restore the viewer to the screen coordinate system after the macro insert.','camera_movement_reason':'Hold the overall screen in view while the existing response becomes visible.'},
]:shots.append(dict(common,**data))
plan={'fps':30,'total_frames':197,'scope':'Chapter 5 only; local 1-197 maps to original timeline 1006-1202. Existing before/after clips are reused in CapCut, not rerendered.','shots':shots}
path=R/'measurement_camera_review_plan.json';path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
for tool in ['validate_shot_diversity.py','validate_virtual_cinematography.py']:
 p=subprocess.run([sys.executable,'-B',str(S/tool),str(path)],capture_output=True,text=True);(R/('F_'+tool.replace('.py','.json'))).write_text(p.stdout,encoding='utf-8');assert p.returncode==0,(p.stdout,p.stderr)
p=subprocess.run([sys.executable,'-B',str(S/'build_camera_briefs.py'),str(path),'--output',str(B/'previews/12_dynamic/camera_briefs')],capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)
print('MEASUREMENT_CAMERA_REVIEW_PASSED; three contextual shots, no new speech or source geometry')
