"""Gambar uji konsep S41-S42 (diam, tidak menyimpan scene): blender -b --factory-startup -P scripts/uji_konsep.py -- <pulang|lubang>"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from shots import *  # noqa
import shots, anim
def jejak(x, y, arah, i):
    """Satu tapak sepatu di tanah; arah +1 = masuk hutan (menjauhi kamera), -1 = keluar."""
    up(); dg = bpy.context.evaluated_depsgraph_get(); h = O("HTN_Lahan"); m = h.matrix_world.inverted(); ok, p, n, _ = h.ray_cast(m @ V((x, y, 3)), (m.to_3x3() @ V((0, 0, -1))).normalized(), depsgraph=dg); z = (h.matrix_world @ p).z if ok else 0
    for dy, r, l in ((.055, .062, .095), (-.085, .048, .055)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, location=(x, y+dy*arah, z+.004)); o = bpy.context.object; o.name = f"SHT_Jejak{i}"; o.scale = (r, l, .008); o.data.materials.append(JM)
def pulang():
    global JM
    b_hutan(); hide("BAPAK_", "TKT_", "TIKET_"); JM = bpy.data.materials.new("Jejak"); JM.use_nodes = True; b = JM.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.030, .014, .006, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    taruh("PSIKO_Root", (.34, .10, 0), -12); pose("PSIKO", "jalan"); muka("PSIKO", "senyum"); lentera("PSIKO", "L")
    k = 0
    for x0, y0 in ((-.62, 0), (-.18, .14)):      # dua orang masuk
        for i in range(8): jejak(x0+(.085 if i % 2 else -.085), -1.75+y0+i*.42, 1, k); k += 1
    for i in range(7): jejak(.56+.17*i+(.085 if i % 2 else -.085), .55+i*.36, -1, k); k += 1   # satu orang keluar
    lampu((-1.6, -2.2, 2.6), (-.3, -.5, 0), 70, (.65, .78, 1), 1.2); lampu((.5, -1.5, 1.5), (.34, .3, 1.4), 14, (1, .72, .42), .5)
    PLAN["X"] = dict(lensa=30, u=.60, v=.72, ukuran="WS"); kam("X", mata("PSIKO"), -6, z=2.15, H=3.2)
def lubang():
    b_hutan(True); hide("TKT_", "TIKET_"); taruh("GAL_Root", (.05, .30, 0)); taruh("SEKOP_Root", (-1.02, .55, -.05), -20); lubangi("HTN_Lahan")
    taruh("PSIKO_Root", (.60, 1.22, 0), -30); pose("PSIKO", "ulur"); muka("PSIKO", "senyum"); taruh("BAPAK_Root", (-.36, 1.30, 0), 14); pose("BAPAK", "kaget"); muka("BAPAK", "kaget"); kepala("BAPAK", 20, 0, 6); up()
    s, e, er = anim.ik("PSIKO", "R", (.22, .72, .98)); print("IK", round(er, 2))
    for n, d in (("Shoulder_R", s), ("Elbow_R", e)): o = O("PSIKO_"+n); o.rotation_euler = [a+R(b) for a, b in zip(o.rotation_euler, d)]
    O("LENTERA_Root").location = (1.05, .95, .05); lampu((.2, -1.4, 2.6), (.05, 1.2, 1.2), 45, (.75, .84, 1), 1.2); lampu((.9, -.2, 1.7), (.1, 1.28, 1.4), 16, (1, .74, .46), .5); lampu((0, .3, 2.4), (.05, .3, -.6), 40, (.7, .8, 1), .6)
    PLAN["X"] = dict(lensa=30, u=.70, v=.73, ukuran="WS"); kam("X", mata("PSIKO"), -4, z=2.35, H=3.35)
if __name__ == "__main__":
    n = sys.argv[-1]; globals()[n](); S = bpy.context.scene; S.render.resolution_percentage, S.eevee.taa_render_samples = 50, 24; S.render.filepath = str(ROOT/"qa"/f"konsep_{n}.png"); bpy.ops.render.render(write_still=True); print("KONSEP", n, "OK")
