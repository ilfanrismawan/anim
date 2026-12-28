"""Abel dengan perut yang bisa membesar -> assets/chr_abel/CHR_Abel_Perut.blend (collection CHR_Abel; library CHR_Seri tidak diubah).
Kontrol baru di ABEL_Root: perut 0..1 (seperti balon, kaos tetap menutup), perut_goyang 0..1 (berkeruyuk)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa
import kepsek_api as K

start()
C = K.load(K.TOKOH, "CHR_Abel")[0]
root = bpy.data.objects["ABEL_Root"]
prop(root, "perut", 0, "perut membesar seperti balon")
prop(root, "perut_goyang", 0, "perut bergoyang / berkeruyuk; hanya terlihat kalau perut > 0")
P0, DEPAN, BELAKANG = V((0, .01, .985)), V((.238, .47, .262)), V((.238, .165, .262))      # pusat di dalam badan


def ss(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def balon(p, lapis):
    """Arah titik dihitung terhadap ukuran badan (bukan ukuran balon), jadi sebaran titik di balon rata dan ujungnya bulat."""
    d = p - P0
    u = V((d.x / .21, d.y / .14, d.z / .30))
    if u.length < 1e-5:
        return p.copy()
    u.normalize()
    R_ = DEPAN if d.y < 0 else BELAKANG
    t = P0 + V((u.x * R_.x, u.y * R_.y, u.z * R_.z))
    k = ss(.13, .33, -t.y)
    t.x *= 1 + .24 * k                                           # melebar hanya di depan lengan
    w = ss(1.31, 1.17, p.z) * ss(.62, .84, p.z) * ss(.06, -.07, d.y)
    t = p.lerp(t, w)
    if (t - P0).length < (p - P0).length:                         # tidak pernah mencekung
        t = p.copy()
    return t + (t - P0).normalized() * lapis * min(1, (t - p).length * 20)


# lapis: celana paling dalam, bordir paling luar
for nm, lapis in (("ABL_Kaos", .006), ("ABL_KaosBawah", .009), ("ABL_CelanaAtas", -.006), ("ABL_CelanaKaki_L", -.010), ("ABL_CelanaKaki_R", -.010),
                  ("ABL_SakuCargo_L", -.004), ("ABL_SakuCargo_R", -.004), ("ABL_BordirToge", .008)):
    o = bpy.data.objects[nm]
    if nm in ("ABL_Kaos", "ABL_KaosBawah", "ABL_CelanaAtas"):       # rapatkan mesh dulu supaya siluet balon tidak bersudut
        md = o.modifiers.new("Rapat", "SUBSURF")
        md.levels = md.render_levels = 2
        o.modifiers.move(len(o.modifiers) - 1, 0)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="Rapat")
    M, Mi = o.matrix_world.copy(), o.matrix_world.inverted()
    o.shape_key_add(name="Basis")
    a, b = o.shape_key_add(name="perut"), o.shape_key_add(name="goyang")
    for i, v in enumerate(o.data.vertices):
        w = M @ v.co
        t = balon(w, lapis)
        a.data[i].co = Mi @ t
        s = (t - w).length
        b.data[i].co = Mi @ (w + (t - P0).normalized() * s * .16 * math.sin(t.x * 17 + 1) * math.sin(t.z * 15))
    drv(a, "value", root, "perut+0.05*perut*perut_goyang*sin(frame*0.5)")
    b.slider_min = -1
    drv(b, "value", root, "perut*perut_goyang*sin(frame*0.9)")
save("chr_abel/CHR_Abel_Perut.blend")
