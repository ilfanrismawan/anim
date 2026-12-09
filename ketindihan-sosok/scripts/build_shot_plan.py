#!/usr/bin/env python3
"""Bangun shot_plan.json (timing dikunci ke VO via Whisper) untuk ketindihan-sosok.

Timing PROVISIONAL: setelah VO direkam, ganti DUR dengan timestamp Whisper lalu jalankan ulang.
Jalankan: python scripts/build_shot_plan.py  (dari folder ketindihan-sosok)
"""
import json
import pathlib

FPS = 60
ROOT = pathlib.Path(__file__).resolve().parents[1]
K = "../ketindihan/assets/"

# (id, durasi_dtk, beat/baris VO, narasi, dict field)
SHOTS = [
    ("S01", 2.5, "VO01 hook", "Maneh hudang tengah peuting… awak teu bisa gerak.", dict(
        subject="mata CHR_kid + sosok buram di pojok", focal_target="mata kiri anak (lalu pojok lemari)",
        new_information="Frame 1 sudah kejadian: mata terbuka lebar, sosok buram sudah berdiri di pojok latar",
        shot_size="extreme close-up", angle_family="profile macro", camera_move="locked-off + rack focus",
        camera_angle_reason="Mata dekat lensa, pojok kamar terlihat di belakang dalam satu frame vertikal",
        camera_movement_reason="Kamera diam supaya frame 1 langsung terbaca; rack focus mata→pojok membawa mata penonton ke sosok",
        movement_start="fokus di mata, pojok bokeh", movement_end="fokus di sosok, mata bokeh",
        reveal_technique="extreme_macro_track", reveal_reason="Hook 0–2 dtk: kejadian + misteri di frame pertama (aturan channel)",
        assets=["SET_bedroom", "CHR_kid", "FX_dream:FX_ShadowFigure"], claims=["k01", "k03"],
        transition_intent="hard cut ke POV", orientation_anchor="jendela bercahaya bulan di sisi frame")),
    ("S02", 4.0, "VO02", "Terus… di pojok kamar, aya nu nangtung. Ningalian maneh.", dict(
        subject="FX_ShadowFigure di pojok lemari", focal_target="FX_ShadowFigure",
        new_information="Dari mata si anak: sosok tinggi tanpa wajah berdiri diam di pojok gelap",
        shot_size="medium", angle_family="POV from bed", camera_move="slow dolly push",
        camera_angle_reason="POV kasur membuat penonton jadi si anak (POV 'maneh')",
        camera_movement_reason="Push sangat pelan meniru mata yang memaksa fokus; tidak ada gerak mendadak",
        movement_start="pojok + lemari + sebagian selimut di bawah frame", movement_end="sosok lebih besar, masih buram",
        reveal_technique="interior_pov", reveal_reason="Penonton mengalami sudut pandang orang yang ketindihan",
        geometry_visibility_strategy="Kepala CHR_kid disembunyikan khusus shot (hide_render per objek) supaya kamera tidak clipping",
        assets=["SET_bedroom", "FX_dream:FX_ShadowFigure"], claims=["k04"],
        transition_intent="cut ke high angle dada", orientation_anchor="tepi selimut berbintang di bawah frame")),
    ("S03", 4.5, "VO03", "Hayang ngajerit, sora teu kaluar. Dada karasa beurat, kayak aya nu neken.", dict(
        subject="wajah & dada CHR_kid", focal_target="mulut lalu dada",
        new_information="Mulut terbuka sedikit tanpa suara; bayangan gelap menekan dada, selimut tertekan",
        shot_size="close-up", angle_family="high angle over chest", camera_move="slow tilt down",
        camera_angle_reason="Dari atas terasa 'ditindih'; wajah dan dada muat vertikal",
        camera_movement_reason="Tilt dari mulut ke dada mengikuti urutan VO (sora → dada)",
        movement_start="wajah & mulut", movement_end="dada + bayangan menekan",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid", "FX_dream:chest_weight"], claims=["k01", "k04"],
        transition_intent="cut ke sudut dari pojok (pembalikan)", orientation_anchor="bantal & kepala ranjang")),
    ("S04", 5.0, "VO04 re-hook pertanyaan", "Naha nya, pas ketindihan teh sok aya \"sosok\"? Teu kabeh ngalaman, tapi loba pisan nu ngarasa.", dict(
        subject="kamar utuh dilihat dari pojok sosok", focal_target="CHR_kid di kasur",
        new_information="Pembalikan sudut: dari posisi sosok, ternyata yang terlihat hanya anak sendirian di kamar",
        shot_size="wide", angle_family="rear three-quarter from corner", camera_move="crane up",
        camera_angle_reason="Sudut dari pojok menimbulkan pertanyaan 'sosoknya di mana?'",
        camera_movement_reason="Naik pelan memperlihatkan seluruh kamar untuk orientasi sebelum masuk penjelasan",
        movement_start="setinggi bahu sosok, siluetnya di tepi frame", movement_end="tinggi, kamar utuh, sosok hilang dari frame",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid", "FX_dream:FX_ShadowFigure"], claims=["k04", "k05"],
        transition_intent="cut ke front-on simetris", orientation_anchor="jendela & lemari")),
    ("S05A", 0, "VO05 fakta aneh (1)", "Jeung ieu nu paling aneh: ceuk hiji panalungtikan, lolobana ngarasa eta lain jelema. Sanajan katingali jelema ge… biasana jelema nu teu dikenal.", dict(
        subject="FX_ShadowFigure berubah bentuk", focal_target="FX_ShadowFigure",
        new_information="Siluet bukan-manusia (jongkok, berat, tanpa wajah) muncul pelan di pojok",
        shot_size="medium", angle_family="front-on symmetry", camera_move="locked-off",
        camera_angle_reason="Simetris & frontal membuat perubahan bentuk mudah dibaca di layar HP",
        camera_movement_reason="Kamera diam; yang bergerak adalah bentuk sosok (fx_form) agar fokus ke info baru",
        movement_start="pojok kosong", movement_end="siluet bukan-manusia utuh",
        reveal_technique="none", reveal_reason="Memvisualkan temuan Sharpless & Klikova: kebanyakan bukan manusia, kalau manusia orang asing",
        assets=["SET_bedroom", "FX_dream:FX_ShadowFigure"], claims=["k06"],
        transition_intent="cut ke low angle (morph)", orientation_anchor="pintu lemari di belakang sosok")),
    ("S05B", 0, 'VO05 fakta aneh (2)', 'Sanajan katingali jelema ge… biasana jelema nu teu dikenal.', dict(
        subject='siluet di pojok berubah bentuk',
        focal_target='siluet',
        new_information='Siluet bukan-manusia larut lalu terbentuk ulang jadi siluet orang asing generik (tetap tanpa wajah)',
        shot_size='medium',
        angle_family='low-angle three-quarter',
        camera_move='slow dolly push',
        camera_angle_reason='Low angle ¾ dari lantai membuat siluet orang asing terasa tinggi tanpa perlu wajah',
        camera_movement_reason='Push pelan selama morph supaya perubahan bentuk jadi fokus',
        movement_start='siluet jongkok bukan-manusia',
        movement_end='siluet orang asing generik berdiri',
        reveal_technique='perspective_morph',
        reveal_reason='Memvisualkan temuan Sharpless & Klikova: kebanyakan bukan manusia, kalau manusia orang asing',
        assets=['SET_bedroom', 'FX_dream:FX_ShadowFigure', 'FX_culture_silhouettes:SIL_Karabasan'],
        claims=['k06'],
        transition_intent='cut ke OTS anak',
        orientation_anchor='lemari di samping sosok')),
    ("S06A", 0, "VO06 momen share", "Ngaku weh: maneh pernah kan, can ningali nanaon, tapi geus YAKIN aya nu ningalian ti pojok? Rasa \"aya nu hadir\" datang heula… sosokna engke.", dict(
        subject="wajah CHR_kid + pojok kosong", focal_target="mata anak melirik ke pojok",
        new_information="Pojok masih KOSONG; mata anak melirik ke pojok, rasa diawasi tanpa sosok",
        shot_size="close-up", angle_family="eye-level over-the-shoulder", camera_move="slow dolly push",
        camera_angle_reason="Bahu anak di depan, pojok di belakang: rasa 'diawasi' sebelum ada sosok",
        camera_movement_reason="Push pelan membangun ketegangan tanpa jumpscare",
        movement_start="pojok kosong", movement_end="pojok tetap kosong, lebih dekat",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid", "FX_dream:FX_ShadowFigure"], claims=["k07"],
        transition_intent="cut ke close-up wajah", orientation_anchor="bahu & rambut anak di foreground")),
    ("S06B", 0, 'VO06 rasa duluan', 'Rasa "aya nu hadir" datang heula… sosokna engke.', dict(
        subject='wajah CHR_kid, pojok bokeh di belakang',
        focal_target='wajah anak lalu pojok',
        new_information='Rasa dulu: wajah tegang lebih dulu, baru setelah itu kabut sosok terbentuk samar di pojok (bokeh)',
        shot_size='close-up',
        angle_family='side-high three-quarter',
        camera_move='slow pan + focus pull',
        camera_angle_reason='Dari samping-atas kasur: beda dari profil mata S01/S15, wajah tegang terbaca jelas',
        camera_movement_reason='Tahan di wajah dulu lalu pan pelan ke pojok = urutan VO (rasa dulu, sosok belakangan)',
        movement_start='fokus wajah, pojok kosong',
        movement_end='fokus pojok, sosok samar',
        reveal_technique='none',
        assets=['SET_bedroom', 'CHR_kid', 'FX_dream:FX_ShadowFigure'],
        claims=['k07'],
        transition_intent='cut lateral ke lintas budaya',
        orientation_anchor='bantal & kepala ranjang')),
    ("S07A", 4.0, "VO07 lintas budaya (1)", "Di Turki, disebutna Karabasan. Di Italia, Pandafeche.", dict(
        subject="deretan kamar/jendela lintas budaya", focal_target="siluet di tiap kamar",
        new_information="Kamar pertama & kedua: pose ketindihan sama, siluet budaya berbeda (netral, tanpa wajah)",
        shot_size="wide", angle_family="side-on dollhouse", camera_move="lateral truck",
        camera_angle_reason="Tampak samping ala rumah boneka membuat beberapa kamar terbaca berurutan",
        camera_movement_reason="Truck lateral = 'pindah negara' tanpa cut",
        movement_start="kamar 1 (Karabasan)", movement_end="kamar 2 (Pandafeche)",
        reveal_technique="none", assets=["SET_bedroom (duplikat linked x3)", "CHR_kid", "FX_culture_silhouettes (baru)"], claims=["k10"],
        transition_intent="lanjut truck (cut tersembunyi)", orientation_anchor="garis lantai & dinding yang menerus")),
    ("S07B", 4.0, "VO07 lintas budaya (2)", "Di urang mah… eureup-eureup. Beda nagara, caritana mirip pisan. Naha bisa sarua?", dict(
        subject="kamar 3 (kamar si anak) + ketiga kamar", focal_target="kamar si anak",
        new_information="Kamar ketiga = kamar penonton (eureup-eureup); kamera mundur, tiga kamar identik polanya",
        shot_size="extreme wide", angle_family="side-on dollhouse", camera_move="dolly pullback",
        camera_angle_reason="Sudut sama dengan S07A agar perbandingan tiga kamar jelas",
        camera_movement_reason="Pullback menegaskan 'sama di semua tempat' sebelum pertanyaan",
        movement_start="kamar 3 dekat", movement_end="tiga kamar sejajar dalam frame",
        reveal_technique="none", assets=["SET_bedroom (linked x3)", "CHR_kid", "FX_culture_silhouettes (baru)"], claims=["k10"],
        transition_intent="cut ke kolong kasur (jeda komedi)", orientation_anchor="tiga jendela bercahaya bulan")),
    ("S08", 4.0, "VO08 kalimat Arab random", "Saacan urang asup ka jero otak… Al-qiththatu naa-imatun tahtas-sariir.", dict(
        subject="kolong kasur", focal_target="kucing clay tidur (atau sendal)",
        new_information="Jeda komedi: di kolong kasur cuma ada kucing tidur — bukan hantu",
        shot_size="medium close-up", angle_family="floor-level under bed", camera_move="locked-off",
        camera_angle_reason="Sudut lantai belum pernah dipakai; kontras setelah shot lebar",
        camera_movement_reason="Diam supaya punchline teks Arab di CapCut terbaca; tanpa gerak mendadak",
        movement_start="kolong redup", movement_end="sama (ekor kucing bergerak pelan)",
        reveal_technique="none", assets=["SET_bedroom", "PROP_cat_clay (baru, opsional)"], claims=[],
        transition_intent="cut ke kepala anak (masuk otak)", orientation_anchor="kaki ranjang & sendal")),
    ("S09", 5.0, "VO09", "Sabab nu nyieunna sarua: otak maneh sorangan.", dict(
        subject="kepala CHR_kid → NEURO_brain", focal_target="dahi lalu otak",
        new_information="Kamera menembus kepala: sumbernya di dalam otak, bukan di kamar",
        shot_size="close-up", angle_family="diagonal reveal", camera_move="push-through",
        camera_angle_reason="Diagonal dari atas dahi menuju pusat kepala",
        camera_movement_reason="Masuk ke tempat kejadian sebenarnya",
        movement_start="dahi anak", movement_end="otak stilisasi utuh di tengah frame",
        reveal_technique="micro_flythrough", reveal_reason="Inti jawaban: 'otak maneh sorangan'",
        geometry_visibility_strategy="Cutaway kepala khusus shot, lalu cut tersembunyi ke set otak berskala besar dengan pose kamera cocok (pola ketindihan S08)",
        scale_transition_strategy="Match di tengah shot: permukaan dahi → permukaan otak, landmark sejajar",
        assets=["CHR_kid", "ASSET_neuro:NEURO_brain"], claims=["k02"],
        transition_intent="cut ke cross-section", orientation_anchor="bentuk kepala/otak")),
    ("S10", 6.0, "VO10", "Pas ketindihan, otak geus hudang satengah, tapi satengahna deui masih ngimpi. Otot masih dikonci lemes.", dict(
        subject="NEURO_brain cross-section", focal_target="batas hangat/biru di otak",
        new_information="Otak setengah hangat (bangun) setengah biru berpartikel (mimpi); jalur ke otot masih terkunci",
        shot_size="medium", angle_family="side-on cross-section", camera_move="locked-off",
        camera_angle_reason="Penampang samping menunjukkan dua 'keadaan' sekaligus",
        camera_movement_reason="Kamera diam karena informasinya di warna & partikel",
        movement_start="otak redup", movement_end="separuh hangat, separuh biru",
        reveal_technique="none", assets=["ASSET_neuro:NEURO_brain", "ASSET_neuro:NEURO_path", "FX_dream:stream"], claims=["k02"],
        transition_intent="cut ke orbit kecil alarm", orientation_anchor="batang otak di bawah frame")),
    ("S11", 6.0, "VO11 hipotesis jaga bahaya", "Para peneliti nyangka, bagian otak nu tugasna jaga bahaya ikut hurung. Siaga pol! Tapi awak teu bisa kabur.", dict(
        subject="FX_alarm_glow di otak", focal_target="FX_alarm_glow",
        new_information="Skema 'alarm' oranye-merah lembut berdenyut; sinyal ke tubuh tetap terkunci",
        shot_size="close-up", angle_family="eye-level three-quarter", camera_move="small arc orbit",
        camera_angle_reason="¾ memperlihatkan alarm dan jalur ke tubuh sekaligus",
        camera_movement_reason="Orbit kecil memberi dimensi pada skema (satu-satunya orbit di sekuens)",
        movement_start="alarm di kiri frame", movement_end="alarm di tengah, jalur terkunci di bawah",
        reveal_technique="xray_orbit", reveal_reason="Menunjukkan hipotesis threat-activated vigilance sebagai skema, bukan anatomi pasti",
        geometry_visibility_strategy="Otak semi-transparan khusus shot; alarm emissive kecil (<= 3,5 W setara), tanpa label",
        assets=["ASSET_neuro:NEURO_brain", "FX_alarm_glow (baru)"], claims=["k08"],
        transition_intent="cut balik ke kamar (OTS)", orientation_anchor="bentuk otak utuh")),
    ("S12", 6.0, "VO12 KLIMAKS", "Otak nu keur ngimpi teh neangan jawaban: 'Bahayana di mana?'… terus ngagambar sorangan: sosok di pojok. INNAMAA SYUDUDUU!!", dict(
        subject="CHR_kid + aliran partikel ke pojok", focal_target="sosok yang terbentuk",
        new_information="Partikel mimpi mengalir dari kepala anak ke pojok dan MEMBENTUK sosok — sosok buatan otak sendiri",
        shot_size="medium", angle_family="over-the-shoulder", camera_move="reverse dolly reveal",
        camera_angle_reason="Dari belakang kepala anak, aliran partikel jelas bergerak dari kepala ke pojok",
        camera_movement_reason="Mundur pelan menampilkan sumber (kepala) dan hasil (sosok) dalam satu frame",
        movement_start="belakang kepala + awal aliran", movement_end="kepala + aliran + sosok utuh",
        reveal_technique="reverse_causality", reveal_reason="Klimaks: sebab (otak) dan akibat (sosok) terlihat bersamaan; beat INNAMAA SYUDUDUU!! + alis clay naik",
        assets=["SET_bedroom", "CHR_kid", "FX_dream:FX_ShadowFigure", "FX_dream:stream"], claims=["k07", "k08"],
        transition_intent="cut ke x-ray dada", orientation_anchor="pojok lemari & jendela")),
    ("S13A", 0, "VO13 dada beurat (1)", "Dada beurat oge sarua. Para peneliti nyangka, kusabab otot keur dikonci, napas karasa beurat — padahal otot napas mah tetep jalan.", dict(
        subject="CHR_kid_xray dada & diafragma", focal_target="diafragma",
        new_information="Penampang x-ray: bayangan berat menindih dada, otot tubuh terkunci lemas",
        shot_size="medium close-up", angle_family="side-on cross-section", camera_move="locked-off",
        camera_angle_reason="Penampang samping paling jelas untuk gerak napas",
        camera_movement_reason="Diam supaya gerak napas terbaca",
        movement_start="beban gelap di dada", movement_end="beban tetap, dada naik-turun pelan",
        reveal_technique="none", assets=["ASSET_xray:CHR_kid_xray", "FX_dream:chest_weight"], claims=["k09", "k03"],
        transition_intent="cut lebih dekat ke diafragma", orientation_anchor="siluet tubuh di kasur")),
    ("S13B", 0, 'VO13 dada beurat (2)', 'Napas karasa beurat — padahal otot napas mah tetep jalan.', dict(
        subject='diafragma CHR_kid_xray',
        focal_target='diafragma',
        new_information='Dekat ke diafragma: tetap naik-turun normal, bayangan berat memudar jadi sekadar rasa',
        shot_size='close-up',
        angle_family='top-down three-quarter x-ray',
        camera_move='slow dolly push',
        camera_angle_reason='Dari atas-samping, gerak napas dan memudarnya beban terbaca bersamaan',
        camera_movement_reason="Push pelan ke diafragma = 'padahal tetap jalan'",
        movement_start='dada + beban',
        movement_end='diafragma bergerak, beban hilang',
        reveal_technique='none',
        assets=['ASSET_xray:CHR_kid_xray', 'FX_dream:chest_weight'],
        claims=['k03', 'k09'],
        transition_intent='cut ke low angle (lega)',
        orientation_anchor='tulang rusuk skematik')),
    ("S14A", 0, "VO14 kabar alus", "Kabar alusna: sosok eta teu bisa nyabak maneh. Teu bahaya.", dict(
        subject="CHR_kid & sosok yang larut", focal_target="jari anak",
        new_information="Jari mulai bergerak, sosok di belakang larut",
        shot_size="close-up", angle_family="low-angle hero", camera_move="crane up",
        camera_angle_reason="Low angle = rasa lega/kuat setelah takut",
        camera_movement_reason="Naik dari tangan ke wajah mengikuti 'kendali kembali'",
        movement_start="jari di atas selimut", movement_end="wajah anak lega",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid", "FX_dream:FX_ShadowFigure"], claims=["k11"],
        transition_intent="cut ke wide kamar (lampu)", orientation_anchor="selimut berbintang")),
    ("S14B", 0, 'VO14 leungit sorangan', 'Biasana leungit sorangan, sababaraha detik nepi ka sababaraha menit.', dict(
        subject='kamar utuh, lampu meja menyala',
        focal_target='pojok yang kini kosong + lampu',
        new_information='Lampu meja menyala hangat pelan, pojok kosong: kejadian selesai sendiri',
        shot_size='wide',
        angle_family='high corner wide',
        camera_move='slow crane down',
        camera_angle_reason='Sudut tinggi dari sudut kamar memperlihatkan lampu, kasur, dan pojok sekaligus',
        camera_movement_reason='Turun pelan seiring cahaya menghangat = tenang kembali',
        movement_start='kamar biru gelap',
        movement_end='kamar hangat, pojok kosong',
        reveal_technique='none',
        assets=['SET_bedroom', 'CHR_kid'],
        claims=['k11'],
        transition_intent='cut ke medium wide (duduk)',
        orientation_anchor='lampu meja & jendela')),
    ("S14C", 0, "VO14 kalimat keamanan", "Mun sering pisan nepi ka sieun sare, carita ka dokter.", dict(
        subject="CHR_kid duduk di kasur", focal_target="CHR_kid",
        new_information="Anak duduk, kamar tenang dan hangat (tidak ada sosok)",
        shot_size="medium wide", angle_family="eye-level three-quarter", camera_move="locked-off",
        camera_angle_reason="Sudut netral dan tenang untuk kalimat keamanan",
        camera_movement_reason="Diam = tenang; kontras dengan shot sebelumnya",
        movement_start="anak duduk", movement_end="anak menarik napas lega",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid"], claims=["k12"],
        transition_intent="match-cut ke ECU mata (loop)", orientation_anchor="jendela & lampu meja")),
    ("S15", 6.0, "VO15 twist + loop", "Jadi… lain sosokna nu datang ka maneh. Maneh nu nyieun sosokna.", dict(
        subject="mata CHR_kid + pojok", focal_target="mata anak",
        new_information="Sisa partikel kembali masuk ke kepala; pojok kosong; frame akhir = komposisi S01 untuk loop",
        shot_size="extreme close-up", angle_family="profile macro", camera_move="slow dolly push",
        camera_angle_reason="Sama dengan S01 supaya loop ke awal mulus",
        camera_movement_reason="Push pelan berakhir tepat di framing S01 (frame 1)",
        movement_start="sedikit lebih lebar dari S01", movement_end="identik dengan frame pertama S01",
        reveal_technique="none", assets=["SET_bedroom", "CHR_kid", "FX_dream:stream"], claims=["k07"],
        transition_intent="loop: frame akhir menyambung ke frame 1 S01", orientation_anchor="jendela bercahaya bulan")),
]


# --- VO lock (2 Des 2026): cut times (s) from faster-whisper word timestamps of vo_ketindihan.mp3
# (postproduction/vo_alignment/whisper_words_raw.json). Each cut sits ~0.1 s before the first word of the shot.
VO_END = 106.92
CUTS = {"S01": 0.00, "S02": 3.74, "S03": 7.48, "S04": 13.16, "S05A": 20.50, "S05B": 26.40, "S06A": 31.00,
        "S06B": 36.94, "S07A": 41.34, "S07B": 45.84, "S08": 52.20, "S09": 55.30, "S10": 58.90, "S11": 66.06,
        "S12": 73.76, "S13A": 80.78, "S13B": 86.40, "S14A": 90.40, "S14B": 94.66, "S14C": 98.82, "S15": 102.38}
BEATS = {"S12": 80.22}   # "INNAMAA SYUDUDUU!!" onset (absolute s)
# What the VO actually says = postproduction/vo_alignment/shot_text.json (verbatim, listen-check pending), split per visual shot.
SPOKEN = {
    "S01": "Maneh hudang tengah malam. Awak gak bisa gerak.",
    "S02": "Terus di pojok kamar, aya nu nangtung. Ningalian maneh.",
    "S03": "Hayang ngajorowok, suara gak kaluar. Dada berasa berat, kayak aya nu neken.",
    "S04": "Naha nya, pas ketindihan sok aya sosok? Gak kabeh ngalamin, tapi banyak pisan nu ngerasa.",
    "S05A": "Sama ieu nu paling aneh. Kata hiji peneliti, banyak nu ngerasa itu bukan jelema.",
    "S05B": "Walaupun kelihatannya manusia, biasanya manusia nu nggak dikenal.",
    "S06A": "Ngaku weh: maneh pernah kan, belum liat nanaon, tapi udah yakin aya nu ngeliatin di pojok?",
    "S06B": "Rasa aya nu hadir datang heula, sosokna nanti.",
    "S07A": "Di Turki disebutnya Karabasan, di Italia Pandafeche,",
    "S07B": "di urang mah eureup-eureup. Beda nagara, tapi ceritanya mirip pisan. Kenapa bisa sarua?",
    "S08": "Al-qiththatu naa-imatun tahtas-sariir.",
    "S09": "Sebab nu bikin sarua: otak maneh sendiri.",
    "S10": "Pas ketindihan, otak udah hudang setengah, tapi setengahnya lagi masih mimpi. Otot masih dikunci lemes.",
    "S11": "Para peneliti nyangka, bagian otak yang tugasnya jaga bahaya ikut hurung. Siaga pol! Tapi awak gak bisa kabur.",
    "S12": "Otak nu keur ngimpi nyari jawaban: bahayanya di mana? Terus ngegambar sendiri diri… INNAMAA SYUDUDUU!!",
    "S13A": "Dada berat juga sarua. Para peneliti nyangka, soalnya otot lagi dikonci,",
    "S13B": "napas berasa berat, padahal otot napas mah tetep jalan.",
    "S14A": "Kabar bagusnya: sosok eta gak bisa nyabak maneh. Gak bahaya,",
    "S14B": "biasanya ilang sorangan, beberapa detik sampe ke beberapa menit.",
    "S14C": "Mun sering banget sampe sieun molor, cerita ke dokter.",
    "S15": "Jadi, lain sosokna nu datang ka maneh. Maneh nu nyieun sosokna!",
}


def main():
    shots, frame = [], 1
    order = [x[0] for x in SHOTS]
    assert order == list(CUTS), (order, list(CUTS))
    for k, (sid, _, beat, narr, f) in enumerate(SHOTS):
        t0 = CUTS[sid]
        t1 = CUTS[order[k + 1]] if k + 1 < len(order) else VO_END
        end = int(round(t1 * FPS))           # absolute frame (1-based) of the last frame
        n = end - frame + 1
        dur = round(n / FPS, 3)
        shot = {"id": sid, "start_frame": frame, "end_frame": frame + n - 1, "duration_s": dur,
                "vo_cut_s": [t0, t1], "beat": beat, "narration": narr, "vo_text_spoken_here": SPOKEN[sid]}
        if sid in BEATS:
            shot["beat_s"] = round(BEATS[sid] - t0, 3)
        shot.update(f)
        shot.setdefault("reveal_reason", "")
        shot.setdefault("geometry_visibility_strategy", "")
        shot.setdefault("scale_transition_strategy", "")
        shot.update({"camera": f"CAM_{sid}", "lens_mm_or_ortho": "32–38mm (9:16 aman) kecuali makro",
                     "fact_status": "verified/qualified - lihat research/claims.json",
                     "technical_qa": "Eevee 60 fps; f_at(sec); USE_VOLUME_HAZE=False; 9:16 safe area; tanpa overlay/teks; 1 shot = 1 MP4; tanpa gore/jumpscare",
                     "timing_status": "vo_locked (faster-whisper, 2 Des 2026)"})
        shots.append(shot)
        frame += n
    plan = {"project": "ketindihan-sosok", "fps": FPS, "resolution": [1080, 1920], "aspect": "9:16",
            "total_frames": frame - 1, "timing_status": "vo_locked",
            "render_engine": "BLENDER_EEVEE", "vo_audio": "vo_ketindihan.mp3",
            "asset_source": K, "shots": shots}
    out = ROOT / "shot_plan.json"
    out.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out}: {len(shots)} shots, {frame - 1} frames ({(frame - 1) / FPS:.1f}s)")


if __name__ == "__main__":
    main()
