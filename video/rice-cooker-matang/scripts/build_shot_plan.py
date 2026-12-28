import json, pathlib
OUT = pathlib.Path(r"D:\Anim\video\rice-cooker-matang\shot_plan.json")
FPS = 30
A = {
 "body": "rice_cooker_body (generic, front panel lamps cook/warm, lever button)",
 "pot": "inner_pot", "water": "water_stylized", "rice": "rice_grains", "steam": "steam_fx",
 "heater": "heater_plate", "sensor": "thermo_sensor (cap, magnetic disc, permanent magnet, spring, holding rod)",
 "switch": "lever_switch_contacts", "kitchen": "kitchen_set", "hand": "human_hand (reuse 02_human_hand.blend, inspect)",
 "heat": "heat_color_driver (shared temperature parameter)", "micro": "micro_water_set (scaled)", "grain_macro": "rice_grain_macro_set (scaled)",
}
S = []
def shot(beat, dur, vo, claims, new, size, angle, move, ang_r, mov_r, focal, m_start, m_end, assets, anim, trans,
         tech="none", tech_r="", vis="", scale="", anchor="", lens="50mm"):
    S.append(dict(beat=beat, dur=dur, narration=vo, claims=claims, new_information=new, purpose=new,
        shot_size=size, angle_family=angle, camera_move=move, camera_angle_reason=ang_r, camera_movement_reason=mov_r,
        focal_target=focal, movement_start=m_start, movement_end=m_end, assets=[A[a] for a in assets],
        animation=anim, transition_intent=trans, reveal_technique=tech, reveal_reason=tech_r,
        geometry_visibility_strategy=vis, scale_transition_strategy=scale, orientation_anchor=anchor or "rice cooker body / pot bottom visible as landmark",
        lens_mm_or_ortho=lens))

shot("hook",3.5,"Setiap hari, rice cooker memasak nasi untuk kita.",[],
 "Benda yang familiar: rice cooker di meja dapur, uap keluar dari lubang tutup.",
 "wide","wide-established","locked",
 "Eye-level wide memberi konteks dapur rumah Indonesia sebelum masuk ke detail.","Diam agar penonton langsung mengenali benda; gerak datang dari uap.",
 "rice cooker body","Rice cooker di sepertiga bawah frame, meja dan dinding dapur terlihat","Sama (locked)",
 ["kitchen","body","steam"],"Uap mengepul pelan dari ventilasi tutup; lampu cook menyala.","Cut ke panel depan mengikuti arah pandang ke lampu.", lens="35mm")
shot("hook",3.0,'Lalu tiba-tiba, lampunya pindah ke "hangat".',["C4"],
 "Kejadian yang dipertanyakan: lampu cook padam, lampu warm menyala.",
 "close-up","eye-level-three-quarter","slow-dolly-in",
 "Tiga perempat ke panel depan supaya tuas dan dua lampu terbaca.","Push-in pelan membangun antisipasi tepat sebelum lampu berganti.",
 "front panel lamps","Panel depan medium close, dua lampu dan tuas","Lampu warm memenuhi pusat frame",
 ["body"],"Pada ~60% durasi: lampu cook padam, lampu warm menyala; tuas sedikit naik (diegetik, tanpa teks).","Cut ke low-angle hero; SFX klik di CapCut (efek, bukan klaim).", lens="85mm")
shot("question",2.0,"Padahal, rice cooker tidak punya mata.",[],
 "Membingkai rice cooker sebagai 'tokoh' yang tidak bisa melihat isi panci.",
 "medium","low-angle-hero","lateral-truck",
 "Low angle membuat benda kecil terasa seperti tokoh utama.","Truck lateral memberi parallax lembut ke badan cooker yang mulus tanpa 'mata'.",
 "rice cooker lid","Cooker di kiri frame, sedikit dari bawah","Cooker di tengah, uap di atas",
 ["kitchen","body","steam"],"Lampu warm menyala stabil.","Cut ke top-down.", lens="28mm")
shot("question",2.5,"Jadi, bagaimana ia tahu nasinya sudah matang?",[],
 "Tutup terbuka: nasi matang terlihat; menimbulkan pertanyaan inti.",
 "medium","top-down","overhead-drop-in",
 "Top-down menunjukkan isi panci yang tidak bisa 'dilihat' cooker.","Drop-in pelan mengikuti tutup yang terbuka, menuju nasi.",
 "rice surface in pot","Tutup tertutup dilihat dari atas","Nasi matang mengepul memenuhi frame",
 ["body","pot","rice","steam"],"Tutup berengsel terbuka, uap menyembur lalu menipis.","Match-cut bentuk lingkaran panci ke penampang samping.", lens="50mm")
shot("water_brake",3.0,"Rahasianya ada pada air.",["C1"],
 "Penampang: panci berisi beras dan air di atas pemanas; posisi semua bagian terlihat.",
 "medium","side-on-cross-section","slow-dolly-in",
 "Side-on cutaway menunjukkan hubungan air, beras, panci dan pemanas sekaligus.","Push-in mengarahkan mata ke lapisan air di dasar panci.",
 "water layer above rice","Seluruh cooker terpotong setengah, ortografis-ish","Dasar panci dan air di tengah frame",
 ["body","pot","water","rice","heater","heat"],"Waktu dimundurkan ke awal masak: air di atas beras, gelembung mulai muncul.","Cut masuk ke skala gelembung.",
 tech="xray_orbit", tech_r="Kulit luar cooker memudar untuk menunjukkan bahwa yang 'dirasakan' cooker adalah dasar panci dan air, bukan nasi.",
 vis="Override material per-shot: shell luar alpha-fade + boolean cutaway non-destruktif pada salinan linked; aset sumber tidak diubah.", lens="50mm")
shot("water_brake",3.5,"Saat air mendidih, panasnya tidak bisa naik lagi.",["C1"],
 "Di dalam air dekat dasar panci: gelembung uap terbentuk dan naik; panas dipakai untuk membuat uap.",
 "extreme-macro","inside-object","forward-flythrough",
 "Kamera di dalam air menunjukkan gelembung lahir di dasar panci — sesuatu yang tidak bisa dilihat dari luar.","Maju pelan bersama gelembung yang naik, memberi rasa 'berada di sana'.",
 "bubbles forming on pot bottom","Dekat permukaan logam dasar panci","Mengikuti satu gelembung naik",
 ["micro","heat"],"Gelembung nukleasi dari dasar, naik; warna panas dasar panci konstan.","Cut ke profil dasar panci (anchor).",
 tech="micro_flythrough", tech_r="Skala gelembung membuat ide 'panas jadi uap, bukan jadi lebih panas' terlihat.",
 vis="Set mikro terpisah (micro_water_set) dengan material air volumetrik ringan; tanpa menembus geometri opaque.",
 scale="Match-cut dari dasar panci SHOT_05: posisi dan warna dasar panci dicocokkan di set berskala besar.", lens="24mm")
shot("water_brake",3.0,"Sekuat apa pun pemanasnya, air menahan panasnya di situ.",["C1"],
 "Pemanas menyala terang, tapi warna panas dasar panci tetap sama.",
 "close-up","profile-macro","locked",
 "Profil dasar panci + pemanas memperlihatkan sebab (pemanas) dan akibat (suhu tetap) dalam satu bingkai.","Locked-off agar perbandingan warna panas terbaca jelas setelah shot bergerak.",
 "pot bottom / heater interface","Profil dasar panci dan pemanas","Sama (locked)",
 ["pot","water","heater","heat"],"Pemanas berdenyut lebih terang; heat_color dasar panci dikunci di nilai 'mendidih'.","Cut ke butir beras.",
 anchor="Profil dasar panci sebagai landmark setelah flythrough")
shot("water_gone",2.5,"Pelan-pelan, beras menyerap airnya.",["C2"],
 "Butir beras membengkak menyerap air.",
 "extreme-macro","diagonal-reveal","follow-target",
 "Diagonal macro memperlihatkan butir membesar terhadap butir di sebelahnya.","Kamera mengikuti satu butir yang mengembang perlahan.",
 "single rice grain","Butir beras kecil terendam","Butir lebih besar, air di sekitarnya menipis",
 ["grain_macro"],"Shape key butir beras membesar; level air turun.","Cut ke top-down uap.",
 tech="extreme_macro_track", tech_r="Menunjukkan ke mana air 'pergi' sebagian: masuk ke beras.", lens="100mm")
shot("water_gone",2.5,"Sisa airnya berubah jadi uap.",["C2"],
 "Uap naik dan keluar lewat ventilasi; level air terlihat turun.",
 "medium","high-angle","crane-up",
 "High angle dari dalam cooker (cutaway) menunjukkan uap meninggalkan panci.","Crane naik mengikuti uap sampai ventilasi tutup.",
 "steam column","Permukaan air/beras di dalam panci","Ventilasi tutup dan uap keluar",
 ["body","pot","rice","steam","water"],"Time-lapse: level air turun; uap naik ke ventilasi.","Cut ke penampang samping saat air habis.",
 vis="Tutup cutaway sama seperti SHOT_05.", lens="35mm")
shot("water_gone",3.0,"Saat air habis, dasar panci mulai jadi lebih panas.",["C2"],
 "Air habis → warna panas dasar panci naik untuk pertama kali.",
 "close-up","side-on-cross-section","tilt-down",
 "Kembali ke penampang yang sama dengan SHOT_05 agar perubahan suhu jelas terhadap acuan.","Tilt turun dari beras ke dasar panci mengikuti 'kemana panas pergi'.",
 "pot bottom heat colour","Beras tanpa air di atas","Dasar panci dengan warna panas naik",
 ["body","pot","rice","heater","heat"],"Lapisan air terakhir hilang; heat_color dasar panci naik dari 'mendidih' ke 'lebih panas'.","Pull-through ke bawah dasar panci.",
 anchor="Komposisi penampang sama dengan SHOT_05")
shot("sensor",3.0,"Nah, di bawah panci ada penjaga kecil.",["C3"],
 "Lokasi sensor: tonjolan kecil di tengah pemanas yang menekan dasar panci.",
 "close-up","under-object","pull-through-cutaway",
 "Dari bawah panci, sensor terlihat menempel di tengah pelat pemanas.","Kamera menembus (lewat cutaway) pelat pemanas menuju sensor.",
 "thermo_sensor cap","Dasar panci dari samping","Sensor di tengah, dasar panci di atas frame",
 ["pot","heater","sensor","heat"],"Cutaway pelat pemanas terbuka melingkar mengikuti kamera.","Cut ke tampilan terurai sensor.",
 tech="interior_pov", tech_r="Penonton tidak pernah melihat bagian bawah panci; ini memperkenalkan tempat 'penjaga'.",
 vis="Boolean cutaway animasi di salinan heater_plate khusus shot; near-clip dicek supaya kamera tidak menembus mesh.", lens="35mm")
shot("sensor",3.0,"Isinya magnet dan sepotong logam khusus.",["C3"],
 "Bagian sensor terurai: tutup, logam khusus, magnet, per, batang penahan.",
 "medium","isometric-exploded","pedestal-up",
 "Isometrik menunjukkan urutan susunan bagian tanpa tumpang tindih.","Pedestal naik menyusuri bagian dari bawah (per) ke atas (logam khusus).",
 "exploded sensor stack","Per di bawah frame","Logam khusus dan tutup di atas",
 ["sensor"],"Bagian terurai keluar sepanjang sumbu, berhenti dengan jarak rapi.","Bagian merapat kembali; cut ke penampang sensor.",
 tech="exploded_flight", tech_r="Memperkenalkan dua tokoh mekanisme: magnet dan logam khusus.",
 vis="Explode controller di rig sensor; hanya transform, tanpa ubah mesh.", lens="ortho")
shot("sensor",3.5,"Selama panci belum terlalu panas, magnet menempel erat ke logam itu.",["C3"],
 "Keadaan awal: magnet menempel ke logam khusus melawan tarikan per.",
 "extreme-macro","side-on-cross-section","locked",
 "Penampang samping menunjukkan per teregang dan magnet menempel.","Locked agar keadaan 'tertahan' terasa stabil.",
 "magnet-to-disc contact","Penampang sensor","Sama (locked)",
 ["sensor","heat"],"Per sedikit bergetar menahan; tidak ada gerak lain.","Cut ke front-on, panas mulai merambat.", lens="ortho")
shot("trigger",3.0,"Saat dasar panci makin panas, logam itu berhenti tertarik magnet.",["C3"],
 "Panas merambat dari dasar panci ke logam khusus; logam berubah warna panas.",
 "close-up","front-on-symmetry","slow-dolly-in",
 "Front-on simetris menekankan satu momen perubahan di tengah frame.","Push-in pelan menuju garis kontak magnet dan logam.",
 "magnetic disc","Sensor penuh di frame","Garis kontak magnet-logam di tengah",
 ["sensor","pot","heat"],"heat_color merambat dari tutup sensor ke logam khusus; tepat di ujung shot, celah sangat tipis muncul.","Freeze dan orbit di momen lepas.", lens="85mm")
shot("trigger",3.5,"Magnetnya lepas, lalu ditarik turun oleh per.",["C4"],
 "Momen lepas dibekukan, lalu per menarik magnet turun.",
 "close-up","rear-three-quarter","small-orbit",
 "Mengitari momen lepas memperlihatkan celah dari beberapa sisi.","Orbit kecil saat waktu beku, lalu waktu jalan lagi.",
 "gap between magnet and disc","Celah tipis, waktu beku","Magnet turun bersama batang, per memendek",
 ["sensor","heat"],"Freeze 1.5 s, lalu resume: per menarik magnet + batang turun.","Cut ikuti batang ke kontak sakelar.",
 tech="bullet_time_orbit", tech_r="Momen paling penting berlangsung sangat cepat; membekukannya membuat sebab-akibat terlihat.", lens="50mm")
shot("trigger",3.0,"Tarikan itu memutus listrik untuk memasak.",["C4"],
 "Batang yang turun menggerakkan tuas dan membuka kontak; aliran ke pemanas masak berhenti.",
 "medium","diagonal-reveal","follow-target",
 "Diagonal menunjukkan rantai batang → tuas → kontak dalam satu garis.","Mengikuti jejak aliran listrik skematis sampai berhenti di kontak terbuka.",
 "switch contacts","Batang sensor turun","Kontak terbuka, pemanas meredup",
 ["sensor","switch","heater"],"Tracer skematis (bukan elektron literal) mengalir lalu berhenti saat kontak terbuka; pemanas meredup.","Match-cut ke panel depan (lampu).",
 tech="signal_follow", tech_r="Menghubungkan gerak mekanis kecil dengan akibat besar: pemanas mati.",
 vis="Shell bawah cooker disembunyikan per-shot; tracer berupa kurva emisi tipis, diberi catatan skematis.", lens="35mm")
shot("result",2.0,"Rice cooker pun pindah ke mode hangat.",["C4"],
 "Kembali ke dunia nyata: lampu warm menyala — kejadian awal kini terjelaskan.",
 "close-up","eye-level-three-quarter","locked",
 "Sama dengan SHOT_02 agar penonton menghubungkan mekanisme dengan kejadian awal.","Locked sebagai jangkar setelah rangkaian shot bergerak.",
 "warm lamp","Panel depan, lampu warm","Sama (locked)",
 ["body"],"Lampu warm menyala; tuas di posisi naik.","Pullback multi-skala.", lens="85mm",
 anchor="Komposisi identik SHOT_02 (callback)")
shot("conclusion",4.5,"Jadi, rice cooker tidak melihat nasi. Ia hanya menunggu airnya habis.",["C1","C2","C3","C4"],
 "Ringkasan skala: dari sensor kecil keluar ke panci, cooker, lalu dapur.",
 "wide","diagonal-reveal","dolly-out",
 "Pullback diagonal merangkum semua lapisan dalam satu gerakan.","Dolly-out kontinu dari sensor ke dapur menyatukan mikro dan makro.",
 "sensor → whole cooker","Sensor close-up (cutaway)","Cooker utuh di dapur, cutaway menutup",
 ["sensor","pot","body","kitchen","heat"],"Cutaway menutup kembali seiring kamera mundur.","Cut ke over-the-shoulder tangan.",
 tech="multiscale_pullback", tech_r="Menutup penjelasan: benda kecil di bawah panci yang membuat keputusan.",
 vis="Cutaway dianimasikan menutup; shell kembali opaque sebelum frame terakhir.",
 scale="Satu set skala nyata; detail sensor diperbesar via instance ber-LOD, kamera mundur dengan easing, tanpa zoom lensa.", lens="35mm")
shot("callback",3.0,"Itulah sebabnya, untuk masak lagi, kamu menekan tombolnya.",["C5"],
 "Tangan menekan tuas masak — tindakan sehari-hari yang kini punya arti.",
 "medium","over-the-shoulder","slow-truck-in",
 "Over-the-shoulder menempatkan penonton sebagai orang yang menekan tombol.","Truck-in pelan bersama tangan yang mendekat.",
 "lever button","Bahu dan tangan mendekati cooker","Jari menekan tuas, lampu cook menyala",
 ["kitchen","body","hand"],"Tangan menekan tuas turun; lampu cook menyala.","Cut ke X-ray sensor di dalam.", lens="50mm")
shot("callback",3.0,"Tombol itu mendorong magnet menempel kembali.",["C5"],
 "Di dalam: tuas mendorong batang naik, magnet menempel lagi ke logam khusus — siklus siap mulai.",
 "close-up","side-on-cross-section","locked",
 "Penampang yang sama dengan SHOT_13 menutup siklus secara visual.","Locked agar akhir terasa tenang dan jelas.",
 "magnet-to-disc contact","Magnet di bawah, per memendek","Magnet menempel, per teregang (sama dengan SHOT_13)",
 ["sensor","switch"],"Batang naik, magnet menempel; heat_color kembali dingin.","Akhir; CapCut mengatur fade/ending.",
 tech="xray_orbit", tech_r="Menunjukkan bagian dalam yang bergerak saat tombol ditekan dari luar.",
 vis="Shell cooker override alpha per-shot; tanpa ubah aset sumber.", lens="ortho",
 anchor="Komposisi identik SHOT_13")

frame = 1
shots = []
for i, s in enumerate(S, 1):
    n = round(s.pop("dur") * FPS)
    s = {"id": f"SHOT_{i:02d}", "start_frame": frame, "end_frame": frame + n - 1, **s}
    s["camera"] = f"CAM_SHOT_{i:02d} (new shot camera; target empty TGT_SHOT_{i:02d})"
    s["fact_status"] = "claims " + (", ".join(s["claims"]) if s["claims"] else "none (observation/framing)") + " — see research/claims.json"
    s["qa"] = "9:16 safe area; focal target readable at phone size; no baked text/arrows; Eevee only"
    s["timing_status"] = "provisional (no VO recorded)"
    s["subject"] = s["focal_target"]
    s["camera_rig"] = s["camera"]
    s["technical_qa"] = s["qa"] + ("; check near-clip and cutaway timing" if s["reveal_technique"] != "none" else "")
    s["cinematic_qa"] = "New information readable within first second; movement eased, no overshoot"
    if s["reveal_technique"] != "none":
        s["scientific_disclaimer"] = "Stylized explanatory visualization, not a photo of a real product interior"
    frame += n
    shots.append(s)
plan = {"fps": FPS, "total_frames": frame - 1, "resolution": [1080, 1920], "render_engine": "Eevee",
        "timing_status": "provisional until VO is recorded and aligned", "shots": shots}
OUT.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(shots), "shots,", frame - 1, "frames,", (frame - 1) / FPS, "s")
