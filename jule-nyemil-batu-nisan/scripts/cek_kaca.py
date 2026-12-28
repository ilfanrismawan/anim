"""Ukur apakah badan Jule keluar dari kaca akuarium di shot akuarium. blender -b -P scripts/cek_kaca.py -- S24 S31 ..."""
import sys
from pathlib import Path
import bpy
AR = Path(__file__).resolve().parent.parent
for s in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(AR / "scenes" / f"shot_{s}.blend")); S = bpy.context.scene; o = bpy.data.objects
    if s == "S31":
        print("MATA", [x.name for x in o if x.name.startswith("JULE") and ("Eye" in x.name or "Lash" in x.name or "Pupil" in x.name)])
    out = []
    for f in range(1, S.frame_end + 1, 12):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        kL, kR, kD = (o["Aku_Kaca" + n].matrix_world.translation for n in ("Kiri", "Kanan", "Depan")); yb = o["Aku_LatarBelakang"].matrix_world.translation.y
        j = [0] * 4
        for x in o:
            if x.type != "MESH" or x.hide_render or not (x.name.startswith("JULE") or x.name.startswith("Nisan")) or x.get("chr") not in (None, "JULE"):
                continue
            e = x.evaluated_get(dg)
            for v in e.bound_box:
                w = e.matrix_world @ __import__("mathutils").Vector(v)
                for i, q in enumerate((kL.x - w.x, w.x - kR.x, kD.y - w.y, w.y - yb)):
                    if q > j[i]:
                        j[i] = q
        out.append((f, [round(q * 100) for q in j]))
    b = [q for q in out if max(q[1]) > 0]
    print("KACA", s, "lebar", round(kR.x - kL.x, 2), "keluar cm [kiri,kanan,depan,belakang]:", b or "tidak ada", flush=True)
