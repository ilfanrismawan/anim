from pathlib import Path
import json,csv,shutil,textwrap,subprocess,hashlib,re,sys,time,zipfile
P=Path('D:/Anim/arsip/productions/wireless_final_v001');SRC=Path('D:/Anim/arsip/productions/wireless_story_v001');REV=Path('D:/Anim/arsip/reports/wireless_charging_60s/revision_02')
PACK=P/'CapCut_Editing_Package';VIDEO=PACK/'01_Video_Per_Scene';AUDIO=PACK/'02_Audio_VO';SUB=PACK/'03_Subtitles';DOC=PACK/'04_Documents'
for d in [VIDEO,AUDIO,SUB,DOC,P/'master']:d.mkdir(parents=True,exist_ok=True)
FF='D:/Anim/arsip/_build/field_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
timeline=json.loads((SRC/'timeline.json').read_text(encoding='utf8'));shots=timeline['shots']
def write(n,s):(DOC/n).write_text(s,encoding='utf8')
def csvwrite(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
shutil.copy2(REV/'Voice Over wireless charger.mp3',AUDIO/'Voice Over wireless charger.mp3')
shutil.copy2(REV/'NASKAH_PENGGUNA.txt',DOC/'Naskah_disetujui.txt')
shutil.copy2(SRC/'voice_alignment_asr.json',DOC/'voice_alignment_asr.json')
captions=[
'ipon ieu teu dicolok kabel.',
'Innamma Syududu!!',
'Tapi batrena terisi.',
'Listrikna masuk lewat mana?',
'Innamaqolli Innama Qolla.',
'Charger-nya tetap terhubung ka listrik.',
'Sambungan tanpa kabel cuma ada antara charger dan iPhone.',
'Di dalam charger ada kumparan.',
'Rangkaian elektronik mengalirkan arus bolak-balik,',
'menghasilkan medan magnet yang terus berubah.',
'Medan ieu menjangkau kumparan penerima di balik bodi ipon,',
'lalu menimbulkan tegangan.',
'Kedua kumparannya bahkan nggak saling bersentuhan.',
'Penyearah mengubah listrik bolak-balik tadi menjadi arus searah.',
'Lalu, rangkaian pengisian mengatur daya yang masuk ke baterai.',
'Listrikna kemudian disimpan secara kimia.',
'Jadi, bukan elektron yang melompat dari charger,',
'menyeberang celah, langsung masuk ke baterai.',
'Magnet MagSafe membantu kedua kumparan tetap sejajar.',
'Tugasnya menjaga posisi.',
'Listrik pengisiannya tetap berasal dari listrik charger.',
'Sebagian energi berubah menjadi panas.',
'Posisi yang kurang pas juga bisa mengganggu transfer.',
'Kabel berhenti di charger.',
'Medan magnet meneruskan transfer energinya.',
'KEPROK ATUHH!!']
alignment=json.loads((SRC/'voice_alignment_asr.json').read_text(encoding='utf8'))['segments'];assert len(alignment)==len(captions)
def stamp(t):
    ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{sec:02},{ms:03}'
cues=[];captionrows=[]
for i,(a,text) in enumerate(zip(alignment,captions),1):
    assert a['end']>a['start'] and (i==1 or a['start']>=alignment[i-2]['end'])
    wrapped='\n'.join(textwrap.wrap(text,width=42,break_long_words=False,break_on_hyphens=False))
    cues.append(f"{i}\n{stamp(a['start'])} --> {stamp(a['end'])}\n{wrapped}\n")
    captionrows.append({'start':a['start'],'end':a['end'],'text':text})
(SUB/'Wireless_Charging_ID_opsional.srt').write_text('\n'.join(cues),encoding='utf-8-sig')
(SUB/'captions.json').write_text(json.dumps(captionrows,indent=2,ensure_ascii=False),encoding='utf8')
(SUB/'CATATAN.txt').write_text('SRT opsional, tidak dibakar ke video. Timing mengikuti segmen ASR rekaman asli, bukan estimasi jumlah kata. Teks dikoreksi menggunakan naskah yang disetujui; Penye-arah dinormalkan menjadi Penyearah. Periksa ulang pengucapan Sunda/ad-lib saat editing. Tidak mengubah audio.',encoding='utf8')
rows=[]
for s in shots:
    rows.append({'scene':s['id'],'judul':s['title'],'file_video':s['id']+'_1080x1920_30fps.mp4','global_start_frame':s['start_frame'],'global_end_frame_inclusive':s['end_frame'],'local_start_frame':1,'frame_count':s['end_frame']-s['start_frame']+1,'timeline_start_seconds':s['start_seconds'],'timeline_end_seconds_exclusive':s['end_seconds'],'duration_seconds':s['duration_seconds'],'fps':30,'overlay':'none','narration':s['narration']})
csvwrite(DOC/'Shot_List.csv',rows)
import copy
handoff_timeline=copy.deepcopy(timeline)
handoff_timeline['revision']='Approved animation; all 2D screen overlays removed for final render.'
for shot in handoff_timeline['shots']:
    shot['overlay']=None;shot['overlay_enabled']=False
    shot['source_video']=str(VIDEO/(shot['id']+'_1080x1920_30fps.mp4'))
    shot['source_sequence']=str(P/'frames'/shot['id']/'frame_%04d.png')
handoff_timeline['shots'][0]['visual']='Ponsel turun ke pad mengikuti staging preview yang disetujui; tanpa overlay layar.'
(DOC/'timeline.json').write_text(json.dumps(handoff_timeline,indent=2,ensure_ascii=False),encoding='utf8')
sfx=[
('SC01',65/30,'Foley sentuhan lembut ponsel di pad','soft phone placement / soft plastic tap','-24 dB','Opsional; kontak visual di frame global 66 (2,167 detik), jangan pakai bunyi charging keras.'),
('SC02',9.83,'Whoosh lembut mengikuti cut kamera','soft short whoosh','-28 dB','Efek editorial, bukan suara listrik.'),
('SC03',16.2,'Whoosh reveal pendek','subtle reveal whoosh','-28 dB','Jangan menambahkan dengung keras seolah medan magnet terdengar.'),
('SC04',23.6,'Air sweep sangat tipis','soft air sweep','-28 dB','Dukung exploded reveal, jangan menutupi ucapan.'),
('SC05',31.83,'Tick lembut perpindahan proses','soft digital tick','-28 dB','Opsional satu aksen; jangan bunyi percikan listrik.'),
('SC06',39.4,'Tidak perlu SFX','none','mute','Prioritaskan penjelasan penyimpanan kimia.'),
('SC07',(shots[6]['start_frame']+int((shots[6]['end_frame']-shots[6]['start_frame'])*.5)-1)/30,'Klik halus ketika alignment tercapai','soft magnetic snap / soft click','-26 dB','Sinkronkan ke posisi sejajar; efek ilustratif, bukan klaim suara perangkat.'),
('SC08',55.9,'Tidak perlu SFX panas','none','mute','Hindari mendesis, api, alarm atau bunyi bahaya.'),
('SC09',61.6,'Whoosh penutup tipis','subtle short whoosh','-30 dB','Biarkan ad-lib terakhir terdengar jelas tanpa tambahan CTA.')]
csvwrite(DOC/'SFX_Disarankan.csv',[dict(scene=a,timeline_seconds=b,rekomendasi=c,kata_kunci=d,level_awal=e,catatan=f) for a,b,c,d,e,f in sfx])
csvwrite(DOC/'BGM_Disarankan.csv',[
{'opsi':'A — utama','karakter':'Minimal ambient technology, instrumental, tanpa vokal','kata_kunci':'minimal ambient technology documentary','tempo':'70–95 BPM atau tanpa beat','level_awal':'-28 sampai -32 dB relatif level klip VO','penggunaan':'Mulai 0 s; fade in 1 s, fade out 64,8–67,33 s; duck 4–8 dB saat narasi.'},
{'opsi':'B — alternatif','karakter':'Warm electronic underscore, pad lembut, perkusi tipis','kata_kunci':'warm electronic science underscore no vocals','tempo':'80–100 BPM','level_awal':'-28 sampai -32 dB relatif level klip VO','penggunaan':'Satu track kontinu, tanpa drop dramatis atau riser berlebihan; pilih dari pustaka berlisensi milik pengguna.'}])
write('Panduan_CapCut_Pro.md','''# Paket editing CapCut Pro — wireless charging

1. Buat proyek 1080×1920, 30 fps, SDR/Rec.709. Impor seluruh video di `01_Video_Per_Scene` menurut SC01 sampai SC09. Klip ini tanpa audio dan tanpa overlay layar.
2. Tempel klip langsung berurutan tanpa gap, overlap, auto-reframe, speed ramp atau transisi tambahan. Cut dan gerak yang disetujui sudah berada pada frame sumber. Gunakan Shot_List.csv sebagai acuan; frame global mulai 1 sedangkan timeline CapCut mulai 00:00.
3. Impor `02_Audio_VO/Voice Over wireless charger.mp3` pada 00:00:00.000. Kecepatan 1,00×, trim-in nol, tanpa time-stretch. Jangan memotong atau menggeser ad-lib. VO PCM asli berdurasi 67,317551 detik; video 67,333333 detik, dengan sisa hold akhir 15,78 ms.
4. Pertahankan volume VO asli sebagai titik awal. Jangan otomatis menambahkan musik atau fitur enhancement jika mengubah karakter narator. Master gabungan dengan VO disediakan terpisah di folder produksi `master` sebagai referensi sinkronisasi; gunakan klip scene tanpa audio agar VO tidak dobel.
5. Semua overlay 2D dihapus: header scene, kartu penjelasan, status charging dan footer ilustrasi. Jangan impor overlay preview lama. Tulisan yang merupakan bagian model 3D tetap ada sesuai model yang disetujui.
6. `03_Subtitles/Wireless_Charging_ID_opsional.srt` tersedia terpisah. Jangan aktifkan jika hasil akhir harus sepenuhnya tanpa teks layar. Jika diperlukan nanti, impor pada offset nol; timing mengikuti ASR dan teks naskah, termasuk Sunda/ad-lib. SRT tidak dibakar ke video.
7. SFX dan BGM belum dipasang. Gunakan CSV rekomendasi sebagai pilihan desain suara; mulai pelan dan prioritaskan kejelasan VO. Medan magnet dan panas tidak perlu diberi suara fisik palsu. Tidak ada file musik berlisensi pihak ketiga yang disertakan.
8. Ekspor H.264, 1080×1920, 30 fps, bitrate 15–25 Mbps, AAC 48 kHz jika ada audio. Hindari interpolasi frame dan stabilisasi otomatis. Periksa lagi awal/akhir tiap scene serta ad-lib terakhir.

Ini paket media dan panduan editing, bukan file proyek native CapCut. Model, aksi, kamera dan durasi tidak direvisi. Source Blender dan PNG lossless dipertahankan terpisah di folder produksi final.
''')
if '--docs-only' in sys.argv:
    print('HANDOFF_DOCS_COMPLETE');sys.exit()
if '--wait' in sys.argv:
    print('WAITING_FOR_FINAL_RENDER',flush=True)
    while not all((P/(s['id']+'_render_complete.json')).exists() for s in shots):time.sleep(15)
def run(cmd,log):
    r=subprocess.run(cmd,capture_output=True,text=True);log.write_text(r.stderr,encoding='utf8');assert r.returncode==0,str(log)
reports=[]
for s,row in zip(shots,rows):
    folder=P/'frames'/s['id'];expected=list(range(s['start_frame'],s['end_frame']+1))
    actual=sorted(int(p.stem.split('_')[-1]) for p in folder.glob('frame_*.png'));assert actual==expected,s['id']+' incomplete'
    dst=VIDEO/row['file_video']
    if not dst.exists():
        tmp=dst.with_name(dst.stem+'.partial.mp4')
        run([FF,'-y','-v','error','-framerate','30','-start_number',str(s['start_frame']),'-i',str(folder/'frame_%04d.png'),'-frames:v',str(row['frame_count']),'-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-threads','2','-preset','fast','-crf','17','-pix_fmt','yuv420p','-r','30','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(tmp)],P/(s['id']+'_encode.log'))
        tmp.replace(dst)
    run([FF,'-v','info','-i',str(dst),'-f','null','-'],P/(s['id']+'_decode.log'))
    log=(P/(s['id']+'_decode.log')).read_text();counts=re.findall(r'frame=\s*(\d+)',log)
    assert counts and int(counts[-1])==row['frame_count'],s['id']+' frame count'
    assert '1080x1920' in log and '30 fps' in log,s['id']+' format'
    reports.append({'scene':s['id'],'frame_count':row['frame_count'],'path':str(dst),'decode_passed':True})
    print('SCENE_ENCODED_VALIDATED',s['id'],flush=True)
concat=P/'concat_final.txt'
concat.write_text('\n'.join("file '"+(VIDEO/r['file_video']).as_posix()+"'\nduration "+format(r['frame_count']/30,'.10f') for r in rows),encoding='utf8')
silent=P/'master/wireless_final_clean_silent.mp4'
run([FF,'-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(silent)],P/'concat.log')
master=P/'master/wireless_final_clean_with_VO.mp4'
run([FF,'-y','-v','error','-i',str(silent),'-i',str(AUDIO/'Voice Over wireless charger.mp3'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(master)],P/'master_encode.log')
run([FF,'-v','info','-i',str(master),'-f','null','-'],P/'master_decode.log')
log=(P/'master_decode.log').read_text();assert int(re.findall(r'frame=\s*(\d+)',log)[-1])==2020
settings=json.loads((P/'render_settings.json').read_text());assert hashlib.sha256(Path(settings['source']).read_bytes()).hexdigest()==settings['source_sha256']
report={'scenes':reports,'all_frames':2020,'fps':30,'resolution':[1080,1920],'overlay':False,'source_blend_unchanged':True,'full_master_decode_passed':True,'subtitle_cues':26,'subtitles_burned_in':False,'master_with_VO':str(master),'source_animation_fingerprint':settings['animation_fingerprint']}
(P/'final_validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
write('VALIDASI_FINAL.md','# Validasi final\n\n- 9 scene, 2020 frame, 1080×1920, 30 fps.\n- Semua scene dan master didekode sampai akhir, frame count cocok.\n- Overlay 2D tidak dikompositkan; SRT opsional terpisah.\n- Hash file animasi sumber tetap sama.\n- VO kecepatan asli, offset nol.\n- SFX/BGM berupa daftar rekomendasi, belum dipasang.\n- Lihat final_validation.json di folder produksi untuk bukti mesin.\n')
archive=P/'CapCut_Editing_Package.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
    for f in PACK.rglob('*'):
        if f.is_file():z.write(f,f.relative_to(PACK.parent))
print('FINAL_PACKAGE_COMPLETE',str(archive),flush=True)
