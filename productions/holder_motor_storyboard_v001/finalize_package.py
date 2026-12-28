from pathlib import Path
import json, html, zipfile, importlib.util

P=Path(__file__).parent
plan=json.loads((P/'shot_plan.json').read_text(encoding='utf8'))
skill=Path('C:/Users/user/.agents/skills/educational-3d-director/scripts')
checks={}
for name in ['validate_shot_diversity','validate_virtual_cinematography']:
    spec=importlib.util.spec_from_file_location(name,skill/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    errors,warnings=module.analyze(plan)
    checks[name]={'errors':errors,'warnings':warnings}
    assert not errors and not warnings,(name,errors,warnings)
assert plan['shots'][0]['start_frame']==1
assert plan['shots'][-1]['end_frame']==2445
assert round(sum(s['duration'] for s in plan['shots']),6)==81.5
script=' '.join((P/'NASKAH_PENGGUNA.txt').read_text(encoding='utf8').split())
assert script==' '.join(' '.join(s['narration'] for s in plan['shots']).split())
checks.update(dict(exact_user_script_preserved=True,contiguous_frames=True,total_frames=2445,
    total_shots=22,audio_duration_seconds=81.475875,picture_duration_seconds=81.5,
    editorial_timing_review_required=True,blender_opened=False,models_created=False,renders_created=False,
    note='Structural validation passed; does not certify actual motion, factual reconstruction, or word-perfect audio alignment.'))
(P/'validation_report.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
e=lambda v:html.escape(str(v))
def stamp(s):
    f=round(s*30);return f'{f//1800:02d}:{f//30%60:02d}:{f%30:02d}'
rows=[]
for s in plan['shots']:
    rows.append('<tr>'+''.join('<td>'+cell+'</td>' for cell in [
        '<b>'+e(s['id'])+'</b><br>'+stamp(s['start_seconds'])+'–'+stamp(s['end_seconds_exclusive'])+f"<br>{s['duration']:.2f} detik<br>Frame {s['start_frame']}–{s['end_frame']}",
        e(s['narration']),e(s['visual_description'])+'<p><b>Aset:</b> '+e(', '.join(s['assets']))+'</p>',
        '<b>Angle:</b> '+e(s['angle_family'])+'<br><b>Size:</b> '+e(s['shot_size'])+'<br><b>Move:</b> '+e(s['camera_move'])+'<br><b>Teknik:</b> '+e(s['reveal_technique']),
        e(s['object_motion'])+'<p><b>Fokus:</b> '+e(s['focal_target'])+'</p>',
        e(s['new_information'])+'<p><b>Tujuan:</b> '+e(s['storytelling_purpose'])+'</p>',
        e(s['transition_intent'])+'<p><b>Scene SFX:</b> '+e(s['scene_sfx'])+'</p><p><b>Transition SFX:</b> '+e(s['transition_sfx'])+'</p>',
        '<b>Awal:</b> '+e(s['movement_start'])+'<p><b>Akhir:</b> '+e(s['movement_end'])+'</p><p><b>Visibility:</b> '+e(s['geometry_visibility_strategy'])+'</p><p><b>Skala:</b> '+e(s['scale_transition_strategy'])+'</p><p><b>Batas:</b> '+e(s['scientific_disclaimer'])+'</p>'
    ])+'</tr>')
page='''<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Storyboard Holder Motor — v001</title>
<style>body{font:15px/1.55 system-ui,sans-serif;margin:28px;color:#182329;background:#f4f6f7}h1{font-size:28px;margin-bottom:6px}.note{max-width:1050px;background:white;border-left:5px solid #d27039;padding:16px;margin:18px 0}.wrap{overflow:auto;background:white;max-height:78vh}table{border-collapse:collapse;min-width:2350px;width:100%}th{background:#163945;color:white;position:sticky;top:0;text-align:left}td,th{border:1px solid #d3dde0;padding:13px;vertical-align:top}td:first-child{min-width:145px}td:nth-child(2){min-width:210px}td:nth-child(3){min-width:360px}td:nth-child(4){min-width:220px}td:nth-child(8){min-width:330px}tr:nth-child(even){background:#edf3f4}p{margin:10px 0}a{color:#14647b}@media print{.wrap{max-height:none;overflow:visible}table{min-width:0;font-size:8px}body{margin:0}th{position:static}td,th{padding:5px}@page{size:A3 landscape;margin:10mm}}</style>
<h1>Kenapa Holder Motor Bisa Merusak Kamera iPhone?</h1><p>Storyboard v001 · 22 shot · 81,50 detik · 1080×1920 · 30 fps · 9:16</p>
<div class="note"><b>Timing:</b> audio terukur 81,475875 detik. Timeline dibulatkan ke 2445 frame (81,50 detik); audio tidak dipercepat atau dipotong. Waktu tabel MM:SS:FF, OUT eksklusif.<br><b>Review:</b> batas shot mengikuti timestamp ASR audio aktual; belum diverifikasi dengan mendengar manual. Dialek, selingan, dan batas kalimat perlu diperiksa di CapCut. Ejaan naskah asli dipertahankan.<br><b>Lingkup:</b> perencanaan saja. Tidak membuka Blender, tidak membuat model/render/subtitle, tidak mengedit CapCut.</div>
<p><a href="shot_plan.json">Shot plan JSON</a> · <a href="storyboard.md">Storyboard Markdown</a> · <a href="capcut_cue_sheet.csv">Cue sheet CapCut</a> · <a href="validation_report.json">Validasi</a></p>
<div class="wrap"><table><thead><tr><th>Shot / waktu</th><th>Voice-over</th><th>Visual / aset</th><th>Kamera</th><th>Gerak / fokus</th><th>Informasi / storytelling</th><th>Transisi / sound design</th><th>Eksekusi kamera virtual / batas ilmiah</th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table></div>
<div class="note"><b>Arah produksi:</b> stylized realistic educational 3D; bagian dalam adalah ilustrasi modul lens-shift, bukan rekonstruksi SKU. Cutaway membuka geometri sebelum kamera masuk. Gerak getaran diperjelas, tanpa komponen patah atau ambang aman rekaan. Teks, sumber, subtitle, transisi dan sound design hanya di CapCut. UI peta/kamera boleh berada pada layar ponsel.<br><b>Kontinuitas:</b> jingga pada bantalan/sambungan, biru pada housing kamera; cincin lensa menjadi jangkar perpindahan skala. Waktu lama dipadatkan sebagai ilustrasi, bukan uji produk.<br><b>Teknik:</b> X-Ray Orbit, Micro Fly-Through, Exploded Flight, Portal Match-Cut, Signal-Follow, Interior POV, Bullet-Time Orbit, Multi-Scale Pullback. Time-Frozen Fly-Through tidak ditambah karena mengulang inspeksi yang sama.<br><b>Sumber:</b> <a href="https://support.apple.com/en-ca/102175">Apple: paparan getaran</a>; <a href="https://support.apple.com/en-ie/102434">Apple: OIS dan autofocus</a>.<br><b>Validasi:</b> kedua validator skill lolos tanpa error/peringatan; bukan validasi render atau sertifikasi sinkron kata.</div></html>'''
(P/'storyboard.html').write_text(page,encoding='utf8')
files=['storyboard.md','storyboard.html','shot_plan.json','capcut_cue_sheet.csv','claims.json','asset_audit.json','timing_review.json','validation_report.json','virtual_camera_validation.json','NASKAH_PENGGUNA.txt','voice_alignment_asr.json']
with zipfile.ZipFile(P/'holder_motor_storyboard_v001.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(P/f,f)
    for f in sorted((P/'camera_briefs').glob('*.md')):z.write(f,'camera_briefs/'+f.name)
print(json.dumps({'package_files':len(files)+22,'validation':checks,'html_bytes':(P/'storyboard.html').stat().st_size},ensure_ascii=False))
