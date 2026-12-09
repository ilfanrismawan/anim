"""Generate shot_plan.json for the Ketindihan episode (provisional timing until VO is recorded)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FPS = json.loads((ROOT / "render_config.json").read_text(encoding="utf-8"))["fps"]   # 60 (render_config.json)

VO = [
    "Kamu terbangun tengah malam. Matamu terbuka.",
    "Tapi badanmu tidak bisa bergerak.",
    "Mau teriak, suaramu tidak keluar.",
    "Rasanya ada sosok di pojok kamar. Dadamu terasa berat, seperti ditindih.",
    "Banyak orang menyebutnya ketindihan. Dulu, orang mengira itu makhluk gaib.",
    "Padahal, semua ini terjadi di dalam kepalamu sendiri.",
    "Waktu tidur nyenyak, kita bermimpi.",
    "Supaya badan tidak ikut lari saat bermimpi, otak membuat otot kita lemas sebentar.",
    "Dari batang otak, dikirim pesan penahan ke saraf penggerak otot: \"diam dulu, ya.\"",
    "Biasanya, saat kita bangun, penahan itu langsung lepas.",
    "Tapi kadang, pikiran sudah bangun duluan, otot masih tertahan.",
    "Matamu tetap bisa melirik. Otot napasmu juga tetap bekerja.",
    "Otak yang masih setengah bermimpi membuat rasa berat dan bayangan yang terasa nyata.",
    "Kabar baiknya, ini tidak berbahaya. Biasanya hilang sendiri, dalam beberapa detik sampai beberapa menit.",
    "Ketindihan lebih sering datang kalau kita kurang tidur, jam tidur berantakan, atau tidur telentang.",
    "Kalau sering terjadi dan bikin takut tidur, ceritakan ke orang tua atau dokter.",
    "Jadi, yang menindihmu bukan hantu. Itu otakmu yang belum selesai bangun.",
]

# Field order:
# id, dur_s, vo, focal, new_info, size, angle, move, move_reason, angle_reason,
# move_start, move_end, technique, reveal_reason, visibility, scale, transition, anchor, assets, claims
R = [
    ("S01", 3.0, 1, "bed_kid", "Anak terbangun di kamar gelap bercahaya bulan", "wide", "top-down", "locked-off",
     "Diam total membangun tegang; hanya kelopak mata yang bergerak", "Dari atas tubuh kecil di kasur besar terasa rentan",
     "kamar utuh, anak telentang di tengah", "sama, mata terbuka", "none", "", "", "", "cut keras ke mata",
     "siluet kasur & jendela", ["SET_bedroom", "CHR_kid"], ["c01"]),
    ("S02", 2.0, 1, "kid_eyes", "Mata melirik kiri-kanan (mata tetap berfungsi)", "extreme close-up", "profile macro", "locked-off",
     "Gerak mata harus terbaca jelas", "Profil menunjukkan bola mata melirik",
     "mata tertutup", "mata melirik ke pojok kamar", "none", "", "", "", "cut ke tangan mengikuti usaha bergerak",
     "kelopak & bulu mata", ["CHR_kid"], ["c01", "c05"]),
    ("S03", 3.0, 2, "kid_hand", "Jari berusaha bergerak tapi hanya bergetar sangat kecil", "close-up", "high-angle over-table", "slow dolly push",
     "Push-in menekankan usaha yang gagal", "Tangan di atas selimut terbaca tanpa wajah",
     "tangan + selimut", "jari memenuhi frame", "none", "", "", "", "cut ke wajah",
     "pola selimut", ["CHR_kid", "SET_bedroom"], ["c01"]),
    ("S04", 2.5, 3, "kid_mouth", "Mulut terbuka sedikit tapi tak ada suara", "medium close-up", "front-on symmetry", "locked-off",
     "Simetris & statis = rasa terjebak", "Wajah menghadap kamera agar dekat dengan penonton",
     "wajah tenang", "mulut sedikit terbuka", "none", "", "", "", "cut ke POV",
     "bantal & wajah", ["CHR_kid"], ["c01"]),
    ("S05", 3.5, 4, "shadow_figure", "Siluet buram muncul di pojok kamar (halusinasi)", "medium", "POV", "slow dolly push",
     "Dorongan pelan meniru tatapan yang terpaku ke pojok", "POV agar penonton ikut merasakan sensasinya",
     "pojok gelap kosong", "siluet buram terbentuk dari asap tipis", "interior_pov",
     "Penonton melihat dari dalam pengalaman anak",
     "Kamera di posisi mata; mesh kepala anak disembunyikan khusus shot ini (holdout/hide_render)", "",
     "cut ke low-angle dada", "lemari & jendela", ["SET_bedroom", "FX_shadow_figure"], ["c06"]),
    ("S06", 3.0, 4, "chest_weight", "Bayangan gelap menekan dada; selimut sedikit tertekan", "medium", "low-angle hero", "locked-off",
     "Diam setelah POV untuk orientasi", "Dari kaki kasur, beban di dada terlihat besar",
     "dada + selimut", "asap gelap mengendap di dada", "none", "", "", "", "cut ke wide",
     "ujung kasur & kaki", ["CHR_kid", "FX_shadow_figure"], ["c06"]),
    ("S07", 3.5, 5, "room_wide", "Bayangan seperti makhluk menindih (gambaran kepercayaan lama), lalu memudar", "wide", "rear 3/4", "crane/pedestal up",
     "Naik ke langit-langit memberi jarak dari 'cerita gaib'", "Belakang-samping menampilkan anak, bayangan, kamar sekaligus",
     "setinggi kasur", "dari langit-langit, bayangan menipis", "none", "", "", "", "match-cut ke dahi",
     "kamar utuh", ["SET_bedroom", "CHR_kid", "FX_shadow_figure"], ["c10"]),
    ("S08", 3.0, 6, "kid_head", "Kamera menembus kepala menuju otak (pindah skala)", "close-up", "diagonal reveal", "push-through",
     "Masuk ke tempat kejadian yang sebenarnya", "Diagonal dari atas dahi menuju pusat kepala",
     "dahi anak", "otak stilisasi utuh di tengah", "micro_flythrough",
     "Inti pesan: kejadiannya di dalam kepala, bukan di kamar",
     "Cutaway kepala khusus shot; berpindah ke set otak berskala besar dengan pose kamera yang cocok",
     "Match di tengah shot: dahi ke permukaan otak, landmark sejajar di frame",
     "cut ke cross-section", "bentuk kepala/otak", ["CHR_kid", "ASSET_neuro:NEURO_brain"], ["c03"]),
    ("S09", 2.5, 7, "brain_dream", "Bagian otak menyala lembut = sedang bermimpi", "medium", "side-on cross-section", "locked-off",
     "Diam setelah flythrough agar posisi dipahami", "Potongan samping menampilkan otak & batang otak",
     "otak redup", "pola cahaya mimpi bergerak", "none", "", "", "", "cut ke kasur",
     "siluet otak + batang otak", ["ASSET_neuro:NEURO_brain"], ["c02"]),
    ("S10", 4.5, 8, "dream_vs_body", "Anak dalam mimpi berlari (proyeksi transparan), tubuh asli tetap lemas", "medium wide", "eye-level three-quarter", "lateral truck",
     "Truck mengikuti lari proyeksi; tubuh asli diam sebagai kontras", "Tiga perempat memisahkan dua lapis dengan jelas",
     "tubuh tidur + proyeksi mulai lari", "proyeksi berlari di udara, tubuh diam", "none", "", "", "", "cut ke batang otak",
     "kasur", ["CHR_kid", "FX_dream_projection"], ["c02"]),
    ("S11", 4.0, 9, "signal_path", "Pesan penahan berjalan dari batang otak turun lewat sumsum tulang belakang ke saraf penggerak kaki; saraf ke otot paha tetap redup", "medium", "isometric exploded assembly", "follow target",
     "Mengikuti sinyal agar urutan sebab-akibat terlihat", "Isometrik memuat otak, tulang belakang, kaki dalam satu ruang",
     "batang otak", "saraf penggerak di sumsum (pinggang) + saraf paha redup", "signal_follow",
     "Menunjukkan dari mana dan ke mana pesan penahan pergi (skema, bukan benda nyata)",
     "Tubuh anak versi x-ray khusus shot; hanya jalur saraf yang padat", "",
     "cut ke makro saraf", "garis tulang belakang", ["ASSET_neuro:NEURO_path", "ASSET_neuro:NEURO_brain", "CHR_kid_xray"], ["c04"]),
    ("S12", 3.0, 9, "motor_neuron", "Pesan penahan sampai di saraf penggerak; gerbang di pangkal sarafnya menutup, jadi tak ada sinyal ke otot dan serat otot tetap lemas", "extreme close-up", "profile macro", "locked-off",
     "Detail kecil butuh bingkai tenang", "Profil memperlihatkan saraf penggerak, gerbang, dan serat otot dalam satu bingkai",
     "pesan penahan dilepas", "gerbang tertutup, serat lemas", "none", "", "", "", "cut ke diagram pagi",
     "sambungan saraf", ["ASSET_neuro:NEURO_synapse"], ["c04"]),
    ("S13", 3.5, 10, "wake_normal", "Bangun normal: pesan penahan berhenti, gerbang saraf penggerak terbuka bersamaan dengan mata membuka", "medium", "top-down orthographic", "crane/pedestal down",
     "Turun pelan; suasana pagi menenangkan sebelum 'glitch'", "Ortografis dari atas = skema bersih dua kejadian",
     "ortho tinggi", "lebih dekat, anak meregangkan tangan", "perspective_morph",
     "Pindah dari dunia nyata ke tampilan skema",
     "Shot terpisah dengan kamera ortho; ukuran tubuh di frame dicocokkan dengan shot sebelumnya", "",
     "cut ke x-ray", "kasur + cahaya pagi", ["CHR_kid_xray", "ASSET_neuro:NEURO_brain", "ASSET_neuro:NEURO_path", "SET_bedroom_morning"], ["c03"]),
    ("S14", 4.0, 11, "head_neck", "Otak sudah 'bangun' (menyala hangat), tapi batang otak masih mengirim pesan penahan dan gerbang saraf penggerak di leher masih tertutup", "close-up", "eye-level three-quarter", "small arc orbit",
     "Arc kecil memperlihatkan otak lalu leher", "Tiga perempat menjaga otak & batang otak dalam satu frame",
     "otak menyala", "batang otak bercahaya + gerbang leher tertutup", "xray_orbit",
     "Inti glitch: bangun dan penahan tidak sinkron",
     "Material override kulit/kepala jadi transparan khusus shot; saraf tetap padat", "",
     "cut ke dada", "profil kepala", ["CHR_kid_xray", "ASSET_neuro:NEURO_brain"], ["c03"]),
    ("S15", 3.5, 12, "chest_diaphragm", "Dada naik-turun, diafragma tetap bergerak", "medium close-up", "side-on cross-section", "locked-off",
     "Kamera diam agar napas jelas terbaca", "Potongan samping menampilkan diafragma",
     "dada mengembang", "dada mengempis, ritme stabil", "none", "", "", "", "cut ke OTS",
     "dada & selimut", ["CHR_kid_xray", "ASSET_diaphragm"], ["c05"]),
    ("S16", 4.0, 13, "shadow_origin", "Sosok bayangan ternyata terbuat dari partikel yang mengalir dari kepala anak", "medium", "over-the-shoulder", "reverse dolly reveal",
     "Mundur dari sosok ke kepala anak untuk menyambung sumbernya", "Dari balik bahu, sosok & kepala segaris",
     "close sosok", "kepala anak + aliran partikel ke sosok", "reverse_causality",
     "Menelusuri bayangan kembali ke sumbernya: otak yang setengah bermimpi (perumpamaan)",
     "Partikel FX dianimasikan dari kepala ke sosok", "",
     "cut ke tangan", "pojok kamar & bahu", ["FX_shadow_figure", "FX_dream_particles", "CHR_kid"], ["c06"]),
    ("S17", 4.0, 14, "kid_wakes", "Gerbang terbuka, jari bergerak, anak duduk; bayangan hilang, cahaya menghangat", "medium", "low-angle hero", "crane/pedestal up",
     "Naik bersama anak yang duduk = lega", "Low-angle membuat anak terlihat kuat kembali",
     "anak terbaring", "anak duduk, lampu hangat", "none", "", "", "", "cut ke top-down",
     "kasur & lampu tidur", ["CHR_kid", "SET_bedroom"], ["c07", "c08"]),
    ("S18", 4.5, 15, "risk_props", "Jam larut, jadwal berantakan, tidur telentang lalu berganti miring", "wide", "top-down", "locked-off",
     "Props berganti tanpa gerak kamera", "Top-down mengulang S01 agar terasa sebagai pelajaran",
     "jam 02.00 + anak telentang", "anak tidur miring, kamar rapi", "none", "", "", "", "cut ke momen orang tua",
     "komposisi S01", ["SET_bedroom", "CHR_kid", "PROP_clock", "PROP_gadget"], ["c09"]),
    ("S19", 3.5, 16, "kid_parent", "Anak duduk di kasur bercerita kepada orang tua", "medium wide", "eye-level three-quarter", "slow dolly push",
     "Dorongan pelan ke momen hangat", "Setinggi mata anak = rasa aman",
     "dua tokoh", "wajah tenang anak", "none", "", "", "", "cut ke luar jendela",
     "lampu tidur", ["CHR_kid", "CHR_parent", "SET_bedroom"], ["c11"]),
    ("S20", 4.0, 17, "house_night", "Kamera mundur keluar jendela; rumah tenang di bawah bulan", "wide", "wide establishing", "reverse dolly pullback",
     "Mundur menutup cerita, skala kembali normal", "Dari luar, kamar menjadi satu jendela kecil yang hangat",
     "dalam kamar", "rumah + bulan", "none", "", "", "", "akhir; fade di CapCut",
     "jendela kamar", ["SET_bedroom", "SET_house_exterior"], ["c03"]),
]

shots, f = [], 0
for (sid, d, v, foc, info, size, ang, mv, mvr, angr, ms, me, tech, rr, vis, sc, tr, anch, assets, cl) in R:
    a, b = f + 1, f + round(d * FPS)
    f = b
    shots.append(dict(
        id=sid, start_frame=a, end_frame=b, duration_s=d, beat=f"VO{v:02d}", narration=VO[v - 1],
        subject=foc, focal_target=foc, new_information=info, shot_size=size, angle_family=ang,
        camera_move=mv, movement_family=mv, camera_movement_reason=mvr, camera_angle_reason=angr,
        movement_start=ms, movement_end=me, reveal_technique=tech, reveal_reason=rr,
        geometry_visibility_strategy=vis, scale_transition_strategy=sc, transition_intent=tr,
        orientation_anchor=anch, assets=assets, claims=cl, camera=f"CAM_{sid}",
        lens_mm_or_ortho="ortho" if "orthographic" in ang else None,
        fact_status="verified/qualified - lihat research/claims.json",
        technical_qa="Eevee; 9:16 safe area; tanpa overlay/teks; 1 shot = 1 MP4",
        timing_status="provisional sampai VO direkam",
    ))

# ---- VO-first retime: if word-aligned VO timing exists, it overrides the provisional durations ----
timing_status = "provisional"
TP = ROOT / "postproduction" / "vo_alignment" / "shot_timing.json"
if TP.exists():
    T = {t["id"]: t for t in json.loads(TP.read_text(encoding="utf-8"))["shots"]}
    for sh in shots:
        t = T[sh["id"]]
        sh["start_frame"], sh["end_frame"], sh["duration_s"] = t["start_frame"], t["end_frame"], t["duration_s"]
        sh["vo_text_spoken_here"] = t["text"]
        sh["vo_speech_s"] = [t["speech_start"], t["speech_end"]]
        sh["vo_cut_s"] = [t["cut_in"], t["cut_out"]]
        sh["timing_status"] = "vo_aligned (faster-whisper words; listen-check pending)"
    f = shots[-1]["end_frame"]
    timing_status = "vo_aligned"
plan = dict(project="ketindihan", fps=FPS, resolution=[1080, 1920], aspect="9:16", total_frames=f,
            timing_status=timing_status, render_engine="BLENDER_EEVEE", vo_audio="voice over ketindihan.mp3",
            render_handle_frames_recommended=6, shots=shots)
(ROOT / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(shots), "shots,", f, "frames,", f / FPS, "s")
