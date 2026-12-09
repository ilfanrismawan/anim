"""Chapter-level camera review around the existing grid insert; no rendering."""
from pathlib import Path
import json,subprocess,sys
B=Path(__file__).resolve().parents[1];R=B/'reports/12_dynamic';S=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
common={'focal_target':'Existing fingertip, field curves and TX/RX contact region','geometry_visibility_strategy':'Reuse chapter-four visibility and field evaluation in source order; no geometry, material, physical behavior or narration changes.','scientific_disclaimer':'Field curves are an explanatory representation of capacitive coupling, not visible sparks, measured field lines or an exact Apple sensor design.','reveal_technique':'none','transition_intent':'Cut in CapCut with shared screen orientation; preserve narration time and all source event evaluation.','orientation_anchor':'The same alternating lattice and approaching fingertip retain the contact-region anchor.'}
shots=[]
for data in [
 {'id':'field_context_before','start_frame':1,'end_frame':87,'source_first':754,'source_last':840,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Establish the finger approaching the screen-wide lattice.','camera_angle_reason':'Front view establishes how the network spans the screen.','camera_movement_reason':'Hold orientation before the closer view.'},
 {'id':'E_field_side','start_frame':88,'end_frame':132,'source_first':841,'source_last':885,'shot_size':'extreme macro','angle_family':'shallow oblique','camera_move':'short oblique sweep','new_information':'Side view separates the moving fingertip from the conceptual field curves and localized response.','camera_angle_reason':'Side oblique angle reveals the air gap and preserves the field-curve silhouette.','camera_movement_reason':'Short oblique arc preserves a fixed contact target while the original finger approach continues.'},
 {'id':'field_context_after','start_frame':133,'end_frame':252,'source_first':886,'source_last':1005,'shot_size':'wide technical','angle_family':'orthographic front','camera_move':'locked','new_information':'Restore the wider coupling view as the original response develops.','camera_angle_reason':'Restore the viewer to the screen coordinate system after the macro insert.','camera_movement_reason':'Hold the overall screen in view while the existing response becomes visible.'},
]:shots.append(dict(common,**data))
plan={'fps':30,'total_frames':252,'scope':'Chapter 4 only; local 1-252 maps to original timeline 754-1005. Existing before/after clips are reused in CapCut, not rerendered.','shots':shots}
path=R/'field_camera_review_plan.json';path.write_text(json.dumps(plan,indent=2),encoding='utf-8')
for tool in ['validate_shot_diversity.py','validate_virtual_cinematography.py']:
 p=subprocess.run([sys.executable,'-B',str(S/tool),str(path)],capture_output=True,text=True);(R/('E_'+tool.replace('.py','.json'))).write_text(p.stdout,encoding='utf-8');assert p.returncode==0,(p.stdout,p.stderr)
p=subprocess.run([sys.executable,'-B',str(S/'build_camera_briefs.py'),str(path),'--output',str(B/'previews/12_dynamic/camera_briefs')],capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)
print('FIELD_CAMERA_REVIEW_PASSED; three contextual shots, no new speech or source geometry')
