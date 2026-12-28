"""Sambung tambalan narator ElevenLabs ke VO yang sudah dirapikan -> VO final + peta waktu lama->baru.

Masukan : postproduction/capcut_handoff/voice_over_rapi.wav (hasil rapikan_vo.py)
          postproduction/capcut_handoff/vo_patch/*.wav     (hasil rapikan_elevenlabs.py)
Keluaran: postproduction/capcut_handoff/voice_over_final.wav
          postproduction/vo_alignment/timemap.json         (dipakai timemap.remap() di build_shots & buat_sub)
          postproduction/vo_alignment/envelope_60fps.json  (lip-sync, dihitung dari VO final)
Pakai: python scripts/sambung_vo.py
"""
import json
import pathlib
import subprocess
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
HO = ROOT / "postproduction" / "capcut_handoff"
AL = ROOT / "postproduction" / "vo_alignment"
SR = 48000
# (detik awal kata pertama, detik akhir kata terakhir) di VO lama -> tambalan; akhir tambalan = kata terakhir + ekor
PATCHES = [
    (111.30, 113.80, "patch_111s_akun_pak_wowo_asli.wav", 2.18),      # "muncul akun Pak RT asli" -> "Pak Wowo asli"
    (181.06, 183.44, "patch_181s_jule_ngakhawatirin.wav", 2.22),
    (190.08, 193.74, "patch_190s_jule_mantau_berteriak.wav", 4.04),
    (198.78, 203.28, "patch_196s_shalat_zuhur_online.wav", 4.82),
]
TAIL = 0.06
XF = int(0.015 * SR)


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def main():
    a = load(HO / "voice_over_rapi.wav")
    parts, spans, cur_old, cur_new = [], [], 0.0, 0.0
    for s, e, fn, last_end in PATCHES:
        p = load(HO / "vo_patch" / fn)[: int((last_end + TAIL) * SR)]
        keep = a[int(cur_old * SR): int(s * SR)]
        parts.append(keep)
        cur_new += len(keep) / SR
        spans.append([s, e, round(cur_new, 4), round(cur_new + len(p) / SR, 4)])
        parts.append(p)
        cur_new += len(p) / SR
        cur_old = e
    parts.append(a[int(cur_old * SR):])
    out = parts[0]
    for q in parts[1:]:                               # sambung dengan crossfade pendek (tanpa klik)
        if len(out) > XF and len(q) > XF:
            r = np.linspace(0, 1, XF, dtype=np.float32)
            out = np.concatenate([out[:-XF], out[-XF:] * (1 - r) + q[:XF] * r, q[XF:]])
        else:
            out = np.concatenate([out, q])
    # crossfade memendekkan 15 ms per sambungan: koreksi peta waktu
    shift = 0.0
    for k, sp in enumerate(spans):
        shift_in = (2 * k + 1) * XF / SR
        shift_out = (2 * k + 2) * XF / SR
        sp[2], sp[3] = round(sp[2] - shift_in, 4), round(sp[3] - shift_out, 4)
    dur_old, dur_new = len(a) / SR, len(out) / SR
    with tempfile.TemporaryDirectory() as td:
        f = pathlib.Path(td) / "o.f32"
        out.astype(np.float32).tofile(f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(f),
                        "-c:a", "pcm_s24le", str(HO / "voice_over_final.wav")], check=True)
    (AL / "timemap.json").write_text(json.dumps({"dur_old": round(dur_old, 4), "dur_new": round(dur_new, 4),
                                                 "spans_old_new": spans}, indent=1), encoding="utf-8")
    hop = SR // 60
    n = len(out) // hop
    rms = np.sqrt((out[: n * hop].reshape(n, hop) ** 2).mean(1))
    rms = np.convolve(rms, np.ones(3) / 3, mode="same")
    env = np.clip(rms / np.percentile(rms[rms > 0.005], 95), 0, 1)
    (AL / "envelope_60fps.json").write_text(json.dumps({"fps": 60, "frame0_is_t0": True, "source": "voice_over_final.wav",
                                                        "env": [round(float(v), 3) for v in env]}), encoding="utf-8")
    print(f"VO final {dur_new:.2f} dtk (lama {dur_old:.2f}); peta: {spans}")


if __name__ == "__main__":
    main()
