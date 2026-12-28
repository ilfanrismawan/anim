"""Samakan klip tambalan narator dari ElevenLabs dengan rekaman narator asli ("voice over.mp3").

Per klip: EQ pencocok spektrum ke narator (±6 dB) -> gain sampai RMS sama -> soft-limit. 48 kHz, 24-bit.
Hasil: postproduction/capcut_handoff/vo_patch/<nama>.wav
Pakai: python scripts/rapikan_elevenlabs.py
"""
import json
import pathlib
import subprocess
import tempfile

import numpy as np

import rapikan_vo as R

CLIPS = {  # file -> (nama keluaran, baris VO asli yang digantikan)
    "ElevenLabs_2026-12-20T21_38_31_gurfon_ivc_s50_sim75_v4.mp3": ("patch_111s_akun_pak_wowo_asli", "±111 dtk: muncul akun Pak RT asli"),
    "ElevenLabs_2026-12-20T21_53_47_gurfon_ivc_s50_sim75_v4.mp3": ("patch_181s_jule_ngakhawatirin", "±181,1 dtk"),
    "ElevenLabs_2026-12-20T21_54_28_gurfon_s50_sim75_v4.mp3": ("patch_190s_jule_mantau_berteriak", "±190,1 dtk"),
    "ElevenLabs_2026-12-20T21_55_34_gurfon_ivc_s50_sim75_v4.mp3": ("patch_196s_shalat_zuhur_online", "±196 dtk"),
}


def main():
    a = R.load(R.SRC)
    mask = np.zeros(len(a), bool)
    for _, ta, tb in R.LINES:
        mask[int((ta - 0.3) * R.SR):int((tb + 0.3) * R.SR)] = True
    nar_rms, nar_bands = R.stats(a[~mask])
    out_dir = R.ROOT / "postproduction" / "capcut_handoff" / "vo_patch"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = []
    for src, (name, note) in CLIPS.items():
        x = R.load(R.ROOT / src)
        rms0, b0 = R.stats(x)
        eq = [f"equalizer=f={c}:t=o:w=1.2:g={float(np.clip(n - b, -6, 6)):.1f}"
              for c, b, n in zip(R.CENTER, b0, nar_bands) if abs(n - b) > 0.5]
        y = R.ffilter(np.pad(x, (int(0.05 * R.SR), int(0.05 * R.SR))), ",".join(["highpass=f=70"] + eq))
        y = y[int(0.05 * R.SR): int(0.05 * R.SR) + len(x)]
        rms1, _ = R.stats(y)
        y = y * 10 ** ((nar_rms - rms1) / 20)
        k = np.abs(y) > 0.8
        y[k] = np.sign(y[k]) * (0.8 + 0.15 * np.tanh((np.abs(y[k]) - 0.8) / 0.15))
        rms2, b2 = R.stats(y)
        dst = out_dir / f"{name}.wav"
        with tempfile.TemporaryDirectory() as td:
            f = pathlib.Path(td) / "o.f32"
            y.astype(np.float32).tofile(f)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R.SR), "-ac", "1", "-i", str(f),
                            "-c:a", "pcm_s24le", str(dst)], check=True)
        line = (f"{name}: rms {rms0:.1f} -> {rms2:.1f} dB (narator {nar_rms:.1f}) | beda band sebelum "
                f"{[round(float(b - n), 1) for b, n in zip(b0, nar_bands)]} sesudah {[round(float(b - n), 1) for b, n in zip(b2, nar_bands)]}")
        print(line)
        report.append({"sumber": src, "hasil": dst.name, "menggantikan": note, "durasi_s": round(len(y) / R.SR, 2)})
    (out_dir / "README.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
