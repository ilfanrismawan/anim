# Sumber tunggal Fase 1: menghasilkan shot_plan.json dan storyboard.md.
# Timing PROVISIONAL sampai VO direkam (estimasi tempo narator ~2,4 kata/dtk, dari kélong wewe). Jalankan: python scripts/build_phase1.py
import json, pathlib

FPS = 30
ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = "Eevee; 1080x1920 9:16 safe area; tanpa overlay/teks/label; 1 shot = 1 MP4; seram lewat suasana, tanpa jumpscare"

# (id, segmen, durasi_s, VO, klaim, focal, new_info, size, angle, move,
#  angle_reason, move_reason, m_start, m_end, reveal, extra, transition, assets, anchor)
S = [
("S01", "1 Hook", 2.8, "Maneh pernah tiba-tiba merinding pas sorangan?", [],
 "bulu halus di tengkuk anak",
 "Frame 1 sudah kejadian: bulu-bulu halus di tengkuk berdiri satu per satu dalam cahaya bulan biru",
 "extreme macro", "profile macro", "locked",
 "Profil tengkuk memperlihatkan siluet bulu melawan cahaya bulan (rim light)",
 "Kamera diam supaya gerak bulu jadi satu-satunya aksi",
 "bulu rebah", "bulu tegak semua", "none", {}, "cut keras ke ruangan gelap",
 ["CHR_kid", "SET_bedroom", "FX_hair_strands"], "tengkuk anak"),
("S02", "1 Hook", 2.8, "Ceuk kolot, itu tanda aya jurig.", ["c01"],
 "bayangan samar di ambang pintu",
 "Arah ancaman: ada bentuk gelap samar di pintu kamar yang setengah terbuka",
 "medium", "over-the-shoulder", "dolly-in",
 "Dari balik bahu anak, penonton melihat apa yang ditakuti anak",
 "Dorongan pelan membangun tegang tanpa jumpscare",
 "bahu anak kiri bawah, pintu kecil", "pintu & bayangan mengisi 1/3 atas", "none", {}, "cut ke reaksi",
 ["CHR_kid", "SET_bedroom", "FX_shadow_figure"], "pintu kamar"),
("S03", "1 Hook", 1.6, "INNAMMAA SYUDUDUU!!", [],
 "wajah anak", "Beat reaksi (satu-satunya): anak menarik selimut sampai hidung",
 "medium close-up", "front-on symmetry", "push-in fast",
 "Simetris frontal = reaksi lucu & jelas", "Push cepat menekankan teriakan",
 "anak di tengah, selimut di dada", "mata anak di atas selimut", "none", {},
 "freeze-frame dimulai di shot berikut", ["CHR_kid", "SET_bedroom"], "wajah anak"),
("S04", "2 Pertanyaan", 3.6, "Tapi saha sih yang ngangkat bulu kuduk maneh?", [],
 "tengkuk anak yang membeku",
 "Waktu dibekukan: kamera berputar ke belakang anak dan memperlihatkan bulu kuduk yang tegak sebagai barang bukti",
 "medium close-up", "rear 3/4", "arc",
 "Dari belakang 3/4 tengkuk & bulu terlihat jelas, pintu tetap di latar",
 "Busur setengah lingkaran mengelilingi momen beku untuk memeriksa tersangka",
 "dari depan wajah", "tengkuk memenuhi tengah frame", "bullet_time_orbit",
 {"reveal_reason": "Membekukan reaksi supaya penonton sempat bertanya siapa yang mengangkat bulu ini",
  "scientific_disclaimer": "Efek waktu beku adalah gaya visual"},
 "match-cut: kamera turun mendekati kulit", ["CHR_kid", "SET_bedroom", "FX_hair_strands"], "tengkuk anak"),
("S05", "3 Mekanisme", 3.2, "Di pangkal tiap bulu, ada otot leutik.", ["c02"],
 "otot arrector pili",
 "Masuk ke dalam kulit: di bawah permukaan ada folikel dan otot kecil miring di samping akar bulu",
 "extreme macro", "under-surface/inside", "dolly-in through cutaway",
 "Turun tegak lurus permukaan kulit agar orientasi atas-bawah jelas",
 "Kamera menembus permukaan lewat potongan kulit buatan",
 "permukaan kulit + 3 bulu", "potongan kulit: akar bulu & otot", "micro_flythrough",
 {"reveal_reason": "Otot tidak terlihat dari luar; satu-satunya cara memperlihatkan penyebab adalah masuk ke kulit",
  "geometry_visibility_strategy": "Dua set ber-skala: CHR_kid untuk awal, ASSET_skin_section (potongan kulit skala besar) untuk akhir; match-cut di permukaan kulit; permukaan set mikro dipotong boolean shot-scoped",
  "scale_transition_strategy": "Pose kamera dicocokkan di permukaan kulit (3 bulu yang sama), lalu pindah ke set mikro skala x200",
  "scientific_disclaimer": "Ilustrasi disederhanakan: satu otot per bulu (aslinya satu otot bisa ke beberapa folikel)"},
 "lanjut di set potongan kulit", ["CHR_kid", "ASSET_skin_section"], "3 bulu yang sama"),
("S06", "3 Mekanisme", 2.0, "Ototnya ngerut, bulunya berdiri.", ["c02"],
 "otot mengerut & bulu tegak",
 "Sebab-akibat utama: otot memendek, akar bulu tertarik, bulu berdiri tegak",
 "close-up", "side-on cross-section", "locked",
 "Potongan samping ortografis paling jelas memperlihatkan sudut bulu berubah",
 "Kamera diam = diagram hidup; gerak hanya di otot dan bulu",
 "bulu miring rebah", "bulu tegak", "none", {"lens_mm_or_ortho": "ortho"}, "cut ke permukaan kulit",
 ["ASSET_skin_section"], "akar bulu"),
("S07", "3 Mekanisme", 1.6, "Kulitnya jadi bintil-bintil.", ["c02"],
 "bintil-bintil di permukaan kulit",
 "Akibat yang terlihat: permukaan kulit naik jadi bukit-bukit kecil di sekitar tiap bulu",
 "close-up", "low-angle across surface", "truck lateral",
 "Sudut rendah menyapu kulit membuat bintil terlihat seperti bukit",
 "Truck menyamping memberi paralaks pada bintil yang naik",
 "kulit datar", "bintil-bintil penuh", "none", {}, "cut: kamera menelusuri balik ke saraf",
 ["ASSET_skin_section"], "barisan bintil"),
("S08", "4 Pemberi perintah", 3.2, "Yang nyuruh? Lain jurig, tapi otak maneh.", ["c03", "c04"],
 "jalur saraf dari otot ke otak",
 "Re-hook: kamera menelusuri benang saraf mundur dari otot, naik melewati tubuh tembus pandang, sampai ke otak",
 "wide", "vertical crane", "crane up along path",
 "Naik vertikal mengikuti saraf menjelaskan bahwa perintah datang dari otak",
 "Gerak mundur menelusuri sebab dari akibat",
 "ujung saraf di otot", "otak bercahaya di atas", "reverse_causality",
 {"reveal_reason": "Menjawab siapa yang menyuruh dengan menelusuri sebab dari akibat",
  "geometry_visibility_strategy": "CHR_kid_xray (tubuh tembus pandang yang sudah ada) dengan NEURO_path; kulit luar disembunyikan per shot",
  "scientific_disclaimer": "Gerak mundur adalah cara menjelaskan, bukan sinyal yang berjalan mundur; jalur saraf disederhanakan"},
 "cut ke otak (anchor)", ["CHR_kid_xray", "NEURO_path", "NEURO_brain"], "tubuh anak tembus pandang"),
("S09", "4 Pemberi perintah", 2.4, "Pas takut, otak nyalain alarm.", ["c04", "c11"],
 "titik alarm di otak",
 "Otak menyalakan alarm: satu titik di dalam otak berdenyut merah dan menyebar",
 "close-up", "front-on", "locked",
 "Frontal diam sebagai jangkar orientasi setelah gerak mundur", "Diam supaya denyut alarm terbaca",
 "otak redup", "denyut alarm merah", "none", {}, "cut: sinyal mulai turun", ["NEURO_brain"], "otak"),
("S10", "4 Pemberi perintah", 2.8, "Sinyalnya lari ke otot bulu. Otomatis.", ["c03"],
 "pulsa sinyal di saraf",
 "Arah perintah: pulsa cahaya meluncur turun dari otak lewat saraf ke otot, dan bulu langsung berdiri",
 "medium", "high-angle follow", "follow target",
 "Dari atas-samping mengikuti pulsa, arah turun terlihat jelas",
 "Kamera mengejar pulsa = rasa otomatis & cepat",
 "pulsa keluar dari otak", "otot mengerut, bulu tegak", "signal_follow",
 {"reveal_reason": "Memperlihatkan perintah yang tak terlihat bergerak dari otak ke kulit",
  "scientific_disclaimer": "Pulsa cahaya adalah lambang sinyal saraf, bukan benda yang bisa dilihat"},
 "match-cut bulu tegak -> bulu kucing", ["CHR_kid_xray", "NEURO_path", "NEURO_synapse"], "jalur saraf"),
("S11", "5 Hewan", 3.2, "Kenapa ada alarm kayak gitu? Liat ucing.", ["c07"],
 "punggung kucing",
 "Re-hook: bayangan di pintu ternyata kucing yang kaget oleh teriakan anak",
 "medium", "eye-level three-quarter", "locked",
 "Setinggi mata kucing supaya penonton bertemu sumber bayangan",
 "Kamera diam; kucing yang bergerak (melompat kaget)",
 "garis bulu tegak anak (dari S10)", "kucing di ambang pintu", "portal_matchcut",
 {"reveal_reason": "Menyambungkan bulu manusia dan bulu kucing lewat bentuk yang sama, sekaligus membayar misteri bayangan S02",
  "geometry_visibility_strategy": "Match-cut di CapCut: garis bulu tegak di akhir S10 disamakan dengan garis punggung kucing di awal S11; dua shot dirender terpisah"},
 "cut ke kucing mengembang", ["CHR_cat", "SET_bedroom"], "pintu kamar (sama dengan S02)"),
("S12", "5 Hewan", 2.8, "Bulunya berdiri, badannya keliatan lebih gede.", ["c07"],
 "kucing mengembang & bayangannya",
 "Bulu kucing mengembang, punggung melengkung, bayangannya di dinding jadi jauh lebih besar",
 "full shot", "low-angle hero", "pedestal up",
 "Sudut rendah membuat kucing terasa besar seperti yang dirasakan musuhnya",
 "Naik pelan memperlihatkan bayangan besar di dinding",
 "kucing biasa", "kucing mengembang + bayangan besar", "none", {}, "cut ke potongan bulu",
 ["CHR_cat", "SET_bedroom"], "kucing"),
("S13", "5 Hewan", 3.2, "Bulunya juga nyimpen udara anget, kayak jaket.", ["c06"],
 "lapisan udara di antara bulu",
 "Fungsi kedua: di antara bulu yang tegak terperangkap lapisan udara hangat dekat kulit",
 "extreme macro", "side-on cross-section", "truck lateral slow",
 "Potongan samping memperlihatkan tebal lapisan udara",
 "Truck pelan sepanjang kulit kucing memperlihatkan lapisan yang rata",
 "bulu rebah, lapisan tipis", "bulu tegak, lapisan hangat tebal", "xray_orbit",
 {"reveal_reason": "Udara tidak terlihat; potongan dengan warna hangat lembut menunjukkan di mana udara tertahan",
  "geometry_visibility_strategy": "Material override per shot: kulit kucing dipotong bidang clip, udara = mesh alpha oranye lembut (tanpa volumetrik)",
  "scientific_disclaimer": "Warna oranye adalah lambang udara hangat; jaket adalah perumpamaan"},
 "cut ke perbandingan", ["CHR_cat", "ASSET_fur_section"], "kulit kucing"),
("S14", "6 Manusia", 2.4, "Tapi bulu urang mah tipis.", ["c08"],
 "lengan anak vs punggung kucing",
 "Perbandingan: bulu kucing tebal di samping lengan anak yang bulunya tipis jarang",
 "medium", "top-down", "locked",
 "Tampak atas ortografis = perbandingan adil berdampingan", "Diam supaya perbandingan dibaca sekilas",
 "kucing di pangkuan + lengan", "sama", "none", {"lens_mm_or_ortho": "ortho"}, "cut ke bayangan dinding",
 ["CHR_kid", "CHR_cat", "SET_bedroom"], "lengan & kucing"),
("S15", "6 Manusia", 5.3, "Ceuk loba ilmuwan, merinding itu sisa warisan nenek moyang yang lebih berbulu.", ["c08"],
 "bayangan anak di dinding",
 "Konsep warisan: bayangan anak di dinding perlahan menebal berbulu, lalu kembali tipis",
 "medium", "side-on wall", "truck lateral",
 "Bayangan di dinding = metafora masa lalu tanpa menggambar urutan evolusi yang keliru",
 "Truck menyamping mengikuti bayangan berubah",
 "bayangan anak normal", "bayangan kembali normal", "none",
 {"scientific_disclaimer": "Bayangan berbulu adalah metafora umum (nenek moyang mamalia berbulu), bukan rekonstruksi spesies tertentu"},
 "cut ke jendela", ["CHR_kid", "SET_bedroom", "FX_shadow_figure"], "dinding kamar"),
("S16", "6 Manusia", 5.7, "Alarm ini juga nyala pas kedinginan, atau pas denger lagu yang bikin terharu.", ["c05"],
 "anak di jendela + lengan merinding",
 "Pemicu lain yang dialami semua orang: angin dingin dari jendela, lalu anak mendengar lagu yang mengharukan di earphone dan lengannya bintil",
 "medium", "high-angle over-shoulder", "crane down",
 "Dari atas jendela turun ke anak = pindah dari dunia luar yang dingin ke reaksi tubuh",
 "Crane turun berakhir di lengan yang mulai bintil",
 "tirai berkibar", "lengan anak merinding", "none", {}, "cut kembali ke komposisi S01",
 ["CHR_kid", "SET_bedroom", "PROP_earphone"], "jendela"),
("S17", "7 Penutup", 6.5, "Jadi kalau bulu kuduk berdiri lagi, itu bukan jurig. Itu badan maneh yang lagi siaga.", ["c12", "c11"],
 "tengkuk anak -> anak tersenyum dengan kucing",
 "Loop ke frame pertama: bulu kuduk rebah lagi, kamera mundur, anak santai memeluk kucing",
 "extreme macro to medium", "profile macro to eye-level", "dolly-out reveal",
 "Mulai dari komposisi S01 yang sama supaya terasa loop", "Dolly-out membuka konteks yang menenangkan",
 "komposisi S01 (bulu tegak)", "anak & kucing santai", "none", {}, "akhir video; frame terakhir menyambung ke S01 saat TikTok mengulang (loop)",
 ["CHR_kid", "CHR_cat", "SET_bedroom", "FX_hair_strands"], "tengkuk anak (sama S01)"),
]

shots = []
f = 1
t = 0.0
for (i, seg, d, vo, cl, foc, ni, size, ang, mv, ar, mr, ms, me, rv, ex, tr, assets, anc) in S:
    ex = dict(ex)
    n = round(d * FPS)
    s = dict(
        id=i, segment=seg, start_frame=f, end_frame=f + n - 1, duration_s=round(n / FPS, 3), beat=i,
        narration=vo, subject=foc, focal_target=foc, new_information=ni, shot_size=size, angle_family=ang,
        camera_move=mv, camera_angle_reason=ar, camera_movement_reason=mr, movement_start=ms, movement_end=me,
        reveal_technique=rv, transition_intent=tr, assets=assets, claims=cl, orientation_anchor=anc,
        camera=f"CAM_{i}", lens_mm_or_ortho=ex.pop("lens_mm_or_ortho", None),
        fact_status=("tanpa klaim faktual" if not cl else "lihat research/claims.json"),
        technical_qa=QA,
        timing_status="provisional (estimasi; kunci ulang ke VO asli setelah rekaman)",
        prov_time_s=[round(t, 2), round(t + n / FPS, 2)],
    )
    s.update(ex)
    shots.append(s)
    f += n
    t += n / FPS
total = f - 1
_plan_p = ROOT / "shot_plan.json"
LOCKED = _plan_p.exists() and "voiceover" in json.loads(_plan_p.read_text(encoding="utf-8"))
if LOCKED:
    # Timing sudah dikunci ke VO asli (scripts/apply_vo_timing.py): JANGAN timpa shot_plan.json.
    # Storyboard dibangun dari plan terkunci; perubahan desain shot dilakukan langsung di shot_plan.json.
    plan = json.loads(_plan_p.read_text(encoding="utf-8"))
    shots = plan["shots"]
    for s in shots:
        s["prov_time_s"] = s["vo_cut_s"]
    total = plan["total_frames"]
plan = plan if LOCKED else dict(fps=FPS, total_frames=total, duration_s=round(total / FPS, 2),
            status="Fase 1 draf: naskah menunggu cek Sunda pemilik channel & rekaman VO; timing provisional",
            shots=shots)
if not LOCKED:
    (ROOT / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

L = ['# Storyboard: "Merinding = aya jurig?" (bulu kuduk berdiri)', "",
     (f"Status: **Timing TERKUNCI ke `voice over.mp3`** ({len(shots)} shot, {total / FPS:.2f} dtk @ {FPS} fps). VO di tabel adalah teks verbatim rekaman. "
      if LOCKED else f"Status: **DRAF Fase 1, timing provisional** ({len(shots)} shot, ±{total / FPS:.1f} dtk @ {FPS} fps). Setelah VO direkam, timing dikunci ulang ke rekaman. ")
     + "Dibuat dari `scripts/build_phase1.py`, jadi jangan diedit manual.", "",
     "Aturan: Eevee saja, tanpa teks atau label di render. Hook text, subtitle verbatim, SFX, dan transisi dikerjakan di CapCut. "
     "Seram hanya lewat suasana.", "",
     ("| Shot | Waktu (VO) |" if LOCKED else "| Shot | Waktu (prov.) |") + " VO | Visual (informasi baru) | Ukuran / sudut / gerak | Teknik | Klaim |",
     "|---|---|---|---|---|---|---|"]
for s in shots:
    a, b = s["prov_time_s"]
    L.append(f"| {s['id']} | {a:.1f}–{b:.1f} | {s['narration']} | {s['new_information']} | "
             f"{s['shot_size']} / {s['angle_family']} / {s['camera_move']} | {s['reveal_technique']} | "
             f"{', '.join(s['claims']) or '–'} |")
L += ["", "## Re-hook (target tiap 8–10 dtk)",
      '- 0 dtk: bulu kuduk berdiri di frame 1, plus teks hook CapCut **"Merinding = aya jurig?"**',
      "- ±9 dtk (S05): kamera masuk ke dalam kulit",
      '- ±17 dtk (S08): "saha yang nyuruh?" lalu kamera menelusuri saraf ke otak',
      "- ±25 dtk (S11): bayangan di pintu ternyata kucing (membayar S02)",
      '- ±35 dtk (S14–S15): "bulu urang mah tipis" lalu metafora bayangan warisan',
      "- ±42 dtk (S17): loop ke frame pertama, penutup yang menenangkan (tanpa Part 2)", "",
      "## Kontinuitas",
      "- Bayangan di pintu (S02) = kucing (S11). Bentuk bayangan S02 harus cocok dengan siluet kucing yang berdiri di pintu, supaya twist-nya jujur.",
      "- 3 bulu yang sama: tengkuk (S04) lalu permukaan kulit (S05). Pose kamera dicocokkan untuk match-cut skala.",
      "- Garis bulu tegak di akhir S10 = garis punggung kucing di awal S11 (match-cut di CapCut).",
      "- S17 memakai pose kamera awal yang identik dengan S01.", "",
      "## Aset (cek & pakai ulang dulu di Fase 2)",
      "- **Pakai ulang dari `ketindihan/assets/`:** SET_bedroom, CHR_kid, CHR_kid_xray (ASSET_xray), NEURO_brain/NEURO_path/NEURO_synapse (ASSET_neuro). Keberadaan FX_shadow_figure perlu dicek.",
      "- **Baru:** FX_hair_strands (bulu tengkuk/lengan), ASSET_skin_section (potongan kulit, folikel, otot arrector pili), CHR_cat (kucing low-poly + shape key mengembang), ASSET_fur_section, PROP_earphone.",
      ""]
(ROOT / "storyboard.md").write_text("\n".join(L), encoding="utf-8")
print(len(shots), "shots", total, "frames", round(total / FPS, 2), "s")
