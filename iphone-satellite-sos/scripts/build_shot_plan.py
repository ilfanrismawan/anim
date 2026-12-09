#!/usr/bin/env python3
"""Generate shot_plan.json + script/voiceover_id.md for Satelit SOS (provisional timing, before VO)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
FPS = 60
E = "BLENDER_EEVEE"

# (id, beat, sec, narration, subject, new_info, size, angle, move, focal, start, end,
#  technique, reveal_reason, visibility, scale, anchor, transition, assets, claims, vis, sfx)
S = [
 ("SHOT_01","hook",2.5,"Bayangkan kamu tersesat di gunung.",
  "Pendaki kecil di punggung gunung berkabut saat sore","Konteks: tempat terpencil, jauh dari kota",
  "wide","wide-established","dolly-in","HIKER_Root","Pendaki kecil di sepertiga bawah, kamera jauh di lembah","Kamera melayang maju dan naik 1,5 m; pendaki menoleh kiri-kanan",
  "none","","","","Garis punggung gunung","Potong ke bahu pendaki",["mountain_set","hiker","sky_dome"],[],"illustrative","angin gunung"),
 ("SHOT_02","problem",3.5,"Kamu mau minta tolong, tapi tidak ada sinyal sama sekali.",
  "Layar iPhone di tangan: indikator tanpa sinyal","Masalah: tidak ada sinyal seluler maupun Wi-Fi",
  "medium-close","over-the-shoulder","dolly-in","PHONE_Screen","Bahu dan layar setengah bingkai","Layar memenuhi 60% bingkai",
  "none","","","","Tangan kiri memegang iPhone","Potong ke makro tepi iPhone",["hiker","hand_rig","iphone_14","ui_no_signal"],["sos-01"],"illustrative","nada error pelan"),
 ("SHOT_03","surprise",3.5,"Ternyata, iPhone 14 dan yang lebih baru masih bisa mengirim pesan.",
  "Profil iPhone di tangan, cahaya sore menyapu badan","Fitur ini hanya di iPhone 14 ke atas",
  "close-up","profile-macro","lateral-truck","PHONE_Body","Tepi kamera belakang masuk kiri","Seluruh profil iPhone dan jempol",
  "none","","","","Siluet iPhone","Potong ke sudut rendah ke langit",["iphone_14","hand_rig"],["sos-01"],"illustrative","whoosh kecil"),
 ("SHOT_04","reveal",3.5,"Bukan ke menara HP. Tapi langsung ke satelit di luar angkasa!",
  "Sudut rendah dari iPhone menengadah ke langit kosong tanpa menara","iPhone terhubung langsung ke satelit, bukan ke menara",
  "wide","low-angle-hero","tilt-up","SKY_Zenith","iPhone di bawah bingkai, cakrawala gunung","Langit senja, satu titik terang bergerak",
  "none","","","","Cakrawala gunung tetap terlihat di bawah","Match cut titik terang → satelit di orbit",["iphone_14","mountain_set","sky_dome","satellite_point"],["sos-02"],"conceptual","nada naik"),
 ("SHOT_05","scale",3.0,"Satelit itu sangat jauh di atas Bumi.",
  "Tarik mundur dari gunung sampai Bumi melengkung dan satelit di depan","Skala: satelit sangat jauh dari pendaki",
  "extreme-wide","orbital-wide","dolly-out","EARTH_Limb","Gunung memenuhi bingkai dari atas","Lengkung Bumi bawah, satelit di sepertiga atas",
  "multiscale_pullback","Menunjukkan jarak pendaki-satelit yang tidak bisa dilihat dari tanah",
  "Set gunung disembunyikan saat masuk set orbit","Dua set berskala berbeda: set gunung → set Bumi; potong di awan dengan pose kamera dicocokkan",
  "Titik lokasi pendaki di permukaan Bumi","Potong ke satelit melintas",["mountain_set","earth_set","satellite_generic"],["sos-03"],"illustrative","dengung ruang angkasa"),
 ("SHOT_06","motion",2.5,"Dan ia bergerak sangat cepat.",
  "Satelit melintas cepat di depan Bumi, kamera diam","Satelit adalah target yang bergerak",
  "medium","front-on-symmetry","locked","SAT_Body","Satelit masuk dari kanan","Satelit keluar kiri, garis gerak tersisa",
  "none","","","","Bumi di bawah bingkai","Potong kembali ke layar iPhone",["earth_set","satellite_generic"],["sos-03"],"illustrative","whoosh cepat"),
 ("SHOT_07","guidance",4.0,"Jadi iPhone menunjukkan arah. Geser ke kiri sedikit... ya, di situ!",
  "POV layar: panah arah, tangan berputar ke kiri, indikator tersambung","Layar menuntun arah ke satelit",
  "close-up","pov","follow-target","UI_Arrow","Panah menunjuk kiri","Tanda tersambung menyala",
  "none","","","","Cakrawala bergeser di belakang layar","Potong ke samping tubuh pendaki",["iphone_14","hand_rig","ui_pointing","mountain_set"],["sos-04"],"illustrative","tik UI + ding sukses"),
 ("SHOT_08","how-to-hold",3.5,"Pegang saja seperti biasa. Tidak perlu diangkat tinggi.",
  "Profil seluruh tubuh pendaki memegang iPhone di depan dada","Tidak perlu mengangkat lengan, tapi jangan di saku",
  "medium","side-on","locked","HIKER_Torso","Pendaki utuh, iPhone di depan dada","Lengan pendaki tetap rileks",
  "none","","","","Gunung di latar belakang","Potong ke atas kepala",["hiker","iphone_14","mountain_set"],["sos-05"],"illustrative","langkah di kerikil"),
 ("SHOT_09","open-sky",3.0,"Tapi kamu harus di tempat terbuka, langit terlihat jelas.",
  "Kamera dari atas turun ke tanah lapang, langit terbuka","Syarat: di luar dan langit serta cakrawala terlihat",
  "wide","high-angle","crane-down","CLEARING_Center","Pandangan burung, pendaki kecil di tanah lapang","Pendaki setengah bingkai, langit luas",
  "none","","","","Tanah lapang melingkar","Potong ke potongan samping bukit",["mountain_set","hiker","sky_dome"],["sos-05"],"illustrative","angin terbuka"),
 ("SHOT_10","blockers",3.5,"Pohon lebat, bukit, dan gedung tinggi bisa menghalangi.",
  "Potongan samping: garis sinyal dari iPhone ke langit terhalang pohon dan bukit","Penghalang memperlambat atau memblokir koneksi",
  "wide","side-on-cross-section","lateral-truck","SIGNAL_Path","Garis lancar di langit terbuka","Garis putus di balik pohon, lalu di balik bukit",
  "signal_follow","Sinyal radio tak terlihat; jalur skematik menunjukkan kenapa penghalang mengganggu",
  "Set potongan bergaya terpisah, hanya siluet","",
  "iPhone tetap di tengah bawah","Potong ke pipa sempit di depan satelit",["blocker_set","signal_tracer","iphone_14"],["sos-06"],"illustrative","bunyi sinyal putus"),
 ("SHOT_11","bandwidth",3.0,"Jalan ke satelit itu sempit. Hanya pesan kecil yang muat.",
  "Metafora: jalur sinyal sempit, kotak pesan besar tidak muat","Bandwidth satelit rendah",
  "medium","front-on-symmetry","dolly-in","PIPE_Mouth","Jalur sempit di tengah, kotak besar di depan","Kotak tersangkut di mulut jalur",
  "none","","","","Satelit kecil terlihat di ujung jalur","Potong ke layar dari atas",["signal_tracer","message_block","satellite_generic"],["sos-03"],"illustrative","bunyi kotak terbentur"),
 ("SHOT_12","questionnaire",4.0,"Jadi iPhone memberi pertanyaan singkat. Kamu cukup mengetuk jawabannya.",
  "Top-down layar: tombol jawaban diketuk jempol","Kuesioner diisi dengan ketukan",
  "close-up","top-down-ortho","locked","UI_Questions","Pertanyaan pertama di layar","Dua jawaban terpilih",
  "none","","","","Bingkai iPhone penuh","Potong ke pesan isometrik",["iphone_14","hand_rig","ui_questions"],["sos-07"],"illustrative","tap tap"),
 ("SHOT_13","compression",4.0,"Lalu pesanmu diperkecil. Rata-rata jadi tiga kali lebih kecil.",
  "Isometrik: tiga balok pesan dipadatkan jadi satu balok kecil","Pesan dikompresi rata-rata 3x",
  "medium","isometric","pedestal-up","MSG_Block","Tiga balok sejajar","Satu balok kecil terangkat",
  "perspective_morph","Mengubah pesan menjadi benda yang bisa terlihat mengecil",
  "Balok pesan adalah objek konseptual terpisah dari iPhone","",
  "Lantai grid samar sebagai acuan ukuran","Balok kecil masuk jalur sempit dan muat",["message_block"],["sos-08"],"illustrative","bunyi diperas"),
 ("SHOT_14","payload",4.0,"Pesan itu juga membawa lokasimu, ketinggian, dan sisa baterai.",
  "Balok pesan terbang dari iPhone ke langit; tiga ikon menempel","Isi pesan: lokasi, ketinggian, baterai",
  "medium","rear-three-quarter","follow-target","MSG_Block","Balok keluar dari iPhone","Balok naik menjauh ke langit",
  "signal_follow","Mengikuti satu pesan dari tangan ke langit",
  "Balok dan ikon objek konseptual; tidak menembus iPhone","",
  "Gunung dan pendaki di bawah","Match cut balok → satelit menerima",["message_block","icon_set","iphone_14","mountain_set"],["sos-09"],"illustrative","whoosh naik"),
 ("SHOT_15","relay",4.0,"Lewat satelit, pesanmu sampai ke petugas yang bisa memanggil bantuan.",
  "Satelit menerima balok lalu memantulkannya ke ruang petugas dengan headset","Pesan diteruskan ke petugas/pusat relay",
  "wide","diagonal-reveal","small-orbit","SAT_Body","Satelit dengan balok masuk","Balok turun, potong ke ruang petugas",
  "portal_matchcut","Menghubungkan satelit dan petugas di Bumi lewat bentuk balok yang sama",
  "Shot satelit dan ruang petugas dirender terpisah; potongan dibuat di CapCut","",
  "Bentuk balok pesan sama di kedua bagian","Potong ke pendaki menunggu",["satellite_generic","earth_set","message_block","relay_room"],["sos-10"],"illustrative","bip pesan masuk"),
 ("SHOT_16","waiting",3.5,"Ini butuh waktu. Bisa setengah menit, bisa juga beberapa menit.",
  "Pendaki duduk menunggu; bayangan batu bergeser","Kirim pesan butuh 30 detik sampai beberapa menit",
  "medium","eye-level-three-quarter","locked","HIKER_Face","Pendaki duduk memegang iPhone","Bayangan bergeser, layar menunjukkan terkirim",
  "none","","","","Batu besar di sebelah pendaki","Potong ke Bumi dari orbit",["hiker","iphone_14","mountain_set","ui_sent"],["sos-11"],"illustrative","jam berdetak pelan"),
 ("SHOT_17","limit",3.0,"Sayangnya, fitur ini belum ada di Indonesia.",
  "Bumi dari orbit, kepulauan Indonesia di tengah, satelit lewat tanpa berhenti","Batas: belum tersedia di Indonesia",
  "extreme-wide","orbital-wide","slow-pan","EARTH_Indonesia","Kepulauan Indonesia masuk bingkai","Satelit lewat dan menghilang",
  "none","","","","Bentuk kepulauan Indonesia","Potong ke pendaki menatap langit",["earth_set","satellite_generic"],["sos-12"],"illustrative","nada turun"),
 ("SHOT_18","ending",3.5,"Tapi di negara yang sudah bisa, satelit sejauh itu bisa jadi penolongmu.",
  "Dari layar 'terkirim' kamera mundur ke pendaki dan langit malam dengan satu titik satelit","Penutup: kembali ke pengalaman manusia",
  "wide","reverse-dolly-reveal","dolly-out","HIKER_Root","Layar terkirim penuh bingkai","Pendaki kecil di bawah langit berbintang",
  "none","","","","Pendaki dan punggung gunung dari SHOT_01","Akhir",["hiker","iphone_14","mountain_set","sky_dome","satellite_point"],["sos-10"],"illustrative","musik naik lalu hening"),
]

shots, frame = [], 1
for (sid,beat,sec,narr,subj,info,size,angle,move,focal,ms,me,tech,rr,vis,scale,anchor,trans,assets,claims,vtype,sfx) in S:
    n = round(sec*FPS); a, b = frame, frame+n-1; frame = b+1
    shots.append({
        "id":sid,"beat":beat,"start_frame":a,"end_frame":b,"duration_seconds":round(n/FPS,3),
        "purpose":info,"new_information":info,"narration":narr,"subject":subj,"assets":assets,
        "shot_size":size,"angle_family":angle,"camera_move":move,
        "camera_angle_reason":f"Sudut {angle} dipilih untuk: {info.lower()}",
        "camera_movement_reason":"Kamera diam supaya gerak subjek terbaca" if move=="locked" else f"Gerak {move} membawa mata ke {focal}",
        "focal_target":focal,"movement_start":ms,"movement_end":me,"camera_rig":f"CAM_{sid}",
        "lens_mm_or_ortho":"ortho" if angle=="top-down-ortho" else "tentukan saat blocking",
        "reveal_technique":tech,"reveal_reason":rr,"geometry_visibility_strategy":vis,"scale_transition_strategy":scale,
        "orientation_anchor":anchor,"transition_intent":trans,"claim_ids":claims,"visualization_type":vtype,
        "scientific_disclaimer":"Visual bergaya; jarak, ukuran dan bentuk satelit tidak sesuai skala." if tech!="none" or "satellite_generic" in assets else "",
        "scene_sfx_capcut":sfx,"fact_status":"verified/qualified via claims.json" if claims else "no factual claim",
        "render_engine":E,"overlays_in_blender":"none",
        "qa":"Subjek terbaca di 9:16; tidak ada teks/label yang dibakar; UI layar diegetik saja"})

plan = {"fps":FPS,"total_frames":frame-1,"resolution":[1080,1920],"timing_status":"provisional — re-time after VO is recorded","shots":shots}
(ROOT/"shot_plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=1),encoding="utf-8")

words = sum(len(s[3].split()) for s in S)
lines = ["# Naskah VO — Bagaimana iPhone kirim pesan ke satelit tanpa sinyal?","",
 f"Draf v1, {words} kata, ±{(frame-1)/FPS:.1f} detik (perkiraan, belum ada VO). Bahasa setara anak 7 tahun. Tanpa CTA.","",
 "| Shot | Detik (perkiraan) | Narasi | Klaim |","|---|---|---|---|"]
for s in shots:
    lines.append(f"| {s['id']} | {(s['start_frame']-1)/FPS:.1f}–{s['end_frame']/FPS:.1f} | {s['narration']} | {', '.join(s['claim_ids']) or '-'} |")
lines += ["","## Glosarium tim produksi (tidak diucapkan, tidak ditampilkan di Blender)",
 "- 'jalan ke satelit sempit' = bandwidth rendah (metafora)",
 "- 'pesan diperkecil' = kompresi teks, rata-rata 3x (Apple Newsroom 2022)",
 "- 'petugas' = dispatcher yang menerima teks atau pusat relay dengan spesialis terlatih Apple",
 "- 'sangat jauh' = Apple: ratusan mil dari Bumi; angka tidak diucapkan",
 "","## Wajib dicek sebelum upload",
 "- Daftar negara di support.apple.com/101573: apakah Indonesia masih belum ada? Kalau sudah ada, SHOT_17 dan SHOT_18 harus ditulis ulang."]
(ROOT/"script").mkdir(exist_ok=True)
(ROOT/"script"/"voiceover_id.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(f"{len(shots)} shots, {frame-1} frames, {words} words")
