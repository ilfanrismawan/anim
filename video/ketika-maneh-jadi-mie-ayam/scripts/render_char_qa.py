"""Render QA karakter: blender -b <file karakter>.blend -P scripts/render_char_qa.py -- [nama view ...]"""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector as V

OUT = Path(__file__).resolve().parents[1] / "qa" / Path(bpy.data.filepath).parent.name
PRE = next(p for p in ("MIE", "SUNDEL", "WOWO", "PNS", "KIPAS", "RISOL", "RAMEN", "GULING", "BADAI", "KUNTI") if p + "_Root" in bpy.data.objects)
S = bpy.context.scene
R = bpy.data.objects[PRE + "_Root"]
RIG = bpy.data.objects[PRE + "_Rig"]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 24
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("QA")
S.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .04, .06, 1)
m = bpy.data.materials.new("QA_floor")
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .055, .075, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
bpy.ops.mesh.primitive_plane_add(size=14)
bpy.context.object.data.materials.append(m)
rig = bpy.data.objects.new("QA_Rig", None)
S.collection.objects.link(rig)


def area(loc, tgt, e, size, col):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new("a", l)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = rig


area((-1.5, -2.2, 2.5), (0, 0, 1.2), 75, 1.1, (1, .90, .82))
area((1.9, -1.5, 1.3), (0, 0, 1.0), 22, 1.6, (.62, .72, 1))
area((1.5, 1.9, 2.3), (0, 0, 1.1), 95, .8, (.45, .62, 1))
area((-1.6, 1.7, 1.8), (0, 0, 1.2), 55, .7, (1, .30, .40))
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .01


def shot(n, az, dist, z, tz, lens=50, pose=None, bidik=(0, 0), **pr):
    if args and n not in args:
        return
    act = RIG.animation_data.action
    if pose:
        RIG.animation_data.action = bpy.data.actions[pose]
    old = {k: R[k] for k in pr}
    for k, v in pr.items():
        R[k] = float(v)
    R.update_tag()
    a = math.radians(az)
    rig.rotation_euler.z = a
    t = V((*bidik, tz))
    co.location = V((math.sin(a) * dist, -math.cos(a) * dist, z))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
    for k, v in old.items():
        R[k] = v
    RIG.animation_data.action = act


if PRE == "MIE":
    shot("01_front", 0, 4.3, 1.1, .84, 68)
    shot("02_three_quarter", 38, 4.3, 1.2, .84, 68)
    shot("03_side", 90, 4.3, 1.15, .84, 68)
    shot("04_back", 180, 4.3, 1.2, .84, 68)
    shot("05_panik", 0, 4.3, 1.1, .84, 68, pose="POSE_Panik", panic=1, mouth_open=1, blink=0, worry=1, noodle_shock=1, sweat=1)
    shot("06_face", 22, 1.7, 1.28, 1.24, 62)
    shot("07_smile", -20, 1.7, 1.30, 1.24, 62, pose="POSE_Panik", smile=1, worry=0, blink=.3, look_x=.5)
    shot("10_tidur", 0, 1.7, 1.32, 1.24, 62, pose="POSE_Netral", blink=1, worry=0)
    shot("08_macro_mie", -15, .75, 1.75, 1.38, 60)
    shot("09_duduk", 50, 4.3, 1.4, .72, 62, pose="POSE_Duduk_LihatTangan", look_y=-.5, look_x=.4)
elif PRE == "WOWO":
    T = dict(pose="POSE_Tegak", marah=1, jadi_masjid=1, galak=1, blink=.1)
    shot("01_front", 0, 4.3, 1.05, .80, 68)
    shot("02_three_quarter", 38, 4.3, 1.15, .80, 68)
    shot("03_back", 180, 4.3, 1.15, .80, 68)
    shot("04_marah", 12, 4.3, 1.05, .80, 68, pose="POSE_Marah", marah=1, galak=1, blink=0, mouth_open=.8, asap_kuping=1)
    shot("05_masjid", 28, 5.6, 1.25, .80, 62, **T)
    shot("06_face", 10, 1.5, 1.28, 1.22, 62)
    shot("07_face_marah", -14, 1.5, 1.26, 1.22, 62, pose="POSE_Marah", marah=1, galak=1, blink=0, mouth_open=.8, asap_kuping=1)
    shot("08_tengah", 20, 4.3, 1.15, .85, 68, **{**T, "jadi_masjid": .5, "mouth_open": 1, "asap_kuping": .6})
    shot("09_masjid_dekat", -14, 3.7, .75, .92, 62, gelombang=.45, **T)
    shot("10_masjid_belakang", 205, 5.6, 1.4, .80, 62, **T)
elif PRE == "PNS":
    SET = bpy.data.collections["PROP_SetStreaming"]
    SET.hide_render = True
    L = dict(pose="POSE_Berdiri_Lesu", mode_streamer=0, smile=0, frown=.4, semangat=0, lelah=1, blink=.45, mouth_open=0, finger_heart=0, ring_nyala=0)
    G = dict(pose="POSE_Berdiri_Lesu", finger_heart=0)
    shot("01_lesu", 0, 4.3, 1.1, .82, 68, **L)
    shot("02_streamer", 0, 4.3, 1.1, .82, 68, **G)
    shot("03_three_quarter", 38, 4.3, 1.15, .82, 68, **G)
    shot("04_back", 180, 4.3, 1.15, .82, 68, **G)
    shot("06_face", -12, 1.5, 1.28, 1.24, 60)
    shot("07_face_lesu", 14, 1.5, 1.26, 1.24, 60, **L)
    SET.hide_render = False
    shot("05_set", 32, 4.6, 1.35, .78, 60, hadiah=.45)
    shot("08_set_depan", 0, 2.9, 1.15, 1.02, 50, hadiah=.55)
    shot("09_bawah_meja", 24, 2.7, .42, .48, 50)
    shot("10_belakang", 205, 3.0, 1.75, .95, 50)
elif PRE == "KIPAS":
    D = dict(pose="POSE_Depan", kabel_santai=1)
    M = dict(pose="POSE_Masuk_Angin", kabel_santai=1, masuk_angin=1, lesu=1, blink=.5, smile=0, frown=1, ingus=1, mouth_open=0, look_y=-.5)
    shot("01_scroll", 0, 4.3, 1.1, .72, 68)
    shot("02_samping", 50, 4.3, 1.15, .72, 68)
    shot("03_belakang", 150, 4.3, 1.3, .72, 68)
    HP = bpy.data.collections["PROP_HP_Kipas"]
    HP.hide_render = True
    shot("04_depan", 0, 4.3, 1.1, .72, 68, blink=.1, smile=1, mouth_open=.5, **D)
    shot("05_masuk_angin", -18, 4.3, 1.1, .72, 68, **M)
    shot("06_face", -10, 1.6, 1.12, 1.06, 62, blink=.1, smile=1, mouth_open=.5, **D)
    shot("07_face_sakit", 14, 1.7, 1.02, .98, 62, **M)
    shot("08_lubang_kamera", 0, 1.5, 1.06, 1.06, 60, grill_buka=1, blink=0, kaget=1, **D)
    shot("10_kerokan", 160, 1.8, 1.25, .98, 60, **M)
    HP.hide_render = False
    shot("09_lihat_layar", 226, .80, 1.26, 1.06, 34, bidik=(-.28, -.40), scroll=1, swipe=.3)
elif PRE == "RISOL":
    K = dict(jebol=1, vario_keluar=1)
    B = dict(pose="POSE_Pasrah", jadi_bubur=1, smile=0, frown=.8, lesu=1, blink=.35, mouth_open=.05, look_y=.2, **K)
    T = dict(kaget=1, blink=0, mouth_open=.8, smile=0)
    shot("01_utuh", 24, 5.2, 1.35, .46, 52, bidik=(0, -.1))
    shot("02_retak", 24, 5.2, 1.35, .46, 52, bidik=(0, -.1), jebol=.15, lampu=1)
    shot("03_jebol", 24, 5.2, 1.35, .46, 52, bidik=(0, -.1), jebol=.34, vario_keluar=.45, lampu=1, pose="POSE_Ngegas")
    shot("04_isi_vario", 24, 5.2, 1.35, .46, 52, bidik=(0, -.1), **K)
    shot("05_bubur", 16, 4.0, 1.5, .42, 55, **B)
    shot("06_utuh_dekat", -20, 2.6, .9, .50, 50, bidik=(0, -.7))
    shot("07_face", 12, 2.4, .72, .50, 60, bidik=(0, -.7), **K)
    shot("08_seperempat", 24, 4.6, 1.5, .40, 55, jadi_bubur=.22, **T, **K)
    shot("09_setengah", 24, 4.6, 1.5, .40, 55, jadi_bubur=.45, **T, **K)
    shot("10_face_bubur", 10, 2.2, .95, .50, 60, **B)
elif PRE == "RAMEN":
    A = dict(angkat=1, sumpit=1)
    N = dict(blink=1, smile=1, mouth_open=0, pose="POSE_Santai", **A)
    L = dict(lumer=1, keringat=1, blink=0, kaget=1, lesu=1, smile=0, frown=.6, mouth_open=.9, pose="POSE_Gantung", **A)
    shot("01_ramen_biasa", 18, 3.6, 1.75, .36, 60)
    shot("02_setengah", 18, 3.6, 1.45, .48, 60, angkat=.40, sumpit=1)
    shot("03_santai", 14, 3.6, 1.25, .56, 60, **N)
    shot("04_luntur", 14, 3.6, 1.25, .56, 60, **L)
    shot("05_belakang", 160, 3.6, 1.45, .50, 60, **A)
    shot("06_atas", 0, .9, 2.4, .34, 60)
    shot("07_ktp_dekat", 4, 1.7, .78, .67, 70, bidik=(0, -.13), **A)
    shot("08_face", 10, 1.25, .74, .66, 90, bidik=(.10, -.13), **N)
    shot("09_face_panik", 10, 1.25, .74, .64, 90, bidik=(.10, -.13), **L)
    shot("10_luntur_dekat", -8, 1.7, .78, .62, 70, bidik=(0, -.13), **L)
elif PRE == "GULING":
    N = dict(pose="POSE_Buang_Muka", urat=1, look_x=-.9, look_y=.2, marah=1)
    S0 = dict(pose="POSE_Menyikat", hadap=0, lipat_tangan=0, gosok=.3)
    shot("01_menyikat", 14, 3.9, 1.0, .70, 52, **S0)
    shot("02_melotot", 8, 3.9, 1.0, .70, 52, pose="POSE_Melotot", blink=.2)
    shot("03_ngambek", 8, 3.9, 1.0, .70, 52, chat=0, **N)
    shot("04_samping", 62, 3.9, 1.1, .70, 52, chat=0)
    shot("05_kinclong", -22, 3.9, 1.3, .70, 52, chat=0, busa=0, bersih=1, kinclong=1, angkat=.5, **N)
    shot("06_face", 8, 1.7, 1.10, 1.05, 70, pose="POSE_Melotot", chat=0)
    shot("07_face_ngambek", 0, 1.7, 1.10, 1.06, 70, chat=0, **N)
    shot("08_busa", 10, 1.8, 1.05, .50, 50, **S0)
    shot("09_siram", 0, .62, 1.25, .30, 40, angkat=1, siram=1, siram_fase=.3, busa=0, bersih=1, chat=0, hadap=0)
    shot("10_chat", -20, 2.2, 1.0, .95, 60, bidik=(-.25, 0), **S0)
elif PRE == "BADAI":
    N = dict(mengamuk=1, papan=1, marah=1, smile=.5, mouth_open=.7, petir=1, pose="POSE_Nengok_Bawah")
    shot("01_imut", 0, 3.2, 1.35, 1.20, 50)
    shot("02_tumbuh", 0, 4.6, 1.2, 1.20, 45, mengamuk=.6, papan=.5, marah=.4, putar=.03)
    shot("03_badai", 0, 4.6, 1.2, 1.20, 45, **N)
    shot("04_badai_putar", 25, 4.6, 1.0, 1.20, 45, putar=.06, **N)
    shot("05_tertiup", 0, 4.6, 1.2, 1.20, 45, tiup=-1, mengamuk=.8, lesu=1, marah=0, smile=0, frown=1, papan=1, pose="POSE_Terdorong", blink=0)
    shot("06_face_imut", 0, 1.3, 1.42, 1.41, 70)
    shot("07_face_badai", 8, 2.6, 1.85, 1.95, 60, **N)
    shot("08_corong", 0, 1.9, 1.0, .85, 50, **N)
    shot("09_kaki", 20, 1.9, .5, .35, 50, **N)
    shot("10_bawah", 0, 1.9, .25, 1.6, 30, **N)
elif PRE == "KUNTI":
    HT = dict(eye_glow=1, creepy_smile=1, mouth_open=.35, blink=0, brow_angry=.5, hair_float=.3)
    shot("01_front", 0, 4.3, 1.15, .87, 68)
    shot("02_three_quarter", 38, 4.3, 1.2, .87, 68)
    shot("03_side", 90, 4.3, 1.15, .87, 68)
    shot("04_back", 180, 4.3, 1.2, .87, 68)
    shot("05_melayang", -20, 4.6, 1.3, 1.05, 62, pose="POSE_Melayang", levitate=.6, hair_float=.35, skirt_sway=.4, eye_glow=.6)
    shot("06_face", 6, 1.35, 1.50, 1.46, 62)
    shot("07_face_hihihi", -8, 1.35, 1.46, 1.46, 62, **HT)
    shot("08_hair_cover", 4, 1.35, 1.50, 1.46, 62, hair_cover=1, eye_glow=1, blink=.1)
    shot("09_outfit", -24, 2.2, 1.05, 1.0, 55)
    shot("10_kuku", 20, 1.2, 1.35, 1.30, 50, bidik=(-.12, 0))
    shot("11_pusar", -12, 1.0, .98, .95, 60)
else:
    shot("01_front", 0, 4.3, 1.15, .87, 68)
    shot("02_three_quarter", 38, 4.3, 1.2, .87, 68)
    shot("03_side", 90, 4.3, 1.15, .87, 68)
    shot("04_back_closed", 180, 4.3, 1.2, .87, 68)
    shot("05_back_reveal", 180, 4.3, 1.2, .87, 68, hair_reveal=1)
    shot("06_face", 6, 1.35, 1.50, 1.46, 62)
    shot("07_face_haunt", -8, 1.35, 1.46, 1.46, 62, ghost_eyes=1, creepy_smile=1, blink=0, brow_angry=.6, hair_float=.35)
    shot("08_hole_macro", 165, 1.25, 1.15, 1.05, 60, hair_reveal=1, hole_glow=.6)
    shot("09_outfit", -24, 2.2, 1.05, 1.0, 55)
