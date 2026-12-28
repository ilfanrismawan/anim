from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,subprocess,shutil,zipfile,hashlib
P=Path('D:/Anim/arsip/productions/wireless_final_v001');S=Path('D:/Anim/arsip/productions/wireless_story_v001');R=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02')
PACK=P/'CapCut_Editing_Package';DOC=PACK/'04_Documents'
FF='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
v=json.loads((P/'final_validation.json').read_text());b=json.loads((P/'final_blend_validation.json').read_text());assert v['full_master_decode_passed'] and b['geometry_matches_approved']
shots=json.loads((S/'timeline.json').read_text(encoding='utf8'))['shots'];qa=P/'encoded_frame_checks';qa.mkdir(exist_ok=True)
color=[]
for shot in shots:
    src=P/'frames'/shot['id']/f"frame_{shot['start_frame']:04d}.png";dst=qa/(shot['id']+'_encoded_first.png')
    video=PACK/'01_Video_Per_Scene'/(shot['id']+'_1080x1920_30fps.mp4')
    subprocess.run([FF,'-y','-v','error','-i',str(video),'-frames:v','1',str(dst)],check=True)
    a=Image.open(src).convert('RGB');z=Image.open(dst).convert('RGB');assert a.size==z.size==(1080,1920)
    error=sum(ImageStat.Stat(ImageChops.difference(a,z)).mean)/3
    assert error<6,(shot['id'],error)
    color.append({'scene':shot['id'],'mean_RGB_8bit_encoding_difference':error,'passed':True})
for mode in ['first','last']:
    sheet=Image.new('RGB',(1080,1920))
    for i,shot in enumerate(shots):
        f=shot['start_frame'] if mode=='first' else shot['end_frame']
        im=Image.open(P/'frames'/shot['id']/f'frame_{f:04d}.png').convert('RGB').resize((360,640))
        sheet.paste(im,((i%3)*360,(i//3)*640))
    sheet.save(P/('QA_'+mode+'_frames.jpg'),quality=93)
source_audio=R/'Voice Over wireless charger.mp3';packed_audio=PACK/'02_Audio_VO/Voice Over wireless charger.mp3'
assert hashlib.sha256(source_audio.read_bytes()).hexdigest()==hashlib.sha256(packed_audio.read_bytes()).hexdigest()
(P/'encoding_color_validation.json').write_text(json.dumps(color,indent=2))
for name in ['final_validation.json','final_blend_validation.json','encoding_color_validation.json']:shutil.copy2(P/name,DOC/name)
archive=P/'CapCut_Editing_Package.zip'
with zipfile.ZipFile(archive,'a',compression=zipfile.ZIP_STORED) as z:
    existing=set(z.namelist())
    for name in ['final_validation.json','final_blend_validation.json','encoding_color_validation.json']:
        f=DOC/name;arc=str(f.relative_to(PACK.parent)).replace('\\','/')
        if arc not in existing:z.write(f,arc)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
status=json.loads((R/'production_status.json').read_text(encoding='utf8'))
status.update(scope='Approved animation rendered per shot, 1080x1920 at 30 fps; screen overlays removed; FFmpeg videos and CapCut editing package validated.',final_rendered=True,final_preview_approved=True,animation_modified=False,final_resolution=[1080,1920],final_fps=30,final_master=str(P/'master/wireless_final_clean_with_VO.mp4'),final_package=str(archive),next_stage='CapCut_Pro_manual_edit',final_validation=str(P/'final_validation.json'))
(R/'production_status.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
cp=R/'CHECKLIST_ASET.md';text=cp.read_text(encoding='utf8');marker='\n## Final render dan paket CapCut Pro — pembaruan terbaru\n'
if marker not in text:text+=marker+'\n- [x] Preview diterima pengguna; model dan animasi dipertahankan.\n- [x] Semua overlay 2D dihapus.\n- [x] 9 shot, 2020 frame, 1080×1920, 30 fps; PNG lossless dan MP4 per scene selesai.\n- [x] Validasi geometri, gerak, lighting, decode video, frame count, warna encode dan arsip ZIP.\n- [x] VO asli, shot list, SRT opsional, panduan VO dan daftar SFX/BGM disertakan.\n- [ ] Editing kreatif di CapCut Pro oleh pengguna.\n\nPaket final: `D:/Anim/arsip/productions/wireless_final_v001/CapCut_Editing_Package.zip`. Semua status integrasi/render yang belum selesai pada bagian terdahulu adalah riwayat sebelum pembaruan final ini.\n'
cp.write_text(text,encoding='utf8')
(P/'README.md').write_text('''# Wireless charging — final tanpa overlay

- `master/wireless_final_clean_with_VO.mp4`: master gabungan 1080×1920, 30 fps, VO asli, tanpa overlay/subtitle burn-in.
- `master/wireless_final_clean_silent.mp4`: master gabungan tanpa audio.
- `CapCut_Editing_Package.zip`: sembilan video scene, VO, shot list, SRT opsional, panduan editing serta rekomendasi SFX/BGM.
- `wireless_final_render.blend`: salinan render final; model, gerak, kamera dan lighting mengikuti preview yang disetujui.
- `frames/SC01` sampai `frames/SC09`: seluruh 2020 PNG lossless.
- `final_validation.json`, `final_blend_validation.json`, `encoding_color_validation.json`: bukti validasi aktual.
- `QA_first_frames.jpg`, `QA_last_frames.jpg`: contact sheet frame pertama/terakhir tiap shot.

Durasi video 67,333333 detik. VO asli 67,317551 detik, speed 1×, mulai nol; hold akhir 15,78 ms. SRT berbasis timing ASR dan naskah, tersedia terpisah serta tidak dibakar. SFX/BGM berupa rekomendasi, belum dipasang. File sumber asli tidak diubah. Ini paket editing media, bukan proyek native CapCut.
''',encoding='utf8')
print('FINAL_POSTFLIGHT_PASSED',json.dumps({'color_checks':len(color),'zip_integrity':True,'package_bytes':archive.stat().st_size}),flush=True)
