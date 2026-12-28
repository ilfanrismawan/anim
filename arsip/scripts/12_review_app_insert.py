"""Chapter-level camera review around the existing grid insert; no rendering."""
from pathlib import Path
import json,subprocess,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';S=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
common={'focal_target':'Existing open Gallery UI aligned to SCREEN_Center','geometry_visibility_strategy':'Reuse chapter-six hero/UI visibility and original gesture replay; no new phone or UI geometry.','scientific_disclaimer':'Fictional educational phone UI; preserve the original valid tap and response timing.','reveal_technique':'none','transition_intent':'Cut in CapCut with shared screen orientation; preserve narration time and all source event evaluation.','orientation_anchor':'The existing screen notch, Gallery tabs and image tiles retain orientation.'}
shots=[]
for data in [
 {'id':'app_context_before','start_frame':1,'end_frame':100,'source_first':1203,'source_last':1302,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Show the valid original tap and application opening.','camera_angle_reason':'Front view establishes how the network spans the screen.','camera_movement_reason':'Hold orientation before the closer view.'},
 {'id':'G_app_detail','start_frame':101,'end_frame':145,'source_first':1303,'source_last':1347,'shot_size':'extreme macro','angle_family':'shallow oblique','camera_move':'short oblique sweep','new_information':'Read the actual application result in macro after its original opening completes.','camera_angle_reason':'Near-front macro makes native UI tiles readable without altering layout.','camera_movement_reason':'Restrained lateral drift reveals glass depth while maintaining UI readability.'},
 {'id':'app_context_after','start_frame':146,'end_frame':176,'source_first':1348,'source_last':1378,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Restore familiar phone context before the mechanism recap.','camera_angle_reason':'Restore the viewer to the screen coordinate system after the macro insert.','camera_movement_reason':'Hold the overall screen in view while the existing response becomes visible.'},
]:shots.append(dict(common,**data))
plan={'fps':30,'total_frames':176,'scope':'Chapter 6 only; local 1-176 maps to original timeline 1203-1378. Existing before/after clips are reused in CapCut, not rerendered.','shots':shots}
path=R/'app_camera_review_plan.json';path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
for tool in ['validate_shot_diversity.py','validate_virtual_cinematography.py']:
 p=subprocess.run([sys.executable,'-B',str(S/tool),str(path)],capture_output=True,text=True);(R/('G_'+tool.replace('.py','.json'))).write_text(p.stdout,encoding='utf-8');assert p.returncode==0,(p.stdout,p.stderr)
p=subprocess.run([sys.executable,'-B',str(S/'build_camera_briefs.py'),str(path),'--output',str(B/'previews/12_dynamic/camera_briefs')],capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)
print('APP_CAMERA_REVIEW_PASSED; three contextual shots, no new speech or source geometry')
