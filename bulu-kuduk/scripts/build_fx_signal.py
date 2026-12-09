"""FX_nerve_signal: alarm di otak + jalur saraf simpatik ke kulit tengkuk (S08, S09, S10). Blender 5.2, Eevee.

blender -b -P scripts/build_fx_signal.py

Rute di sisi KANAN tubuh (-X) supaya terlihat dari kamera sisi -X saat BRAIN_Root.cutaway=1.
Dibuat di RUANG REST CHR_kid (anak berdiri, menghadap -Y, kepala di z≈1.01, punggung di +Y),
sama seperti NPATH_Root ketindihan: di scene shot, parent SIG_Root ke KID_Root dengan matriks identitas
(berlaku selama tulang belakang/leher tidak dipose; kalau dipose, pakai bone-parent per segmen).

Rute (stilistik, mengikuti jalur simpatik ke kulit kepala/leher):
  amigdala (alarm) -> batang otak -> sumsum tulang belakang turun ke dada atas (T1)
  -> keluar ke rantai simpatik di samping tulang belakang -> naik ke ganglion leher -> kulit tengkuk.
Kontrol di SIG_Root:
  alarm       0..1  titik alarm (amigdala) menyala merah
  alarm_wave  0..1  gelombang alarm menyebar dari amigdala (0 -> 1 = satu denyut; keyframe berulang untuk berdenyut)
  from_skin   0..1  jalur terlihat bertahap DARI kulit ke otak (S08, menelusuri mundur)
  from_brain  0..1  jalur terlihat bertahap DARI otak ke kulit
  path_glow   0..1  terang jalur
  pulse_pos   0..1  posisi pulsa sinyal (0 = otak, 1 = kulit) (S10)
  pulse_on    0..1  pulsa terlihat
  arrive      0..1  kilatan kecil di ujung kulit saat sinyal tiba
Disclaimer: pulsa cahaya = LAMBANG sinyal saraf, bukan benda yang bisa dilihat. Jalur disederhanakan.
"""
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

sc = C.reset()
coll = C.collection("FX_nerve_signal")
root = C.empty("SIG_Root", coll, kind="ARROWS", size=0.05)
for k, d, desc in (("alarm", 0.0, "titik alarm (amigdala) menyala"),
                   ("alarm_wave", 0.0, "gelombang alarm menyebar (0->1 satu denyut)"),
                   ("from_skin", 0.0, "jalur tampak dari kulit menuju otak (menelusuri mundur)"),
                   ("from_brain", 0.0, "jalur tampak dari otak menuju kulit"),
                   ("path_glow", 1.0, "terang jalur"),
                   ("pulse_pos", 0.0, "posisi pulsa 0=otak 1=kulit"),
                   ("pulse_on", 0.0, "pulsa terlihat"),
                   ("arrive", 0.0, "kilatan saat sinyal tiba di kulit")):
    C.prop(root, k, d, desc, 0.0, 1.0)

RED = (1.0, 0.22, 0.08)
M_PATH = C.principled("MAT_Sig_Path", (0.9, 0.35, 0.15), rough=0.4, emit=RED, emit_strength=0.0)
M_PULSE = C.principled("MAT_Sig_Pulse", (1.0, 0.6, 0.3), rough=0.2, emit=(1.0, 0.45, 0.2), emit_strength=0.0)
M_ALARM = C.principled("MAT_Sig_Alarm", (0.6, 0.1, 0.08), rough=0.3, emit=RED, emit_strength=0.0)
M_WAVE = C.principled("MAT_Sig_Wave", (1.0, 0.3, 0.15), rough=0.5, emit=RED, emit_strength=3.0, alpha=0.0)
M_ARRIVE = C.principled("MAT_Sig_Arrive", (1.0, 0.8, 0.5), rough=0.3, emit=(1.0, 0.75, 0.4), emit_strength=0.0, alpha=0.0)
bsdf = lambda m: m.node_tree.nodes["Principled BSDF"]  # noqa: E731
C.drive(bsdf(M_PATH).inputs["Emission Strength"], "default_value", None, root, "path_glow", "var*4")
C.drive(bsdf(M_ALARM).inputs["Emission Strength"], "default_value", None, root, "alarm", "var*14")
C.drive(bsdf(M_PULSE).inputs["Emission Strength"], "default_value", None, root, "pulse_on", "var*25")
# gelombang = cangkang bercahaya di tepi, transparan di tengah (Layer Weight Facing)
_nt = M_WAVE.node_tree
for _n in list(_nt.nodes):
    if _n.type != "OUTPUT_MATERIAL":
        _nt.nodes.remove(_n)
_out = [n for n in _nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
_lw = _nt.nodes.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.35
_pw = _nt.nodes.new("ShaderNodeMath"); _pw.operation = "POWER"; _pw.inputs[1].default_value = 2.5
_amp = _nt.nodes.new("ShaderNodeValue"); _amp.name = "WaveAmp"
_mul = _nt.nodes.new("ShaderNodeMath"); _mul.operation = "MULTIPLY"
_tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
_em = _nt.nodes.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (*RED, 1); _em.inputs["Strength"].default_value = 6.0
_mix = _nt.nodes.new("ShaderNodeMixShader")
_nt.links.new(_lw.outputs["Facing"], _pw.inputs[0]); _nt.links.new(_pw.outputs[0], _mul.inputs[0])
_nt.links.new(_amp.outputs[0], _mul.inputs[1]); _nt.links.new(_mul.outputs[0], _mix.inputs["Fac"])
_nt.links.new(_tr.outputs[0], _mix.inputs[1]); _nt.links.new(_em.outputs[0], _mix.inputs[2])
_nt.links.new(_mix.outputs[0], _out.inputs["Surface"])
M_WAVE.surface_render_method = "BLENDED"
C.drive(_amp.outputs[0], "default_value", None, root, "alarm_wave", "sin(var*pi)")
C.drive(bsdf(M_ARRIVE).inputs["Alpha"], "default_value", None, root, "arrive", "0.8*sin(var*pi)")
C.drive(bsdf(M_ARRIVE).inputs["Emission Strength"], "default_value", None, root, "arrive", "20*sin(var*pi)")

# ---- rute (ruang rest CHR_kid) ----
AMYG = Vector((-0.004, -0.004, 0.985))  # garis tengah: terlihat saat BRAIN_Root.cutaway=1 (belahan kanan disembunyikan)
ROUTE = [AMYG,
         Vector((-0.010, 0.020, 0.945)),   # menuju batang otak
         Vector((0.0, 0.040, 0.900)),     # batang otak
         Vector((0.0, 0.050, 0.840)),     # sumsum leher
         Vector((0.0, 0.052, 0.805)),     # dada atas (T1), dangkal supaya terbaca
         Vector((-0.020, 0.058, 0.795)),   # keluar ke rantai simpatik
         Vector((-0.030, 0.062, 0.828)),   # naik di rantai
         Vector((-0.030, 0.062, 0.855)),   # ganglion leher
         Vector((-0.020, 0.085, 0.872))]   # kulit tengkuk
SKIN_END = ROUTE[-1]

cu = bpy.data.curves.new("SIG_Path", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.0032
cu.bevel_resolution = 3
cu.use_fill_caps = True
cu.resolution_u = 24
cu.use_path = True
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(len(ROUTE) - 1)
for bp, co in zip(sp.bezier_points, ROUTE):
    bp.co = co
    bp.handle_left_type = bp.handle_right_type = "AUTO"
path = bpy.data.objects.new("SIG_Path", cu)
coll.objects.link(path)
path.parent = root
C.assign(path, M_PATH)


def drive2(target, prop, expr, idx=None):
    fc = target.driver_add(prop, idx) if idx is not None else target.driver_add(prop)
    d = fc.driver
    d.type = "SCRIPTED"
    for nm, p in (("a", '["from_skin"]'), ("b", '["from_brain"]')):
        v = d.variables.new()
        v.name = nm
        v.targets[0].id = root
        v.targets[0].data_path = p
    d.expression = expr


# tampak [start, end] sepanjang kurva: from_skin -> [1-a, 1]; from_brain -> [0, b]
drive2(cu, "bevel_factor_start", "(1 - a) * (1 - ceil(b))")
drive2(cu, "bevel_factor_end", "max(b, ceil(a))")

# ---- pulsa + ekor ----
for k, (r, lag, strength) in enumerate(((0.0075, 0.0, 1.0), (0.0055, 0.025, 0.6), (0.004, 0.05, 0.35), (0.003, 0.075, 0.18))):
    pu = C.prim("sphere", f"SIG_Pulse_{k}", coll, segments=16, ring_count=8, radius=r, location=(0, 0, 0))
    m = M_PULSE if k == 0 else M_PULSE.copy()
    if k:
        m.name = f"MAT_Sig_PulseTrail_{k}"
        C.drive(bsdf(m).inputs["Emission Strength"], "default_value", None, root, "pulse_on", f"var*25*{strength}")
    C.assign(pu, m)
    pu.parent = root
    fp = pu.constraints.new("FOLLOW_PATH")
    fp.target = path
    fp.use_fixed_location = True
    C.drive(fp, "offset_factor", None, root, "pulse_pos", f"clamp(var - {lag}, 0, 1)")
    for i in range(3):  # pulsa mati = mengecil ke nol (tidak terlihat)
        C.drive(pu, "scale", i, root, "pulse_on", "min(1, var*4)")

# ---- alarm di amigdala ----
al = C.prim("sphere", "SIG_AlarmCore", coll, segments=24, ring_count=12, radius=0.011, location=AMYG)
al.scale = (1.0, 1.4, 0.9)
C.assign(al, M_ALARM)
al.parent = root
wave = C.prim("sphere", "SIG_AlarmWave", coll, segments=32, ring_count=16, radius=0.012, location=AMYG)
C.assign(wave, M_WAVE)
wave.parent = root
wave.visible_shadow = False
for i in range(3):
    C.drive(wave, "scale", i, root, "alarm_wave", "1 + 4*var")

# ---- kilatan tiba di kulit ----
arr = C.prim("sphere", "SIG_Arrive", coll, segments=24, ring_count=12, radius=0.01, location=SKIN_END)
C.assign(arr, M_ARRIVE)
arr.parent = root
arr.visible_shadow = False
for i in range(3):
    C.drive(arr, "scale", i, root, "arrive", "0.6 + 2.2*var")
C.empty("SIG_SkinEnd", coll, loc=SKIN_END, parent=root, size=0.01)
C.empty("SIG_Amygdala", coll, loc=AMYG, parent=root, size=0.01)

C.stats(coll)
C.save(C.PROJECT / "assets" / "FX_nerve_signal.blend")
