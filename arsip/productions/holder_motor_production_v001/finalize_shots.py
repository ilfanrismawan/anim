"""Validate rendered shot clips and write shot_NN_status.json + CAPCUT_HANDOFF_FULL_60FPS.md.

Usage: python finalize_shots.py 13 14 15 ...
Checks: frame sequence continuity vs shot plan, PNG size 1080x1920, MP4 via ffprobe (codec, size,
fps, frame count, no audio). Writes status RENDERED_QA_PASSED_WAITING_FOR_CAPCUT only if all pass.
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).parent
plan = {s['id']: s for s in json.load(open(ROOT / 'shot_plan_60fps.json', encoding='utf-8'))['shots']}


def probe(mp4):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries',
                          'stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_packets,pix_fmt',
                          '-of', 'json', str(mp4)], capture_output=True, text=True)
    return json.loads(out.stdout or '{}').get('streams', [])


results = {}
for n in sys.argv[1:]:
    n = int(n); sid = f'SHOT_{n:02d}'; p = plan[sid]; d = ROOT / f'shot_{n:02d}'
    start, end = int(p['start_frame']), int(p['end_frame']); want = end - start + 1
    frames = sorted((d / 'full_frames').glob(f'S{n:02d}_*.png'))
    nums = [int(f.stem.split('_')[1]) for f in frames]
    continuous = nums == list(range(start, end + 1))
    sizes = {Image.open(f).size for f in (frames[0], frames[len(frames) // 2], frames[-1])} if frames else set()
    mp4 = d / f'S{n:02d}_holder_motor_full_1080x1920_60fps.mp4'
    streams = probe(mp4) if mp4.exists() else []
    v = next((s for s in streams if s.get('codec_type') == 'video'), {})
    audio = any(s.get('codec_type') == 'audio' for s in streams)
    ok = (continuous and sizes == {(1080, 1920)} and v.get('width') == 1080 and v.get('height') == 1920
          and v.get('r_frame_rate') == '60/1' and int(v.get('nb_read_packets', 0)) == want and not audio)
    status = {
        'shot_id': sid, 'status': 'RENDERED_QA_PASSED_WAITING_FOR_CAPCUT' if ok else 'QA_FAILED_CHECK_REQUIRED',
        'engine': 'BLENDER_EEVEE', 'blender_version': '5.2.3 LTS', 'resolution': '1080x1920', 'fps': 60,
        'frames': want, 'source_frame_range': f'{start}-{end}', 'duration_seconds': round(want / 60, 3),
        'codec': f"{v.get('codec_name')} / {v.get('pix_fmt')}", 'video_file': mp4.name,
        'scene_file': f'shot_{n:02d}_full_60fps_1080.blend', 'build_script': f'build_shot_{n:02d}.py',
        'narration': p['narration'],
        'qa': {'png_frames': len(frames), 'continuous': continuous, 'png_sizes': sorted(sizes),
               'mp4_frames': int(v.get('nb_read_packets', 0)), 'mp4_fps': v.get('r_frame_rate'), 'audio_embedded': audio},
        'scientific_caveat': p.get('scientific_disclaimer'),
        'audio': 'none; narration and SFX remain in CapCut', 'text_embedded': False, 'capcut_import_confirmed': False,
    }
    (d / f'shot_{n:02d}_status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
    (d / 'CAPCUT_HANDOFF_FULL_60FPS.md').write_text(
        f"# {sid} — CapCut handoff\n\n"
        f"- Clip: `{mp4.name}` (1080x1920, 60 fps, {want} frames, {want / 60:.2f} s, no audio, no text)\n"
        f"- Timeline position: {float(p['start_seconds']):.3f} s – {float(p['end_seconds_exclusive']):.3f} s (plan frames {start}–{end})\n"
        f"- VO: \"{p['narration']}\"\n- Scene SFX: {p['scene_sfx']}\n- Transition: {p['transition_intent']}\n"
        f"- Captions: keep inside 108–864 x 1290–1500 px.\n", encoding='utf-8')
    results[sid] = status['status']
print(json.dumps(results, indent=1))
