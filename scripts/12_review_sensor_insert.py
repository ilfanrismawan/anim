"""Chapter-level camera review around the existing grid insert; no rendering."""
from pathlib import Path
import json,subprocess,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';S=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
common={'focal_target':'Existing SCREEN_TouchSensor film in exploded stack','geometry_visibility_strategy':'Shot C hides only SCREEN_CoverGlass after source evaluation to expose the existing sensor film; all other shots reuse original visibility.','scientific_disclaimer':'Layer thickness and spacing are explanatory, not a documented Apple manufacturing stack.','reveal_technique':'none','transition_intent':'Cut in CapCut with shared screen orientation; preserve narration time and all source event evaluation.','orientation_anchor':'The original camera notch and cyan sensor-film outline anchor screen orientation.'}
shots=[]
for data in [
 {'id':'sensor_context_before','start_frame':1,'end_frame':200,'source_first':224,'source_last':423,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Establish the existing exploded screen stack.','camera_angle_reason':'Existing wide view establishes the screen footprint.','camera_movement_reason':'Hold orientation before the closer view.'},
 {'id':'C_sensor_layer','start_frame':201,'end_frame':245,'source_first':424,'source_last':468,'shot_size':'extreme macro','angle_family':'shallow oblique','camera_move':'short oblique sweep','new_information':'Reveal the cyan sensor film behind cover glass, distinct from the lower optical and display layers.','camera_angle_reason':'Opposite oblique view exposes the sensor-film silhouette after the glass cutaway.','camera_movement_reason':'Short oblique drift separates the sensor edge from lower display layers.'},
 {'id':'sensor_context_after','start_frame':246,'end_frame':291,'source_first':469,'source_last':514,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Return to the full exploded stack before the next electrode chapter.','camera_angle_reason':'Restore the viewer to the screen coordinate system after the macro insert.','camera_movement_reason':'Restore the original stack animation and orientation.'},
]:shots.append(dict(common,**data))
plan={'fps':30,'total_frames':291,'scope':'Chapter 2 only; local 1-291 maps to original timeline 224-514. Existing before/after clips are reused in CapCut, not rerendered.','shots':shots}
path=R/'sensor_camera_review_plan.json';path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
for tool in ['validate_shot_diversity.py','validate_virtual_cinematography.py']:
 p=subprocess.run([sys.executable,'-B',str(S/tool),str(path)],capture_output=True,text=True);(R/('C_'+tool.replace('.py','.json'))).write_text(p.stdout,encoding='utf-8');assert p.returncode==0,(p.stdout,p.stderr)
p=subprocess.run([sys.executable,'-B',str(S/'build_camera_briefs.py'),str(path),'--output',str(B/'previews/12_dynamic/camera_briefs')],capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)
print('SENSOR_CAMERA_REVIEW_PASSED; three contextual shots, no new speech or source geometry')
