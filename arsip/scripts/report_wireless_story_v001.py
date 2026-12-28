from pathlib import Path
import json,hashlib
from PIL import Image,ImageStat
P=Path('D:/Anim/arsip/productions/wireless_story_v001');R=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02')
v=json.loads((P/'preview_validation.json').read_text());r=json.loads((P/'reopen_validation.json').read_text());assert not r['errors'] and v['full_decode_passed']
samples=[]
for p in sorted((P/'frames').glob('*.png')):
    im=Image.open(p).convert('L');st=ImageStat.Stat(im)
    assert im.size==(360,640) and st.stddev[0]>1, str(p)
    samples.append(st.stddev[0])
report='''# Validasi integrasi dan preview v001

- [x] Tujuh kelompok aset utama digunakan kembali, ditambah iPhone, baterai dan lingkungan lama.
- [x] File produksi terpisah; hash seluruh file sumber tetap sama.
- [x] Animasi penempatan/angkat ponsel, alignment magnet, offset RX dan respons diagram daya.
- [x] Animasi medan berubah, pembalikan panah AC, jalur DC dan zona panas.
- [x] Kamera dan lighting, cut/reveal antarscene, sembilan marker narasi.
- [x] VO utuh 67,317551 detik; timeline 2020 frame / 30 fps; audio tidak dipercepat.
- [x] Batas scene berdasarkan alignment ujaran lokal. Naskah pengguna tidak diganti hasil ASR.
- [x] Blocking still dan tes gerak sebelum render preview lengkap.
- [x] Proyek dibuka ulang; driver valid, scrub deterministik, tanpa gap/overlap scene.
- [x] Preview lengkap 360×640 dengan overlay UI dan VO, 2020 frame encoded; seluruh video berhasil didekode.
- [x] Seluruh PNG sampel diperiksa ukuran dan variasi luminansinya; sembilan scene diperiksa visual melalui contact sheet.
- [ ] Review editorial pengguna dan penyempurnaan staging tangan pembuka.
- [ ] Render final 1080×1920 dengan sampel gerak penuh dan kualitas akhir.
- [ ] Editing akhir di CapCut Pro.

## Hasil dan batas validasi

Validasi teknis integrasi/preview lulus. Preview merupakan blocking bergerak dengan sampel visual 6 fps dalam container 30 fps, bukan bukti kehalusan akhir. Ketepatan ujaran berasal dari ASR; ejaan Sunda/ad-lib tetap mengikuti naskah asli. Shot pembuka memakai gerak ponsel tanpa tangan dan perlu ditinjau terhadap staging storyboard awal. Ini adalah catatan editorial terbuka, bukan kegagalan file atau izin render final.

Cutaway, loop medan, panah, gain transfer dan zona panas adalah ilustrasi. Tidak ada angka suhu, efisiensi atau frekuensi yang diklaim sebagai pengukuran. Cincin MagSafe dipakai untuk alignment; loop medan transfer disembunyikan pada shot magnet agar tidak menyiratkan magnet sebagai sumber energi.

Final belum dirender. Lihat `README.md`, `preview_validation.json`, `reopen_validation.json` dan `source_integrity.json` untuk bukti/limitasinya.
'''
(P/'VALIDASI.md').write_text(report,encoding='utf8')
status=json.loads((R/'production_status.json').read_text(encoding='utf8'))
status.update(animation_started=True,final_animation_started=True,final_rendered=False,scope='Storytelling integration and full low-resolution preview; technical QA passed; editorial staging review remains.',production_blend=str(P/'wireless_story_v001.blend'),production_preview=str(P/'wireless_story_preview_360x640.mp4'),integration_validation=str(P/'VALIDASI.md'),next_stage='preview_editorial_review_before_final',voice_alignment_completed=True,low_resolution_preview_completed=True)
(R/'production_status.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
cp=R/'CHECKLIST_ASET.md';text=cp.read_text(encoding='utf8');marker='\n## Integrasi storytelling v001 — pembaruan terbaru\n'
if marker not in text:text+=marker+'\nIntegrasi, timeline VO, kamera/lighting dan preview lengkap kini tersedia di `D:/Anim/arsip/productions/wireless_story_v001`. Lihat `VALIDASI.md` di folder tersebut untuk checklist produksi terbaru; butir integrasi pada bagian lama di atas adalah status sebelum pembaruan ini. Validasi teknis lulus, tetapi staging tangan pada shot pembuka masih menjadi catatan review. Render final belum dijalankan.\n'
cp.write_text(text,encoding='utf8')
print('REPORT_COMPLETE',len(samples),'sample frames checked')
