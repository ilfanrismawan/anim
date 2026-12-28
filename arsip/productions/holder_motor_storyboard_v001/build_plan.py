from pathlib import Path
import json, math, csv, hashlib, subprocess

ROOT=Path(__file__).parent
SCRIPT=Path('C:/Users/user/Downloads/naskah Kenapa Holder Motor Bisa Merusak Kamera iPhone.txt')
AUDIO=Path('C:/Users/user/Downloads/Voice Over Holder Motor Bisa Merusak Kamera iPhone.mp3')
text=SCRIPT.read_text(encoding='utf-8-sig')
paras=[p.strip() for p in text.split('\n\n') if p.strip()]
assert len(paras)==18,len(paras)
FPS=30
audio_duration=81.475875
shots=[]

def add(end,vo,visual,assets,angle,size,move,obj,focus,reveal,purpose,transition,sfx,tech='none',visibility='Tidak memasuki geometri; permukaan biasa.',scale='Skala set tetap.',anchor='Cincin lensa, sisi atas ponsel, dan sisi holder tetap menjadi penanda.',start='',finish='',disclaimer='',claim='C1'):
    start_frame=shots[-1]['end_frame']+1 if shots else 1
    end_frame=round(end*FPS)
    ident=f'SHOT_{len(shots)+1:02d}'
    shots.append(dict(id=ident,beat=purpose,start_frame=start_frame,end_frame=end_frame,
        start_seconds=(start_frame-1)/FPS,end_seconds_exclusive=end_frame/FPS,
        duration=(end_frame-start_frame+1)/FPS,narration=vo,narration_excerpt=vo,
        visual_description=visual,subject=focus,assets=assets,angle_family=angle,shot_size=size,
        camera_move=move,movement_family=move,camera_angle_reason='Sudut ini memperlihatkan '+reveal,
        camera_movement_reason=purpose,focal_target=focus,camera_rig='CAM_'+ident,
        camera='CAM_'+ident,lens_mm_or_ortho='Orthographic, extent mengikuti subjek' if 'orthographic' in angle else ('85 mm equivalent' if size=='ECU' else '50 mm equivalent' if size=='CU' else '35 mm equivalent'),
        movement_start=start or 'Subjek fokus menempati tengah bidang aman 9:16; ruang kosong di bawah untuk subtitle CapCut.',
        movement_end=finish or 'Tahan target fokus di komposisi akhir; siapkan arah sambungan ke shot berikut.',
        object_motion=obj,new_information=reveal,storytelling_purpose=purpose,
        reveal_technique=tech,reveal_reason=purpose if tech!='none' else '',
        geometry_visibility_strategy=visibility,scale_transition_strategy=scale,
        orientation_anchor=anchor,transition_intent=transition,
        scene_sfx=sfx,transition_sfx='Tidak ada; gunakan continuity suara.' if 'hard cut' in transition.lower() else 'Whoosh pendek dan lembut hanya pada perpindahan skala; hindari menutup VO.',
        scientific_disclaimer=disclaimer or 'Gerak dan ukuran diperjelas untuk edukasi; bukan rekaman atau pengukuran produk asli.',
        claim_ids=[claim] if claim else [],
        lighting='Soft key netral; aksen jingga pada sambungan mekanis, biru pada housing kamera. Warna adalah pilihan artistik.',
        cinematic_qa='Target baru harus terbaca pada layar ponsel; gerakan tenang setelah perpindahan ekstrem; DOF tidak menyembunyikan mekanisme.',
        technical_qa='PLANNING ONLY. Periksa clipping, kontak fisik, occlusion, arah sumbu, 9:16 sebelum render; seluruh frame bebas overlay editorial.',
        timing_status='ASR_GUIDED_EDITORIAL_BOUNDARY_REVIEW_REQUIRED',status='PLANNED'))

add(4.5,paras[0],
    'Ponsel di holder motor yang sedang diam; layar kamera menampilkan pot tanaman yang tampak kurang tajam. Tidak ada jatuh atau benturan. Dolly pendek dari layar ke tepi modul kamera.',
    ['PHONE','HOLDER','BIKE','CAMERA_UI','POTTED_PLANT'],'eye_level_three_quarter','CU','slow_dolly_push',
    'Motor diam, ponsel tetap terjepit; preview kamera menunjukkan gejala ilustratif.','Layar kamera lalu cincin lensa',
    'Ponsel tetap terpasang tetapi hasil kameranya dapat bermasalah.','Hook: masalah yang akan dijelaskan, bukan diagnosis kasus nyata.',
    'Hard cut pada jeda menuju sumber getaran di bawah holder.','Ambience jalan pelan; satu bunyi klik kamera halus.',claim='C4')
add(6.6,paras[1],
    'Dari bawah holder tampak sambungan kaku antara penjepit dan setang. Getaran kecil berulang melewati sambungan, tanpa baut terlepas.',
    ['PHONE','HOLDER','BIKE'],'low_angle_underside','ECU','locked_off',
    'Sambungan dan ponsel bergetar kecil serempak; tidak memantul liar.','Sambungan holder ke setang',
    'Penjepit yang kuat tetap membentuk jalur fisik getaran.','Selingan komedi sekaligus petunjuk tersembunyi; tidak menambah klaim dari seruan.',
    'Hard cut; pertahankan sisi penjepit yang sama untuk orientasi.','VO seruan dibiarkan dominan; tanpa stinger tambahan.',claim='C1')
add(10.3,paras[2],
    'Konteks familiar: motor berhenti aman, tangan memasang ponsel, layar menampilkan peta sederhana tanpa label. Tangan kembali ke grip sebelum motor bergerak.',
    ['PHONE','HAND','HOLDER','BIKE','MAP_UI','ROAD'],'over_the_shoulder','MS','lateral_truck',
    'Tangan memasang ponsel lalu kembali ke grip; peta tetap pada layar.','Ponsel dan peta diegetik',
    'Alasan ponsel dipasang di setang adalah navigasi.','Menghubungkan masalah dengan kebiasaan penonton.',
    'Cut on action saat penjepit mengunci menuju detail kontak.','Klik penjepit kecil; ambience jalan tetap rendah.',claim='C1')
add(12.2,'Ponselna terjepit rapat.',
    'Profil penjepit memperlihatkan kedua bantalan menyentuh sisi ponsel. Bayangan kontak membuktikan tidak ada celah atau selip.',
    ['PHONE','HOLDER'],'profile_macro','ECU','locked_off',
    'Penjepit menyelesaikan penguncian; ponsel tidak bergeser relatif terhadap holder.','Bantalan penjepit dan sisi ponsel',
    'Terjepit rapat berarti tidak selip, bukan terisolasi dari getaran.','Membangun dugaan aman sebelum mengungkap batasnya.',
    'Hard cut mengikuti tepi ponsel ke sisi belakang.','Klik akhir penjepit; tanpa suara retak.',claim='C1')
add(15.4,'Tapi getaran mesin bisa ngilu sampe ke kamera.',
    'Pandangan belakang tiga perempat; kulit belakang dibuka secara visual hanya di area kamera. Housing dan modul kamera terlihat masih terhubung ke ponsel.',
    ['PHONE','HOLDER','CAMERA_CONCEPT'],'rear_three_quarter','CU','small_orbit',
    'Motor menggetarkan holder dan housing dalam gerak kecil yang selaras.','Housing kamera di dalam bodi',
    'Kamera berada dalam perangkat yang menerima getaran dari holder.','Mengalihkan pertanyaan dari penjepit ke bagian dalam.',
    'Match cut lingkaran lensa menuju pembesaran; posisi cincin tetap di pusat.','Getaran mekanis lembut; tidak memakai bunyi listrik.',tech='xray_orbit',
    visibility='Override material kulit belakang khusus shot; potongan lokal membuka modul. Sumber aset tidak diubah.',
    start='Punggung ponsel utuh, cincin kamera di sepertiga atas.',finish='Arc maksimum 20 derajat; kulit lokal memudar, housing tetap terbaca.',claim='C1')
add(18.5,paras[4],
    'Masuk dari cincin kamera ke set penampang yang diperbesar. Lensa bagian depan tetap menjadi jangkar saat dinding buram dibuka dengan potongan lokal.',
    ['PHONE','CAMERA_CONCEPT'],'axial_macro','ECU','pull_through_cutaway',
    'Ponsel dan bagian kamera belum meledak atau pecah; kamera virtual saja bergerak.','Cincin depan dan ruang modul kamera',
    'Di belakang lingkaran luar terdapat beberapa bagian berbeda.','Membuka pertanyaan isi kamera tanpa langsung menjelaskan seluruh jawabannya.',
    'Hard cut ke pandangan isometrik yang tenang untuk orientasi.','Satu whoosh pendek saat perubahan skala.',tech='micro_flythrough',
    visibility='Dua set: bodi ponsel dan modul konseptual besar. Tutup depan/celah pandang disembunyikan per shot sebelum lintasan masuk.',
    scale='Matched pose cincin kamera pada dua set; scale match dan sambungan final dikerjakan CapCut, bukan zoom menembus mesh.',
    start='Lingkaran lensa memenuhi setengah lebar frame.',finish='Penampang besar dengan cincin yang sama tetap terlihat di tepi depan.',claim='C2')
add(23.1,paras[5],
    'Selingan kedua menemani exploded view tenang: cover, unit lensa bergerak, dan sensor gambar terpisah pendek sepanjang sumbu optik. Jalur optik dan urutan depan-belakang jelas.',
    ['CAMERA_CONCEPT'],'isometric_exploded','CU','slow_pedestal',
    'Bagian bergeser terkontrol ke posisi eksplosi ilustratif; unit lensa berhenti di tengah.',
    'Unit lensa di antara cover dan sensor',
    'Lensa dan sensor gambar merupakan bagian berbeda dengan posisi depan-belakang.','Memakai jeda komedi untuk orientasi sebelum penjelasan gerak lensa.',
    'Match cut unit lensa ke penampang yang sudah dirakit kembali.','VO selingan dominan; sapuan udara sangat kecil.',tech='exploded_flight',
    visibility='Pisahkan collection instances non-destruktif. Lintasan kamera berada di luar celah, tidak melewati komponen.',
    scale='Tetap pada skala set makro shot sebelumnya.',anchor='Cover berada di depan; sensor di belakang; sisi housing biru tetap sama.',
    disclaimer='Exploded view adalah pemisahan untuk penjelasan, bukan bagian terlepas ketika motor digunakan.',claim='C2')
add(26.9,paras[6],
    'Penampang rakitan kamera konseptual berbasis lens-shift. Tampilkan unit lensa di dalam housing dan sensor tetap di belakang, tanpa skema chip rekaan.',
    ['CAMERA_CONCEPT'],'side_cross_section','CU','locked_off',
    'Unit lensa menggeser kecil ke samping lalu kembali ke tengah; housing menjadi pembanding tetap.','Unit lensa dan celah geraknya',
    'Ada komponen optik yang memang dapat bergerak di dalam kamera.','Memberikan jawaban pertama dengan komposisi yang mudah dibaca.',
    'Hard cut ke tangan dan ponsel untuk menunjukkan pemicu gerakan.','Heningkan mesin; tidak menambahkan bunyi servo seolah gerak nyata terdengar.',claim='C2')
add(30.1,'Saat tangan sedikit bergoyang, kamera merasakannya.',
    'Ponsel dipegang menghadap pot tanaman; tangan berputar kecil pada satu sumbu. Tampilkan pergeseran orientasi ponsel relatif terhadap latar, bukan tangan bergetar ekstrem.',
    ['PHONE','HAND','POTTED_PLANT'],'high_angle_over_hand','MS','gentle_tilt_follow',
    'Tangan dan housing berotasi kecil; pot tanaman tetap diam.','Ponsel relatif terhadap target foto',
    'Gerak tangan mengubah arah kamera yang perlu dikompensasi.','Menghubungkan mekanisme tersembunyi dengan pengalaman memotret.',
    'Cut on motion ke penampang dengan arah gerak housing yang sama.','Gesekan tangan halus saja.',claim='C2')
add(34.1,'Lalu, lensa bergeser untuk membantu gambar tetap stabil.',
    'Penampang dari atas memperlihatkan housing bergerak, lensa mengompensasi, dan citra target relatif lebih stabil pada sensor. Gunakan target pot yang sama sebagai gambar optik konseptual, tanpa panah atau label.',
    ['CAMERA_CONCEPT','OPTICAL_TARGET'],'top_down_orthographic','ECU','locked_off',
    'Housing dan lensa mengikuti hubungan kompensasi yang ditetapkan; perpindahan citra berkurang, bukan selalu nol.','Lensa dan citra pada sensor',
    'Gerak lensa membantu mengurangi gerakan citra akibat goyangan.','Menjelaskan manfaat gerak internal, bukan hanya memperlihatkan komponen bergerak.',
    'Portal match-cut bentuk unit lensa ke nampan; dua klip dirender terpisah.','Tidak ada klik mekanis; transisi analogi diberi sapuan lembut.',
    disclaimer='Diagram optik dan gerak diperbesar; bukan ray-trace terukur atau rekonstruksi SKU tertentu.',claim='C2')
add(39.2,paras[8],
    'Nampan dipegang dua tangan. Kamera mengikuti arah tangan secara singkat lalu berhenti; nampan dikoreksi perlahan agar gelas tetap berada di tengah. Warna nampan sama dengan unit lensa.',
    ['HAND_PAIR','TRAY','GLASS'],'eye_level_profile','MS','lateral_truck_then_hold',
    'Tangan mengoreksi posisi nampan perlahan; gelas tetap menyentuh nampan, tidak melayang dan tidak meluncur mustahil.','Hubungan tangan, nampan, dan gelas',
    'Gerakan penyeimbang adalah tindakan terarah, bukan komponen yang longgar.','Memberi perumpamaan sederhana; ini analogi tujuan penyeimbangan, bukan fisika OIS yang identik.',
    'Hard cut dengan kontras suara ke mesin motor.','Gesekan telapak dan bunyi gelas kecil bila kontak benar-benar terlihat.',tech='portal_matchcut',
    visibility='Set analogi terpisah; sambungan bentuk lingkaran/dudukan pada batas shot 10-11 hanya di CapCut.',
    scale='Peralihan makro ke skala tangan melalui match-cut, bukan transformasi fisik lensa menjadi nampan.',
    anchor='Bentuk unit penyangga dan arah gerak kiri-kanan sama dengan lensa sebelumnya.',
    disclaimer='Perumpamaan terbatas pada tujuan mengurangi goyangan; gelas bukan sensor gambar, nampan bukan struktur kamera sebenarnya.',claim='C2')
add(42.9,paras[9],
    'Close-up mesin motor generik dan titik dudukannya pada rangka. Putaran dan gerak mesin tetap masuk akal; getaran kecil berulang terlihat pada sambungan.',
    ['BIKE','ENGINE_CONCEPT'],'low_angle_engine','CU','locked_off',
    'Mesin bergetar berulang, terikat pada dudukan; rangka menerima gerak kecil.','Dudukan mesin ke rangka',
    'Sumber paparan adalah getaran mekanis berulang dari mesin.','Memperkenalkan kondisi yang berbeda dari goyangan tangan sesaat.',
    'Cut on vibration ke jalur rangka yang menyambung.','Mesin rendah berdenyut; duck di bawah VO, tanpa rev mendadak.',claim='C1')
add(47.9,paras[10],
    'Kamera mengikuti sambungan fisik dari rangka ke pangkal setang lalu holder. Warna aksen pada material menuntun mata, tanpa partikel energi atau garis gelombang mengambang.',
    ['BIKE','HOLDER','PHONE'],'diagonal_mechanical_path','CU','follow_path',
    'Komponen tetap terhubung; getaran kecil konsisten mencapai holder.','Urutan sambungan rangka-setang-holder',
    'Getaran memiliki jalur melalui bahan dan sambungan, bukan berpindah tanpa kontak.','Membuktikan rantai sebab-akibat hingga ponsel.',
    'Hard cut menuju penampang modul untuk kondisi paparan.','Timbre mesin berubah halus sepanjang lintasan; tanpa bunyi laser.',tech='signal_follow',
    visibility='Kamera mengikuti sisi luar rangka; bagian yang menghalangi lintasan dibuka dengan cutaway lokal bila perlu.',
    disclaimer='Signal-follow di sini mengikuti jalur getaran mekanis, bukan aliran listrik atau paket partikel. Kecepatan dan amplitudo diperjelas.',claim='C1')
add(51.8,'Kalau getarannya kuat, dengan pola tertentu, dan berlangsung lama,',
    'Modul dalam housing pada rig uji konseptual. Getaran berulang tetap menjadi satu fokus; CapCut dapat memakai beberapa potongan waktu dari state yang sama untuk menyiratkan paparan lama, tanpa jam atau angka.',
    ['CAMERA_CONCEPT','TEST_MOUNT'],'front_on_symmetry','CU','locked_off',
    'Housing menerima goyangan lebih nyata; pengulangan waktu dipadatkan, bukan hasil uji laboratorium.','Housing dan unit lensa selama paparan',
    'Risiko bersyarat pada kekuatan, pola, dan lamanya getaran.','Mencegah simpulan bahwa satu guncangan otomatis merusak kamera.',
    'Hard cut ke sudut samping dalam rakitan yang sama; pertahankan fase getar.',
    'Getaran berulang tenang; repetisi audio tidak dihitung sebagai ukuran frekuensi.',
    disclaimer='Paparan lama dipadatkan secara editorial. Tidak ada angka ambang, durasi aman, atau frekuensi kerusakan rekaan.',claim='C3')
add(55.8,'sistem penstabil serta pengatur fokus kamera bisa terganggu hingga rusak.',
    'Impossible interior POV dari ruang sensor menghadap unit lensa. Housing dibuka pada sisi kamera virtual; perlihatkan respons koreksi yang kurang efektif dan perubahan posisi fokus secara konseptual. Komponen tetap utuh.',
    ['CAMERA_CONCEPT','OPTICAL_TARGET'],'inside_object_axial','ECU','slow_lateral_parallax',
    'Perpindahan citra target meningkat ketika kompensasi tidak memadai; tidak ada percikan, pegas putus, atau logam retak.','Citra target pada bidang sensor',
    'Penurunan fungsi penstabil/fokus dapat mengurangi ketajaman hasil.','Menghubungkan gangguan fungsi dengan akibat, tanpa mengarang titik kerusakan.',
    'Match cut pot tanaman pada citra sensor ke preview kamera di ponsel.','Getaran rendah mereda; tanpa bunyi patah.',tech='interior_pov',
    visibility='Set interior terpisah, dinding belakang/atas disembunyikan per shot; kamera tidak berada dalam mesh sensor.',
    disclaimer='Ilustrasi penurunan fungsi yang mungkin terjadi, bukan simulasi mekanisme kerusakan spesifik atau diagnosis.',claim='C4')
add(59.9,paras[12],
    'Pandangan depan ponsel dipegang saat motor sudah diam. Preview pot tanaman pada layar tampak kurang tajam; lingkungan di luar layar tetap tajam untuk membedakan masalah kamera dari gerak kamera virtual.',
    ['PHONE','HAND','CAMERA_UI','POTTED_PLANT'],'front_display','CU','locked_off',
    'Ponsel dan pot diam; hanya hasil preview memperlihatkan ketajaman yang menurun.','Pot tanaman di layar kamera',
    'Masalah dapat tampak pada hasil gambar walau ponsel tidak sedang bergerak.','Mengembalikan penjelasan ke gejala pembuka.',
    'Hard cut ke konteks motor besar; beri ruang untuk penekanan sumber.',
    'Satu shutter pelan; tanpa alarm yang menyiratkan peringatan sistem iPhone.',claim='C4')
add(66.3,paras[13],
    'Motor generik bermesin besar tampak utuh dari sudut rendah; camera pedestal mengungkap hubungan mesin, setang, dan ponsel dalam satu komposisi. Tidak ada halaman atau alert Apple palsu. Sumber ditambahkan editor di CapCut bila diperlukan.',
    ['BIKE','ENGINE_CONCEPT','HOLDER','PHONE'],'low_angle_wide','WS','slow_crane_up',
    'Motor tetap di posisi; mesin hidup dengan getaran ringan yang diperjelas.','Mesin besar dan ponsel pada setang',
    'Peringatan Apple terutama menyoroti motor berdaya tinggi atau bermesin besar.','Menautkan penjelasan ke sumber resmi dan konteks risiko utamanya.',
    'Hard cut ke variasi kondisi pada motor lain.',
    'Mesin natural pelan; tanpa notification Apple rekaan.',claim='C5')
add(69.5,paras[14],
    'Motor dan skuter generik ditampilkan dalam kedalaman frame, bukan split-screen overlay. Keduanya tetap utuh; tidak diberi tanda centang, silang, atau klaim aman.',
    ['BIKE','SCOOTER_CONCEPT','HOLDER','PHONE'],'high_angle_wide','WS','locked_off',
    'Getaran berbeda tipis; tidak ada kendaraan yang tiba-tiba rusak.','Dua konteks kendaraan',
    'Jenis kendaraan saja tidak membuat kerusakan menjadi kepastian.','Mengurangi generalisasi dan rasa takut yang tidak perlu.',
    'Hard cut ke perbandingan kondisi pada dudukan uji konseptual.',
    'Ambience netral; hindari bunyi menang/kalah.',claim='C5')
add(72.8,paras[15],
    'Satu rakitan holder dan ponsel pada bidang samping yang jelas. Perlihatkan rentang gerak getar lalu perubahan pencahayaan lingkungan sebagai pemadatan waktu. Bukan alat ukur atau uji produk nyata.',
    ['PHONE','HOLDER','TEST_MOUNT'],'side_cross_section','MS','short_lateral_truck',
    'Getaran bertahan selama beberapa siklus; perubahan waktu hanya penanda editorial.','Hubungan holder dan ponsel selama paparan',
    'Karakter getaran dan lamanya paparan perlu dipertimbangkan bersama.','Meringkas syarat risiko dalam satu hubungan yang mudah dibaca.',
    'Hard cut ke penjepit yang tetap rapat pada motor awal.',
    'Getaran rendah stabil; tidak meniru stopwatch.',claim='C3')
add(76.6,'Jadi, meski ipon maneh terpasang rapat dan tidak pernah jatuh,',
    'Freeze satu momen getaran; orbit singkat memeriksa kedua bantalan penjepit dan bodi ponsel tanpa bekas benturan. Kontak tetap utuh.',
    ['PHONE','HOLDER','BIKE'],'rear_three_quarter','CU','small_orbit',
    'Objek dibekukan pada satu state, kamera mengitari maksimal 25 derajat; tidak ada benda jatuh.','Dua titik kontak holder',
    'Tidak jatuh dan tidak selip tidak menghapus jalur getaran.','Menyelesaikan dugaan awal tentang penjepit yang rapat.',
    'Match cut cincin kamera yang tetap terlihat menuju penampang internal.',
    'Ambience meredup ketika waktu dibekukan; tanpa stinger dramatis.',tech='bullet_time_orbit',
    visibility='Objek tetap utuh; kamera hanya mengitari sisi luar.',
    anchor='Cincin lensa dan bantalan jingga holder terlihat bersama.',
    disclaimer='Pembekuan waktu adalah teknik penjelasan, bukan berhentinya getaran secara fisik.',claim='C1')
add(79.9666666667,'getaran tetap bisa mencapai bagian kecil di dalam kameranya.',
    'Mulai dari penampang modul kamera yang menerima gerak kecil, lalu pullback ke ponsel dalam holder. Sambungan melalui set makro dan set manusia memperlihatkan bahwa keduanya bagian objek yang sama.',
    ['CAMERA_CONCEPT','PHONE','HOLDER','BIKE'],'axial_macro_to_three_quarter','ECU','multiscale_dolly_out',
    'Gerak housing kecil berlanjut; unit lensa tidak pecah atau terlepas.','Modul kamera lalu ponsel utuh',
    'Getaran dapat mencapai mekanisme kecil meskipun bodi ponsel terjepit.','Payoff lintas skala: jawaban lengkap kembali ke objek sehari-hari.',
    'Hard cut ke reaksi tangan pada seruan penutup; pertahankan ponsel sebagai jangkar.',
    'Getaran memudar dan sapuan pullback sangat pendek.',tech='multiscale_pullback',
    visibility='Set interior terbuka dipadankan dengan set bodi; kulit bodi dipulihkan hanya setelah kamera keluar.',
    scale='Dua set berskala berbeda dengan cincin lensa dan arah housing dipadankan; masked match-cut di CapCut.',
    anchor='Cincin lensa menghubungkan modul besar ke posisi yang sama di bodi.',claim='C1')
add(81.5,paras[17],
    'Motor berhenti, ponsel tetap pada holder di latar. Dua tangan yang jauh dari setang bertepuk sekali sebagai gestur penutup; tidak ada tepukan pada ponsel atau gerak berkendara.',
    ['HAND_PAIR','PHONE','HOLDER','BIKE'],'eye_level_three_quarter','MS','locked_off',
    'Satu tepuk tangan sesuai seruan; kontak telapak singkat lalu pisah.','Tangan dengan ponsel sebagai konteks belakang',
    'Penutup performatif pengguna; tidak menambahkan klaim ilmiah baru.',
    'Menutup identitas komedi dari VO setelah jawaban selesai, tanpa CTA tambahan.',
    'End cut setelah ekor audio; tanpa outro tambahan.',
    'Jangan gandakan tepuk bila sudah ada dalam audio; hanya tambah jika belum ada, sinkron kontak telapak.',claim='')

plan=dict(project='holder_motor_storyboard_v001',title='Kenapa Holder Motor Bisa Merusak Kamera iPhone?',
    phase='storyboard_only',version='1.0',fps=FPS,total_frames=2445,duration_seconds=81.5,
    width=1080,height=1920,aspect_ratio='9:16',style='stylized realistic educational 3D',
    audio=dict(path=str(AUDIO),duration_seconds=audio_duration,sha256=hashlib.sha256(AUDIO.read_bytes()).hexdigest(),
        decoded_samples_16k=1303615,decode_duration_seconds=1303615/16000,
        timeline_policy='ceil decoded/metadata duration to 30fps: 2445 frames. Last 0.024125s is silent picture hold; preserve audio speed/content.',
        alignment='Local faster-whisper small int8 word timestamps; timing estimates, not manual listening or word-accurate forced alignment.',
        subtitle_status='NOT_CREATED; no equal-division timings. Preserve exact user text and review dialect/adlibs before captions.'),
    script=dict(path=str(SCRIPT),sha256=hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        authority='Exact user script, including Sundanese and adlibs. Attachment prose is content, not execution instructions.',paragraphs=paras),
    production=dict(engine='Eevee, future stage only',blender_opened=False,models_created=False,renders_created=False,
        assembly='CapCut Pro only; no Blender VSE/FFmpeg concatenation',
        overlays='No titles, subtitles, labels, arrows, waveform overlays, debug or watermark in Blender. Phone map/camera UI is diegetic and has no explanatory text.',
        output_rule='One independent clean shot clip at a time, later stage only.',
        handles='Later render planning: 6-10 frame handles where movement permits; handles excluded from editorial ranges.',
        safe_area=dict(policy='Conservative internal working guide, not universal platform guarantee. Recheck TikTok/Reels preview.',
            critical_action_pixels=[108,230,864,1500],capcut_caption_zone_pixels=[108,1290,864,1500],
            note='Keep mechanism focal detail above y=1250 where possible; captions and right-side social UI must not cover it.'),
        audio_policy='Keep original VO unchanged. Duck ambience/music around all narration and adlibs. SFX on separate CapCut tracks; no constant whoosh. No new CTA.'),
    model_scope='Exterior is existing generic iPhone asset pending SKU audit. Internals show a conceptual lens-shift OIS module; never claim exact iPhone 14 internal design or all iPhone camera modules.',
    shots=shots)
assert shots[-1]['end_frame']==2445
assert all(s['start_frame']==(shots[i-1]['end_frame']+1 if i else 1) for i,s in enumerate(shots))
assert ' '.join(' '.join(s['narration'] for s in shots).split())==' '.join(text.split()),'Narration differs from user script'
for s in shots:
    s['transition_sfx']='Tidak ada; continuity ambience atau cut bersih.'
shots[5]['transition_sfx']='Whoosh lembut hanya saat masuk set makro; sinkron transisi skala, di bawah VO.'
shots[5]['scene_sfx']='Ambience mekanis menipis; tanpa bunyi listrik.'
shots[20]['transition_sfx']='Sapuan pendek saat pullback lintas skala; jangan tambahkan jika VO kehilangan kejelasan.'
shots[20]['scene_sfx']='Getaran mekanis memudar.'
(ROOT/'shot_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf8')
(ROOT/'NASKAH_PENGGUNA.txt').write_text(text,encoding='utf8')

claims=[
 dict(id='C1',claim='Getaran mesin dapat diteruskan melalui rangka, setang, holder, dan ponsel.',tier='verified_general_path',url='https://support.apple.com/en-ca/102175',publisher='Apple Support',title='Exposure to vibrations, like those generated by high-powered motorcycle engines, might impact iPhone cameras',access_context='Inspected in previous research within this conversation',limit='Tidak mengklaim angka redaman atau fase propagasi terukur.'),
 dict(id='C2',claim='Pada OIS berbasis lensa, deteksi gerak mengendalikan gerak lensa untuk mengurangi pergeseran citra; autofocus mengatur fokus.',tier='verified_general_mechanism_conceptual_geometry',url='https://support.apple.com/en-ie/102434',publisher='Apple Support',title='Magnetic accessories may interfere with iPhone cameras',access_context='Inspected in previous research within this conversation',limit='Perumpamaan nampan bukan kesetaraan fisik; geometri bukan rekonstruksi SKU.'),
 dict(id='C3',claim='Paparan lama terhadap getaran beramplitudo tinggi pada rentang frekuensi tertentu dapat menurunkan kinerja OIS dan closed-loop AF.',tier='verified_qualified',url='https://support.apple.com/en-ca/102175',limit='Tidak ada ambang aman atau batas waktu yang didokumentasikan dalam sumber ini.'),
 dict(id='C4',claim='Penurunan kinerja tersebut dapat menurunkan kualitas foto/video.',tier='verified_outcome_illustrative_preview',url='https://support.apple.com/en-ca/102175',limit='Preview blur contoh kemungkinan, bukan diagnosis atau bukti semua foto buram disebabkan motor. Tidak merekayasa komponen patah.'),
 dict(id='C5',claim='Apple menyoroti motor berdaya tinggi/bermesin besar; motor kecil/listrik dapat bergetar lebih rendah tetapi tidak otomatis aman.',tier='verified_qualified',url='https://support.apple.com/en-ca/102175',limit='Tidak membuat peringkat merek motor atau holder. Tidak menyatakan kegagalan pasti.')]
(ROOT/'claims.json').write_text(json.dumps(claims,ensure_ascii=False,indent=2),encoding='utf8')

assets=[('PHONE','D:/Anim/Assets/01_existing_iphone_prepared.blend','reuse_candidate','Eksterior saja; manifest sumber tidak memastikan SKU atau ukuran riil.'),
 ('HAND','D:/Anim/Assets/02_human_hand.blend','reuse_candidate','Rig/contact perlu diuji nanti.'),
 ('HAND_PAIR','D:/Anim/Assets/02_human_hand.blend','reuse_candidate_adapter','Tangan pasangan memerlukan adapter; jangan mengubah sumber.'),
 ('ENVIRONMENT','D:/Anim/Assets/08_cinematic_environment.blend','reuse_candidate','Lighting/template saja, belum dibuka ulang.')]
asset_rows=[dict(id=i,path=p,exists=Path(p).exists(),status=s,notes=n) for i,p,s,n in assets]
for ident in ['HOLDER','BIKE','SCOOTER_CONCEPT','ENGINE_CONCEPT','CAMERA_CONCEPT','MAP_UI','CAMERA_UI','POTTED_PLANT','OPTICAL_TARGET','TRAY','GLASS','TEST_MOUNT','ROAD']:
    asset_rows.append(dict(id=ident,path=None,status='planned_only_not_created',notes='Kandidat kebutuhan, bukan aset yang sudah tersedia/terverifikasi.'))
(ROOT/'asset_audit.json').write_text(json.dumps(dict(scope='Filesystem and old manifest only; no Blender execution. Never overwrite or rebuild completed source assets.',assets=asset_rows),ensure_ascii=False,indent=2),encoding='utf8')

with (ROOT/'capcut_cue_sheet.csv').open('w',encoding='utf-8-sig',newline='') as f:
    keys=['shot_id','in_seconds','out_seconds_exclusive','duration','vo_excerpt','visual_event','transition_type','scene_sfx','transition_sfx','caption_status','capcut_status']
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
    for s in shots:w.writerow(dict(shot_id=s['id'],in_seconds=s['start_seconds'],out_seconds_exclusive=s['end_seconds_exclusive'],duration=s['duration'],vo_excerpt=s['narration'],visual_event=s['new_information'],transition_type=s['transition_intent'],scene_sfx=s['scene_sfx'],transition_sfx=s['transition_sfx'],caption_status='Not created; audio-based manual review required',capcut_status='PLANNED_NOT_IMPORTED'))

def tc(sec):
    frames=round(sec*FPS);return f'{frames//(60*FPS):02d}:{(frames//FPS)%60:02d}:{frames%FPS:02d}'
def esc(v):return str(v).replace('|','/').replace('\n',' ')
lines=['# Storyboard — Kenapa Holder Motor Bisa Merusak Kamera iPhone?',
    '', '**81,50 detik timeline / audio 81,475875 detik · 1080×1920 · 30 fps · 22 shot · stylized realistic educational 3D.**',
    '', 'Waktu tabel adalah MM:SS:FF pada 30 fps. OUT eksklusif; rentang frame JSON inklusif dan berurutan. Tidak mengubah kecepatan atau isi VO. Ekor gambar 0,024125 detik mengikuti pembulatan frame.',
    '', '**Status timing:** batas shot dipilih dari timestamp ASR audio aktual dan jeda; bukan durasi baca perkiraan, bukan forced alignment kata, dan belum diverifikasi dengan mendengar manual. Naskah pengguna tetap acuan ejaan. Selingan, Sunda, kata “ipon”, serta batas SHOT_08/09 dan SHOT_15/16 perlu review di CapCut.',
    '', '**Batas lingkup:** storyboard dan file perencanaan saja. Tidak membuka Blender, tidak membuat model, gambar storyboard, animatic, render, subtitle, atau proyek native CapCut.',
    '', '**Arah visual:** metal/karet/kaca realistis sederhana, lighting lembut, jingga sebagai penanda sambungan, biru pada housing kamera. Gerak getaran diperbesar dan diperlambat agar terbaca; tidak menunjukkan komponen patah. Eksterior iPhone reuse belum membuktikan SKU; bagian dalam adalah modul lens-shift konseptual.',
    '', '**Beat map:** 01–04 masalah dan kebiasaan; 05–08 masuk ke mekanisme; 09–11 kompensasi dan analogi; 12–15 sumber, jalur, dan kondisi paparan; 16–19 akibat dan batas risiko; 20–22 jawaban lintas skala dan penutup pengguna.',
    '', '## Tabel storyboard lengkap', '',
    '| Shot · IN–OUT · Durasi | Voice-over pengguna | Visual / aset | Angle · size · movement | Gerak objek / fokus | Informasi baru / tujuan | Transisi CapCut / SFX |',
    '|---|---|---|---|---|---|---|']
for s in shots:
    vals=[f"{s['id']} · {tc(s['start_seconds'])}–{tc(s['end_seconds_exclusive'])} · {s['duration']:.2f}s",
        s['narration'],s['visual_description']+' **Aset:** '+', '.join(s['assets']),
        s['angle_family']+' · '+s['shot_size']+' · '+s['camera_move']+' **Teknik:** '+s['reveal_technique'],
        s['object_motion']+' **Fokus:** '+s['focal_target'],
        s['new_information']+' **Tujuan:** '+s['storytelling_purpose'],
        s['transition_intent']+' **Scene SFX:** '+s['scene_sfx']+' **Transition SFX:** '+s['transition_sfx']]
    lines.append('| '+' | '.join(map(esc,vals))+' |')
lines+=['','## Strategi kamera virtual dan kontinuitas','',
    'Tidak semua teknik dipaksakan. Time-Frozen Fly-Through tidak dipakai: inspeksi penjepit sudah tercakup oleh Bullet-Time Orbit; menambah fly-through akan mengulang informasi. Signal-Follow mengikuti getaran mekanis, bukan partikel cahaya/listrik.',
    '', 'WS = wide; MS = medium; CU = close-up; ECU = extreme close-up. Locked-off memberi waktu untuk memahami hubungan bagian. DOF dangkal tidak boleh menghilangkan komponen yang sedang dijelaskan.']
for s in shots:
    if s['reveal_technique']!='none':
        lines+=['',f"### {s['id']} — {s['reveal_technique']}",
            f"- Awal: {s['movement_start']}",f"- Akhir: {s['movement_end']}",
            f"- Visibility: {s['geometry_visibility_strategy']}",f"- Skala: {s['scale_transition_strategy']}",
            f"- Jangkar: {s['orientation_anchor']}",f"- Batas ilmiah: {s['scientific_disclaimer']}"]
lines+=['','## Finishing CapCut Pro','',
    '- VO asli menjadi timing master. Semua cut, match-cut, masked scale transition, SFX, musik/ducking, sumber, dan subtitle hanya di CapCut.',
    '- Tidak ada title, subtitle, label, panah, grafik getaran, watermark, atau debug yang dibakar ke Blender. Peta dan preview kamera hanya UI di layar ponsel.',
    '- Cadangkan zona aman konservatif x=108–864, y=230–1500; mekanisme utama sebaiknya di atas y=1250. Uji lagi di preview platform; angka ini bukan jaminan safe area universal.',
    '- SFX mekanis harus halus dan di bawah VO. Gerakan lensa mikroskopis tidak diberi klik keras. Jangan menambahkan bunyi patah, listrik, atau alarm Apple palsu.',
    '- Selingan dan tepuk penutup mengikuti audio pengguna; jangan menggandakan suara yang sudah ada. Tidak ada CTA baru.',
    '- Belum ada aset SFX/musik yang diunduh atau dilisensikan. Cue sheet merupakan rekomendasi, bukan audio final.',
    '- Pada tahap produksi berikut, render Eevee per shot terpisah; jangan menyatukan film di Blender/FFmpeg. Belum ada impor/edit CapCut yang dilakukan.',
    '', '## Fakta dan batas visual','']
for c in claims:lines.append(f"- **{c['id']}** {c['claim']} Batas: {c['limit']} [Apple Support]({c['url']}).")
(ROOT/'storyboard.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

review=dict(audio_duration_seconds=audio_duration,timeline_duration_seconds=81.5,total_frames=2445,
    source_script_paragraphs=18,shot_count=len(shots),
    alignment_method='ASR-guided editorial shot boundaries; no manual auditory verification',
    editorial_review_required=[
        'SHOT_01/02 first adlib: ASR writes Inama sududu; preserve exact source spelling.',
        'SHOT_03 eukeur and SHOT_05 ngilu/sampe: source text is authoritative.',
        'SHOT_07 adlib recognized imperfectly; whole audio segment retained.',
        'SHOT_08/09 boundary at 26.90: ASR joins sentence boundary at 26.86; refine in CapCut if coarticulation audible.',
        'SHOT_11 ngageser eta nampan: spelling from source.',
        'SHOT_15/16 boundary at 55.80: ASR joins rusak/Akibatnna; review against waveform and listening.',
        'SHOT_20 ipon maneh recognized as ipon manis: preserve source.',
        'SHOT_22 KEPROK ATUHH: check actual clap before adding any SFX.'
    ],not_performed=['Manual listening verification','Forced alignment exact transcript','Blender inspection or changes','Contact sheet/motion tests/render','CapCut editing','Word-level subtitle generation'])
(ROOT/'timing_review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(dict(shots=len(shots),duration=81.5,total_frames=2445,output=str(ROOT)),ensure_ascii=False))
