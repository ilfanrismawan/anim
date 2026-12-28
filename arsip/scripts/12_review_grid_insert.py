"""Chapter-level camera review around the existing grid insert; no rendering."""
from pathlib import Path
import json,subprocess,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';S=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
common={'focal_target':'Existing electrode TX/RX geometry relative to SCREEN_Center','geometry_visibility_strategy':'Reuse the approved chapter-three collection visibility; no new mesh or shader changes.','scientific_disclaimer':'Existing colored electrode geometry is a conceptual educational model, not a documented Apple manufacturing stack.','reveal_technique':'none','transition_intent':'Cut in CapCut with shared screen orientation; preserve narration time and all source event evaluation.','orientation_anchor':'The same existing electrode lattice and alternating TX/RX colors.'}
shots=[]
for data in [
 {'id':'grid_context_before','start_frame':1,'end_frame':107,'source_first':515,'source_last':621,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Establish the full screen-wide electrode lattice and its existing TX reveal.','camera_angle_reason':'Front view establishes how the network spans the screen.','camera_movement_reason':'Hold orientation before the closer view.'},
 {'id':'D_crossing','start_frame':108,'end_frame':152,'source_first':622,'source_last':666,'shot_size':'extreme macro','angle_family':'shallow oblique','camera_move':'short oblique sweep','new_information':'Resolve repeated TX/RX diamond crossings and narrow connecting traces during the original RX reveal.','camera_angle_reason':'A close oblique angle distinguishes the crossing geometry from the preceding full-screen view.','camera_movement_reason':'Sweep gently across a fixed physical target to make the lattice legible without changing sensor behavior.'},
 {'id':'grid_context_after','start_frame':153,'end_frame':239,'source_first':667,'source_last':753,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Return to the full grid and its original localized touch response.','camera_angle_reason':'Restore the viewer to the screen coordinate system after the macro insert.','camera_movement_reason':'Hold the overall screen in view while the existing response becomes visible.'},
]:shots.append(dict(common,**data))
plan={'fps':30,'total_frames':239,'scope':'Chapter 3 only; local 1-239 maps to original timeline 515-753. Existing before/after clips are reused in CapCut, not rerendered.','shots':shots}
path=R/'grid_camera_review_plan.json';path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
for tool in ['validate_shot_diversity.py','validate_virtual_cinematography.py']:
 p=subprocess.run([sys.executable,'-B',str(S/tool),str(path)],capture_output=True,text=True);(R/('D_'+tool.replace('.py','.json'))).write_text(p.stdout,encoding='utf-8');assert p.returncode==0,(p.stdout,p.stderr)
p=subprocess.run([sys.executable,'-B',str(S/'build_camera_briefs.py'),str(path),'--output',str(B/'previews/12_dynamic/camera_briefs')],capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)
print('GRID_CAMERA_REVIEW_PASSED; three contextual shots, no new speech or source geometry')
