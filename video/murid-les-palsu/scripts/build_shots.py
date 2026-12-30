"""46 scene shot murid-les-palsu -> scenes/shot_Sxx.blend + qa/diam/Sxx_0..2.png. blender -b --factory-startup -P scripts/build_shots.py -- S01 S02 ... (tambah 'tanpa' = tidak merender gambar diam)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shot_dasar as SD, shots_a, shots_b, shots_c
A = sys.argv[sys.argv.index("--") + 1:]
for s in [a for a in A if a != "tanpa"]:
    next(getattr(m, s) for m in (shots_a, shots_b, shots_c) if hasattr(m, s))(); SD.darah(); SD.simpan()
    if "tanpa" not in A: SD.diam()
