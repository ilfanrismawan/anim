"""Subtitle Indonesia + kartu josjis dan Mandarin."""
import re, sys
from pathlib import Path
from data_vo import *
A = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(A.parents[1] / "tools/post"))
from kit import Proyek
L = [(re.sub(r"@([\d.]+)", lambda m: f"@{g(float(m[1])):.3f}", t), g(z - .001)) for t, z in BARIS] + [(f"@{t:.3f} josjis", round(t + PANJANG, 3)) for t, _ in JOSJIS]
L.sort(key=lambda q: float(re.match(r"@([\d.]+)", q[0])[1]))
if __name__ == "__main__":
    Proyek(A, "postproduction/capcut_handoff/voice_over_final.wav", DUR, "muridlespalsu").subtitle(L, kartu=[(g(MANDARIN[0]), g(MANDARIN[1]), *MANDARIN[2:])])
