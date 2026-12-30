"""Sumber tunggal naskah final + waktu VO + daftar shot -> scripts/timing.json, shot_plan.json, storyboard.md, script_vo.md (tabel). python scripts/buat_storyboard.py"""
import json, re, sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]; sys.stdout.reconfigure(encoding="utf8")
TOTAL = 4121                                   # vo.mp3 = 68,676 dtk
# mulai, selesai (Whisper + deteksi jeda), VO, subtitle Indonesia
BARIS = [(0, 4.92, "Jangan pernah scroll TikTok pake bo'ol, kalau teu mau kesurupan siluman mie ayam.", "Jangan pernah scroll TikTok pakai pantat, kalau nggak mau kesurupan siluman mie ayam."),
 (5.46, 7.12, "Ini yang dialami Deyan Bonteng.", "Ini yang dialami Deyan Bonteng."),
 (7.68, 11.44, "Deyan Bonteng nekat, soalnyah jempolnyah lagi liburan ke Garut.", "Deyan Bonteng nekat, soalnya jempolnya lagi liburan ke Garut."),
 (11.92, 15.32, "Baru tilu kali geser, aya ceker keluar dari HP.", "Baru tiga kali geser, ada ceker keluar dari HP."),
 (15.82, 19.27, "Silumannyah masuk lewat ceuli, sendalnyah dilepas heula.", "Silumannya masuk lewat telinga, sandalnya dilepas dulu."),
 (19.72, 21.42, "as-salāmu ʿalaykum.", "اَلسَّلَامُ عَلَيْكُمْ"),
 (21.88, 25.71, "Tiap ngabangus, yang keluar mie. Keringetnyah jadi kuah.", "Tiap ngomong, yang keluar mie. Keringatnya jadi kuah."),
 (26.15, 31.02, "Babatemen KKN-nyah panik, terus... mesen satu, nggak pake sawi.", "Teman-teman KKN-nya panik, terus... pesan satu, nggak pakai sawi."),
 (31.55, 36.94, "Peutingnyah, lampu posko pareum. Deyan Bonteng ngalayang, matanyah beureum.", "Malamnya, lampu posko mati. Deyan Bonteng melayang, matanya merah."),
 (37.34, 39.08, "INNAMAA SYUDUDUU!!", "INNAMAA SYUDUDUU!!"),
 (39.45, 41.74, "Sambelnyah... dicampur atau dipisah?", "Sambalnya... dicampur atau dipisah?"),
 (42.24, 46.32, "Warga nyoba ngusir pake uyah, tapi kuahnyah malah makin ngeunah.", "Warga nyoba ngusir pakai garam, tapi kuahnya malah makin enak."),
 (46.68, 49.58, "Jadi Pak Wowo nanya, \"Maneh téh hayang naon?\"", "Jadi Pak Wowo nanya, \"Kamu itu maunya apa?\""),
 (49.95, 57.93, "Silumannyah ngaluarin struk. Ternyatah, pas scroll tadi, bo'ol Deyan mencet checkout: opat puluh mangkok, bayar di tempat.", "Silumannya ngeluarin struk. Ternyata, pas scroll tadi, pantat Deyan mencet checkout: empat puluh mangkok, bayar di tempat."),
 (58.26, 62.31, "Masalahnyah, nagih Deyan Bonteng mah leuwih hese dari ngusir siluman.", "Masalahnya, nagih Deyan Bonteng itu lebih susah dari ngusir siluman."),
 (62.72, 64.9, "Kata Deyan, \"Pake duit maneh heula.\"", "Kata Deyan, \"Pakai uang kamu dulu.\""),
 (65.34, 68.55, "Keisukannyah, silumannyah yang kesurupan Deyan Bonteng.", "Besoknya, silumannya yang kesurupan Deyan Bonteng.")]
# id | mulai dtk | potongan VO | kejadian | ukuran | keluarga sudut | sudut | lensa | gerak | fokus | posisi layar | aturan komposisi | foreground | cahaya | sfx
T = """S01|0|Jangan pernah scroll TikTok pake bo'ol,|Frame 1: Deyan SUDAH setengah jongkok membelakangi HP raksasa dan menggeser video pakai pantat. Helai mie dari layar sudah menyentuh bahunya; dia belum sadar.|MLS|eye-3/4|3/4 kanan, setinggi dada|35|dolly-in|wajah Deyan|.36,.66|sepertiga: wajah kiri, layar HP kanan|tepi teras|sore hangat + cahaya layar|swipe_layar
S02|2.30|kalau teu mau kesurupan siluman mie ayam.|Gerakannya berhenti. Helai mie menepuk pundaknya dua kali; senyumnya hilang dan matanya melirik ke belakang.|CU|eye-3/4|setinggi mata|85|statis|mata Deyan|.36,.66|sepertiga; ruang di kanan diisi layar dan mie|helai mie|rim hijau dari layar|mie_basah
S03|5.25|Ini yang dialami Deyan Bonteng.|Perkenalan di samping papan POSKO KKN: Deyan memamerkan dompetnya yang dirantai dan digembok.|MS|low|sedikit dari bawah|50|dolly-in|wajah Deyan|.62,.68|dua elemen: papan kiri, tokoh kanan|papan posko|siang hangat|rantai_gembok
S04|7.45|Deyan Bonteng nekat, soalnyah jempolnyah|Di depan HP raksasa dia meregangkan leher, lalu mengangkat dua kepalan. Jempolnya tidak ada; di tempatnya tergantung papan kecil LIBUR.|MCU|frontal|setinggi dada|50|dolly-in|wajah Deyan|.50,.70|center_symmetry: komedi deadpan|dua kepalan|sore hangat|klik_pulpen
S05|10.25|lagi liburan ke Garut.|Dua jempol berkacamata hitam berendam di kolam air panas, koper di pinggir, gunung dan papan GARUT di belakang.|MS|high|sedikit dari atas|35|truck kiri|dua jempol|.46,.58|segitiga: jempol, papan, gunung|batu kolam|pagi pegunungan cerah|tetes_kuah
S06|11.65|Baru tilu kali geser,|Tiga geseran cepat. Di geseran ketiga kartu keranjang muncul sekejap (petunjuk untuk ditonton ulang), lalu layar menjadi hijau.|FS|low|samping dari bawah|24|statis|Deyan dan layar|.36,.60|diagonal badan ke layar|lantai teras|sore, lalu hijau|swipe_layar x3
S07|13.50|aya ceker keluar dari HP.|Dua tangan mie bercakar menembus layar di samping kepala Deyan, disusul wajah siluman.|MCU|low|dari bawah, 3/4 kanan|35|dolly-in|cakar|.62,.62|Deyan kiri, ancaman kanan|kepala Deyan|hijau mengalahkan sore|dengung, jantung
S08|15.55|Silumannyah masuk lewat ceuli, sendalnyah dilepas heula.|Siluman mini berjalan di bahu Deyan menuju telinga, berhenti, keluar dari sandalnya, lalu sandal itu dirapikan.|ECU|side|samping, setinggi telinga|85|statis|siluman mini|.55,.60|telinga kiri atas, sandal di bawah tengah|lengan jaket|hijau tipis|mie_basah, sandal_ditaruh
S09|19.45|as-salāmu ʿalaykum.|Siluman mini mengangguk memberi salam di depan lubang telinga, lalu tersedot masuk. Sandalnya tertinggal.|CU|frontal|setinggi mata|65|statis|wajah Deyan|.40,.66|sepertiga; siluman di kanan|bahu jaket|sore + hijau tipis|seruput_mie
S10|21.60|Tiap ngabangus, yang keluar mie.|Deyan membuka mulut untuk bicara, yang keluar mie panjang. Matanya melotot melihat ke bawah.|CU|low|sedikit dari bawah|50|dolly-in|mata Deyan|.42,.68|garis mie menuntun ke bawah|mie|sore hangat|mie_basah
S11|24.10|Keringetnyah jadi kuah.|Kuah menetes di pipinya. Sebuah mangkok disodorkan dari samping untuk menampungnya.|CU|side|3/4 kiri|85|statis|pipi Deyan|.58,.68|diagonal wajah ke mangkok|mangkok|hangat, uap|tetes_kuah
S12|25.92|Babatemen KKN-nyah panik, terus...|Tiga teman lari mengitari Deyan, lalu berhenti serentak dan menatapnya.|FS|high|sedikit dari atas|24|statis|Deyan|.50,.60|center_symmetry: lingkaran panik|teman yang lewat|siang|langkah_ribut lalu hening
S13|29.05|mesen satu, nggak pake sawi.|Teman berambut mangkok mengangkat telunjuk dan menyodorkan mangkok. Sawi di mangkoknya terlempar.|MCU|eye-3/4|setinggi mata|50|statis|wajah teman|.38,.68|sepertiga; mangkok kanan bawah|mangkok|siang|mangkok_denting
S14|31.25|Peutingnyah, lampu posko pareum.|Malam. Deyan berdiri menunduk di bawah lampu teras. Lampu berkedip lalu padam.|MLS|low|dari bawah|24|statis|lampu dan Deyan|.50,.60|center_symmetry: ancang-ancang horor|tiang teras|lampu kuning lalu gelap biru|saklar, dengung mati
S15|33.90|Deyan Bonteng ngalayang, matanyah beureum.|Deyan naik dari lantai, rambutnya memanjang jadi mie, lalu dua matanya menyala merah.|MS|low|dari bawah|35|dolly-in|mata Deyan|.50,.66|center_symmetry: konfrontasi|lantai gelap|rim hijau, mata merah|angin, napas_hantu
S16|37.15|INNAMAA SYUDUDUU!!|Tiga teman menjerit serentak sambil memeluk mangkok.|MCU|high|sedikit dari atas|35|handheld|tiga wajah|.50,.66|segitiga wajah|mangkok|merah dari depan|tanpa musik
S17|39.25|Sambelnyah... dicampur atau dipisah?|Deyan yang melayang mengangkat botol sambal, lalu buku pesanan. Sikapnya seperti pelayan warung.|MCU|low|dari bawah|35|statis|mata merah|.50,.70|center_symmetry: botol kiri, buku kanan|botol sambal|hijau dari bawah|napas_hantu, klik_pulpen
S18|42.00|Warga nyoba ngusir pake uyah,|Teman berkerudung menaburkan garam ke arah Deyan yang melayang.|MS|ots|dari belakang bahu|50|statis|Deyan|.62,.68|OTS: bahu kiri, Deyan kanan|bahu teman|rim putih pada garam|garam_jatuh
S19|44.02|tapi kuahnyah malah makin ngeunah.|Dia menyeruput kuahnya, diam, lalu mengangguk senang. Deyan melayang bengong di belakang.|CU|eye-3/4|setinggi mata|85|statis|wajah teman|.40,.66|sepertiga; Deyan blur kanan|mangkok|hangat|seruput_mie
S20|46.50|Jadi Pak Wowo nanya, "Maneh téh hayang naon?"|Pak Wowo berhadapan dengan Deyan yang melayang, asap keluar dari kupingnya.|MS|side|samping|35|dolly-in|Pak Wowo|.30,.62|dua tokoh di dua sepertiga|tiang teras|hangat kiri, hijau kanan|ketel
S21|49.75|Silumannyah ngaluarin struk.|Tangan bercakar keluar dari kerah Deyan membawa struk yang memanjang sampai lantai.|MS|low|setinggi dada|50|tilt turun|cakar dan struk|.56,.66|struk jadi garis penuntun|struk|hijau redup|printer_struk
S22|51.75|Ternyatah, pas scroll tadi, bo'ol Deyan mencet checkout:|Kilas balik: tiap Deyan bergeser, angka di kartu keranjang naik 1, 10, 20, 40.|MS|frontal|setinggi layar|50|dolly-in|kartu keranjang|.58,.62|layar harus terbaca; Deyan kiri|Deyan|sore pudar|tombol_checkout x4
S23|55.60|opat puluh mangkok, bayar di tempat.|Empat puluh mangkok bermunculan di halaman. Siluman bertas pinggang menengadahkan tangan di samping Deyan.|WS|high|dari atas|24|pull-back|siluman dan Deyan|.50,.70|leading lines dari baris mangkok|mangkok|lampu menyala lagi|mangkok_berantai
S24|58.00|Masalahnyah, nagih Deyan Bonteng mah leuwih hese dari ngusir siluman.|Siluman menagih. Deyan langsung telentang, irisan bonteng turun menutup mata, lalu mengintip.|MLS|high|dari atas|35|dolly-in|wajah Deyan|.40,.52|diagonal badan rebah, siluman kanan atas|siluman di belakang|hangat|ngorok
S25|62.50|Kata Deyan, "Pake duit maneh heula."|Deyan merangkul siluman. Mata merah siluman padam dan mie di kepalanya layu.|MCU|frontal|setinggi mata|50|dolly-in|Deyan dan siluman|.33,.68|dua tokoh di dua sepertiga|tangan Deyan|hangat lembut|mie_layu
S26|65.10|Keisukannyah, silumannyah yang kesurupan Deyan Bonteng.|Pagi. Siluman ber-bando bonteng dan berdompet gembok menggeser HP dengan pantat. Dari portal di layar Deyan menongol sambil tersenyum dan mengulurkan tangan ke bahunya: cermin S01, jadi bisa loop.|MLS|eye-3/4|sama dengan S01|35|dolly-in|wajah siluman|.36,.66|sama dengan S01|tepi teras|pagi cerah|ayam_jago, swipe_layar"""
S = [r.split("|") for r in T.splitlines()]; F0 = [round(float(r[1]) * 60) + 1 for r in S]; shots = []
for i, r in enumerate(S):
    d = dict(zip("id mulai narration animation shot_size angle_family angle lens camera_move focal_target pos composition_rule foreground lighting sfx".split(), r)); x, y = map(float, d["pos"].split(","))
    shots.append({"id": d["id"], "start_frame": F0[i], "end_frame": F0[i + 1] - 1 if i + 1 < len(S) else TOTAL, "narration": d["narration"], "purpose": d["animation"], "new_information": d["animation"], "set": "Garut" if d["id"] == "S05" else "Teras posko", "animation": d["animation"], "controls": "lihat scripts/shots.py",
        "shot_size": d["shot_size"], "angle_family": d["angle_family"], "angle": d["angle"], "lens_mm": int(d["lens"]), "camera_move": d["camera_move"], "focal_target": d["focal_target"], "subject_screen_pos": [x, y], "composition_rule": d["composition_rule"], "foreground": d["foreground"], "negative_space": "di atas kepala dan pita subtitle",
        "camera_angle_reason": d["composition_rule"], "camera_movement_reason": d["camera_move"], "lighting": d["lighting"], "sfx": d["sfx"], "transition_intent": "potong langsung", "reveal_technique": "none", "qc_komposisi": f"{d['focal_target']} di ({x:.2f}; {y:.2f}); wajah, layar, dan teks di atas pita subtitle (y > 0,34)"})
assert shots[0]["start_frame"] == 1 and all(a["end_frame"] + 1 == b["start_frame"] for a, b in zip(shots, shots[1:]))
kata = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
assert kata(" ".join(s["narration"] for s in shots)) == kata(" ".join(b[2] for b in BARIS)), "narasi shot tidak sama dengan naskah"
(A / "shot_plan.json").write_text(json.dumps({"fps": 60, "timing": "vo", "vo": "../../Assets/siluman-mie-ayam/vo/vo_bulat_jernih.wav", "total_frames": TOTAL, "shots": shots}, ensure_ascii=False, indent=1), encoding="utf8")
(A / "scripts/timing.json").write_text(json.dumps([dict(zip(("mulai", "selesai", "vo", "subtitle"), b)) for b in BARIS], ensure_ascii=False, indent=1), encoding="utf8")
dt = lambda x: f"{x:.1f}".replace(".", ",")  # noqa: E731
o = ["# Storyboard: Siluman Mie Ayam (final, terkunci ke VO)", "", f"Dibuat oleh `scripts/buat_storyboard.py` dari `vo.mp3` (68,68 dtk, {TOTAL} frame, 60 fps, {len(S)} shot). Jangan edit file ini langsung.", "",
     "Alur waktu: S01–S13 sore, S14–S25 malam, S26 pagi. Tempat: teras posko KKN (`SET_Teras`), kecuali S05 (Garut).", "", "| Shot | Waktu (dtk) | Frame | Kamera | VO |", "|---|---|---|---|---|"]
for s in shots: o.append(f"| {s['id']} | {dt((s['start_frame'] - 1) / 60)}–{dt(s['end_frame'] / 60)} | {s['end_frame'] - s['start_frame'] + 1} | {s['shot_size']}, {s['lens_mm']}mm, {s['camera_move']} | {s['narration']} |")
for s in shots:
    o += ["", f"### {s['id']}", f"> {s['narration']}", ""]
    if s["id"] == "S01": o += ["- **Konflik frame 1:** HP digeser pakai pantat, dan mie dari layar sudah menyentuh bahunya.", "- **Konflik VO ≤2 dtk:** \"Jangan pernah scroll TikTok pake bo'ol\" (selesai di 2,2 dtk)."]
    o += [f"- **Kejadian:** {s['animation']}", f"- **Kamera:** {s['shot_size']}, {s['angle']}, {s['lens_mm']}mm, {s['camera_move']}. Foreground: {s['foreground']}. Aturan: {s['composition_rule']}.", f"- **QC Komposisi:** {s['qc_komposisi']}.", f"- **Cahaya:** {s['lighting']}. **SFX:** {s['sfx']}."]
(A / "storyboard.md").write_text("\n".join(o) + "\n", encoding="utf8")
p = A / "script_vo.md"; t = p.read_text(encoding="utf8"); a, b = "<!-- tabel -->", "<!-- /tabel -->"
if a in t:
    tab = ["| # | Waktu (dtk) | VO | Subtitle (Indonesia penuh) |", "|---|---|---|---|"] + [f"| {i} | {dt(m)}–{dt(z)} | {v} | {q} |" for i, (m, z, v, q) in enumerate(BARIS, 1)]
    p.write_text(t.split(a)[0] + a + "\n" + "\n".join(tab) + "\n" + b + t.split(b)[1], encoding="utf8")
print("LOLOS", len(shots), "shot,", sum(s["end_frame"] - s["start_frame"] + 1 for s in shots), "frame; terpendek", min((s["end_frame"] - s["start_frame"] + 1, s["id"]) for s in shots))
