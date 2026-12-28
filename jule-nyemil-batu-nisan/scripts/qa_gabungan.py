"""Uji aset dipakai bersama: blender -b --factory-startup -P scripts/qa_gabungan.py -- <A|B|C|D|E ...> -> qa/gabungan/"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V, Euler, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nisan_api as N

R, OUT = math.radians, Path(__file__).resolve().parents[1] / "qa" / "gabungan"
JN, PD, PR, AK = "chr_jule/CHR_Jule_Nisan.blend", "chr_pendukung/CHR_Pendukung_Nisan.blend", "props/PROP_Nisan.blend", "props/PROP_Akuarium.blend"
class _O:                                          # selalu cari ulang: pointer lama basi setelah read_factory_settings
    def __getitem__(self, k):
        return bpy.data.objects[k]


O = _O()


def baru(bg=(.02, .025, .045), k=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "BLENDER_EEVEE"
    S.render.resolution_x, S.render.resolution_y = 540, 960
    S.eevee.taa_render_samples = 16
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = k
    S.world = w


def lampu(loc, tgt, e, c, s=1.):
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.color, l.size = e, c, s
    o = bpy.data.objects.new("l", l)
    o.location, o.rotation_euler = loc, (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def foto(n, loc, tgt, lens):
    S = bpy.context.scene
    c = bpy.data.cameras.new("c")
    c.lens, c.clip_start = lens, .01
    o = bpy.data.objects.new("c", c)
    S.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera = o
    S.frame_set(1)
    S.render.filepath = str(OUT / n)
    bpy.ops.render.render(write_still=True)


def taruh(root, loc, rot=(0, 0, 0)):
    O[root].location, O[root].rotation_euler = loc, Euler([R(a) for a in rot])


def A():   # menggigit serpihan nisan
    baru()
    N.load(JN, "CHR_jule"); N.load(PR, "PROP_NisanCamilan")
    N.pose("JULE", "gigit_nisan"); N.expr("JULE", "ketawa"); N.set("JULE_Root", "ompong", 1); N.set("NISAN_Root", "gigit", 2)
    bpy.context.view_layer.update()
    t = (O["JULE_Hand_L"].matrix_world.translation + O["JULE_Hand_R"].matrix_world.translation) / 2
    O["NISAN_Root"].scale = (.55,) * 3
    taruh("NISAN_Root", (t.x, t.y - .07, t.z - .20), (-12, 0, 0))
    lampu((-1.4, -2, 2.4), (0, 0, 1.2), 70, (1, .85, .7)); lampu((1.6, 1.4, 2.2), (0, 0, 1.2), 90, (.4, .55, 1)); lampu((1.5, -2, 1.2), (0, 0, 1.1), 20, (.6, .7, 1))
    foto("A_gigit_nisan", (.55, -2.1, 1.4), (0, 0, 1.2), 45)


def B():   # di rumah sakit
    baru((.3, .33, .38))
    N.load("sets/SET_RumahSakit.blend", "SET_RumahSakit"); N.load(JN, "CHR_jule"); N.load(PD, "CHR_dokter")
    N.pose("JULE", "kaku"); N.expr("JULE", "kaget"); N.pose("DOKTER", "tolak"); N.expr("DOKTER", "kaget")
    for k, v in dict(marmer=1, ukiran=1).items():
        N.set("JULE_Root", k, v)
    N.set("RS_Root", "hasil", 1); N.set("RS_Root", "pindai", 1); N.set("RS_Root", "alarm", 1)
    taruh("JULE_Root", (.78, .35, .92), (-90, 0, 90)); taruh("DOKTER_Root", (1.05, -.45, 0), (0, 0, -28))
    foto("B_rumah_sakit", (-.7, -4.3, 2.05), (.1, .5, 1.25), 29)


def C():   # kelurahan
    baru((.3, .33, .38))
    N.load("sets/SET_Kelurahan.blend", "SET_Kelurahan"); N.load(PD, "CHR_petugas"); N.load(PR, "PROP_KTP", "PROP_NasiKuning")
    N.pose("PETUGAS", "tolak"); N.expr("PETUGAS", "kaget"); N.set("KTP_Root", "nasi", 1)
    taruh("PETUGAS_Root", (0, .92, 0)); taruh("KTP_Root", (-.12, .02, 1.035), (-14, 0, 0)); taruh("NASI_Root", (.40, .12, 1.032))
    O["NASI_Root"].scale = (.8,) * 3
    foto("C_kelurahan", (.35, -2.5, 1.75), (.08, .3, 1.42), 32)


def D():   # akuarium + mimbar
    baru((.03, .04, .07))
    N.load(AK, "PROP_Akuarium"); N.load(JN, "CHR_jule"); N.load(PR, "PROP_MimbarPidato")
    N.pose("JULE", "melayang"); N.expr("JULE", "jule_pout")
    for k, v in dict(marmer=.6, lumut=1).items():
        N.set("JULE_Root", k, v)
    taruh("JULE_Root", (0, -.02, .56)); N.set("AKUARIUM_Root", "gelembung_fase", .35)
    taruh("MIMBAR_Root", (0, -1.25, 0)); O["MIMBAR_Root"].scale = (.8,) * 3
    lampu((-2, -3.4, 3), (0, 0, 1.2), 90, (1, .85, .7)); lampu((2.2, -2.8, 1.8), (0, 0, 1), 35, (.6, .7, 1))
    foto("D_akuarium_pidato", (1.1, -5.8, 1.7), (0, 0, 1.2), 42)


def E():   # duyung dugong
    baru((.03, .04, .07))
    N.load(AK, "PROP_Akuarium"); N.load(JN, "CHR_jule")
    N.pose("JULE", "melayang"); N.expr("JULE", "kaget")
    for k, v in dict(dugong=1, moncong=1, kibas=-.4).items():
        N.set("JULE_Root", k, v)
    taruh("JULE_Root", (0, .12, .56)); N.set("AKUARIUM_Root", "gelembung_fase", .7); N.set("AKUARIUM_Root", "lumut", .2)
    lampu((-2, -3.4, 3), (0, 0, 1.2), 70, (1, .85, .7)); lampu((2.2, -2.8, 1.8), (0, 0, 1), 30, (.6, .7, 1))
    foto("E_dugong", (-.7, -4.7, 1.6), (0, 0, 1.25), 40)


def _kub():
    baru()
    N.load("sets/SET_KuburanBelakang.blend", "SET_KuburanBelakang")
    with bpy.data.libraries.load(str(N.A / "sets/SET_KuburanBelakang.blend")) as (_, d):
        d.worlds = ["KUB_Langit"]
    bpy.context.scene.world = bpy.data.worlds["KUB_Langit"]


def F():   # Jule memungut serpihan di kuburan belakang rumah
    _kub()
    N.load(JN, "CHR_jule")
    N.pose("JULE", "gigit_nisan"); N.expr("JULE", "ketawa")
    N.load(PR, "PROP_Serpihan")
    for o in list(bpy.data.collections["PROP_Serpihan"].objects):
        o.hide_render = o.name != "Serpihan_Genggam"
    taruh("JULE_Root", (-.35, -.75, .02), (0, 0, 14))
    bpy.context.view_layer.update()
    t = (O["JULE_Hand_L"].matrix_world.translation + O["JULE_Hand_R"].matrix_world.translation) / 2
    O["SERPIHAN_Root"].scale = (1.5,) * 3
    taruh("SERPIHAN_Root", (t.x, t.y - .06, t.z - .05))
    lampu((-2.2, -3.2, 2.2), (-.35, -.75, 1.2), 55, (1, .80, .58))
    foto("F_kuburan_belakang", (.5, -5.6, 1.7), (.1, .6, 1.45), 30)


def G():   # peristirahatan: akuarium di kuburan, malam
    _kub()
    N.load(AK, "PROP_Akuarium"); N.load(JN, "CHR_jule")
    N.pose("JULE", "melayang"); N.expr("JULE", "jule_pout")
    for k, v in dict(marmer=.6, lumut=1).items():
        N.set("JULE_Root", k, v)
    taruh("AKUARIUM_Root", (-.5, .5, 0)); taruh("JULE_Root", (-.5, .48, .56)); N.set("AKUARIUM_Root", "gelembung_fase", .35)
    foto("G_akuarium_kuburan", (.9, -5.6, 1.5), (.0, .6, 1.5), 32)


for a in sys.argv[sys.argv.index("--") + 1:]:
    globals()[a]()
