#!/usr/bin/env python3
"""Generate shot_plan.json + storyboard.md for kesurupan-massal-sekolah (DRAF, durasi estimasi sebelum VO direkam).

Durasi di sini adalah ESTIMASI dari jumlah kata (~2,7 kata/dtk). Setelah VO direkam,
timing dikunci ulang dari alignment Whisper (jangan pakai angka ini untuk final edit).
"""
import json, pathlib

FPS = 30
ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = "Eevee; 9:16 safe area; tanpa overlay/teks; 1 shot = 1 MP4"

# (id, segment, dur_s, narration, focal, new_info, size, angle, move, angle_reason, move_reason,
#  start, end, technique, transition, assets, claims, anchor, extra)
S = [
 ("S01","1 Hook",2.6,"Maneh pernah ngalamin?","tangan siswi mencengkeram meja",
  "Frame 1 langsung kejadian: tangan mencengkeram tepi meja, pensil menggelinding jatuh; kamera mundur memperlihatkan siswi tersentak tegak di bangkunya",
  "extreme close-up","low-angle desk level","quick dolly pull",
  "Sejajar permukaan meja supaya tangan & pensil jatuh terasa dekat",
  "Mundur cepat = reveal dari detail ke orang, energi sejak frame pertama",
  "tangan & pensil memenuhi frame","siswi tersentak, kepala menengadah","none","cut ke reaksi kelas",
  ["SET_classroom_smp","CHR_student_index","PROP_classroom_props"],[],"tepi meja",{}),
 ("S02","1 Hook",2.4,"Lagi belajar, tiba-tiba ada yang ngajerit di kelas.","seluruh kelas menoleh",
  "Dari pojok belakang kelas: semua kepala menoleh serentak ke satu bangku; papan tulis & guru di depan",
  "wide","high-angle rear corner","locked",
  "Sudut CCTV pojok belakang memberi orientasi ruang kelas penuh",
  "Diam supaya gerakan menoleh serentak yang terbaca",
  "kelas tenang menulis","semua kepala menghadap bangku siswi","none","cut ke barisan",
  ["SET_classroom_smp","CHR_students","CHR_teacher","CHR_student_index"],[],"papan tulis",{}),
 ("S03","1 Hook",2.8,"Terus hiji, dua, tilu… sakelas ikut nangis sama ngajerit.","barisan siswa bereaksi berurutan",
  "Efek domino: siswa 1, 2, 3 di satu baris bereaksi berurutan (menutup wajah, menangis), ritme mengikuti hitungan",
  "medium","eye-level side profile row","lateral truck",
  "Profil samping menjajarkan wajah dalam satu garis seperti domino",
  "Truck menyusuri baris mengikuti urutan penularan",
  "siswa 1 bereaksi","siswa 3 bereaksi, baris belakang mulai menoleh","none","freeze ke beat reaksi",
  ["SET_classroom_smp","CHR_students"],["k04"],"baris bangku",{}),
 ("S04","1 Hook",1.8,"INNAMMAA SYUDUDUU!!","momen beku",
  "Beat reaksi: waktu membeku, kertas & pensil melayang, gorden tertahan di udara, siswa beku di tengah reaksi",
  "medium wide","eye-level three-quarter","orbit",
  "Tiga perempat memperlihatkan banyak wajah beku sekaligus",
  "Orbit di waktu beku = jeda dramatis tanpa jumpscare",
  "kertas melayang di depan lensa","gorden & jendela di belakang","bullet_time_orbit","cut keluar ke skala sekolah",
  ["SET_classroom_smp","CHR_students","PROP_classroom_props"],[],"jendela kelas",
  {"reveal_reason":"Membekukan kepanikan supaya penonton sempat melihat banyak reaksi sekaligus; beat khas channel (maks 1x)"}),
 ("S05","2 Fakta",4.2,"Kesurupan massal kayak gini sering kejadian di sekolah. Di berita, paling sering pas lagi belajar di kelas.","gedung sekolah dari atas",
  "Kamera naik menembus atap kelas (cutaway) ke maket sekolah utuh: banyak ruang kelas, lapangan upacara, tiang bendera",
  "wide","top-down aerial","crane up",
  "Dari atas supaya terlihat ini 'tempat sekolah', bukan satu kelas saja",
  "Naik = memperluas skala dari satu kejadian ke pola umum",
  "atap kelas dari dalam","kampus sekolah utuh; kelas tadi masih tampak lewat atap terbuka","multiscale_pullback","cut ke wajah bertanya",
  ["SET_classroom_smp","SET_school_campus_mini"],["k01","k02"],"atap kelas yang terbuka",
  {"reveal_reason":"Mengubah kejadian tunggal jadi pola: sekolah adalah lokasi tersering",
   "geometry_visibility_strategy":"Atap SET_classroom_smp disembunyikan khusus shot ini (collection per-shot); maket kampus memakai cutaway atap kelas yang sama",
   "scale_transition_strategy":"Matched scaled set: kelas skala 1:1 disilangkan ke kelas versi mini di SET_school_campus_mini pada frame atap"}),
 ("S06","3 Pertanyaan",2.6,"Kenapah bisa nular sakelas, secepet itu?","siswa laki-laki tenang di bangku belakang",
  "Satu siswa yang belum terdampak menatap kamera, bingung dan cemas: pertanyaan inti video",
  "close-up","front-on symmetry","locked",
  "Simetris frontal = menatap penonton, pertanyaan terasa ditujukan langsung",
  "Diam supaya wajah dan pertanyaan yang bicara",
  "wajah cemas","mata melirik ke samping (ke arah siswi)","none","cut ke kelas melambat",
  ["SET_classroom_smp","CHR_students"],[],"mata siswa",{}),
 ("S07","4 Hormat",3.6,"Soal goib, itu urusan kepercayaan masing-masing.","sinar jendela kelas",
  "Kelas melambat dan warna meredup; sinar matahari lewat jendela nako, debu melayang, siswa diam. Nada hormat, tanpa simbol agama",
  "medium wide","eye-level","slow dolly push",
  "Setinggi mata, tenang, memberi nada hormat",
  "Dorong pelan = jeda tenang sebelum masuk penjelasan",
  "kelas redup dengan debu di sinar jendela","siswi pertama di tengah frame, tenang","none","cut ke cahaya di dada",
  ["SET_classroom_smp","CHR_student_index","CHR_students"],[],"jendela kelas",{}),
 ("S08","4 Hormat",3.9,"Tapi ilmuwan nemu satu hal: rasa takut juga bisa nular.","cahaya hangat di dada siswi",
  "Satu cahaya kecil kuning-jingga (metafora 'rasa takut') menyala di dada siswi pertama, lalu berdenyut keluar",
  "close-up","high-angle three-quarter","crane down",
  "Sedikit dari atas supaya cahaya di dada & tangan di meja terbaca bersamaan",
  "Turun mendekat = penonton 'masuk' ke penjelasan sains",
  "bahu & meja siswi","cahaya berdenyut memenuhi tengah frame","none","cut ke denah",
  ["SET_classroom_smp","CHR_student_index","FX_fear_threads"],["k05"],"siswi pertama",{}),
 ("S08","5 Mekanisme",2.2,"Biasanya mulai dari satu murid dulu.","satu bangku menyala",
  "Denah kelas dari atas: semua bangku abu-abu, satu bangku menyala jingga (siswa pencetus)",
  "wide","top-down orthographic","locked",
  "Orthografis atas = peta yang mudah dibaca untuk pola penyebaran",
  "Diam supaya satu titik yang menyala langsung terbaca",
  "denah abu-abu","satu bangku jingga berdenyut","none","match ke benang cahaya",
  ["SET_classroom_smp","CHR_students","FX_fear_threads"],["k03"],"bangku menyala",{"lens_mm_or_ortho":"ortho"}),
 ("S09","5 Mekanisme",3.0,"Temen-temennya ngeliat, sama ngedenger jeritannya.","benang cahaya & riak suara",
  "Kamera menumpang benang cahaya dari wajah siswi ke mata teman, bersamaan riak suara melingkar masuk ke telinga",
  "medium","eye-level following signal","signal follow",
  "Setinggi wajah siswa agar jalur mata-ke-mata jelas",
  "Mengikuti sinyal = penonton melihat jalur penularan, bukan cuma hasilnya",
  "wajah siswi pertama","mata & telinga teman sebangku","signal_follow","masuk ke kepala teman",
  ["SET_classroom_smp","CHR_students","CHR_student_index","FX_fear_threads","FX_sound_ripples"],["k04"],"benang cahaya",
  {"reveal_reason":"Memperlihatkan dua jalur nyata penularan (lihat & dengar) yang tak kasatmata"}),
 ("S10","5 Mekanisme",3.2,"Otak urang téh otomatis niru ekspresi orang di sekitar, tanpa sadar.","otak teman sebangku",
  "X-ray kepala teman: otak menyala dengan warna yang sama; wajahnya pelan-pelan menyamai ekspresi siswi pertama",
  "close-up","eye-level three-quarter","xray orbit",
  "Tiga perempat agar wajah dan otak terlihat bersamaan",
  "Orbit pendek mengungkap lapisan kepala tanpa memotong",
  "wajah normal","otak menyala + ekspresi meniru","xray_orbit","cut ke dua wajah",
  ["CHR_students","ASSET_xray_head","FX_fear_threads"],["k05"],"wajah siswa",
  {"reveal_reason":"Menunjukkan peniruan terjadi otomatis di dalam, bukan disengaja",
   "geometry_visibility_strategy":"Material x-ray khusus shot (adaptasi ketindihan ASSET_xray + ASSET_neuro di file baru); kulit jadi transparan via driver per-shot, aset karakter asli tidak diubah"}),
 ("S11","5 Mekanisme",2.6,"Jadi rasa takutnya pindah, dari satu orang ke orang lain,","dua wajah berhadapan",
  "Dua wajah profil berhadapan; cahaya takut berpindah dari satu dada ke dada lain lewat garis pandang",
  "close-up","profile two-shot","locked",
  "Profil dua orang membuat garis pandang horizontal yang jelas",
  "Diam; yang bergerak hanya cahaya yang berpindah",
  "cahaya di dada kiri","cahaya di dada kanan, kiri meredup sedikit","none","naik ke seluruh kelas",
  ["CHR_students","CHR_student_index","FX_fear_threads"],["k04","k05"],"garis pandang",{}),
 ("S12","5 Mekanisme",2.6,"lewat mata sama ceuli.","jaring benang cahaya",
  "Dari atas miring: benang cahaya menjalar bangku ke bangku membentuk jaring di seluruh kelas",
  "wide","high-angle diagonal","crane up",
  "Diagonal tinggi berbeda dari denah S08, memberi kedalaman jaring",
  "Naik saat jaring meluas = skala penyebaran bertambah",
  "tiga bangku terhubung","hampir seluruh kelas terhubung jaring","none","cut ke penolong",
  ["SET_classroom_smp","CHR_students","FX_fear_threads","FX_sound_ripples"],["k04"],"bangku pencetus",{}),
 ("S13","5 Mekanisme",2.6,"Malah yang lagi nolongin juga kadang ikut kebawa.","tangan penolong",
  "Siswa yang berlutut menenangkan teman: cahaya merambat dari teman ke tangan dan matanya",
  "medium","over-the-shoulder from helper","slow dolly push",
  "Dari bahu penolong supaya penonton berada di posisinya",
  "Dorong pelan mengikuti cahaya merambat ke penolong",
  "punggung penolong & teman","wajah penolong mulai cemas","none","cut ke POV",
  ["SET_classroom_smp","CHR_students","FX_fear_threads"],["k06"],"tangan di bahu",{}),
 ("S14","5 Mekanisme",3.2,"Dan rasanya beneran: pusing, sesak, sampai pingsan. Bukan pura-pura.","lampu langit-langit",
  "POV siswa: pandangan bergoyang pelan, fokus kabur, lampu langit-langit miring, lalu duduk pelan di lantai dan ditopang teman",
  "medium","POV low","handheld sway",
  "POV agar penonton merasakan gejala nyata, bukan menonton dari luar",
  "Goyangan halus kamera fisik (bukan efek overlay) meniru pusing",
  "meja & papan tulis","langit-langit, wajah teman menopang","none","cut ke guru",
  ["SET_classroom_smp","CHR_students"],["k07"],"lampu langit-langit",{}),
 ("S15","6 Solusi",2.6,"Kata dokter, yang paling ngebantu: pisahin dulu,","guru membimbing keluar",
  "Guru membimbing siswa yang bergejala keluar kelas; benang cahaya menipis dan putus saat jarak bertambah",
  "wide","eye-level doorway","lateral truck",
  "Dari arah pintu memperlihatkan jarak yang bertambah",
  "Truck mengikuti siswa keluar = pemisahan terbaca sebagai gerakan",
  "kelas penuh benang","benang putus di ambang pintu","none","cut ke ruang tenang",
  ["SET_classroom_smp","CHR_teacher","CHR_students","FX_fear_threads"],["k08"],"pintu kelas",{}),
 ("S16","6 Solusi",2.6,"bawa ke tempat yang tenang, terus tenangin.","segelas air",
  "Ruang UKS terang: guru memberi air, tangan di bahu; cahaya jingga di dada memudar jadi biru tenang",
  "medium","eye-level two-shot","locked",
  "Setinggi mata, sejajar = suasana aman",
  "Diam; perubahan warna cahaya yang jadi cerita",
  "siswa tegang memegang gelas","siswa bernapas pelan, cahaya biru","none","cut ke ponsel",
  ["SET_uks_room","CHR_teacher","CHR_student_index","FX_fear_threads"],["k08"],"gelas air",{}),
 ("S17","7 Penutup",3.0,"Jadi kalau ada temen maneh kesurupan, jangan direkam, jangan ditonton.","ponsel yang merekam",
  "Tangan siswa menurunkan ponsel yang sedang merekam (UI kamera diegetik); fokus pindah ke kelas yang mulai tenang",
  "close-up","low-angle over phone","rack focus",
  "Rendah di balik ponsel = sudut 'penonton' yang kita minta berhenti",
  "Rack focus dari layar ke manusia = pesan berpindah dari rekaman ke teman",
  "layar ponsel merekam","ponsel turun, kelas tajam","none","match ke tangan di meja (loop)",
  ["SET_classroom_smp","PROP_phone_generic","CHR_students"],["k09"],"layar ponsel",{}),
 ("S18","7 Penutup",3.2,"Tenangin, terus panggil guru.","tangan di meja",
  "Loop ke S01: kelas terang & tenang, guru datang, teman menepuk tangan siswi pencetus; kamera mendorong masuk ke ECU tangan santai di tepi meja (= frame 1 S01)",
  "extreme close-up","low-angle desk level","slow dolly push",
  "Frame akhir = komposisi frame 1 S01 (loop)",
  "Dorong masuk dari kelas tenang ke tangan di meja = payoff + loop mulus ke S01",
  "kelas terang & tenang, teman menepuk tangan","ECU tangan santai di tepi meja = frame 1 S01","none","loop ke S01 / teks Part 2",
  ["SET_classroom_smp","CHR_student_index","CHR_students","CHR_teacher"],["k08"],"tepi meja",{}),
]

shots = []
f = 1
for idx, (_sid, seg, dur, narr, focal, info, size, angle, move, ar, mr, ms, me, tech, trans, assets, claims, anchor, extra) in enumerate(S, 1):
    sid = f"S{idx:02d}"
    n = round(dur * FPS)
    shot = {
        "id": sid, "segment": seg, "start_frame": f, "end_frame": f + n - 1, "duration_s": dur,
        "narration": narr, "focal_target": focal, "new_information": info,
        "shot_size": size, "angle_family": angle, "camera_move": move,
        "camera_angle_reason": ar, "camera_movement_reason": mr,
        "movement_start": ms, "movement_end": me, "reveal_technique": tech,
        "transition_intent": trans, "assets": assets, "claims": claims,
        "orientation_anchor": anchor, "camera": f"CAM_{sid}", "lens_mm_or_ortho": None,
        "fact_status": "lihat research/claims.json" if claims else "tanpa klaim faktual",
        "technical_qa": QA, "timing_status": "ESTIMASI (VO belum direkam)",
    }
    shot.update(extra)
    shots.append(shot)
    f += n

# Kunci ke VO asli bila alignment sudah ada (postproduction/vo_alignment/shot_timing.json dari align_vo.py)
TIMING = ROOT / "postproduction" / "vo_alignment" / "shot_timing.json"
locked = TIMING.exists()
if locked:
    tm = {x["id"]: x for x in json.loads(TIMING.read_text(encoding="utf-8"))["shots"]}
    assert set(tm) == {s["id"] for s in shots}, "SHOT_TEXT di align_vo.py tidak cocok dengan daftar shot"
    for s in shots:
        x = tm[s["id"]]
        s.update(narration=x["text"], vo_text_spoken_here=x["text"], start_frame=x["start_frame"], end_frame=x["end_frame"],
                 duration_s=x["duration_s"], vo_speech_s=[x["speech_start"], x["speech_end"]], vo_cut_s=[x["cut_in"], x["cut_out"]],
                 timing_status="vo_aligned (faster-whisper words tanpa prompt + naskah verbatim; listen-check pending)")
    f = shots[-1]["end_frame"] + 1

plan = {"fps": FPS, "total_frames": f - 1, "duration_s": round((f - 1) / FPS, 2),
        "status": ("Fase 1 terkunci ke VO asli; Fase 2-4 aset/mekanisme/FX selesai 28 Nov; berikutnya Fase 7 scene per shot; listen-check pending" if locked
                   else "Fase 1 DRAF: naskah belum direkam, timing estimasi"), "shots": shots,
        "voiceover": {"file": "voice over.mp3", "script": "script_vo.md", "recorded": locked}}
(ROOT / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

rows = "\n".join(
    f"| {s['id']} | {s['segment']} | {s['duration_s']} | {s['narration']} | {s['shot_size']} / {s['angle_family']} / {s['camera_move']} | {s['new_information']} | {s['reveal_technique']} | {', '.join(s['claims']) or '-'} |"
    for s in shots)
(ROOT / "storyboard.md").write_text(f"""# Storyboard: Kenapa kesurupan bisa NULAR satu kelas? (9:16, 30 fps, {plan['duration_s']} dtk, {len(shots)} shot)

Status gate: **Fase 0 riset lolos** (`research/claims.json`, 10 klaim, full text dibuka 28 Nov 2026). **Fase 1 Story TERKUNCI ke `voice over.mp3`** (69,96 dtk; Whisper tanpa prompt + naskah verbatim; INNAMMAA dikoreksi manual dari energi audio). Menunggu listen-check (`postproduction/vo_alignment/LISTEN_CHECK.md`), lalu Fase 2 aset.

Dibuat oleh `scripts/build_shot_plan.py` (edit di sana, lalu jalankan ulang).

Re-hook (detik VO asli): tangan & pensil jatuh S01 (0), domino S03 (5), beat beku S04 (10), skala sekolah S05 (12), pertanyaan + ad-lib S06 (19), cahaya takut S08 (27), bangku menyala S09 (32), x-ray kepala S11 (37), penolong ikut kebawa S14 (47), POV pusing S15 (49), ponsel merekam S18 (61). Ending loop: S19 meniru komposisi S01 versi tenang.

Urutan script: `align_vo.py` → `build_shot_plan.py` → `apply_vo_timing.py` (SRT).

| Shot | Bagian | Dtk | VO | Ukuran / Sudut / Gerak | Info baru | Teknik | Klaim |
|---|---|---|---|---|---|---|---|
{rows}

## Aset (status 28 Nov 2026; detail di `asset_manifest.json`, preview di `previews/assets/`)

| Aset | Status |
|---|---|
| SET_classroom_smp | **SELESAI (Fase 2)**: kelas 7,5x9 m, 40 kursi + anchor `SEAT_r*_c*_*`, atap bisa disembunyikan (S05), kontrol `CTRL_Class` (daylight, dim, neon_flicker, curtain_wind, fan_speed) |
| SET_school_campus_mini | **SELESAI (Fase 2)**: kampus skala 1:1 dengan kelas utama sebagai instance di origin, jadi crane-up S05 kontinu tanpa trik ganti skala |
| SET_uks_room | **SELESAI (Fase 2)**: ruang UKS terang, anchor ranjang & guru |
| CHR_students | **SELESAI (Fase 2)**: 9 siswa SMP (STU00 = siswi pencetus, jepit kuning; 3 siswi berkerudung), dari `ketindihan/assets/CHR_kid.blend` (sumber tidak diubah) |
| CHR_student_index | = `CHR_STU00` di `CHR_students.blend` |
| CHR_teacher | **SELESAI (Fase 2)**: dari `ketindihan/assets/CHR_parent.blend`, khaki + kerudung biru tua |
| PROP_classroom_props | **SELESAI (Fase 2)**: bangku, kursi, pensil, buku, tas, kertas, gelas air |
| PROP_phone_generic | **SELESAI (Fase 2)**: ponsel tanpa merek, titik REC diegetik berkedip |
| ASSET_xray_head | **SELESAI (Fase 3)**: otak dari ASSET_neuro + kulit MAT_KidXray, glow jingga->biru + denyut; helper `ks_xray.py` |
| FX_fear_threads | **SELESAI (Fase 4)**: cahaya di dada (instance, level per siswa) + benang mata-ke-mata (progress, calm, flow, snap); helper `ks_fx.py` |
| FX_sound_ripples | **SELESAI (Fase 4)**: 5 cincin riak mulut → telinga (active, speed, calm) |

## Catatan produksi (sensitif)
- Seram hanya lewat suasana: kelas siang yang mendadak sunyi, gorden bergerak, lampu neon berkedip pelan. **Tanpa** mata putih, wajah setan, makhluk, gore, atau jumpscare.
- Siswa yang bergejala digambarkan dengan empati (menangis, menutup wajah, lemas). Tidak lucu, tidak dieksploitasi.
- Tidak ada adegan ruqyah, ustaz, dukun, atau ritual. Video tidak menyangkal kepercayaan (VO baris 6).
- "Cahaya takut" dan benang cahaya adalah **metafora visual** (k05 conceptual), bukan sesuatu yang benar-benar terlihat. Dibuat sebagai objek 3D di scene, bukan overlay 2D.
- Goyangan & blur POV di S14 dibuat dengan kamera fisik + depth of field Eevee, bukan efek editorial.
""", encoding="utf-8")
print(f"{len(shots)} shots, {plan['total_frames']} frames, {plan['duration_s']} s")
