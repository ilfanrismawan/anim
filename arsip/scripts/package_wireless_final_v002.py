from pathlib import Path
import json,subprocess,re,shutil,csv,zipfile,hashlib
P=Path('D:/Anim/arsip/productions/wireless_final_v002')
SRC=Path('D:/Anim/arsip/productions/wireless_story_v002')
FF='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
VO=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02/Voice Over wireless charger.mp3')
shots=json.loads((SRC/'shot_plan_v002.json').read_text())['shots']
for sh in shots:
    assert (P/(sh['id']+'_complete.json')).exists(),sh['id']
    f=P/'scenes'/(sh['id']+'.mp4')
    r=subprocess.run([FF,'-hide_banner','-i',str(f),'-map','0:v:0','-f','null','-'],capture_output=True,text=True)
    assert r.returncode==0 and '1080x1920' in r.stderr and '30 fps' in r.stderr
    counts=re.findall(r'frame=\s*(\d+)',r.stderr)
    assert counts and int(counts[-1])==sh['end_frame']-sh['start_frame']+1,(sh['id'],counts)
concat=P/'scenes_concat.txt'
lines=[]
for sh in shots:
    lines.append("file '"+str(P/'scenes'/(sh['id']+'.mp4')).replace('\\','/')+"'")
    lines.append('duration '+format((sh['end_frame']-sh['start_frame']+1)/30,'.9f'))
concat.write_text('\n'.join(lines))

master=P/'master';master.mkdir(exist_ok=True)
def run(args):
    r=subprocess.run([FF,'-y',*args],capture_output=True,text=True)
    assert r.returncode==0,r.stderr[-2000:]
run(['-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(master/'wireless_v002_silent.mp4')])
run(['-i',str(master/'wireless_v002_silent.mp4'),'-i',str(VO),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(master/'wireless_v002_with_VO.mp4')])
handoff=P/'CapCut_Package';handoff.mkdir(exist_ok=True)
shutil.copy2(VO,handoff/VO.name);shutil.copy2(SRC/'Shot_List_v002.csv',handoff/'Shot_List_v002.csv')
edit=Path('D:/Anim/arsip/productions/capcut_wireless_edit_v002');recipe=json.loads((edit/'edit_recipe.json').read_text())
shutil.copy2(edit/'edit_recipe.json',handoff/'CapCut_Edit_Recipe.json')
with (handoff/'SFX_Cue_Sheet.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['label','source','start_ms','duration_ms','volume']);w.writeheader();w.writerows(recipe['sound_effects'])
words=json.loads(Path('D:/Anim/arsip/productions/capcut_wireless_edit_v001/word_captions.json').read_text())
def stamp(ms):
    h,ms=divmod(int(ms),3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
(handoff/'Subtitle_Kata_Per_Kata.srt').write_text('\n\n'.join(f"{i}\n{stamp(w['start_time'])} --> {stamp(w['end_time'])}\n{w['text']}" for i,w in enumerate(words,1))+'\n',encoding='utf-8-sig')
with (handoff/'Edit_Decisions.csv').open('w',newline='',encoding='utf-8-sig') as out:
    writer=csv.DictWriter(out,fieldnames=['shot','file','start_ms','duration_ms','start_frame','end_frame']);writer.writeheader()
    for sh in shots:
        writer.writerow({'shot':sh['id'],'file':sh['id']+'.mp4','start_ms':round((sh['start_frame']-1)/30*1000),'duration_ms':round(sh['end_frame']/30*1000)-round((sh['start_frame']-1)/30*1000),'start_frame':sh['start_frame'],'end_frame':sh['end_frame']})
(handoff/'Panduan_CapCut.md').write_text('''# CapCut Pro — Wireless v002

24 shot berurutan S01–S24, 1080×1920 / 30 FPS, 2020 frame. Letakkan VO asli pada 00:00; jangan retime atau menambahkan jeda untuk transisi. Subtitle SRT berisi 141 kata sesuai alignment VO yang sudah dibuat. Kata ditampilkan satu per satu, putih dengan outline gelap, dalam safe area bawah.

Transisi pendek dan whoosh dipakai pada perpindahan bab S06→07, S09→10, S12→13, S15→16, S18→19, S22→23. Cut lain mengikuti gerakan kamera dan narasi. SFX kecil pada ikon charging dan alignment; efek medan adalah penekanan ilustratif, bukan suara nyata wireless charging. VO tetap dominan. Tidak ada CTA atau overlay kartu judul.

PNG sumber disimpan per shot untuk resume/revisi. MP4 scene adalah H.264 CRF17 dari PNG. Master dengan VO belum mencakup hasil edit CapCut. Status cloud dan editor disimpan terpisah setelah penyimpanan CapCut benar-benar berhasil.
''',encoding='utf8')
with zipfile.ZipFile(P/'Wireless_v002_CapCut_Package.zip','w',compression=zipfile.ZIP_STORED) as z:
    for f in handoff.iterdir():z.write(f,'Wireless_v002/'+f.name)
    for f in sorted((P/'scenes').glob('S*.mp4')):z.write(f,'Wireless_v002/scenes/'+f.name)
report={'shots':24,'frames':2020,'resolution':[1080,1920],'fps':30,'samples':32,'raytracing':False,'all_scene_videos_decoded':True,'subtitle_words':len(words),'master_with_VO':str(master/'wireless_v002_with_VO.mp4'),'capcut_cloud_saved':False}
original=json.loads(Path('D:/Anim/arsip/productions/wireless_story_v001/source_integrity.json').read_text())['before']
report['source_asset_hashes_unchanged']=all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in original.items())
assert report['source_asset_hashes_unchanged'],'An original asset changed; inspect before delivery'
for partial in (P/'frames').rglob('*.partial.png'):
    assert partial.resolve().is_relative_to((P/'frames').resolve())
    if partial.with_name(partial.name.replace('.partial','')).exists():partial.unlink()
progress=json.loads((P/'progress.json').read_text());progress.update(state='render_and_encoding_complete',frames_validated=2020,shots_encoded=24);(P/'progress.json').write_text(json.dumps(progress,indent=2))
(P/'final_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
