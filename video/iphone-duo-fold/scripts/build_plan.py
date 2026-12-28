"""Story/plan stage for iphone-duo-fold: writes project_brief.json, script/voiceover_id.md, shot_plan.json and updates
research/claims.json shot_ids. Timing is PROVISIONAL (about 2.4 spoken words per second) until a real voice-over exists.
Run: python scripts/build_plan.py"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1]
FPS = 30
WPS = 2.4  # Indonesian narration pace measured on the crash-detection VO (159 words / 68.9 s = 2.3); provisional

DUO, HINGE, LAYERS, HAND = "duo_exterior_v2", "hinge_concept_v2", "fold_layers_concept_v2", "Assets/02_human_hand.blend (user model; append, do not recreate)"
CONCEPT = "Ilustrasi konseptual: Apple tidak merilis bentuk dalam engsel atau tebal lapisan."

# id, beat, narration, claims, assets, controls (start -> end), shot_size, angle_family, camera_move, movement_family,
# focal_target, subject, new_information, angle_reason, move_reason, move_start, move_end, lens, reveal, reveal_reason,
# visibility, scale, transition, anchor, viz, min_seconds
S = [
    ("hook", "Ini iPhone Duo. Layarnya bisa dibuka dan dilipat seperti buku.", ["duo-01"], [DUO, HAND],
     {"fold": [0.6, 0.0], "inner_glow": [1.2, 1.2]}, "medium", "low-angle hero", "dolly-push", "dolly",
     "ANCHOR_Hinge", "Tangan membuka iPhone Duo dari setengah terlipat sampai rata", "Ponsel ini bisa dilipat",
     "Sudut rendah membuat ponsel terasa besar dan menjadi tokoh utama", "Dorongan pelan mengikuti gerak membuka, berhenti saat layar rata",
     "Ponsel setengah terlipat di tangan, engsel di tengah bawah bingkai", "Layar rata memenuhi dua pertiga bingkai", "50",
     "none", "", "", "", "Potong langsung ke tampak atas tepat saat layar rata", "Tangan dan dua paruh layar", "illustrative", 0),
    ("question", "Coba lihat bagian tengahnya, tempat layar ditekuk.", [], [DUO],
     {"fold": [0.0, 0.0]}, "close-up", "high-angle over-table", "lateral-truck", "truck",
     "DUO_HingeStrip", "Garis tengah layar di atas engsel", "Ada satu bagian layar yang harus ikut melengkung",
     "Dari atas, garis lipat terlihat lurus dari ujung ke ujung", "Geser menyusuri garis lipat agar mata mengikuti panjangnya",
     "Garis lipat masuk dari bawah bingkai", "Garis lipat keluar di atas bingkai", "65",
     "none", "", "", "", "Potong ke tampak tiga perempat saat garis lipat di tengah", "Dua paruh layar kiri-kanan", "illustrative", 0),
    ("question", "Kenapa layarnya tidak pecah saat dilipat?", [], [DUO],
     {"fold": [0.5, 0.5]}, "medium", "eye-level three-quarter", "small-orbit", "orbit",
     "CAM_Target_Duo", "Ponsel membeku setengah terlipat", "Pertanyaan utama video: layar melengkung tapi utuh",
     "Tiga perempat menunjukkan dua paruh dan sudut lipatnya sekaligus", "Busur kecil di sekitar momen yang dibekukan memberi waktu untuk bertanya",
     "Paruh kiri di depan", "Paruh kanan di depan, engsel menghadap kamera", "45",
     "bullet_time_orbit", "Membekukan momen lipat supaya penonton fokus pada bagian yang melengkung", "", "",
     "Potong ke tampak samping yang diam sebagai jangkar arah", "Engsel tetap di tengah bingkai", "illustrative", 0),
    ("map", "Rahasianya ada di dua tempat: engsel, dan lapisan layarnya.", [], [DUO],
     {"fold": [0.5, 0.5]}, "medium", "side-on cross-section", "locked", "locked",
     "ANCHOR_Hinge", "Ponsel dari samping, bentuk V terbuka", "Dua tempat yang akan dijelajahi: engsel di bawah dan layar di dalam V",
     "Dari samping, engsel dan tebal layar terlihat dalam satu bingkai", "Kamera diam setelah busur; jangkar arah sebelum pindah skala",
     "Bentuk V di tengah", "Sama (diam)", "60",
     "none", "", "", "", "Cocokkan bentuk tabung engsel dengan penutup engsel besar di shot berikut (portal di CapCut)", "Tabung engsel di bawah bingkai", "illustrative", 0),
    ("hinge", "Engsel ini dibuat dari lebih dari seratus bagian kecil.", ["duo-02"], [HINGE],
     {"fold": [0.0, 0.0]}, "wide", "top-down orthographic", "crane-down", "pedestal",
     "CAM_Target_Hinge", "Model engsel besar terbuka, roda gigi dan penopang terlihat", "Engsel bukan satu batang, tapi banyak bagian",
     "Dari atas, banyak bagian terlihat berjajar tanpa saling menutupi", "Turun dari jauh ke dekat menunjukkan jumlah bagian",
     "Penutup engsel memenuhi bingkai seperti tabung engsel shot 4", "Seluruh deretan roda gigi dan magnet terlihat", "35",
     "portal_matchcut", "Menghubungkan tabung engsel kecil dengan model engsel besar yang bisa dibedah",
     "Set terpisah: hinge_concept_v2 diskalakan besar; ponsel tidak terlihat", "Pindah skala lewat bentuk tabung yang sama, dipotong di CapCut",
     "Potong langsung", "Penutup engsel setengah lingkaran di bawah", "conceptual", 0),
    ("hinge", "Saat ponsel terbuka, engsel menahan bagian tengah layar tetap rata.", ["duo-02"], [HINGE],
     {"fold": [0.0, 0.0]}, "medium", "side-on orthographic", "locked", "locked",
     "HINGE_CentreSupport", "Penopang tengah terangkat rata dengan dua pelat", "Bagian tengah ditopang supaya rata saat terbuka",
     "Tampak samping agak tinggi memperlihatkan permukaan rata dari kiri ke kanan", "Diam supaya garis rata mudah dinilai",
     "Pelat kiri, penopang, pelat kanan dalam satu garis", "Sama (diam)", "ortho",
     "none", "", "Cutaway khusus shot: sembunyikan kedua tutup ujung (HINGE_CoverCap_S/N) dan semua roda gigi beserta giginya (HINGE_Gear_*, HINGE_Tooth_*) di scene shot ini saja, agar permukaan rata pelat-penopang-pelat terbaca; roda gigi sudah tampil di SHOT_05 dan SHOT_07. File aset tidak diubah", "", "Potong ke makro roda gigi", "Penutup engsel di bawah", "conceptual", 0),
    ("hinge", "Saat ditutup, bagian-bagian ini ikut bergerak bersama.", ["duo-02"], [HINGE],
     {"fold": [0.0, 1.0]}, "extreme-macro", "profile macro", "follow-target", "follow",
     "HINGE_Gear_L1", "Pasangan roda gigi emas dan perak di ujung engsel berputar berlawanan saat engsel menutup", "Kedua sisi engsel bergerak serempak",
     "Profil makro memperlihatkan gigi yang saling mengait", "Kamera mengikuti pasangan gigi tengah dengan batas kecepatan",
     "Gigi saling kait di tengah bingkai, pelat rata", "Pelat tegak, gigi masih saling kait", "85",
     "extreme_macro_track", "Gigi saling kait hanya terbaca dari dekat", "", "",
     "Potong ke magnet saat pelat hampir tegak", "Sumbu roda gigi", "conceptual", 0),
    ("hinge", "Ada juga magnet yang membantu ponsel menutup.", ["duo-03"], [HINGE],
     {"fold": [0.7, 1.0], "magnet_glow": [0.0, 1.5]}, "close-up", "low-angle hero", "dolly-push", "dolly",
     "ANCHOR_PlateEdge_R", "Deretan magnet di ujung pelat saling mendekat dan menyala lembut", "Magnet ikut membantu menutup",
     "Dari bawah, dua deret magnet terlihat bertemu", "Dorongan pelan sampai magnet berhadapan",
     "Dua tepi pelat dengan celah lebar", "Magnet berhadapan, celah kecil", "50",
     "none", "", "", "", "Potong ke ponsel tertutup dari belakang", "Ujung pelat", "conceptual", 0),
    ("hinge", "Penutup engselnya dibuat dengan printer 3D, dari titanium daur ulang.", ["duo-04"], [DUO],
     {"fold": [1.0, 1.0]}, "extreme-macro", "rear 3/4", "lateral-truck", "truck",
     "DUO_HingeCover", "Penutup engsel titanium pada ponsel tertutup, cahaya miring", "Bahan penutup engsel",
     "Dari belakang serong, tekstur logam terkena cahaya miring", "Geser menyusuri penutup memperlihatkan permukaannya",
     "Ujung bawah penutup", "Ruas tengah penutup", "90",
     "none", "", "", "", "Potong ke ponsel terbuka untuk pindah ke layar", "Ponsel tertutup", "illustrative", 0),
    ("layers", "Sekarang, intip layarnya dari samping.", [], [DUO],
     {"fold": [0.0, 0.0]}, "extreme-macro", "eye-level three-quarter", "dolly-push", "dolly",
     "ANCHOR_ScreenCenter_R", "Kamera mendekati tepi layar sampai tebalnya memenuhi bingkai", "Kita masuk ke dalam tebal layar",
     "Sejajar permukaan layar agar tepinya terlihat sebagai garis", "Dorongan masuk mengantar perpindahan skala",
     "Ponsel terbuka, tepi layar di tengah", "Tepi layar memenuhi bingkai", "50",
     "micro_flythrough", "Lapisan terlalu tipis untuk dilihat tanpa pindah ke model besar",
     "Akhir shot berpindah ke set fold_layers_concept_v2 (set terpisah)", "Potong cocok: tepi layar ponsel -> potongan lapisan besar dengan arah dan warna sama",
     "Potong cocok di CapCut ke potongan lapisan", "Tepi layar horizontal", "illustrative", 0),
    ("layers", "Ternyata, layarnya bukan satu lembar. Ada banyak lapisan tipis.", ["duo-05", "duo-07"], [LAYERS],
     {"fold": [0.0, 0.0]}, "close-up", "profile macro", "pedestal-up", "pedestal",
     "ANCHOR_FoldCentre", "Potongan tumpukan lapisan rata", "Layar terdiri dari banyak lapisan",
     "Profil memperlihatkan semua lapisan sebagai garis berwarna", "Naik pelan memperlihatkan lapisan satu per satu",
     "Lapisan bawah di tengah bingkai", "Seluruh tumpukan terlihat", "55",
     "none", "", "", "", "Potong langsung", "Tumpukan horizontal", "conceptual", 0),
    ("layers", "Paling bawah ada pelat titanium. Paling atas ada lapisan pelindung.", ["duo-07"], [LAYERS],
     {"fold": [0.0, 0.0]}, "medium", "diagonal reveal", "tilt", "pan-tilt",
     "FOLD_TitaniumPlate", "Pelat titanium sikat di bawah, pelindung buram di atas", "Lapisan terbawah dan teratas",
     "Diagonal memperlihatkan permukaan atas dan sisi potongan sekaligus", "Mendongak dari bawah ke atas mengikuti urutan kalimat",
     "Pelat titanium", "Lapisan pelindung", "45",
     "none", "", "", "", "Potong ke tampak lurus", "Tumpukan diagonal", "conceptual", 0),
    ("layers", "Di atas dan di bawah panel layar, ada kaca yang sangat kuat.", ["duo-05"], [LAYERS],
     {"fold": [0.0, 0.0], "panel_glow": [1.0, 1.0]}, "close-up", "front-on symmetry", "locked", "locked",
     "FOLD_FoldingPanel", "Panel biru menyala di antara dua kaca cyan", "Panel dilindungi kaca di kedua sisi",
     "Simetris lurus: panel di tengah, kaca di atas dan bawahnya", "Diam supaya urutan lapisan mudah dibaca",
     "Panel di tengah", "Sama (diam)", "ortho",
     "none", "", "", "", "Potong ke makro lem", "Panel biru di tengah", "conceptual", 0),
    ("layers", "Di antara lapisan, ada lem khusus.", ["duo-06"], [LAYERS],
     {"fold": [0.0, 0.0], "adhesive_glow": [0.6, 2.0]}, "extreme-macro", "profile macro", "locked", "locked",
     "FOLD_Adhesive_2", "Lapisan lem amber menyala pelan", "Ada lem di antara lapisan",
     "Profil sangat dekat agar lapisan lem yang tipis terlihat", "Diam; yang bergerak hanya nyala lem",
     "Lem redup", "Lem menyala", "85",
     "none", "", "", "", "Potong ke tampak samping lebar", "Lapisan lem horizontal", "conceptual", 0),
    ("layers", "Lem ini membuat lapisan bisa bergeser sedikit saat layar dilipat.", ["duo-06"], [LAYERS],
     {"fold": [0.0, 1.0]}, "wide", "side-on orthographic", "locked", "locked",
     "ANCHOR_FoldCentre", "Tumpukan melengkung dari rata sampai bentuk U", "Saat dilipat, lapisan bergeser satu sama lain",
     "Tampak samping lurus: seluruh lengkungan dan ujung lapisan dalam satu bingkai", "Diam; mekanisme penting butuh pandangan stabil",
     "Tumpukan rata", "Tumpukan bentuk U, ujung kanan bertingkat", "ortho",
     "none", "", "", "", "Potong ke ujung lapisan", "Ujung kiri tetap rata", "conceptual", 4.5),
    ("layers", "Lihat ujungnya. Tiap lapisan bergeser tidak sama jauh.", ["duo-06"], [LAYERS],
     {"fold": [1.0, 1.0]}, "close-up", "diagonal reveal", "dolly-along", "truck",
     "FOLD_PolymerCover", "Ujung kanan lapisan bertingkat seperti tangga, garis penanda tidak lagi sejajar", "Besar geseran berbeda per lapisan",
     "Diagonal memperlihatkan tangga ujung lapisan", "Menyusuri ujung dari lapisan dalam ke luar",
     "Ujung lapisan dalam", "Ujung lapisan luar", "60",
     "none", "", "", "", "Potong ke tampak atas", "Lengkungan U di belakang", "conceptual", 0),
    ("analogy", "Mirip halaman buku tebal yang ditekuk. Halamannya ikut bergeser.", ["duo-06"], [LAYERS],
     {"fold": [1.0, 0.0]}, "medium", "high-angle over-table", "locked", "locked",
     "ANCHOR_FoldCentre", "Tumpukan dibuka kembali: garis penanda kembali sejajar", "Geseran itu kembali saat layar dibuka, seperti halaman buku",
     "Dari atas serong, permukaan atas dan ujung semua lapisan terlihat bersama sehingga garis penanda bisa dibandingkan", "Diam; perubahan ada pada lapisan",
     "Bentuk U, garis tidak sejajar", "Rata, garis sejajar lagi", "ortho",
     "reverse_causality", "Membuka kembali lipatan memperlihatkan bahwa geseran bisa kembali", "", "",
     "Potong ke lipatan dari dekat", "Garis penanda vertikal", "illustrative", 0),
    ("result", "Karena bisa bergeser, layar tidak terlalu tegang saat ditekuk.", ["duo-06"], [LAYERS],
     {"fold": [0.0, 1.0]}, "close-up", "rear 3/4", "dolly-pull", "dolly",
     "FOLD_FoldingPanel", "Lengkungan panel dari belakang serong sambil menekuk", "Akibat geseran: tarikan pada layar berkurang",
     "Dari belakang serong, panel biru di tengah lengkungan terlihat utuh", "Mundur pelan memperlihatkan lengkungan penuh",
     "Panel di tengah lengkungan", "Seluruh bentuk U", "55",
     "none", "", "", "", "Potong ke ponsel menutup (kembali ke dunia nyata)", "Lengkungan U", "conceptual", 0),
    ("resolution", "Jadi, engsel dan lapisan yang bisa bergeser bekerja bersama.", ["duo-02", "duo-06"], [DUO],
     {"fold": [0.0, 1.0]}, "medium", "eye-level three-quarter", "locked", "locked",
     "CAM_Target_Duo", "Ponsel menutup penuh, strip layar melengkung di engsel", "Dua rahasia bekerja dalam satu gerakan",
     "Tiga perempat setinggi mata: kembali ke sudut yang akrab", "Diam supaya gerak menutup jelas",
     "Ponsel terbuka", "Ponsel tertutup", "50",
     "none", "", "", "", "Potong ke tangan memegang ponsel", "Engsel di bawah tengah", "illustrative", 0),
    ("resolution", "Itulah rahasia layar yang bisa dilipat.", [], [DUO, HAND],
     {"fold": [1.0, 1.0]}, "wide", "wide establishing", "dolly-pull", "dolly",
     "CAM_Target_Duo", "Tangan memegang ponsel tertutup", "Kembali ke benda sehari-hari",
     "Lebar: ponsel kembali kecil di tangan", "Mundur menutup cerita",
     "Ponsel tertutup di tangan, dekat", "Tangan dan ponsel di tengah, ruang kosong di atas", "40",
     "none", "", "", "", "Akhir video", "Tangan", "illustrative", 0),
]

claims = json.loads((P / "research/claims.json").read_text(encoding="utf-8"))
known = {c["id"]: c for c in claims["claims"]}
shots, frame = [], 1
for i, s in enumerate(S, 1):
    (beat, text, cids, assets, controls, size, angle, move, mfam, focal, subject, info, a_reason, m_reason, m_start, m_end, lens,
     reveal, r_reason, vis, scale, trans, anchor, viz, min_s) = s
    for c in cids:
        assert known[c]["status"] == "verified", c
    secs = max(len(text.split()) / WPS + 0.25, min_s, 2.4)
    n = round(secs * FPS)
    sid = f"SHOT_{i:02d}"
    shots.append({
        "id": sid, "beat": beat, "start_frame": frame, "end_frame": frame + n - 1, "duration_seconds": round(n / FPS, 3),
        "purpose": info, "new_information": info, "narration": text, "subject": subject, "assets": assets, "controls": controls,
        "shot_size": size, "angle_family": angle, "camera_move": move, "movement_family": mfam,
        "camera_angle_reason": a_reason, "camera_movement_reason": m_reason, "focal_target": focal,
        "movement_start": m_start, "movement_end": m_end, "camera_rig": f"CAM_{sid}", "lens_mm_or_ortho": lens,
        "reveal_technique": reveal, "reveal_reason": r_reason, "geometry_visibility_strategy": vis, "scale_transition_strategy": scale,
        "orientation_anchor": anchor, "transition_intent": trans, "claim_ids": cids, "visualization_type": viz,
        "scientific_disclaimer": CONCEPT if viz == "conceptual" else "",
        "fact_status": "verified (lihat claim_ids)" if cids else "no factual claim",
        "render_engine": "BLENDER_EEVEE", "overlays_in_blender": "none",
        "qa": "Subjek terbaca di 9:16; tanpa teks/label/panah di Blender; kontrol aset hanya dalam rentang manifest",
    })
    frame += n
    for c in cids:
        if sid not in known[c]["shot_ids"]:
            known[c]["shot_ids"].append(sid)
total = frame - 1
plan = {"fps": FPS, "total_frames": total, "resolution": [1080, 1920], "voiceover": None,
        "timing_status": f"PROVISIONAL: estimated at {WPS} words/s + 0.25 s per shot; re-time from the real VO before any shot render",
        "shots": shots}
(P / "shot_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(P / "research/claims.json").write_text(json.dumps(claims, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

words = sum(len(s["narration"].split()) for s in shots)
md = ["# Naskah VO (draf) — Bagaimana layar iPhone Duo bisa dilipat tanpa pecah?", "",
      f"Draf untuk direkam/direvisi pengguna. {words} kata, perkiraan {total / FPS:.1f} detik. Waktu per shot SEMENTARA sampai ada rekaman VO.", "",
      "| Shot | Detik (perkiraan) | Narasi | Klaim |", "|---|---|---|---|"]
for s in shots:
    a, b = (s["start_frame"] - 1) / FPS, s["end_frame"] / FPS
    md.append(f"| {s['id']} | {a:.1f}–{b:.1f} | {s['narration']} | {', '.join(s['claim_ids']) or '-'} |")
md += ["", "## Yang sengaja tidak dinarasikan",
       "- Jumlah lipatan yang tahan (duo-08 belum terverifikasi).",
       "- Ukuran layar dalam inci, tebal lapisan, jumlah dan letak magnet, bentuk roda gigi: bukan data Apple / tidak perlu untuk cerita.",
       "- \"Tidak pernah pecah\": Apple tidak mengklaim layar mustahil pecah; penutup memakai \"rahasia layar yang bisa dilipat\".",
       "", "## Glosarium tim produksi (tidak diucapkan, tidak tampil di Blender)",
       "- lapisan pelindung = penutup polimer bertekstur nano (duo-07)",
       "- lem khusus = perekat khusus (duo-06)",
       "- kaca yang sangat kuat = kaca berkekuatan tinggi (duo-05)",
       "- dibuat dengan printer 3D = dicetak 3D (duo-04)",
       "", "## Cek bahasa anak 7 tahun",
       "- Satu ide per kalimat, 6–12 kata, tanpa singkatan atau istilah teknis.",
       "- Analogi buku ditandai dengan kata \"mirip\" (bukan klaim fisik persis).",
       "- Tanpa ajakan (CTA)."]
(P / "script").mkdir(exist_ok=True)
(P / "script/voiceover_id.md").write_text("\n".join(md) + "\n", encoding="utf-8")

brief = {"topic": "Bagaimana layar iPhone Duo bisa dilipat tanpa pecah?", "niche": "electronics",
         "audience": "Penonton TikTok/Reels Indonesia; bahasa setara anak 7 tahun", "language": "id-ID",
         "narrative_question": "Kenapa layar yang dilipat tidak pecah?", "format": "mechanism reveal",
         "duration_seconds": round(total / FPS, 3), "duration_status": "provisional (no VO yet)", "fps": FPS, "resolution": [1080, 1920],
         "visual_style": "stylized realistic educational 3D", "render_engine": "Eevee ONLY", "editorial_assembly": "CapCut Pro ONLY",
         "shot_delivery": "one verified shot at a time; CapCut edit gate",
         "assets": ["assets/duo_exterior_v2.blend", "assets/hinge_concept_v2.blend", "assets/fold_layers_concept_v2.blend", "assets/preview_lighting.blend", "../Assets/02_human_hand.blend (user model)"],
         "claims_register": "research/claims.json", "voiceover_source": "belum ada; draf naskah di script/voiceover_id.md",
         "production_status": "plan stage: script draft + shot plan; no shot cameras or renders yet",
         "content_safety": "Tanpa CTA; tanpa klaim ketahanan lipat; mekanisme dalam ditandai konseptual"}
(P / "project_brief.json").write_text(json.dumps(brief, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("shots", len(shots), "frames", total, "seconds", round(total / FPS, 1), "words", words)
