"""Render QA aset: blender -b <aset>.blend --python-exit-code 1 -P scripts/render_qa.py -- [nama view ...]
Hasil di qa/<folder aset>/. Preset kamera per root di PRESETS."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector as V

OUT = Path(__file__).resolve().parents[1] / "qa" / Path(bpy.data.filepath).parent.name
S = bpy.context.scene
ROOTS = [o for o in bpy.data.objects if o.name.endswith("_Root")]
args = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if not a.startswith("--")]
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 24
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
LATAR = bool(S.world and S.world.name.startswith("BG_Langit"))     # set punya langit + tanah sendiri
if "--sore" in sys.argv and "BG_Langit_Sore" in bpy.data.worlds:
    S.world = bpy.data.worlds["BG_Langit_Sore"]
if "--siang" in sys.argv and "BG_Langit_Siang" in bpy.data.worlds:
    S.world = bpy.data.worlds["BG_Langit_Siang"]
if not LATAR:
    w = bpy.data.worlds.new("QA")
    S.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .04, .06, 1)
    m = bpy.data.materials.new("QA_floor")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .055, .075, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(m)
cam_clip = 2000 if LATAR else 200
rig = bpy.data.objects.new("QA_Rig", None)
S.collection.objects.link(rig)
SC = 1.


def area(loc, tgt, e, size, col):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new("a", l)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = rig


def lights(k):
    if LATAR:                                   # set berlatar: matahari + langit world saja
        sw = S.world.name.endswith("Sore")
        l = bpy.data.lights.new("sun", "SUN")
        l.energy, l.angle = (2.2, .08) if sw else (3.2, .05)
        l.color = (1, .72, .5) if sw else (1, .95, .88)
        o = bpy.data.objects.new("sun", l)
        S.collection.objects.link(o)
        o.rotation_euler = (math.radians(72 if sw else 50), 0, math.radians(-35 if sw else 30))
        return
    rig.scale = (k,) * 3
    area((-1.5, -2.2, 2.5), (0, 0, 1.2), 75, 1.1, (1, .90, .82))
    area((1.9, -1.5, 1.3), (0, 0, 1.0), 22, 1.6, (.62, .72, 1))
    area((1.5, 1.9, 2.3), (0, 0, 1.1), 95, .8, (.45, .62, 1))
    area((-1.6, 1.7, 1.8), (0, 0, 1.2), 55, .7, (1, .30, .40))
    for o in rig.children:
        o.data.energy *= k * k


cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .01
cam.clip_end = cam_clip


def shot(n, az, dist, z, tz, lens=50, pose=None, root=None, bidik=(0, 0), hide=(), **pr):
    if args and n not in args:
        return
    R = bpy.data.objects[root] if root else ROOTS[0]
    RIG = next((c for c in R.children if c.type == "ARMATURE"), None)
    act = RIG.animation_data.action if RIG and RIG.animation_data else None
    if pose:
        RIG.animation_data.action = bpy.data.actions[pose]
    old = {k: R[k] for k in pr}
    for k, v in pr.items():
        R[k] = float(v)
    R.update_tag()
    hid = [c for c in bpy.data.collections if c.name in hide]
    for c in hid:
        c.hide_render = True
    a = math.radians(az)
    rig.rotation_euler.z = a
    rig.location = (bidik[0], bidik[1], 0)
    t = V((*bidik, tz))
    co.location = V((math.sin(a) * dist + bidik[0], -math.cos(a) * dist + bidik[1], z))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
    for k, v in old.items():
        R[k] = v
    for c in hid:
        c.hide_render = False
    if RIG and pose:
        RIG.animation_data.action = act


names = {r.name for r in ROOTS}
if "BANSTUM_Root" in names:
    lights(.6)
    shot("01_front", 0, 2.6, .55, .42, 55)
    shot("02_three_quarter", 40, 2.6, .75, .42, 55)
    shot("03_side", 90, 2.6, .55, .42, 55)
    shot("04_back", 180, 2.6, .75, .42, 55)
    shot("05_roll", 20, 2.6, .55, .42, 55, roll=.12, squash=-.6, dot=0, look_x=.6, asap=1)
    shot("06_nangis", 0, 1.3, .48, .45, 60, cry=1, dot=0)
    shot("07_kedip", 0, 1.3, .48, .45, 60, blink=1, dot=0)
elif "DAJJAL_Root" in names:
    lights(1)
    shot("01_front", 0, 3.4, .75, .55, 62)
    shot("02_three_quarter", 38, 3.4, .85, .55, 62)
    shot("03_side", 90, 3.4, .75, .55, 62)
    shot("04_back", 180, 3.4, .85, .55, 62)
    shot("05_dorong", -30, 3.4, .85, .55, 62, pose="POSE_Dorong", grin=1)
    shot("06_face", 6, 1.3, .92, .86, 62)
    shot("07_face_grin", -12, 1.3, .92, .86, 62, grin=1, look_x=-.5)
    shot("08_face_kedip", 10, 1.3, .92, .86, 62, blink=1, grin=.5)
    shot("09_gandeng", 25, 3.4, .85, .55, 62, pose="POSE_Gandeng")
elif "SUNDEL_Root" in names:
    lights(1)
    SR = dict(root="SUNDEL_Root")
    shot("01_front", 0, 4.5, 1.15, .88, 62, **SR)
    shot("02_three_quarter", 35, 4.5, 1.2, .88, 62, **SR)
    shot("03_side", 90, 4.5, 1.15, .88, 62, **SR)
    shot("04_back", 180, 4.5, 1.2, .88, 62, **SR)
    shot("05_back_lubang", 180, 2.6, 1.1, .98, 62, hair_reveal=1, hole_glow=.4, **SR)
    shot("06_face", 6, 1.4, 1.52, 1.48, 62, **SR)
    shot("07_face_innamaa", -10, 1.4, 1.52, 1.48, 62, ghost_eyes=1, creepy_smile=1, brow_angry=1, **SR)
    shot("08_netral", 25, 4.5, 1.2, .88, 62, pose="POSE_Netral", **SR)
    shot("09_flanel_ayun", -40, 4.5, 1.1, .7, 62, skirt_sway=1, hair_sway=-.6, **SR)
    shot("10_bolong_depan", 0, 1.8, 1.0, .98, 50, **SR)
    shot("11_bolong_tembus", 20, 1.8, 1.0, .98, 50, hair_reveal=1, hole_glow=.5, **SR)
elif "GBK_Root" in names:
    lights(1)
    G = dict(root="GBK_Root")
    shot("01_front", 0, 4.4, 1.15, .86, 62, **G)
    shot("02_three_quarter", 35, 4.4, 1.2, .86, 62, **G)
    shot("03_side", 90, 4.4, 1.15, .86, 62, **G)
    shot("04_back", 180, 4.4, 1.2, .86, 62, **G)
    shot("05_face", 8, 1.5, 1.52, 1.46, 62, **G)
    shot("06_face_bentak", -12, 1.5, 1.52, 1.46, 62, mouth_open=1, look_x=.5, **G)
    shot("07_tunjuk", 20, 4.4, 1.2, .86, 62, pose="POSE_Tunjuk", **G)
    shot("08_gembung", 0, 4.4, 1.15, .86, 62, gembung=1, mouth_open=0, blink=.6, **G)
elif "ABEL_Root" in names:
    lights(1)
    A = dict(root="ABEL_Root")
    shot("01_front", 0, 4.4, 1.15, .86, 62, **A)
    shot("02_three_quarter", 35, 4.4, 1.2, .86, 62, **A)
    shot("03_side", 90, 4.4, 1.15, .86, 62, **A)
    shot("04_back", 180, 4.4, 1.2, .86, 62, **A)
    shot("05_face", 8, 1.5, 1.52, 1.46, 62, **A)
    shot("06_face_ekspresi", -12, 1.5, 1.52, 1.46, 62, smile=1, brow_up=1, look_x=.6, **A)
    shot("07_lambai", 20, 4.4, 1.2, .86, 62, pose="POSE_Lambai", smile=.8, **A)
    shot("08_pamer", -15, 3.0, 1.2, 1.0, 55, pose="POSE_Pamer", smile=1, **A)
    shot("09_gehu_dekat", 10, 1.3, 1.25, 1.10, 55, **A)
elif "GEHU_Root" in names:
    lights(2.2)
    shot("01_lineup", -12, 12.5, 3.0, 2.2, 38, bidik=(-.8, 1.2))
    shot("02_pohon", 25, 8.0, 2.3, 2.4, 40, bidik=(-3, .8), hide=("ENV_RumahAbel", "CHR_AbelGehu"))
    shot("03_rumah", 0, 9.0, 1.8, 1.9, 40, bidik=(1.4, 1.0), hide=("ENV_PohonToge",))
    shot("04_abel", 10, 1.9, .55, .32, 55, root="GEHU_Root", hide=("ENV_RumahAbel", "ENV_PohonToge"), bidik=(0, 0))
    shot("05_abel_lambai", -25, 1.9, .55, .32, 55, root="GEHU_Root", hide=("ENV_RumahAbel", "ENV_PohonToge"), wave=1, smile=1)
    shot("06_pucuk", 15, 3.6, 4.4, 3.4, 40, bidik=(-3, .8), hide=("ENV_RumahAbel", "CHR_AbelGehu"))
    shot("07_kampung_lebar", 8, 20, 2.2, 3.6, 24, bidik=(-.5, 1.5))
elif "KKJ_Root" in names:
    lights(1)
    RK, RD = bpy.data.objects["KKJ_Rig"], bpy.data.objects["DOOM_Rig"]

    def pose2(k, d=None):
        RK.animation_data.action = bpy.data.actions[k]
        if d:
            RD.animation_data.action = bpy.data.actions[d]
    pose2("KKJ_POSE_Kuda2", "DOOM_POSE_Kuda2")
    shot("01_kkajhe", 0, 3.6, 1.1, .95, 45)
    shot("02_kkajhe_34", 35, 3.6, 1.2, .95, 45)
    shot("03_kkajhe_wajah", 15, 1.0, 1.68, 1.64, 60)
    shot("04_kkajhe_sabuk", 0, 1.0, 1.10, 1.0, 55)
    shot("05_kkajhe_kostum", 20, 3.6, 1.2, .95, 45, kkajhe_kostum=1)
    shot("06_kostum_wajah", 15, 1.1, 1.70, 1.62, 60, kkajhe_kostum=1)
    shot("07_kostum_belakang", 160, 3.6, 1.3, .95, 45, kkajhe_kostum=1, jubah_kibar=.6)
    shot("08_doom", 0, 3.6, 1.1, .95, 45, bidik=(1.6, 0))
    shot("09_doom_34", 35, 3.6, 1.2, .95, 45, bidik=(1.6, 0), jubah_kibar=.5)
    for n, b, p_, h in (("10_ubah_0", 0, 0, 0), ("11_ubah_setengah", .5, .45, 0), ("12_ubah_penuh", 1, 0, 0), ("13_puff", 1, 1, 0), ("14_puff_hilang", 1, 1, .75)):
        shot(n, 10, 3.8, 1.1, .9, 45, bidik=(-1.2, 0), berubah=b, puff=p_, puff_hilang=h)
    pose2("KKJ_POSE_Menang")
    shot("15_menang", 15, 3.6, 1.2, 1.0, 45)
    pose2("KKJ_POSE_Netral", "DOOM_POSE_Netral")
    shot("16_netral_berdua", 0, 5.2, 1.2, .95, 40, bidik=(.8, 0))
    RK.parent.location, RD.parent.location = (7.3, -.3, .55), (8.7, .3, .55)
    RD.parent.rotation_euler.z = math.radians(-55)
    RK.parent.rotation_euler.z = math.radians(55)
    pose2("KKJ_POSE_Kuda2", "DOOM_POSE_Kuda2")
    shot("17_ring", 20, 9.5, 3.2, 1.2, 30, bidik=(8, 0), kkajhe_kostum=1)
    shot("18_ring_dekat", 0, 5.5, 1.9, 1.5, 35, bidik=(8, 0), kkajhe_kostum=1)
elif "MIE_Root" in names:
    lights(1)
    shot("01_front", 0, 4.3, 1.1, .84, 68, hamil=1)
    shot("02_three_quarter", 38, 4.3, 1.2, .84, 68, hamil=1)
    shot("03_side_hamil", 90, 4.3, 1.1, .84, 68, hamil=1)
    shot("04_side_kempes", 90, 4.3, 1.1, .84, 68, hamil=0)
    shot("05_panik_gugur", 25, 4.3, 1.1, .84, 68, pose="POSE_Panik", hamil=0, panic=1, mouth_open=1, blink=0, worry=1, noodle_shock=1, sweat=1)
    shot("06_lari_samping", 90, 4.3, 1.0, .70, 68, pose="POSE_Lari", hamil=0, panic=1, mouth_open=.6, worry=1, sweat=1)
    shot("07_lari_34", -35, 4.3, 1.1, .70, 68, pose="POSE_Lari", hamil=0, panic=1, mouth_open=.6, worry=1)
    shot("08_peluk", 30, 3.6, .9, .55, 68, pose="POSE_Peluk", hamil=0, smile=.6, blink=.3)
    shot("09_peluk_samping", 90, 3.6, .8, .55, 68, pose="POSE_Peluk", hamil=0, smile=.6, blink=.3)
    shot("10_duduk_santai", 25, 3.6, .8, .45, 68, pose="POSE_DudukSantai", hamil=0, smile=.8, blink=.5)
    shot("11_duduk_samping", 90, 3.6, .7, .45, 68, pose="POSE_DudukSantai", hamil=0, smile=.8, blink=.5)
elif "LOMBA_Root" in names:
    lights(1)
    shot("01_lineup", 0, 6.5, 1.5, .6, 30, bidik=(.6, .3))
    shot("02_finis_putus", 15, 4.6, 1.3, .7, 35, putus=1, konfeti=.6)
    shot("03_karung", 20, 2.8, .8, .40, 45, bidik=(0, 1.0))
    shot("04_karung_lompat", 20, 2.8, .8, .55, 45, bidik=(0, 1.0), lompat_1=1, lompat_2=-1, lompat_3=.5)
    shot("05_piala", 15, .9, .30, .15, 50, bidik=(2.6, 0), piala_kilau=.3)
    shot("06_konfeti_awal", 0, 3.0, 1.3, 1.2, 40, konfeti=.15)
    shot("07_konfeti_jatuh", 0, 4.2, 1.2, .5, 35, konfeti=.85)
    shot("08_pita_putus", 10, 3.2, 1.0, .6, 40, bidik=(-.9, 0), putus=1)
    shot("09_pita_utuh", 10, 3.2, 1.0, .6, 40, bidik=(-.9, 0), pita_kibar=1)
elif "PROPSV3_Root" in names:
    lights(1)
    shot("01_kalender", 0, 1.1, 1.5, 1.5, 50, bidik=(0, 0))
    shot("02_kalender_sobek", 10, 1.4, 1.4, 1.35, 50, bidik=(-.1, 0), sobek=.6)
    shot("03_panci", 15, .9, .65, .12, 50, bidik=(1.2, 0), uap=.6)
    shot("04_panci_aduk", -20, .9, .65, .12, 50, bidik=(1.2, 0), aduk=.3, uap=1)
    shot("05_kostum", 0, 2.3, .40, .18, 50, bidik=(2.65, 0))
    shot("06_kostum_34", 35, 2.3, .45, .18, 50, bidik=(2.65, 0), jubah_kibar=1)
    shot("07_kostum_belakang", 160, 2.3, .45, .18, 50, bidik=(2.65, 0))
    shot("08_kaleng", 15, .6, .25, .13, 50, bidik=(3.6, 0))
    shot("09_tank", 25, 7.0, 2.2, .7, 35, bidik=(6.5, 0))
    shot("10_tank_samping", 0, 6.0, 1.0, .7, 35, bidik=(6.5, 0), asap=.4)
    shot("11_tank_belakang", 150, 6.5, 2.2, .7, 35, bidik=(6.5, 0), asap=1)
    shot("12_kkajhe", -10, 1.4, .40, .20, 50, bidik=(2.4, 0))
    shot("13_kkajhe_34", 40, 1.4, .45, .20, 50, bidik=(2.4, 0))
    shot("14_ring", 25, 3.2, 1.3, .25, 40, bidik=(10, 0))
    shot("15_bulu", 10, .35, .32, .31, 60, bidik=(4.45, 0))
    shot("16_bulu_melayang", 10, .35, .32, .31, 60, bidik=(4.45, 0), melayang=1)
elif "PROPS_Root" in names:
    lights(1)
    shot("01_lineup", 8, 8.0, 1.6, .45, 32, bidik=(1.7, 0))
    shot("02_hp", 0, .95, .12, .09, 50, bidik=(-2.11, 0))
    shot("03_buku", 0, .42, .62, .0, 40, bidik=(-1.0, 0))
    shot("04_buku_gepeng", 0, .42, .62, .0, 40, bidik=(-1.0, 0), gepeng=1)
    shot("05_bel", 0, 1.3, .62, .52, 50, bidik=(0, 0), marah=0)
    shot("06_bel_dentang", -20, 1.3, .62, .52, 50, bidik=(0, 0), dentang=1, marah=1)
    shot("07_seblak", 25, 2.2, .9, .40, 45, bidik=(1.0, 0))
    shot("08_cilok", 0, 1.2, .40, .20, 50, bidik=(2.0, 0))
    shot("09_cilok_semprot", -25, 1.4, .45, .20, 45, bidik=(1.9, 0), semprot=1, cilok_senyum=1)
    shot("10_gerobak", 25, 3.6, 1.4, .95, 45, bidik=(3.4, 0))
    shot("11_sapi", 12, 2.2, 1.0, .62, 45, bidik=(5.5, -.1))
    shot("12_sapi_seruput", -15, 1.7, 1.0, .70, 45, bidik=(5.5, -.1), seruput=1)
elif "SEKOLAH_Root" in names:
    lights(4)
    shot("01_depan", 6, 17, 3.2, 2.6, 30, bidik=(0, 0))
    shot("02_gerbang_spanduk", 10, 8.5, 1.8, 2.2, 32, bidik=(0, -4), angin=.6)
    shot("03_kelas", 0, 6.5, 2.0, 1.1, 30, bidik=(25, 1.2))
    shot("04_kantin", 0, 6.5, 2.0, 1.2, 30, bidik=(-25, 2.0))
    shot("05_bendera", 20, 6, 5.0, 5.8, 40, bidik=(5.5, 1.0), angin=1)
    shot("06_kelas_jendela", 62, 6.0, 1.8, 1.5, 26, bidik=(23.0, -1.5))
    shot("07_kelas_koridor", -60, 5.5, 1.7, 1.6, 26, bidik=(27.5, -1.0))
    shot("08_kantin_luar", -58, 6.0, 1.7, 1.5, 26, bidik=(-22.0, -1.0))
    shot("09_depan_lebar", -8, 26, 2.0, 5.0, 24, bidik=(0, 2))
