"""Build a local CapCut desktop draft for "Kenapa Holder Motor Bisa Merusak Kamera iPhone".

Uses the user's existing local draft "iPhone Duo Fold" (CapCut 9.8, plain JSON) only as a schema
template: every segment/material is deep-copied with new IDs. The template project is not modified.
Timeline: 22 shot clips back-to-back on one video track (4890 frames = 81.5 s), original VO on an
audio track, 175 word-by-word captions (forced alignment of the user's script) on a text track.
No SFX/music/transitions are added (none are available locally); those stay for the editor.
CapCut must be closed while this runs. Refuses to overwrite an existing project folder.
"""
import copy, json, os, shutil, subprocess, sys, time, uuid
from pathlib import Path

NAME = 'Holder Motor Kamera iPhone'
ROOT = Path(os.environ['LOCALAPPDATA']) / 'CapCut/User Data/Projects/com.lveditor.draft'
TEMPLATE = ROOT / 'iPhone Duo Fold'
DST = ROOT / NAME
PROD = Path('D:/Anim/arsip/productions/holder_motor_production_v001')
HERE = Path(__file__).parent
VO = Path('D:/Anim/Voice Over Holder Motor Bisa Merusak Kamera iPhone.mp3')
US = 1_000_000

if subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower().count('capcut.exe'):
    sys.exit('CapCut is running: close it first.')
if DST.exists():
    if '--replace' not in sys.argv: sys.exit(f'{DST} already exists; pass --replace to rebuild it.')
    shutil.rmtree(DST)

def nid(): return str(uuid.uuid4()).upper()

T = json.loads((TEMPLATE / 'draft_content.json').read_text(encoding='utf-8'))
index = {}
for k, lst in T['materials'].items():
    if isinstance(lst, list):
        for x in lst:
            if isinstance(x, dict) and 'id' in x: index[x['id']] = (k, x)
tpl_track = {t['type']: t for t in T['tracks']}
tpl_seg = {k: tpl_track[k]['segments'][0] for k in ('video', 'audio', 'text')}

D = copy.deepcopy(T)
for k, lst in D['materials'].items():
    if isinstance(lst, list): lst.clear()
D['tracks'] = []; D['relationships'] = []
D['id'] = nid(); D['name'] = ''

def clone(kind, start_us, dur_us, src_start_us=0, **mat_over):
    seg = copy.deepcopy(tpl_seg[kind]); seg['id'] = nid()
    lst, mat = index[seg['material_id']]
    mat = copy.deepcopy(mat); mat['id'] = nid(); mat.update(mat_over)
    D['materials'][lst].append(mat); seg['material_id'] = mat['id']
    refs = []
    for r in seg['extra_material_refs']:
        rl, rm = index[r]; rm = copy.deepcopy(rm); rm['id'] = nid(); D['materials'][rl].append(rm); refs.append(rm['id'])
    seg['extra_material_refs'] = refs
    seg['target_timerange'] = {'start': start_us, 'duration': dur_us}
    if seg.get('source_timerange') is not None:
        seg['source_timerange'] = {'start': src_start_us, 'duration': dur_us}
    return seg, mat

def track(kind, segs):
    t = copy.deepcopy(tpl_track[kind]); t['id'] = nid(); t['segments'] = segs; D['tracks'].append(t)

# ---- video: 22 clips
plan = json.loads((PROD / 'shot_plan_60fps.json').read_text(encoding='utf-8'))['shots']
vsegs, meta_media, t_us, now = [], [], 0, int(time.time())
for s in plan:
    n = int(s['id'].split('_')[1]); d = PROD / f'shot_{n:02d}'
    clip = next((p for p in sorted(d.glob('*.mp4')) if '1080' in p.name and 'preview' not in p.name), None)
    assert clip, s['id']
    frames = int(s['end_frame']) - int(s['start_frame']) + 1
    dur = round(frames * US / 60)
    seg, mat = clone('video', t_us, dur, path=clip.as_posix(), material_name=clip.name, duration=dur,
                     width=1080, height=1920, has_audio=False, unique_id=uuid.uuid4().hex, local_material_id=str(uuid.uuid4()))
    seg['volume'] = 1.0
    vsegs.append(seg); t_us += dur
    meta_media.append(dict(ai_group_type='', create_time=now, duration=dur, enter_from=0, extra_info=clip.name,
                           file_Path=clip.as_posix(), height=1920, id=str(uuid.uuid4()), import_time=now,
                           import_time_ms=now * 1000000, item_source=1, material_color_tag='', md5='', metetype='video',
                           roughcut_time_range={'duration': dur, 'start': 0}, sub_time_range={'duration': -1, 'start': -1},
                           type=0, width=1080))
TOTAL = t_us
track('video', vsegs)

# ---- audio: original VO, unchanged
vo_dur = round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(VO)]).decode()) * US)
aseg, amat = clone('audio', 0, min(vo_dur, TOTAL), path=VO.as_posix(), name=VO.name, duration=vo_dur,
                   music_id=str(uuid.uuid4()), local_material_id=str(uuid.uuid4()), unique_id=uuid.uuid4().hex)
aseg['volume'] = 1.0
track('audio', [aseg])
meta_media.append(dict(ai_group_type='', create_time=now, duration=vo_dur, enter_from=0, extra_info=VO.name, file_Path=VO.as_posix(),
                       height=0, id=str(uuid.uuid4()), import_time=now, import_time_ms=now * 1000000, item_source=1,
                       material_color_tag='', md5='', metetype='music', roughcut_time_range={'duration': vo_dur, 'start': 0},
                       sub_time_range={'duration': -1, 'start': -1}, type=0, width=0))

# ---- captions: one word per caption, script-exact, aligned to the VO
words = json.loads((HERE / 'vo_word_alignment.json').read_text(encoding='utf-8'))['words']
tsegs = []
for i, w in enumerate(words):
    st = round(w['start'] * US)
    en = round((words[i + 1]['start'] if i + 1 < len(words) and words[i + 1]['start'] - w['end'] < .35 else w['end']) * US)
    nxt = round(words[i + 1]['start'] * US) if i + 1 < len(words) else TOTAL
    en = min(max(en, st + 120000), nxt, TOTAL)   # never overlap the next word (CapCut would spill to a 2nd track)
    seg, mat = clone('text', st, en - st)
    c = json.loads(mat['content']); c['text'] = w['text']
    for sty in c['styles']: sty['range'] = [0, len(w['text'])]
    mat['content'] = json.dumps(c, ensure_ascii=False, separators=(',', ':'))
    tsegs.append(seg)
track('text', tsegs)
D['duration'] = TOTAL

# ---- write project folder
# full folder structure from the working template (CapCut silently refuses a minimal folder)
TPL_TL = json.loads((TEMPLATE / 'timeline_layout.json').read_text(encoding='utf-8'))['dockItems'][0]['timelineIds'][0]
skip = shutil.ignore_patterns('draft_content.json*', 'draft_cover.jpg', 'draft_meta_info.json', 'Timelines', 'template-*.tmp')
shutil.copytree(TEMPLATE, DST, ignore=skip)
shutil.copytree(TEMPLATE / 'Timelines' / TPL_TL, DST / 'Timelines' / D['id'], ignore=shutil.ignore_patterns('draft_content.json*', 'draft_cover.jpg', 'template*.tmp'))
body = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
for p in (DST / 'draft_content.json', DST / 'Timelines' / D['id'] / 'draft_content.json'):
    p.write_text(body, encoding='utf-8')
for f in ('draft_agency_config.json', 'draft.extra'):
    shutil.copy2(TEMPLATE / f, DST / f)
(DST / 'draft_biz_config.json').write_text('', encoding='utf-8')
(DST / 'key_value.json').write_text('{}', encoding='utf-8')
(DST / 'draft_virtual_store.json').write_text(json.dumps({'draft_materials': [], 'draft_virtual_store': []}), encoding='utf-8')
(DST / 'timeline_layout.json').write_text(json.dumps({'dockItems': [{'dockIndex': 0, 'ratio': 1, 'timelineIds': [D['id']], 'timelineNames': ['Timeline 01']}], 'layoutOrientation': 1}), encoding='utf-8')
(DST / 'draft_settings').write_text(f'[General]\ncustom_ratio_height=1920\ncustom_ratio_width=1080\ndraft_create_time={now}\ndraft_last_edit_time={now}\nreal_edit_seconds=0\nreal_edit_keys=0\n', encoding='utf-8')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '2', '-i', vsegs and json.loads(body)['materials']['videos'][0]['path'],
                '-frames:v', '1', '-vf', 'scale=360:640', str(DST / 'draft_cover.jpg')], check=True)
shutil.copy2(DST / 'draft_cover.jpg', DST / 'Timelines' / D['id'] / 'draft_cover.jpg')
meta = json.loads((TEMPLATE / 'draft_meta_info.json').read_text(encoding='utf-8'))
draft_id = nid()
meta.update(draft_fold_path=DST.as_posix(), draft_id=draft_id, draft_name=NAME, tm_duration=TOTAL,
            tm_draft_create=now * 1000000, tm_draft_modified=now * 1000000, draft_cover='draft_cover.jpg',
            draft_materials=[{'type': 0, 'value': meta_media}], draft_segment_extra_info=[], draft_materials_copied_info=[])
(DST / 'draft_meta_info.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')

# ---- register in the project list (backup first)
rp = ROOT / 'root_meta_info.json'
shutil.copy2(rp, HERE / f'root_meta_info.backup_{now}.json')
root = json.loads(rp.read_text(encoding='utf-8'))
entry = copy.deepcopy(next(e for e in root['all_draft_store'] if e['draft_name'] == 'iPhone Duo Fold'))
entry.update(draft_name=NAME, draft_fold_path=DST.as_posix(), draft_id=draft_id, tm_duration=TOTAL,
             draft_json_file=str(DST / 'draft_content.json').replace('/', '\\').replace('\\', '/', 0),
             draft_cover=DST.as_posix() + '\\draft_cover.jpg', tm_draft_create=now * 1000000, tm_draft_modified=now * 1000000)
entry['draft_json_file'] = DST.as_posix() + '\\draft_content.json'
existing = [e for e in root['all_draft_store'] if e['draft_name'] == NAME]
root['all_draft_store'] = [e for e in root['all_draft_store'] if e['draft_name'] != NAME]
root['all_draft_store'].insert(0, entry)
if isinstance(root.get('draft_ids'), int) and not existing: root['draft_ids'] += 1
rp.write_text(json.dumps(root, ensure_ascii=False), encoding='utf-8')

report = dict(project=str(DST), duration_us=TOTAL, video_segments=len(vsegs), captions=len(tsegs), vo_us=vo_dur,
              clips=[m['file_Path'] for m in meta_media if m['metetype'] == 'video'])
(HERE / 'capcut_draft_report.json').write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
print('CAPCUT_DRAFT_READY', DST, 'segments', len(vsegs), 'captions', len(tsegs), 'duration_s', TOTAL / US)
