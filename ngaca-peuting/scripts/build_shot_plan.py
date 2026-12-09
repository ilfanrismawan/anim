"""Fill the cinematography/storyboard fields of shot_plan.json (timing fields from align_vo.py are kept).
Usage: python -I scripts/build_shot_plan.py"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
p = ROOT / "shot_plan.json"
plan = json.loads(p.read_text(encoding="utf-8"))

B, LAB, STU = "SET_bedroom + PROP_mirror/PROP_vanity + CHR_kid + RKID (mirror world)", "SET_lab (shot-built) + PROP_booth + CHR_kid seated", "studio + ASSET_neuro"
# id: (beat, new_information, assets, angle_family, camera_move, shot_size, focal_target, angle_reason, move_reason,
#      start, end, reveal_technique, reveal_reason, animation, transition, fact)
M = {
 "SHOT_01": ("hook", "Pantulan di cermin bergerak sendiri: matanya melirik ke kamera dan berkedip, padahal anak diam.", B, "over-shoulder", "push-in", "close-up",
             "RKID_Head (wajah pantulan)", "Bahu anak gelap di kiri frame menegaskan 'itu pantulan maneh'.", "Push-in pelan membangun tegang ke kedipan.",
             "Bahu gelap + pantulan setengah badan", "Wajah pantulan memenuhi frame", "none", "", "RKID eye_look_x 0→-0.55 (1.3-1.7 dtk), kedip 2.55-2.9 dtk", "cut ke wide untuk orientasi", "folklore larangan (np-c01)"),
 "SHOT_02": ("setup", "Konteks: kamar malam, anak sendirian di depan cermin tua; mitos jiwa nyangkut/sosok menyerupai.", B, "high-3/4", "arc", "wide",
             "cermin + anak", "Wide pertama memberi orientasi ruang setelah hook close-up.", "Arc pelan menjaga gerak tanpa info baru berlebih.",
             "Kamar dari sudut kasur", "Anak + cermin lebih rapat", "none", "", "brow_worry naik 3.0-4.5 dtk", "cut ke dunia eksperimen (match: cermin→kalender)", "mitos (np-c01)"),
 "SHOT_03A": ("fact", "Tahun 2010 ada ilmuwan yang menguji (kalender berganti 2009→2010).", "SET_lab + PROP_calendar + booth row", "macro-3/4", "slow-push", "macro",
              "CAL_Year (teks 3D 2010)", "Macro kalender = penanda waktu yang langsung terbaca.", "Push kecil memberi hidup saat halaman membalik.",
              "Halaman 2009", "Halaman 2010 tajam, bilik blur di belakang", "none", "", "CAL_FlipPivot -175° (0.9-1.6 dtk)", "cut ke bohlam 25 W", "Caputo 2010 (np-c02)"),
 "SHOT_03B": ("fact", "Desain eksperimen: 50 orang, 10 menit, kamar gelap, lampu 25 W.", LAB, "macro-to-high", "pull-back-crane", "macro→wide",
              "BOOTH_BulbLabel '25W' lalu deretan bilik", "Mulai dari detail 25 W lalu buka skala ke banyak peserta.", "Pullback = re-hook skala (detail→banyak orang).",
              "Label 25W di bohlam", "Deretan 10 bilik, timer berjalan", "multiscale_pullback", "Menghubungkan detail lampu redup dengan skala eksperimen.", "timer -300°", "cut balik ke cermin", "Caputo 2010 (np-c02, np-c03)"),
 "SHOT_04": ("re-hook", "Hasil: <1 menit wajah di cermin mulai berubah.", B, "over-shoulder", "push-in", "medium→close",
             "RKID_Head", "Kembali ke sudut hook agar penonton paham ini 'maneh' sekarang.", "Push-in menyamai momen persepsi berubah.",
             "Bahu + pantulan", "Wajah pantulan dengan fitur bergeser", "none", "", "fitur RKID drift (1.5 dtk→akhir), kilatan wajah lain 3.6 dtk", "cut cepat ke montase wajah", "np-c03"),
 "SHOT_05": ("montage", "Ada yang wajahnya membesar.", B, "front-mirror", "slow-push", "close-up",
             "RKID head bone", "Kamera di antara anak dan kaca: pantulan tanpa halangan.", "Push kecil menegaskan pembesaran.",
             "Wajah normal", "Kepala pantulan 1.6x", "none", "", "RKID head scale 1→1.6", "snap cut", "np-c03 (laporan peserta)"),
 "SHOT_06": ("montage", "Ada yang melihat wajah orang tuanya.", B, "low-3/4-mirror", "locked", "medium-close",
             "MASK_parent", "Sudut rendah 3/4 memberi variasi dari shot sebelumnya.", "Diam: wajah baru cukup jadi kejutan.",
             "Wajah ayah di cermin", "Sama", "none", "", "mask parent", "snap cut", "np-c03"),
 "SHOT_07": ("montage", "Nenek-nenek, anak kecil.", B, "front-mirror-dutch", "slow-push", "close-up",
             "MASK_grandma→MASK_baby", "Sedikit offset/dutch agar montase tidak monoton.", "Push kecil.",
             "Nenek", "Bayi", "none", "", "swap 0.95 dtk", "snap cut", "np-c03"),
 "SHOT_08": ("montage", "Kucing, babi, singa (wajah hewan).", B, "front-mirror", "bump", "close-up",
             "MASK_cat/pig/lion", "Frontal = wajah terbaca jelas walau cepat.", "Bump kamera tiap ganti wajah = ritme lucu.",
             "Kucing", "Singa", "none", "", "swap 0.72 & 1.48 dtk + shake", "snap cut", "np-c03"),
 "SHOT_09": ("montage/joke", "Anjing, keledai (goblok), kepinding (bangsat) - plesetan visual.", B, "front-mirror-offset", "push+bump", "close-up",
             "MASK_dog/donkey/bedbug", "Variasi offset dari SHOT_08.", "Push + bump menjaga energi joke.",
             "Anjing", "Kepinding", "none", "", "swap 0.6 & 1.22 dtk + shake", "cut ke klimaks", "joke (subtitle disensor)"),
 "SHOT_10": ("climax", "Sampai makhluk kayak monster -> reaksi INNAMAA SYUDUDUU!!", B, "over-shoulder-wide", "push+shake", "medium",
             "MASK_monster + anak", "Anak dan monster dalam satu frame = reaksi terbaca.", "Push lalu jolt saat kaget (bukan jumpscare: monster muncul pelan).",
             "Pantulan normal", "Anak mundur kaget, monster di cermin", "none", "", "monster 0.55 dtk, anak mundur 1.65 dtk", "cut ke 50 peserta", "np-c03"),
 "SHOT_11": ("fact", "Semua 50 orang mengalami wajah sendiri jadi orang lain.", LAB, "low-to-top-down", "crane-up", "extreme-wide",
             "grid 10x5 bilik", "Grid 50 bilik membuktikan 'semua' secara visual.", "Crane-up = re-hook skala.",
             "Bilik depan", "Grid 50 dari atas", "infinite_crane", "Naik terus memperlihatkan jumlah peserta (50).", "semua peserta condong ke belakang 3.6-4.1 dtk", "cut ke mata", "np-c03"),
 "SHOT_12": ("mechanism", "Kenapa? Saraf mata capek kalau menatap terlalu lama.", B, "eye-level-front", "push-in", "close→extreme-macro",
             "KID_Iris.L", "Dari sisi cermin melihat wajah asli: sumbernya mata maneh.", "Push sampai ke mata = masuk ke mekanisme.",
             "Wajah anak", "Satu mata, kelopak berat", "extreme_macro_track", "Membawa penonton ke mata sebagai sumber efek.", "eyes_open 1→0.72", "cut ke pantulan memudar", "np-c04 (HIPOTESIS: adaptasi saraf)"),
 "SHOT_13": ("mechanism", "Detail wajah pelan-pelan luntur.", B, "front-mirror", "slow-push", "close-up",
             "fitur wajah RKID", "Frontal: hilangnya fitur paling terbaca.", "Push sangat pelan.",
             "Wajah lengkap", "Wajah tanpa mata/hidung/mulut", "none", "", "skala fitur 1→0.02", "cut", "np-c04"),
 "SHOT_14": ("mechanism", "Otak mengisi kekosongan pakai ingatan + rasa takut (fitur kembali di tempat salah).", B, "front-mirror-arc", "lateral-arc", "close-up",
             "fitur wajah RKID", "Arc lateral memberi sedikit paralaks pada fitur yang melayang.", "Arc menandai 'menyusun ulang'.",
             "Fitur muncul acak", "Fitur hampir tersusun tapi miring", "none", "", "fitur scale/delta_location/rotasi acak", "cut ke kunci (jeda Arab)", "np-c04"),
 "SHOT_15": ("arabic-joke", "Kalimat Arab random: 'Aina al-miftaahu yaa akhii?' (kunci motor di meja rias).", B + " + PROP_key", "top-3/4-macro", "locked", "macro",
             "KEY_Fob", "Diam & tenang = ruang napas untuk jokes Arab.", "Locked supaya teks Arab di CapCut terbaca.",
             "Kunci di meja", "Sama", "none", "", "-", "cut", "jokes channel"),
 "SHOT_16": ("fact", "Bukan kekuatan cermin: dua orang saling tatap di kamar gelap juga bisa mengalami.", "SET_bedroom + CHR_kid + teman (FKID)", "side-profile", "slow-dolly", "medium-wide",
             "dua anak saling tatap", "Profil samping menunjukkan tatapan mata ke mata.", "Dolly pelan.",
             "Dua anak duduk berhadapan", "Sedikit lebih dekat", "none", "", "alis naik 3.5-5 dtk", "cut ke ajakan tag", "np-c05"),
 "SHOT_17": ("share-cta", "Ajakan: tag teman yang berani saling tatap semenit (momen 'kirim ke teman').", "SET_bedroom + CHR_kid", "eye-level-front", "slow-push", "medium",
             "wajah + jari menunjuk", "Menatap lensa = bicara langsung ke penonton.", "Push pelan.",
             "Anak menoleh", "Menunjuk ke penonton", "none", "", "lengan kanan menunjuk 0.4-1.0 dtk", "cut ke cermin tenang", "-"),
 "SHOT_18A": ("payoff", "Kesimpulan: itu bukan jurig.", B, "over-shoulder-to-wide", "pull-back", "close→wide",
              "pantulan normal → kamar", "Kembali ke sudut hook, kali ini tenang.", "Pull-back = lega, payoff.",
              "Pantulan normal", "Kamar utuh", "none", "", "brow_worry 0.6→0", "cut ke otak", "np-c04"),
 "SHOT_18B": ("payoff", "Itu otak maneh yang mengisi bagian yang hilang.", STU, "orbit", "orbit", "medium",
              "BRAIN_Root", "Studio gelap fokus ke otak.", "Orbit pelan menutup penjelasan.",
              "Otak samping", "Otak 3/4", "none", "", "dream_glow naik", "cut ke penutup", "np-c04"),
 "SHOT_18C": ("ending-loop", "Tapi mamah ada benarnya: malam itu tidur, bukan ngaca (anak menjatuhkan diri ke kasur).", "SET_bedroom + CHR_kid + CHR_parent", "high-corner", "slow-push", "wide",
              "anak di kasur + orang tua di pintu", "Sudut tinggi dari pojok memperlihatkan pintu dan kasur sekaligus.", "Push pelan; aksi jatuh ke kasur jadi punchline.",
              "Lampu menyala, anak berdiri di kasur", "Anak rebahan, mata terpejam", "none", "", "lamp_on 0.25-0.4 dtk, jatuh 3.4-4.4 dtk, mata tertutup 4.6-5.1", "loop ke SHOT_01 (malam, cermin)", "-"),
}
for s in plan["shots"]:
    m = M[s["id"]]
    s.update({"beat": m[0], "purpose": m[1], "new_information": m[1], "assets": [a.strip() for a in m[2].split("+")],
              "angle_family": m[3], "camera_move": m[4], "shot_size": m[5], "focal_target": m[6],
              "camera_angle_reason": m[7], "camera_movement_reason": m[8], "movement_start": m[9], "movement_end": m[10],
              "reveal_technique": m[11], "reveal_reason": m[12], "animation": m[13], "transition_intent": m[14],
              "fact_status": m[15], "orientation_anchor": "cermin / kamar" if "SET_bedroom" in m[2] else "deretan bilik / lantai",
              "geometry_visibility_strategy": "mirror world: lubang boolean di SET_Wall_Front + kamar dicerminkan (instance) + RKID" if "mirror world" in m[2] else "",
              "scale_transition_strategy": "", "camera": f"CAM_{s['id']} + Track-To target (scenes/shot_{s['id']}.blend)",
              "qa": "contact sheet 5 frame (0/25/50/75/100%) diperiksa sebelum render final"})
extra = {
 "SHOT_03B": {"geometry_visibility_strategy": "kamera mulai 17 cm dari bohlam (DOF fokus 0.17 m) lalu mundur keluar bilik; tidak menembus geometri",
              "scale_transition_strategy": "lens 60→40→28 mm + focus_distance 0.17→1.2→4.5 m selama pullback"},
 "SHOT_12": {"hold_justification": "7.1 dtk = satu gerak push kontinu dari wajah ke mata (pertanyaan + jawaban); bukan sudut statis"},
}
for s in plan["shots"]:
    s.update(extra.get(s["id"], {}))
plan["timing_status"] = "vo_aligned 60fps; blocking scenes built (phase 7)"
p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", len(plan["shots"]), "shots")
