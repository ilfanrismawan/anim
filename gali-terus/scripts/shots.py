"""Susun scene per shot (tanpa animasi; hanya reveal yang terkunci ke VO).
blender -b --factory-startup -P shots.py -- S01 S02 ... [--tanpa-render] -> scenes/shot_Sxx.blend + qa/shots/Sxx.png"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.append(r"D:\Anim\.agents\skills\educational-3d-director\scripts")
from gt_api import *  # noqa
import compose_camera as cc, waktu_vo as W
from mathutils import Vector as V
PLAN = {d["id"]: d for d in json.loads((ROOT/"shot_plan.json").read_text(encoding="utf-8"))["shots"]}
POSES.update({
 "tegak_sekop": {"Shoulder_L": (-30, 0, 10), "Elbow_L": (-60, 0, -10), "Shoulder_R": (-18, 0, -8), "Elbow_R": (-60, 0, 0)},
 "ayun": {"Spine": (12, 0, -14), "Head": (4, 0, 8), "Shoulder_L": (-62, 0, 10), "Elbow_L": (-40, 0, 0), "Shoulder_R": (-44, 0, -10), "Elbow_R": (-58, 0, 0), "Leg_L": (-14, 0, 0), "Knee_L": (16, 0, 0), "Leg_R": (10, 0, 0)},
 "hitung": {"Head": (10, 0, 0), "Shoulder_L": (-78, 0, 8), "Elbow_L": (-118, 0, -34), "Shoulder_R": (-78, 0, -8), "Elbow_R": (-118, 0, 34)},
 "garpu": {"Pelvis_z": .47, "Leg_L": (-90, 0, 3), "Knee_L": (90, 0, 0), "Leg_R": (-90, 0, -3), "Knee_R": (90, 0, 0), "Shoulder_L": (-28, 0, 16), "Elbow_L": (-92, 0, 0), "Shoulder_R": (-28, 0, -16), "Elbow_R": (-92, 0, 0)},
 "jalan": {"Spine": (6, 0, 0), "Leg_L": (-26, 0, 0), "Knee_L": (12, 0, 0), "Leg_R": (22, 0, 0), "Knee_R": (26, 0, 0), "Shoulder_L": (-20, 0, 6), "Elbow_L": (-50, 0, 0), "Shoulder_R": (-14, 0, -4), "Elbow_R": (-24, 0, 0)},
 "dada": {"Head": (-6, 0, 10), "Shoulder_R": (-34, 0, 4), "Elbow_R": (-112, 0, 44)},
 "ulur": {"Shoulder_L": (-62, 0, 0), "Elbow_L": (-22, 0, 0), "Shoulder_R": (-62, 0, 0), "Elbow_R": (-22, 0, 0)},
 "sentuh": {"Spine": (12, 0, 0), "Head": (14, 0, 0), "Shoulder_R": (-52, 0, 8), "Elbow_R": (-18, 0, 0)},
 "ngendap": {"Spine": (12, 0, 0), "Head": (-4, 0, -14), "Leg_L": (-30, 0, 0), "Knee_L": (34, 0, 0), "Shoulder_L": (-44, 0, 4), "Elbow_L": (-80, 0, 0), "Shoulder_R": (-44, 0, -4), "Elbow_R": (-80, 0, 0)},
})
H_ = dict(ECU=.78, CU=1.05, MCU=1.40, MS=1.80, MLS=2.45, FS=2.7, WS=3.3)
TGT, TITIK = {}, {}
def up(): bpy.context.view_layer.update()
def baru(bg=(.02, .03, .06), k=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y, S.render.fps, S.render.fps_base = 1080, 1920, 60, 1.; S.eevee.taa_render_samples = 32
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"; w = bpy.data.worlds.new("w"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*bg, 1); b.inputs[1].default_value = k; S.world = w
def lampu(loc, tgt, e, c=(1, .95, .88), s=1.5):
    l = bpy.data.lights.new("SHT_Lampu", "AREA"); l.energy, l.color, l.size = e, c, s; o = bpy.data.objects.new("SHT_Lampu", l); o.location, o.rotation_euler = loc, (V(tgt)-V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o
def hide(*aw):
    for o in bpy.data.objects:
        if o.name.startswith(aw) and o.type != "EMPTY": o.driver_remove("hide_render"); o.driver_remove("hide_viewport"); o.hide_render = o.hide_viewport = True
def pusat(*n):
    up(); ps = [O(x).matrix_world @ V(c) for x in n for c in O(x).bound_box]; return sum(ps, V())/len(ps)
def mata(P): up(); return O(f"{P}_Head").matrix_world @ V((0, -.164, .236))   # tidak bergantung ekspresi
def kepala(P, x=0, y=0, z=0): O(f"{P}_Head").rotation_euler = [R(a) for a in (x, y, z)]
def kam(sid, tgt, yaw=0, z=None, naik=None, H=None, loc=None, f=None):
    """Kamera dari arah yaw (0 = dari depan, + = kanan). Ukuran, lensa, dan posisi layar diambil dari shot_plan."""
    d = PLAN[sid]; S = bpy.context.scene; c = bpy.data.cameras.new("CAM"); c.lens, c.clip_start, c.clip_end = d["lensa"], .02, 200; o = bpy.data.objects.new("CAM", c); S.collection.objects.link(o); S.camera = o; tgt = V(tgt)
    if loc is None:
        D = (H or H_[d["ukuran"]])*d["lensa"]/36; dz = D*math.sin(R(naik)) if naik is not None else (z-tgt.z if z is not None else 0.); r = math.sqrt(max(.01, D*D-dz*dz)); loc = tgt+V((r*math.sin(R(yaw)), -r*math.cos(R(yaw)), dz))
    o.location = loc; u, v = cc.aim_at_screen(o, tgt, d["u"], d["v"]); cc.setup_guides(o)
    if f: c.dof.use_dof = True; c.dof.focus_distance = (tgt-V(loc)).length; c.dof.aperture_fstop = f
    TGT[sid] = (u, v); TITIK[sid] = tuple(tgt)
def pegang(P, root, loc, rot, sisi="R"): up(); o = O(root); o.parent = O(f"{P}_Elbow_{sisi}"); o.location = loc; o.rotation_euler = [R(a) for a in rot]
def angkat(nm, awalan, asal, loc, rot):
    """Pindahkan benda yang menyatu di properti (garpu, pisau) ke titik lain."""
    e = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(e); e.location = asal; up()
    for o in [o for o in bpy.data.objects if o.name.startswith(awalan)]: m = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = m
    e.location = loc; e.rotation_euler = [R(a) for a in rot]; up(); return e
def cipratan(p, n=14):
    import random; random.seed(3); m = O("GAL_Bibir0").data.materials[0]
    for i in range(n): bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=random.uniform(.015, .045), location=V(p)+V((random.uniform(-.22, .30), random.uniform(-.15, .15), random.uniform(-.12, .30)))); o = bpy.context.object; o.name = f"SHT_Tanah{i}"; o.data.materials.append(m)
# ---------- 1 galian
def b_galian(pb="gali", pa="nanya"):
    baru(); halaman(); muat("PROP_Galian.blend"); y = -1.2; taruh("GAL_Root", (0, y, 0)); taruh("KARPET_Root", (.15, y+1.05, .03), -14); lubangi(); tokoh("bapak", "anak"); taruh("BAPAK_Root", (-.42, y+.05, -.72), 28); pose("BAPAK", pb); taruh("ANAKG_Root", (.72, y-.62, .03), -42); pose("ANAKG", pa)
    pegang("BAPAK", "SEKOP_Root", (0, -.07, -1.), (0, 0, 0)); taruh("SEKOPK_Root", (1.25, y-.50, .02), 20); O("SEKOPK_Root").rotation_euler[0] = R(8); lampu((-2.5, y-3, 3), (0, y, .4), 130, (.65, .76, 1), 2); lampu((2.2, y-1.5, 2.2), (0, y, .5), 60, (1, .75, .5))
def S01(): b_galian("ayun"); taruh("ANAKG_Root", (.50, -.50, .03), -50); up(); cipratan((.02, -1.6, 1.0)); kam("S01", mata("BAPAK"), 4, z=.42, H=2.6)
def S02(): b_galian(); hide("KARPET_", "SEKOP_", "BAPAK_"); taruh("ANAKG_Root", (.72, -1.82, .03), -30); muka("ANAKG", "neutral"); kam("S02", mata("ANAKG"), -8, H=.95, f=3)
def S03(): b_galian("tegak_sekop"); hide("KARPET_", "ANAKG_", "SEKOPK_"); taruh("BAPAK_Root", (-.30, -1.15, -.72), 26); muka("BAPAK", "marah"); kam("S03", mata("BAPAK"), 6, z=.45, f=4)
def S04(): b_galian(); hide("ANAKG_"); kam("S04", (.92, -.35, .27), 38, z=.95, H=1.35)
def S05(): b_galian("keprok_tutup"); hide("SEKOP_"); taruh("BAPAK_Root", (-.30, -1.2, -.72), 10); kepala("BAPAK", -30); muka("BAPAK", "senyum"); hide("ANAKG_"); O("KARPET_Root").location.x = -.12; kam("S05", (0, -1.0, .2), 0, naik=68, H=3.4)
# ---------- 2 loak
def b_loak(*t): baru(); muat("SET_Loak.blend"); tokoh(*t); lampu((-1.5, -4, 3), (0, 0, 1), 170, (.80, .86, 1), 2)
def S06(): b_loak("bapak"); taruh("BAPAK_Root", (1.27, .12, 0), 158); lampu((2.4, -1.2, 2.3), (1.5, 1.2, 1.5), 45, (1, .88, .7), .8); kam("S06", (1.55, 1.2, 1.55), 12, z=1.55, H=2.0)
def S07(): b_loak("bapak", "polisi"); taruh("POLISI_Root", (1.9, .3, 0), -22); pose("POLISI", "jelasin"); kepala("POLISI", 8); taruh("BAPAK_Root", (1.10, -.78, 0), 155); lampu((.8, -2.4, 2.2), (1.9, .3, 1.5), 40, (1, .9, .78), .8); kam("S07", mata("POLISI"), -14, z=1.45, f=4)
def S08(): b_loak("tukang_loak"); taruh("LOAK_Root", (-.50, .02, 0), 12); pose("LOAK", "jelasin"); muka("LOAK", "senyum"); kam("S08", mata("LOAK"), 10, z=1.5)
def S09(): b_loak("tukang_loak"); taruh("LOAK_Root", (-.66, .25, 0), 30); muka("LOAK", "senyum"); kam("S09", (0, .55, 1.22), 0, z=1.3, H=1.55)
def S10(): b_loak("bapak"); taruh("BAPAK_Root", (0, -.95, 0), 0); pose("BAPAK", "kaget"); lampu((.5, -2.6, 2.1), (0, -1, 1.6), 25, (1, .9, .78), .6); kam("S10", mata("BAPAK"), 0, H=.95)
# ---------- 3 makam
def b_rumah(malam=1, lmp=.5, meja=True):
    baru(); muat("SET_Rumah.blend"); kontrol("RUMAH_Root", malam=malam, lampu=lmp)
    if meja: muat("PROP_MejaMakan.blend")
ISI = ("MJA_Piring", "MJA_Jepit", "MJA_Cincin", "MJA_Permata", "MJA_Selada", "MJA_Tudung", "MJA_Es", "MJA_Garpu", "MJA_Gigi", "MJA_Pisau")
def S11(): b_rumah(1, .8); hide(*ISI); [bpy.data.objects.remove(O("MEJA_Root")) for _ in ()]; taruh("KURSIB_Root", (.42, .82, 0)); taruh("KURSI_Root", (-.45, .80, 0)); tokoh("bapak"); taruh("BAPAK_Root", (-.45, .66, 0)); pose("BAPAK", "duduk"); kepala("BAPAK", 14, 0, 12); kam("S11", mata("BAPAK"), loc=(1.15, -1.75, 2.35))
def b_makam(muncul=False):
    baru(); halaman(); muat("PROP_Makam.blend", *([] if muncul else ["PROP_Buket"])); tokoh("bapak", "pacar"); taruh("BAPAK_Root", (-.55, -1.45, 0), 32); taruh("PACAR_Root", (.45, -1.45, 0), -28); pose("BAPAK", "bawa"); muka("PACAR", "senyum"); muka("BAPAK", "senyum"); lampu((-2, -5, 3), (0, -1, 1), 170, (.75, .82, 1), 2); lampu((1.4, -3.4, 2.2), (0, -1.4, 1.4), 45, (1, .82, .62), .8)
def buket(): up(); p = (pusat("BAPAK_Hand_L")+pusat("BAPAK_Hand_R"))/2; o = O("BUKET_Root"); o.location = p+V((.02, -.05, .10)); o.rotation_euler = (R(24), 0, R(20))
def S12(): b_makam(); hide("BKT_"); taruh("BAPAK_Root", (-.20, -2.55, 0), 160); pose("PACAR", "bawa"); kam("S12", mata("PACAR"), -9, z=1.5, H=1.5, f=4)
def S13(): b_makam(); buket(); pose("PACAR", "ulur"); O("PACAR_Root").location.x = .28; up(); kam("S13", O("BUKET_Root").location+V((0, 0, .14)), 4, z=1.75, H=1.2, f=4)
def S14(): b_makam(); buket(); hide("PACAR_"); kepala("BAPAK", 20, 0, 24); kam("S14", mata("BAPAK"), 14, H=.85, f=4)
def S15(): b_makam(True); taruh("MAKAM_Root", (0, -.1, 0)); taruh("BAPAK_Root", (-.70, -.62, 0), 14); taruh("PACAR_Root", (.70, -.62, 0), -14); buket(); O("BUKET_Root").location.z -= .14; kam("S15", (0, -.15, .55), 0, z=.9, H=4.4)
# ---------- 4 lemari
def b_lemari():
    b_rumah(.75, 1, False); muat("PROP_Lemari.blend"); hide("RMH_Jam", "RMH_Rak", "RMH_Stoples", "RMH_Kompor", "RMH_Panci", "RMH_Tungku", "RMH_Laci", "RMH_Kabinet", "RMH_Meja"); taruh("LEMARI_Root", (0, 1.44, 0)); tokoh("pacar", "bapak"); taruh("PACAR_Root", (0, 1.58, .12)); pose("PACAR", "ngumpet"); muka("PACAR", "senyum")
def S16(): b_lemari(); hide("PACAR_"); taruh("BAPAK_Root", (.52, .55, 0), 22); pose("BAPAK", "hitung"); muka("BAPAK", "ketawa"); kam("S16", mata("BAPAK"), 0, z=1.6, H=2.0)
def S17(): b_lemari(); hide("PACAR_", "BAPAK_"); lampu((.6, -.6, 2.2), (1.2, 1.8, 1.5), 18, (1, .85, .65), .5); kam("S17", (1.22, 1.79, 1.50), -8, z=1.45, H=1.7)
def S18(): b_lemari(); hide("BAPAK_"); kam("S18", (0, 1.1, 1.0), 0, z=1.0, H=2.6)
# ---------- 5 bayi
def b_bayi():
    baru(); rumah_sakit(); muat("PROP_Bayi.blend"); muat(NISAN/"chr_pendukung"/"CHR_Pendukung_Nisan.blend", "CHR_dokter"); tokoh("bapak"); hide("RS_Ranjang", "RS_Kasur", "RS_Seprai", "RS_Bantal", "RS_Kaki", "RS_Roda", "RS_Sandaran", "RS_Infus")
    taruh("BOKS_Root", (0, -.25, 0)); taruh("DETAK_Root", (0, .95, .28)); taruh("DOKTER_Root", (.76, .1, 0), -25); taruh("BAPAK_Root", (-.76, 0, 0), 30); import arwah; arwah.ranjang()
def S19(): b_bayi(); hide("DOKTER_"); taruh("BAPAK_Root", (-.62, -.05, 0), 30); kepala("BAPAK", 12, 0, 6); O("BOKS_Root").location.y = .10; kam("S19", mata("BAPAK"), -16, z=2.0, H=2.25)
def S20(): b_bayi(); hide("DOKTER_"); kam("S20", mata("BAPAK"), 16, f=4)
def S21(): b_bayi(); hide("BKS_"); taruh("BAPAK_Root", (0, -1.10, 0), 155); kam("S21", mata("DOKTER"), -14, z=1.45, f=4)
def S22():
    global KEL
    b_bayi(); import arwah; KEL = arwah.keluarga(); kam("S22", (0, -.10, 1.15), 0, z=2.75, H=3.7)
def S23(): b_bayi(); hide("DOKTER_", "BAPAK_"); import arwah; arwah.keluarga(); kam("S23", mata("ARWAHIBU"), -4, z=2.55, H=3.05)
def S24(): b_bayi(); hide("DOKTER_", "BKS_"); taruh("BAPAK_Root", (0, -.2, 0), 0); kam("S24", mata("BAPAK"), 0); return [("BAPAK", "senyum")]
# ---------- 6 napas
def b_napas(): baru(); rumah_sakit(); muat("PROP_AlatNapas.blend"); tokoh("kakek", "bapak"); taruh("NAPAS_Root", (0, 1.03, 0)); taruh("KAKEK_Root", (.78, .35, .93), (-90, 0, 90)); taruh("BAPAK_Root", (.60, .92, 0), -22); hide("RS_Infus", "RS_Troli")
def S25(): b_napas(); hide("HP_", "NPS_RakHP"); pose("BAPAK", "bawa"); kepala("BAPAK", 16, 0, -10); kam("S25", (-.62, .33, 1.18), 14, z=1.75, H=3.8)
def S26(): b_napas(); hide("HP_", "NPS_RakHP"); pose("BAPAK", "bawa"); kepala("BAPAK", 18, 0, -8); lampu((.5, .35, 1.15), mata("BAPAK"), 1.6, (1, .18, .12), .12); kam("S26", mata("BAPAK"), -12, z=1.85, f=4)
def S27():
    b_napas(); hide("BAPAK_", "NPS_RakHP", "NPS_Kontak"); p = V((.35, -.15, 1.35)); O("HP_Root").location = p; O("HP_Root").rotation_euler = (R(-42), 0, 0); n = V((0, -math.cos(R(42)), math.sin(R(42)))); t = V((0, math.sin(R(42)), math.cos(R(42)))); m = O("BAPAK_Hand_R").data.materials[0]
    for i, (x, zz, dy, s) in enumerate(((.078, -.085, .012, (.022, .020, .055)), (-.082, -.06, -.010, (.018, .018, .034)), (-.082, -.105, -.010, (.018, .018, .034)), (.03, -.18, -.045, (.085, .045, .075)))): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=p+V((x, 0, 0))+t*zz+n*dy); o = bpy.context.object; o.name, o.scale, o.rotation_euler = f"SHT_Jari{i}", s, (R(-42), 0, 0); o.data.materials.append(m); bpy.ops.object.shade_smooth()
    lampu((.2, -1.2, 2.3), p, 14, (.85, .92, 1), .6); kam("S27", p, loc=p+n*1.35+V((.04, 0, 0)))
def S28(): b_napas(); hide("BAPAK_"); O("HP_Root").location = (.905, .89, 1.139); O("HP_Root").rotation_euler = (R(-6), 0, R(-10)); kam("S28", (.80, 1.08, .98), loc=(.42, -.38, 1.72))
# ---------- 7 kopi
def b_kopi(*t):
    baru(); muat("SET_Rumah.blend"); muat("PROP_Kopi.blend"); muat("PROP_MejaMakan.blend", "PROP_MejaMakan"); tokoh(*t); hide(*ISI, "MJA_Lilin", "MJA_Api"); O("MJA_CahayaLilin").hide_render = True
    for r_ in ("TOPLES_Root", "SUGUHAN_Root"): O(r_).location = (0, 0, .768)
    taruh("FOTO_Root", (-.20, 1.84, 1.42)); lampu((0, -2.6, 2), (0, 0, .9), 40)
def S29(): b_kopi("bapak"); hide("TPL_LabelBelakang"); hide("SGH_Cangkir2", "SGH_Tatak2", "SGH_Bibir2", "SGH_Kuping2", "SGH_Kopi2"); taruh("BAPAK_Root", (.10, .62, 0), 0); pose("BAPAK", "ulur"); O("TOPLES_Root").location.y = .20; kam("S29", (0, .09, .905), 0, z=1.0, H=.80)
def S30(): b_kopi("tamu"); hide("TPL_LabelBelakang"); taruh("TAMU_Root", (.32, .78, 0), -14); pose("TAMU", "minum"); muka("TAMU", "ketawa"); kam("S30", mata("TAMU"), 0, z=1.5, H=1.5)
def S31():
    b_kopi("tamu", "anak", "bapak"); hide("TPL_LabelBelakang");   # tembus pandang lewat kaca kalau isi turun
    O("TOPLES_Root").location = (0, -.12, .768); hide("SGH_Cangkir2", "SGH_Tatak2", "SGH_Bibir2", "SGH_Kuping2", "SGH_Kopi2"); taruh("TAMU_Root", (-.52, .80, 0), 10); taruh("ANAKG_Root", (0, .95, .42)); taruh("BAPAK_Root", (.52, .80, 0), -10)
    for P in ("TAMU", "ANAKG", "BAPAK"): pose(P, "dada"); muka(P, "senyum")
    kam("S31", mata("TAMU"), 0, z=1.5, H=2.75)
def S32(): b_kopi("tamu", "bapak"); hide("BAPAK_", "SGH_Cangkir2", "SGH_Tatak2", "SGH_Bibir2", "SGH_Kuping2", "SGH_Kopi2"); taruh("TAMU_Root", (-.16, .95, 0), 4); kam("S32", (0, -.11, .905), 0, z=1.0, H=1.4)
# ---------- 8 makan
def b_makan(*t): b_rumah(1, .5); tokoh(*(t or ("bapak",))); taruh("KURSIB_Root", (.42, .82, 0), 8); taruh("KURSI_Root", (-.45, .80, 0)); lampu((.5, -2.8, 2.2), (0, 0, .9), 28, (1, .8, .6))
def S33():
    b_makan(); taruh("KURSIB_Root", (.75, .9, 0), 8); taruh("KURSI_Root", (0, .80, 0)); taruh("BAPAK_Root", (0, .68, 0)); pose("BAPAK", "garpu"); up()
    for sisi, nm, aw, x in (("R", "SHT_Garpu", ("MJA_Garpu", "MJA_Gigi"), -.27), ("L", "SHT_Pisau", ("MJA_Pisau",), .27)):
        h = pusat("BAPAK_Hand_R"), pusat("BAPAK_Hand_L"); q = min(h, key=lambda p: abs(p.x-x)); angkat(nm, aw, (x, -.02, .774), q+V((0, -.05, .06)), (90, 0, 0))
    kam("S33", mata("BAPAK"), 0, z=1.4, H=1.95)
def S34(): b_makan(); hide("KURSI_"); taruh("KURSIB_Root", (-.30, -.72, 0), 172); taruh("BAPAK_Root", (.62, 1.05, 0), -24); pose("BAPAK", "ngendap"); kam("S34", mata("BAPAK"), -12, z=1.25, H=3.7)
def S35(): b_makan(); hide("KURSI_"); taruh("BAPAK_Root", (.10, .60, 0), 0); pose("BAPAK", "sentuh"); kam("S35", (0, 0, .96), 0, naik=24, H=1.0)
def S36(): b_makan(); hide("MJA_"); taruh("KURSIB_Root", (-.35, 1.35, 0), 25); taruh("BAPAK_Root", (.2, .4, 0), -18); kepala("BAPAK", 4, 0, -24); kam("S36", mata("BAPAK"), -6, H=.9, f=4); return [("BAPAK", "senyum")]
def S37(): b_makan(); hide("BAPAK_"); kam("S37", (0, -.02, .80), 0, naik=62, H=.85)
# ---------- 9 hutan
def b_hutan(lubang=False):
    baru((.012, .020, .045)); muat("SET_Hutan.blend"); tokoh("bapak", "psikopat"); muat("PROP_Tiket.blend", "PROP_Lentera"); muka("PSIKO", "senyum")
    if lubang: muat("PROP_Galian.blend", "PROP_Galian", "PROP_SEKOP"); taruh("GAL_Root", (.1, 1.25, 0)); lubangi("HTN_Lahan"); taruh("SEKOP_Root", (-.42, .52, -.05), -20)
def lentera(P="BAPAK", s="L"): O("LENTERA_Root").location = pusat(f"{P}_Hand_{s}")+V((0, 0, -.36))
def S38(): b_hutan(); taruh("BAPAK_Root", (-.42, -.2, 0), 48); pose("BAPAK", "jalan"); taruh("PSIKO_Root", (.42, .1, 0), 48); pose("PSIKO", "jalan"); lentera(); kam("S38", (-.1, -.1, 1.25), -6, z=.45, H=3.5)
def S39(): b_hutan(); hide("PSIKO_"); taruh("BAPAK_Root", (-.3, -.3, 0), 26); pose("BAPAK", "bawa"); muka("BAPAK", "kaget"); O("LENTERA_Root").location = (-.12, -.95, .95); kam("S39", mata("BAPAK"), 8, z=1.75, H=1.1); return [("BAPAK", "kaget")]
def S40(): b_hutan(); taruh("PSIKO_Root", (.42, -.2, 0), -20); pose("PSIKO", "sembunyi_belakang"); taruh("BAPAK_Root", (-.12, -.82, 0), 155); lampu((.2, -1.8, .7), (.42, -.3, 1.6), 9, (1, .66, .34), .3); O("LENTERA_Root").location = (.9, -.9, .02); kam("S40", mata("PSIKO"), -10, z=1.2, H=1.6)
def telunjuk(P, s="R"):
    """Jari telunjuk di ujung tangan, searah lengan bawah, supaya gerak menunjuk terbaca."""
    up(); e, h = O(f"{P}_Elbow_{s}"), O(f"{P}_Hand_{s}"); c = pusat(h.name); d = (c-e.matrix_world.translation).normalized(); m = h.data.materials[0]
    for k in range(6): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.030-.0012*k, location=c+d*(.045+.022*k)); o = bpy.context.object; o.name = f"SHT_Telunjuk{k}"; o.data.materials.append(m); bpy.ops.object.shade_smooth(); up(); w = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = w
def rapat(n=150):
    """Daun tambahan tepat di atas mulut lubang supaya tidak ada celah gelap sebelum reveal; driver ikut tersalin."""
    import random; rnd = random.Random(9)
    for i in range(n):
        o = O(f"GAL_Daun{i}").copy(); o.name = f"SHT_DaunRapat{i}"; bpy.context.scene.collection.objects.link(o); o.location = (-.92+1.84*((i % 15)+.5)/15+rnd.uniform(-.04, .04), -.48+.96*((i//15)+.5)/10+rnd.uniform(-.03, .03), .055+rnd.uniform(0, .02)); o.scale = [q*1.25 for q in o.scale]; o.rotation_euler = (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.random()*6.28)
def S41():
    b_hutan(True); rapat(); hide("SEKOP_"); taruh("GAL_Root", (.05, .30, 0)); taruh("PSIKO_Root", (.62, 1.22, 0), -26); pose("PSIKO", "sembunyi_belakang"); telunjuk("PSIKO"); taruh("BAPAK_Root", (-.40, 1.30, 0), 14); pose("BAPAK", "idle"); O("LENTERA_Root").location = (1.10, .98, .05)
    lampu((.2, -1.4, 2.6), (.05, 1.2, 1.2), 45, (.75, .84, 1), 1.2); lampu((.9, -.2, 1.7), (.1, 1.28, 1.4), 16, (1, .74, .46), .5); lampu((0, .3, 2.4), (.05, .3, -.6), 40, (.7, .8, 1), .6); kam("S41", mata("PSIKO"), -4, z=2.35, H=3.35)
def S42(): b_hutan(True); hide("TKT_", "HTN_Kabut"); taruh("BAPAK_Root", (-.32, 1.30, -.72), 28); pose("BAPAK", "tegak_sekop"); pegang("BAPAK", "SEKOP_Root", (0, -.07, -1.), (0, 0, 0)); taruh("PSIKO_Root", (.62, 2.0, 0), -14); pose("PSIKO", "keprok_tutup"); O("LENTERA_Root").location = (1.0, 1.75, .05); lampu((.9, .6, 2.2), (.62, 2, 1.5), 30, (1, .8, .55), .6); lampu((-1.6, -1.6, 2.6), (0, 1.2, .8), 60, (.65, .76, 1), 1.5); lampu((1.6, -.8, 1.4), (0, 1.2, .8), 25, (1, .7, .42), .6); kam("S42", mata("BAPAK"), 4, z=.42, H=2.6)
# ---------- jalankan
def uji_frame(d):
    t = [x for x in W.KUNCI[d["adegan"]] if x[1] in ("reveal", "samar")][0]; n = d["frames"]
    if "REVEAL" in d["ditahan"]: return min(n, round((t[4]+t[5]-d["awal_shot"])*60)+10)
    return max(1, round(n*(.75 if d["id"] in ("S06", "S17", "S23") else .5)))
def main(ids, render):
    for sid in ids:
        t0 = time.time(); d = PLAN[sid]; lanjut = globals()[sid]() or []; S = bpy.context.scene; up()
        roots = {k[0] for k in W.KUNCI[d["adegan"]]} | {f"{m[0]}_Root" for m in W.MUKA.get(d["adegan"], [])}; ada = {r for r in roots if r in bpy.data.objects}; kunci_sebagian(d["adegan"], d["awal_shot"], ada)
        for P, e in lanjut:
            for o in bpy.data.objects:
                if o.get("chr") == P and "expr" in o: o.animation_data_clear()
            muka(P, e)
        if "--diam" not in sys.argv: import anim; anim.animasikan(sid, d, TITIK[sid], (d["u"], d["v"]), sys.modules[__name__])
        S.frame_start, S.frame_end = 1, d["frames"]; S.name = f"shot_{sid}"; f = uji_frame(d); S.frame_set(f)
        for i in bpy.data.images:
            if i.source == "FILE" and i.users and not i.packed_file: i.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"scenes"/f"shot_{sid}.blend"), compress=True)
        if "--gerak" in sys.argv:   # 4 potongan kecil sepanjang shot
            S.render.resolution_percentage, S.eevee.taa_render_samples = 22, 4
            for i, q in enumerate((0, .36, .70, 1)): S.frame_set(1+round(q*(d["frames"]-1))); S.render.filepath = str(ROOT/"qa"/"gerak"/f"{sid}_{i}.png"); bpy.ops.render.render(write_still=True)
        elif render: S.render.resolution_percentage, S.eevee.taa_render_samples = 38, 8; S.render.filepath = str(ROOT/"qa"/"shots"/f"{sid}.png"); bpy.ops.render.render(write_still=True)
        print(f"SHOT {sid} OK frame={f}/{d['frames']} target=({TGT[sid][0]:.2f},{TGT[sid][1]:.2f}) kunci={sorted(ada)} {time.time()-t0:.0f}s", flush=True)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--")+1:]; main([x for x in a if x[0] == "S"] or list(PLAN), "--tanpa-render" not in a)
