"""Tempel SFX dari library ke waktu kejadian -> postproduction/capcut_handoff/sfx (sfx_cues.csv + MP3). python scripts/buat_sfx.py [vo.mp3]
Waktu = awal shot + frame kejadian di shots_anim/shots_lanjut. dB = keras bunyi terhadap VO. Semua bunyi diambil dari Assets, tidak ada yang baru."""
import csv, json, subprocess, sys
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[1]; LIB = A.parents[1] / "Assets"; OUT = A / "postproduction/capcut_handoff/sfx"; OUT.mkdir(parents=True, exist_ok=True); SR = 44100
MULAI = {s["id"]: (s["start_frame"] - s["start_frame"] % 1) / 60 for s in json.loads((A / "shot_plan.json").read_text(encoding="utf8"))["shots"]}
d0 = min(MULAI.values()); MULAI = {k: v - d0 for k, v in MULAI.items()}
J, B, F, M = "jule-nyemil-batu-nisan", "kalo-maneh-hamil-ban-stum", "foto-bertiga", "siluman-mie-ayam"
# shot, frame, nama, folder library, nama file sumber, dB, panjang maksimal (dtk)
C = [("S01", 1, "gigit_kaleng", J, "gigit_nisan", -8, 1), ("S01", 75, "kunyah", J, "kunyah_nisan", -15, 1.1),
     ("S02", 6, "jam_berdetak", J, "jam_berdetak", -20, 1.9), ("S03", 30, "kunyah", J, "kunyah_nisan", -15, 1.2), ("S03", 130, "kunyah", J, "kunyah_nisan", -16, 1.2),
     ("S04", 14, "baut_jatuh", J, "gigi_jatuh", -11, .8), ("S05", 40, "kepala_tumbuh", B, "gembung", -15, 1), ("S05", 122, "kepsek_muncul", F, "S04_aman_pop", -13, .5), ("S05", 131, "kepsek_muncul", F, "S07_kotak2_pop", -14, .5), ("S05", 140, "kepsek_muncul", F, "S07_kotak3_pop", -14, .5),
     ("S06", 188, "bel_masuk", B, "bel_sekolah", -13, .9), ("S07", 118, "bel_istirahat", B, "bel_sekolah", -13, 1), *[("S07", 130 + i * 8, "lari_jajan", J, "langkah_lari", -17, .3) for i in range(6)],
     ("S08", 100, "bekok", B, "puff", -12, .7), ("S08", 174, "bel_pulang", B, "bel_sekolah", -13, 1), ("S08", 190, "sorak", B, "sorak", -21, 1),
     ("S09", 184, "baterai_habis", "jule-ngecas-pusar", "hp_lowbat", -14, .8), ("S10", 58, "bel_membatu", "desa-anu-batu-ginyal", "membatu", -14, .9), ("S10", 94, "ketuk_batu", J, "pahat_batu", -15, .5),
     ("S11", 14, "perut_melar", B, "gembung", -14, .7), ("S11", 52, "perut_melar", B, "gembung", -13, .7), ("S11", 78, "perut_melar", B, "gembung", -12, .8), ("S12", 6, "oksigen_mendesis", "live-uji-nyali", "mendesis", -18, 1.3), ("S13", 66, "papan_nilai", F, "S07_tengah_merah_warn", -16, .5),
     ("S14", 3, "kopiah_terbang", F, "S13_hp_dilempar_whoosh", -14, .6), ("S15", 106, "telan_baut", J, "gigit_nisan", -11, .7), ("S15", 124, "kunyah", J, "kunyah_nisan", -15, .6), ("S16", 28, "pipi_gembung", B, "gembung", -15, .7), ("S17", 8, "angin_omelan", "desa-anu-batu-ginyal", "angin_lewat", -17, 1.6),
     ("S18", 12, "tiga_bel", B, "bel_sekolah", -14, 1.2), ("S18", 22, "tiga_bel", J, "bel_loket", -14, 1.1), ("S18", 32, "tiga_bel", B, "bel_sekolah", -16, 1),
     *[("S19", 4 + i * 7 + i % 3, "murid_lari", J, "langkah_lari", -16, .3) for i in range(9)], ("S19", 72, "sorak", B, "sorak", -20, 1.6), ("S20", 9, "gebrak_meja", "langkahi-dulu", "gebrak_tembok", -8, .8),
     ("S21", 8, "balik_kertas", "disket-btk", "kertas_dibalik", -13, .4), ("S21", 34, "balik_kertas", "disket-btk", "kertas_dibalik", -13, .4), ("S21", 56, "balik_kertas", "disket-btk", "kertas_dibalik", -13, .4),
     ("S22", 4, "sorak", B, "sorak", -20, 2.2), ("S22", 176, "ayam_kokok", J, "ayam_jago", -13, 1.3), ("S22", 188, "jepret", F, "S09_cekrek_flash", -14, .5), ("S23", 126, "surat_robek", "paket-nyasar", "kertas_dipotong", -12, .7),
     ("S24", 4, "ngorok", "tidur-duluan", "ngorok", -18, 2), ("S24", 140, "penghapus_bergeser", "begadang-subuh", "papan_bergeser", -17, .8), ("S25", 20, "spidol", "tidur-duluan", "spidol_coret", -17, .8),
     *[("S26", f, "scroll_pantat", M, "swipe_layar", -8, .4) for f in (54, 80, 106, 143)],
     ("S27", 48, "lampu_korslet", "langkahi-dulu", "lampu_korslet", -15, .5), ("S27", 72, "mie_keluar_hp", M, "mie_basah", -11, 1.1), ("S27", 118, "napas_hantu", M, "napas_hantu", -11, 1), ("S27", 176, "lampu_nyala", "tidur-duluan", "lampu_nyala", -13, .3), ("S27", 193, "gigit_kaleng", J, "gigit_nisan", -8, .2)]


def baca(p, sr=SR): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
def keras(x, w=4410):                            # RMS jendela 0,1 dtk paling keras
    e = np.convolve(x ** 2, np.ones(min(w, len(x))) / min(w, len(x)), "valid"); return 20 * np.log10(np.sqrt(e.max()) + 1e-9)


def sumber(f, n):
    P = sorted(p for p in (LIB / f / "sfx").iterdir() if p.suffix in (".mp3", ".wav") and (p.stem == n or p.stem.partition("_")[2].partition("_")[2] == n))
    assert P, (f, n); return P


vo = baca(A / (sys.argv[1] if len(sys.argv) > 1 else "vo_bekok_rapat.mp3")); vdb = 20 * np.log10(np.sqrt((vo[np.abs(vo) > .01] ** 2).mean()))
for p in OUT.glob("sfx_*.mp3"): p.unlink()
baris, urut, campur = [], {}, vo.copy()
for s, f, nama, fo, src, db, pj in sorted(C, key=lambda c: MULAI[c[0]] + c[1] / 60):
    P = sumber(fo, src); k = urut.get((fo, src), 0); urut[fo, src] = k + 1; x = baca(P[k % len(P)])      # varian bergantian supaya tidak terdengar diulang
    on = np.flatnonzero(np.abs(x) > .06 * np.abs(x).max())[0]; x = x[max(0, on - 200):][:int(pj * SR)].copy(); r = min(len(x) // 3, int(.18 * SR)); x[-r:] *= np.linspace(1, 0, r) ** 1.5; x[:60] *= np.linspace(0, 1, 60)
    x *= .89 / np.abs(x).max(); t = MULAI[s] + (f - 1) / 60; g = min(10 ** ((vdb + db - keras(x)) / 20), .6); i = len(baris) + 1; o = OUT / f"sfx_{i:02d}_{nama}.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k", str(o)], input=x.astype("<f4").tobytes(), check=True)
    a = int(t * SR); n = min(len(x), len(campur) - a); campur[a:a + n] += x[:n] * g; baris.append([i, f"{t:.3f}", s, nama, o.name, db, f"{g:.5f}"]); print(i, f"{t:.2f}", s, nama, P[k % len(P)].name, f"{len(x) / SR:.2f} dtk", db, f"{g:.2f}")
with open(OUT / "sfx_cues.csv", "w", newline="", encoding="utf8") as h: csv.writer(h).writerows([["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"], *baris])
(OUT / "stem.json").write_text(json.dumps({"senyap": [], "bgm_db": -15}))
print("puncak campuran", round(np.abs(campur).max(), 2)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "192k", str(A / "qa/pratinjau/vo_sfx.mp3")], input=(campur * min(1, .95 / np.abs(campur).max())).astype("<f4").tobytes())
