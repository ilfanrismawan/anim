"""Render cek aset: blender -b --factory-startup -P cek_aset.py -- <nama ...> -> qa/aset_<nama>.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ld_api import *  # noqa
V = mathutils.Vector
def mulai(w=486, h=864, latar=(.02, .025, .035)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = w, h; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    W = bpy.data.worlds.new("W"); s.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (*latar, 1)
def jepret(n, loc, tgt, mm=35):
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens, c.clip_start = mm, .02; o = bpy.data.objects.new("c", c); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(tgt)-V(loc)).to_track_quat("-Z", "Y").to_euler(); s.camera = o; s.render.filepath = str(ROOT_/f"qa/aset_{n}.png"); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); print("RENDER", n)
ROOT_ = Path(r"D:\Anim\video\langkahi-dulu")
def lampu(e=500): 
    for l, k in (((3, -5, 5), e), ((-5, -4, 3), e*.4)): d = bpy.data.lights.new("l", "AREA"); d.energy, d.size = k, 4; o = bpy.data.objects.new("l", d); bpy.context.scene.collection.objects.link(o); o.location = l; o.rotation_euler = (-V(l)+V((0, 0, .8))).to_track_quat("-Z", "Y").to_euler()
def tokoh_semua():
    mulai(1500, 560, (.35, .38, .42)); muat("CHR_langkahidulu.blend"); lampu(900)
    P = ["KAMU", "KAMUN", "IBU", "AYAH", "MERTUAL", "MERTUAP", "PELAYAT", "KANIBUL", "TEMAN", "KATERING", "ARWAH"]
    for i, p in enumerate(P): taruh(p+"_Root", ((i-5)*.78, 0, 0)); muka(p, ("neutral", "senyum", "marah", "neutral", "neutral", "kaget", "neutral", "senyum", "kaget", "senyum", "neutral")[i])
    jepret("tokoh", (0, -9.5, 1.25), (0, 0, .88), 38); fx("KAMU", "celemek"); jepret("celemek", (-3.9, -3.2, 1.3), (-3.9, 0, 1.05), 45)
def teras():
    mulai(); muat("SET_Teras.blend"); muat("PROP_Motor.blend"); O("MOTOR_Root").location.x = 50; tokoh("kamu"); tokoh_gt("kakek"); taruh("KAKEK_Root", (.35, .72, .12)); pose("KAKEK", "duduk"); muka("KAKEK", "senyum"); jepret("teras1", (2.0, -2.6, 1.3), (.3, .7, 1.0), 40)
    taruh("MOTOR_Root", (0, -2.4, 0), 205); taruh("KAMU_Root", (0, -2.62, 0), 205); pose("KAMU", "naik_motor"); muka("KAMU", "senyum"); jepret("teras2", (2.6, 1.2, 1.2), (0, -2.4, .85), 32)
def ambang():
    mulai(); muat("SET_Ambang.blend"); tokoh("kamu_nikah", "ibu"); taruh("IBU_Root", (.45, 1.1, 0)); pose("IBU", "hadang"); muka("IBU", "marah"); taruh("KAMUN_Root", (-.65, .0, 0), 150); jepret("ambang1", (.3, -2.9, .7), (.1, 1, 1.05), 28)
    muat("PROP_Kubur.blend", "PROP_Jenazah"); O("IBU_Root").location.x = 50; taruh("JNZ_Root", (0, 1.25, 0)); kontrol("AMB_Root", pintu=1); taruh("KAMUN_Root", (.05, 1.15, .03), 180); pose("KAMUN", "melangkah"); jepret("ambang2", (.0, -2.6, .3), (0, 1.4, 1.0), 28)
def kamar():
    mulai(); muat("SET_Kamar.blend"); muat("PROP_Katering.blend", "PROP_Katering"); O("KTR_Root").location.x = 50; tokoh("ayah", "kamu", "katering"); taruh("AYAH_Root", (-.95, .95, .12)); pose("AYAH", "duduk_selonjor"); O("AYAH_Pelvis").location.z = .50; taruh("KAMU_Root", (.25, .55, 0), -60); muka("KAMU", "marah"); jepret("kamar1", (1.3, -2.9, 1.6), (-.35, 1, .95), 30)
    kontrol("KMR_Root", pintu=1); taruh("KTR_Root", (1.15, 2.15, 0)); taruh("KATERING_Root", (1.15, 2.60, 0)); muka("KATERING", "senyum"); O("KAMU_Root").location.x = 50; jepret("kamar2", (.6, -2.4, 1.35), (.65, 1.9, 1.05), 32)
    kontrol("KMR_Root", pintu=0, infus=0, malam=1); O("AYAH_Root").location.x = 50; O("KTR_Root").location.x = 50; O("KATERING_Root").location.x = 50; tokoh("arwah_istri"); taruh("ARWAH_Root", (.45, .3, .35), -30); jepret("kamar3", (.9, -2.6, 2.3), (-.3, .8, .9), 28)
def makam():
    mulai(); muat("SET_Makam.blend"); muat("PROP_Kecil.blend", "PROP_Payung"); taruh("PYG_Root", (1.98, .42, 0)); tokoh("mertua_ibu", "pelayat", "kamu"); taruh("MERTUAP_Root", (1.75, .5, 0), 20); taruh("PELAYAT_Root", (-2.0, .9, 0), -20); taruh("KAMU_Root", (0, .2, 0), 0); muka("KAMU", "kaget"); jepret("makam1", (.3, -5.2, 3.0), (0, .5, .5), 30)
    muat("PROP_Kubur.blend", "PROP_Peti", "PROP_Sekop"); tokoh("mertua_mayat"); kontrol("MKMS_Root", malam=1, timbun1=0, lubang2=0); kontrol("PETI_Root", tutup=0); taruh("PETI_Root", (-.9, 0, -.62)); taruh("MERTUAL_Root", (-.9, .42, -.50)); pose("MERTUAL", "duduk_selonjor"); muka("MERTUAL", "senyum"); taruh("KAMU_Root", (.10, -.2, 0), -75); pose("KAMU", "ayun_sekop"); [setattr(O(n), "location", (50, 0, 0)) for n in ("MERTUAP_Root", "PELAYAT_Root", "PYG_Root")]; O("SKP_Root").location.x = 50; jepret("makam2", (-1.3, -3.6, 1.9), (-.5, .2, .55), 32)
def dapur():
    mulai(); muat("SET_DapurKanibul.blend"); muat("PROP_Kertas.blend", "PROP_FotoMantan"); tokoh("kanibul"); taruh("KANIBUL_Root", (-.2, .2, 0), 0); pose("KANIBUL", "bawa"); taruh("FTM_Root", (-.2, -.30, 1.12)); O("FTM_Root").scale = (.9,)*3; jepret("dapur1", (.5, -2.9, 1.4), (.1, .8, 1.1), 32)
    kontrol("DPR_Root", buka=1); O("FTM_Root").location.x = 50; taruh("KANIBUL_Root", (.3, .25, 0), 150); jepret("dapur2", (.2, -2.2, 1.55), (.95, 1.2, 1.15), 32); kontrol("DPR_Root", dalam=1); taruh("KANIBUL_Root", (1.25, .15, 0), 180); muka("KANIBUL", "senyum"); jepret("dapur3", (1.3, 2.05, 1.62), (1.25, .15, 1.36), 24)
def restoran():
    mulai(); muat("SET_Restoran.blend"); tokoh("kanibul"); taruh("KANIBUL_Root", (-.75, .75, 0), 15); muka("KANIBUL", "senyum"); jepret("restoran1", (.2, -3.4, 1.5), (0, 1, 1.45), 30); kontrol("RST_Root", buka=1, didih=1); jepret("restoran2", (.1, -.55, 2.0), (0, .55, .98), 45)
def kejar():
    mulai(); muat(GT/"SET_Hutan.blend"); tokoh("kamu", "kanibul"); muat("PROP_Kecil.blend", "PROP_GarpuBesar", "PROP_PisauBesar"); taruh("KAMU_Root", (.45, -.35, 0), 35); pose("KAMU", "lari"); muka("KAMU", "kaget"); fx("KAMU", "celemek"); taruh("KANIBUL_Root", (-.45, .75, 0), 30); pose("KANIBUL", "lari"); muka("KANIBUL", "marah"); tempel("GRP_Root", "KANIBUL", "R", rot=(90, 0, 0)); tempel("PSU_Root", "KANIBUL", "L", rot=(90, 0, 0)); jepret("kejar", (.4, -3.5, 1.1), (0, .2, .95), 32)
def props():
    mulai(1500, 700, (.45, .46, .48)); lampu(420); muat("PROP_Motor.blend"); taruh("MOTOR_Root", (-1.9, 0, 0), 28); kontrol("MOTOR_Root", lampu=0); muat("PROP_Kubur.blend"); taruh("PETI_Root", (-.2, .4, 0), 60); kontrol("PETI_Root", tutup=0); taruh("SKPR_Root", (1.35, -.2, 0)); taruh("SKP_Root", (1.65, -.2, 0)); O("JNZ_Root").location.x = 50; muat("PROP_Katering.blend"); taruh("KTR_Root", (2.5, .2, 0)); O("KTS_Root").location.x = 50; jepret("props1", (.3, -6, 2.0), (.3, 0, .55), 42)
    mulai(1500, 700, (.45, .46, .48)); lampu(420); muat("PROP_Kertas.blend"); muat("PROP_Kecil.blend"); X = ["KRD", "SRT", "KRTC", "KRTM", "FTM", "HPT", "ULS", "RSP", "BTL"]
    for i, n in enumerate(X): taruh(n+"_Root", ((i % 5-2)*.5, 0, .75 if i < 5 else .28))
    O("HPT_Root").scale = (2,)*3; kontrol("KRTC_Root", tanda=1); kontrol("KRTM_Root", tanda=1); taruh("STL_Root", (1.25, 0, 0)); taruh("CAP_Root", (-1.25, 0, .1)); O("PYG_Root").location.x = 50; taruh("GRP_Root", (-1.05, 0, .1)); taruh("PSU_Root", (.0, 0, -.55)); jepret("props2", (0, -3.6, .7), (0, 0, .5), 46)
def cek_gang():
    mulai(); gang(); tokoh("kamu", "teman"); tokoh_gt("psikopat"); taruh("PSIKO_Root", (.65, 1.6, 0), 0); taruh("TEMAN_Root", (.35, .7, 0), 150); pose("TEMAN", "terdorong"); muka("TEMAN", "kaget"); taruh("KAMU_Root", (-.55, .2, 0), 150); pose("KAMU", "dorong"); jepret("gang", (.2, -2.7, 1.25), (0, .8, 1.0), 30)
for a in sys.argv[sys.argv.index("--")+1:]: globals()[a]()
