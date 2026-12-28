"""Peta waktu VO lama ("voice over.mp3") -> VO final (voice_over_final.wav, sesudah tambalan ElevenLabs).

Semua angka detik di build_shots.py, buat_sub.py, dan storyboard tetap ditulis di timeline LAMA; remap() mengubahnya.
Di dalam bagian yang ditambal, waktu dipetakan linear dari rentang lama ke rentang baru.
"""
import json
import pathlib

_P = pathlib.Path(__file__).resolve().parents[1] / "postproduction" / "vo_alignment" / "timemap.json"
_M = json.loads(_P.read_text(encoding="utf-8")) if _P.exists() else {"dur_old": 0, "dur_new": 0, "spans_old_new": []}
SPANS = _M["spans_old_new"]
DUR_NEW = _M["dur_new"]


def remap(t):
    shift = 0.0
    for s, e, ns, ne in SPANS:
        if t < s:
            return t + shift
        if t <= e:
            return ns + (t - s) * (ne - ns) / (e - s)
        shift = ne - e
    return t + shift


def unmap(tn):
    """Kebalikan remap (untuk menulis waktu kata tambalan di timeline lama)."""
    shift = 0.0
    for s, e, ns, ne in SPANS:
        if tn < ns:
            return tn - shift
        if tn <= ne:
            return s + (tn - ns) * (e - s) / (ne - ns)
        shift = ne - e
    return tn - shift
