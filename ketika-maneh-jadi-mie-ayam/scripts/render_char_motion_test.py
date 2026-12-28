"""Uji gerak @60fps, karakter di-append dari file aset (bukan dibuka langsung).

blender -b --factory-startup -P scripts/render_char_motion_test.py -- sundel|mie|wowo|pns|kipas|kipas_sakit|risoles|ramen|guling|badai|duet
sundel: putar 360 (6 dtk). mie: purwarupa pembuka one-shot (5 dtk). wowo: galak -> marah -> masjid (6 dtk). duet: satu gambar kedua tokoh."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V

P = Path(__file__).resolve().parents[1]
MODE = sys.argv[sys.argv.index("--") + 1]
STEP = int(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 1     # pratinjau: tiap STEP frame
FILES = {"sundel": ("sundel_baddie/CHR_Sundel_Baddie.blend", "CHR_Sundel_Baddie"), "mie": ("mie_ayam_tokoh/CHR_MieAyam.blend", "CHR_MieAyam"), "wowo": ("pak_wowo/CHR_PakWowo.blend", "CHR_PakWowo"), "pns": ("pns_streamer/CHR_PNS_Streamer.blend", "CHR_PNS_Streamer"), "kipas": ("kipas/CHR_Kipas.blend", "CHR_Kipas"), "risoles": ("risoles/CHR_Risoles.blend", "CHR_Risoles"), "ramen": ("ramen/CHR_Ramen.blend", "CHR_Ramen"), "guling": ("guling/CHR_Guling.blend", "CHR_Guling"), "badai": ("badai/CHR_Badai.blend", "CHR_Badai")}
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
for m in {"duet": ("sundel", "mie"), "kipas": ("kipas", "pns"), "kipas_sakit": ("kipas",), "badai": ("badai", "mie", "kipas")}.get(MODE, (MODE,)):
    with bpy.data.libraries.load(str(P / "assets" / FILES[m][0]), link=False) as (a, b):
        b.collections = [FILES[m][1]]
        b.actions = [n for n in a.actions if n.startswith("POSE_")]
    S.collection.children.link(b.collections[0])
S.render.engine = "BLENDER_EEVEE"
S.render.fps = 60
S.render.resolution_x, S.render.resolution_y = 432, 768
S.eevee.taa_render_samples = 8
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("W")
S.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.03, .035, .055, 1)
bpy.ops.mesh.primitive_plane_add(size=14)
m = bpy.data.materials.new("floor")
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .055, .075, 1)
bpy.context.object.data.materials.append(m)
piv = bpy.data.objects.new("Pivot", None)
S.collection.objects.link(piv)


def look(o, loc, tgt):
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler("XYZ", o.rotation_euler)      # sudut terdekat, tidak memutar balik


def put(data, loc, tgt, parent=piv):
    o = bpy.data.objects.new("x", data)
    S.collection.objects.link(o)
    look(o, loc, tgt)
    o.parent = parent
    return o


for loc, e, sz, c in (((-1.5, -2.2, 2.5), 75, 1.1, (1, .9, .82)), ((1.9, -1.5, 1.3), 22, 1.6, (.62, .72, 1)), ((1.5, 1.9, 2.3), 95, .8, (.45, .62, 1)), ((-1.6, 1.7, 1.8), 55, .7, (1, .3, .4))):
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.size, l.color = e, sz, c
    put(l, loc, (0, 0, 1.1))
cam = bpy.data.cameras.new("cam")
cam.lens = 62
cam.clip_start = .005
S.camera = put(cam, (0, -4.0, 1.2), (0, 0, .93))
fr = lambda t: 1 + round(t * 60)


def key(R, prop, *kv):
    for t, v in kv:
        R[prop] = float(v)
        R.keyframe_insert(f'["{prop}"]', frame=fr(t))


def set_pose(rig, name):
    for ly in bpy.data.actions[name].layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    bn, at = fc.data_path.split('"')[1], fc.data_path.rsplit(".", 1)[1]
                    getattr(rig.pose.bones[bn], at)[fc.array_index] = fc.evaluate(1)


def sundel():
    R = bpy.data.objects["SUNDEL_Root"]
    for t, d in ((.5, 0), (2.4, 180), (3.6, 180), (5.2, 360)):
        piv.rotation_euler.z = math.radians(d)
        piv.keyframe_insert("rotation_euler", index=2, frame=fr(t))
    key(R, "blink", (0, .3), (.15, .3), (.22, 1), (.32, .3), (5.1, .3), (5.2, 0))
    key(R, "hair_reveal", (2.3, 0), (3.1, 1), (4.0, 1), (4.8, 0))
    key(R, "hole_glow", (2.8, 0), (3.2, .5), (3.7, 0))
    key(R, "hair_sway", (.5, 0), (1.3, -.5), (2.4, .25), (3.0, 0), (4.4, -.5), (5.3, .2), (5.9, 0))
    key(R, "skirt_sway", (.5, 0), (1.3, -.5), (2.4, .3), (3.0, 0), (4.4, -.5), (5.3, .25), (5.9, 0))
    key(R, "ghost_eyes", (5.1, 0), (5.35, 1))
    key(R, "creepy_smile", (5.1, 0), (5.6, 1))
    return 360


def poses(rig, *kv):
    rig.animation_data.action = None
    for t, a in kv:
        set_pose(rig, a)
        for b in rig.pose.bones:
            b.keyframe_insert("rotation_quaternion", frame=fr(t))
            b.keyframe_insert("location", frame=fr(t))


def wowo():
    """Galak -> meledak marah -> jadi masjid. Kamera bergerak terus, tanpa cut."""
    R = bpy.data.objects["WOWO_Root"]
    poses(bpy.data.objects["WOWO_Rig"], (0, "POSE_Galak"), (1.0, "POSE_Galak"), (1.45, "POSE_Marah"), (2.9, "POSE_Marah"), (3.3, "POSE_Tegak"), (6, "POSE_Tegak"))
    c = S.camera
    c.parent = None
    for t, loc, tg in ((0, (.35, -3.6, 1.30), (0, 0, .95)), (2.0, (-.25, -2.5, 1.20), (0, 0, 1.12)), (3.0, (-.5, -2.7, 1.12), (0, 0, 1.08)), (4.3, (-1.6, -5.6, .55), (0, 0, .84)), (6, (-.9, -5.1, .50), (0, 0, .88))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "blink", (0, .25), (.4, .25), (.48, 1), (.58, .25), (1.1, .25), (1.3, 0))
    key(R, "look_x", (0, .8), (.55, .8), (.75, 0))
    key(R, "galak", (0, .45), (1.0, .5), (1.4, 1))
    key(R, "marah", (1.0, 0), (1.9, 1))
    key(R, "frown", (1.1, .6), (1.4, 0))
    key(R, "mouth_open", (1.15, 0), (1.45, .9), (1.75, .45), (2.0, 1), (2.3, .5), (2.6, 1))
    key(R, "asap_kuping", (1.5, 0), (1.9, 1), (3.0, .9), (3.5, 0))
    key(R, "asap_fase", (1.4, 0), (3.6, 1))
    key(R, "jadi_masjid", (3.25, 0), (4.3, 1))
    for a in (4.45, 5.15):
        key(R, "gelombang", (a, 0), (a + .65, 1), (a + .67, 0))
    return 360


def pns():
    """Pegawai lesu -> live menyala -> kamera menembus ring light -> turun: ternyata pakai kolor."""
    R = bpy.data.objects["PNS_Root"]
    poses(bpy.data.objects["PNS_Rig"], (0, "POSE_Duduk_Kerja"), (1.1, "POSE_Duduk_Kerja"), (1.6, "POSE_Streaming"), (3.6, "POSE_Streaming"), (4.1, "POSE_Duduk_Sapa"), (6, "POSE_Duduk_Sapa"))
    c = S.camera
    c.parent = None
    cam.lens = 38
    for t, loc, tg in ((0, (0, -2.55, 1.16), (0, 0, 1.08)), (1.3, (0, -1.95, 1.17), (0, 0, 1.12)), (2.5, (0, -.98, 1.18), (0, 0, 1.17)), (3.3, (.04, -.84, 1.18), (0, 0, 1.18)), (3.9, (.52, -1.00, 1.08), (.02, 0, 1.05)), (4.9, (.95, -1.45, .50), (0, -.10, .52)), (6, (.85, -1.40, .40), (0, -.12, .42))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "ring_nyala", (0, 0), (1.15, 0), (1.22, 1), (1.28, .3), (1.36, 1))
    key(R, "mode_streamer", (1.2, 0), (1.55, 1))
    key(R, "rgb_fase", (0, 0), (6, 1))
    key(R, "lelah", (0, 1), (1.2, 1), (1.5, 0))
    key(R, "semangat", (1.25, 0), (1.6, 1), (6, .8))
    key(R, "smile", (1.3, 0), (1.6, .9))
    key(R, "frown", (1.2, .4), (1.5, 0))
    key(R, "blink", (0, .5), (.5, .5), (.6, 1), (.75, .5), (1.2, .5), (1.4, .05), (2.6, .05), (2.68, 1), (2.8, .1))
    key(R, "look_y", (0, -.8), (1.15, -.8), (1.35, 0))
    key(R, "mouth_open", (1.35, 0), (1.6, .5), (2.0, .2), (2.4, .6), (2.9, .25), (3.5, .6), (4.2, .3), (5, .6), (6, .3))
    key(R, "finger_heart", (1.6, 0), (1.8, 1), (3.55, 1), (3.7, 0))
    key(R, "hadiah", (1.8, 0), (4.4, 1))
    return 360


def kipas():
    """Transisi asli: kipas scroll -> lowongan PNS -> kamera menembus sela baling-baling -> ring light PNS streamer."""
    R, N = bpy.data.objects["KIPAS_Root"], bpy.data.objects["PNS_Root"]
    N.location, N.rotation_euler = (.20, -3.7, 0), (0, 0, math.pi)
    poses(bpy.data.objects["KIPAS_Rig"], (0, "POSE_Scroll"), (2.0, "POSE_Scroll"), (2.2, "POSE_Kaget"), (2.7, "POSE_Kaget"), (3.2, "POSE_Depan"), (6, "POSE_Depan"))
    c = S.camera
    c.parent = None
    cam.lens = 34
    for t, loc, tg in ((0, (-.62, .78, 1.40), (-.22, -.30, 1.06)), (1.7, (-.50, .34, 1.22), (-.34, -.44, 1.05)), (2.3, (-.50, .36, 1.22), (-.33, -.44, 1.05)), (3.2, (.14, .92, 1.08), (.12, -.4, 1.0)), (3.8, (.195, .50, 1.00), (.20, -1., .99)), (4.4, (.198, -.10, .990), (.20, -2., 1.05)), (6, (.20, -2.55, 1.17), (.20, -3.7, 1.17))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    for i in range(3):
        a = .30 + .60 * i
        key(R, "scroll", (a, i / 3), (a + .26, (i + 1) / 3))
        key(R, "swipe", (a - .05, 0), (a + .22, 1), (a + .48, 0))
    key(R, "kaget", (1.9, 0), (2.1, 1), (3.0, .6), (4, 0))
    key(R, "blink", (0, .42), (.75, .42), (.82, 1), (.92, .42), (1.9, .4), (2.1, 0))
    key(R, "mouth_open", (1.9, .1), (2.2, .9), (3, .5))
    key(R, "putar", (0, 0), (2.1, .10), (3.0, .45), (3.65, .60), (6, .60))
    key(R, "kabur", (2.3, 0), (2.7, .8), (3.1, .5), (3.45, 0))
    key(R, "grill_buka", (3.25, 0), (3.85, 1), (6, 1))
    key(R, "kabel_santai", (2.5, 0), (3.1, 1))
    key(R, "look_x", (3.0, -.1), (3.4, 0))
    key(N, "hadiah", (3.8, 0), (6.4, 1))
    key(N, "rgb_fase", (0, 0), (6, 1))
    key(N, "mouth_open", (4, .3), (4.5, .6), (5, .2), (5.5, .6))
    return 360


def kipas_sakit():
    """Babak badai cicilan: embusan kencang -> terkulai masuk angin."""
    R = bpy.data.objects["KIPAS_Root"]
    for o in list(bpy.data.collections["PROP_HP_Kipas"].objects):
        o.hide_render = True
    R["kabel_santai"] = 1.
    poses(bpy.data.objects["KIPAS_Rig"], (0, "POSE_Depan"), (1.0, "POSE_Depan"), (1.8, "POSE_Masuk_Angin"), (4, "POSE_Masuk_Angin"))
    c = S.camera
    c.parent = None
    cam.lens = 46
    for t, loc, tg in ((0, (.25, -2.3, 1.05), (0, 0, .92)), (4, (.12, -1.7, 1.0), (.02, 0, .93))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "angin", (0, .9), (.9, 1), (1.6, 0))
    key(R, "angin_fase", (0, 0), (1.8, 1))
    key(R, "putar", (0, 0), (1, .5), (4, .8))
    key(R, "kabur", (0, .5), (1, .5), (1.6, 0))
    key(R, "blink", (0, .15), (1, .15), (1.6, .5), (2.4, .5), (2.5, 1), (2.7, .5))
    for p, a, b in (("smile", .8, 0), ("frown", 0, 1), ("lesu", 0, 1), ("masuk_angin", 0, 1), ("look_y", 0, -.5), ("mouth_open", .4, 0)):
        key(R, p, (1.0, a), (1.75, b))
    key(R, "ingus", (1.9, 0), (3.3, 1))
    return 240


def risoles():
    """13,74-19,8 dtk VO: risoles utuh -> bergetar, retak -> jebol di kata "vario" -> "ternyata" lumer jadi bubur Pak Wowo."""
    R = bpy.data.objects["RISOL_Root"]
    poses(bpy.data.objects["RISOL_Rig"], (0, "POSE_Tegak"), (1.42, "POSE_Tegak"), (1.62, "POSE_Ngegas"), (2.0, "POSE_Ngerem"), (2.3, "POSE_Tegak"), (3.7, "POSE_Tegak"), (4.2, "POSE_Belok"), (5.1, "POSE_Pasrah"), (6.1, "POSE_Pasrah"))
    c = S.camera
    c.parent = None
    cam.lens = 34
    for t, loc, tg in ((0, (1.25, -3.2, 1.15), (.02, -.15, .50)), (1.4, (.95, -2.95, .95), (0, -.30, .48)), (1.75, (.98, -3.35, 1.10), (0, -.30, .52)), (3.6, (.70, -2.95, 1.0), (0, -.30, .50)), (5.0, (.45, -2.75, 1.25), (.05, 0, .42)), (6.1, (.25, -2.05, 1.02), (.10, 0, .48))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    for o in S.objects:                  # lanjutan gelap dari punggung Sundel
        if o.type == "LIGHT" and o.name.startswith("x"):
            e = o.data.energy
            for t, q in ((0, .02), (.35, 1)):
                o.data.energy = e * q
                o.data.keyframe_insert("energy", frame=fr(t))
    key(R, "getar", (.80, 0), *((.86 + .06 * i, (-1) ** i * (.3 + .07 * i)) for i in range(10)), (1.50, 0))
    key(R, "jebol", (.95, 0), (1.15, .13), (1.42, .15), (2.35, 1))
    key(R, "vario_keluar", (1.40, 0), (1.95, 1))
    key(R, "roda", (1.40, 0), (1.95, .22))
    key(R, "lampu", (1.0, 0), (1.1, 1), (2.6, 1), (3.0, 0))
    key(R, "asap", (1.5, 0), (1.9, 1), (3.2, 0))
    key(R, "asap_fase", (1.5, 0), (3.2, .5))
    key(R, "uap", (0, .35), (3.7, .35), (5.2, .8))
    key(R, "uap_fase", (0, 0), (6.1, 1))
    key(R, "jadi_bubur", (3.65, 0), (5.15, 1))
    key(R, "smile", (3.6, .7), (3.8, 0))
    key(R, "kaget", (3.6, 0), (3.8, 1), (4.8, 1), (5.2, 0))
    key(R, "mouth_open", (1.7, .2), (2.0, .6), (3.4, .25), (3.8, .9), (4.8, .8), (5.2, .05))
    key(R, "blink", (2.6, .12), (2.7, 1), (2.82, .12), (3.7, 0), (4.9, 0), (5.3, .35), (5.55, .35), (5.63, 1), (5.75, .35))
    key(R, "frown", (4.8, 0), (5.2, .8))
    key(R, "lesu", (4.8, 0), (5.2, 1))
    key(R, "look_x", (2.2, 0), (2.5, .7), (2.8, .7), (3.1, 0), (3.7, 0), (4.0, -.5), (4.4, .5), (4.8, 0), (5.6, 0), (5.85, .8))
    return 366


def ramen():
    """29,08-34,32 dtk VO: ramen biasa dari atas -> sumpit mencari -> KTP terangkat di kata "KTP" -> "haneut": tinta luntur, uap tersedot."""
    R = bpy.data.objects["RAMEN_Root"]
    poses(bpy.data.objects["RAMEN_Rig"], (0, "POSE_Gantung"), (2.35, "POSE_Gantung"), (2.75, "POSE_Ayun_Kiri"), (3.05, "POSE_Ayun_Kanan"), (3.4, "POSE_Santai"), (3.95, "POSE_Santai"), (4.2, "POSE_Nengok_Bawah"), (4.55, "POSE_Nengok_Bawah"), (4.8, "POSE_Gantung"))
    c = S.camera
    c.parent = None
    cam.lens = 34
    for t, loc, tg in ((0, (0, -.35, 1.45), (0, -.06, .34)), (1.2, (.10, -.95, 1.50), (0, -.05, .36)), (2.2, (.28, -1.75, 1.10), (0, -.08, .44)), (2.95, (.14, -1.70, .84), (0, -.13, .66)), (4.2, (.02, -1.18, .76), (.05, -.13, .66)), (4.6, (.02, -1.18, .76), (.05, -.13, .66)), (5.24, (.10, -1.40, .92), (.28, -.10, .86))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "aduk", (0, 0), (2.2, .22), (5.24, .30))
    key(R, "uap", (0, .9), (.8, .35), (3.9, .35), (4.4, .9))
    key(R, "uap_fase", (0, 0), (5.24, 1))
    key(R, "sedot", (4.45, 0), (5.2, 1))
    key(R, "sumpit", (1.15, 0), (2.1, 1))
    key(R, "angkat", (2.25, 0), (2.85, 1))
    key(R, "blink", (2.2, 1), (3.95, 1), (4.05, 0))
    key(R, "smile", (3.9, 1), (4.05, 0))
    key(R, "mouth_open", (2.8, 0), (3.95, 0), (4.1, 1), (4.5, .8), (4.7, 1))
    key(R, "kaget", (3.95, 0), (4.08, 1))
    key(R, "lesu", (4.1, 0), (4.5, 1))
    key(R, "look_y", (4.1, 0), (4.22, -1), (4.5, -1), (4.62, 0))
    key(R, "look_x", (4.1, 0), (4.22, -.6), (4.5, -.6), (4.62, 0))
    key(R, "lumer", (3.85, 0), (4.95, 1))
    key(R, "keringat", (3.4, 0), (4.4, 1))
    return 314


def guling():
    """43,72-48,0 dtk VO: "sikat" menggosok WC -> menoleh di kata "guling" -> "ngambek" buang muka -> disiram, kamera menyelam ke pusaran."""
    R = bpy.data.objects["GULING_Root"]
    poses(bpy.data.objects["GULING_Rig"], (0, "POSE_Menyikat"), (1.95, "POSE_Menyikat"), (2.15, "POSE_Tegak"), (2.42, "POSE_Melotot"), (2.62, "POSE_Melotot"), (2.82, "POSE_Buang_Muka"), (4.3, "POSE_Buang_Muka"))
    c = S.camera
    c.parent = None
    cam.lens = 34
    cam.clip_start = .01
    for t, loc, tg in ((0, (.42, -1.35, .62), (.02, 0, .52)), (1.0, (.30, -2.05, .74), (.0, 0, .70)), (1.95, (.16, -2.55, .95), (0, 0, .84)), (2.45, (.08, -1.75, 1.10), (0, 0, 1.02)), (3.0, (.05, -1.55, 1.12), (0, 0, 1.04)), (3.5, (0, -.80, 1.22), (0, .01, .48)), (3.9, (0, -.10, .86), (0, .015, .20)), (4.3, (0, -.004, .34), (0, .012, -.30))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "hadap", (0, 0), (2.08, 0), (2.36, 1))
    key(R, "gosok", (0, .08), (2.05, 1))
    key(R, "lipat_tangan", (0, 0), (2.2, 0), (2.5, 1))
    key(R, "chat", (0, 1), (2.3, 1), (2.62, 0))
    key(R, "busa", (0, .45), (1.6, 1), (3.05, .9), (3.4, 0))
    key(R, "bersih", (0, 0), (3.1, 1))
    key(R, "kinclong", (2.95, 0), (3.35, 1))
    key(R, "basah", (0, .3), (1.5, 1))
    key(R, "urat", (2.5, 0), (2.75, 1))
    key(R, "marah", (2.1, .6), (2.5, 1))
    key(R, "manyun", (2.6, .4), (2.85, 1))
    key(R, "blink", (2.1, .1), (2.45, .22), (2.72, .22), (2.80, 1), (2.95, .45))
    key(R, "look_x", (2.5, 0), (2.62, 0), (2.85, -.9))
    key(R, "angkat", (3.05, 0), (3.45, 1))
    key(R, "siram", (3.3, 0), (3.75, 1))
    key(R, "siram_fase", (3.1, 0), (4.3, 1))
    return 258


def badai():
    """47,2-52,9 dtk VO: awan imut "0%" -> "badai cicilan" mengamuk -> kipas meniup -> kipas masuk angin."""
    R, M, K = (bpy.data.objects[n + "_Root"] for n in ("BADAI", "MIE", "KIPAS"))
    for o in list(bpy.data.collections["PROP_HP_Kipas"].objects):
        o.hide_render = True
    R.location, R.scale = (-.42, .80, 0), (1.2, 1.2, 1.2)
    M.location, M.rotation_euler = (.20, -.10, 0), (0, 0, math.radians(-6))
    K.location, K.rotation_euler = (.84, -.62, 0), (0, 0, math.radians(-58))
    K["kabel_santai"] = 1.
    c = S.camera
    c.parent = None
    cam.lens = 34
    for t, loc, tg in ((0, (-.46, -.05, 1.70), (-.42, .80, 1.69)), (.5, (-.48, -.30, 1.68), (-.42, .80, 1.68)), (1.5, (-.16, -2.4, 1.30), (-.06, 0, 1.32)), (2.5, (-.10, -3.0, 1.0), (-.04, 0, 1.16)), (3.5, (-.10, -3.0, 1.0), (-.04, 0, 1.16)), (4.15, (-.12, -2.95, 1.05), (.14, 0, 1.12)), (4.9, (.04, -2.15, 1.05), (.72, -.60, .98)), (5.8, (.20, -1.85, 1.0), (.80, -.62, .95))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    poses(bpy.data.objects["BADAI_Rig"], (0, "POSE_Tegak"), (.6, "POSE_Miring"), (1.5, "POSE_Tegak"), (2.1, "POSE_Tegak"), (2.6, "POSE_Nengok_Bawah"), (3.6, "POSE_Nengok_Bawah"), (3.95, "POSE_Terdorong"), (5.8, "POSE_Terdorong"))
    key(R, "mengamuk", (0, 0), (2.0, 0), (2.85, 1), (3.9, 1), (4.9, .12))
    key(R, "papan", (0, 0), (2.05, 0), (2.55, 1))
    key(R, "putar", (0, 0), (2.0, .04), (5.8, .86))
    key(R, "petir", (2.6, 0), (2.95, 1), (3.5, 1), (3.8, 0))
    key(R, "tiup", (3.6, 0), (4.15, -.75), (5.0, -1))
    key(R, "marah", (2.0, 0), (2.4, 1), (3.6, 1), (3.9, 0))
    key(R, "smile", (0, .8), (3.6, .8), (3.9, 0))
    key(R, "mouth_open", (0, .1), (2.1, .1), (2.6, .8), (3.6, .7), (3.95, 1))
    key(R, "lesu", (3.6, 0), (3.95, 1))
    key(R, "frown", (3.6, 0), (3.95, .8))
    key(R, "blink", (0, .08), (.9, .08), (.98, 1), (1.08, .08), (2.1, .08), (2.5, .30), (3.6, .30), (3.85, 0))
    poses(bpy.data.objects["MIE_Rig"], (0, "POSE_Netral"), (2.1, "POSE_Netral"), (2.5, "POSE_Panik"), (5.8, "POSE_Panik"))
    key(M, "smile", (0, .6), (2.1, .6), (2.4, 0))
    key(M, "look_x", (0, -.6), (2.2, -.6), (2.6, 0), (3.4, 0), (3.7, .9))
    key(M, "look_y", (0, .9), (2.3, .9), (2.6, .2))
    key(M, "panic", (2.2, 0), (2.5, 1))
    key(M, "worry", (2.2, 0), (2.5, 1))
    key(M, "mouth_open", (2.2, 0), (2.5, 1), (3.4, .7), (4.2, .3))
    key(M, "noodle_shock", (2.2, 0), (2.5, .9), (4.4, .4))
    key(M, "noodle_sway", *((2.5 + i * .16, .8 * (-1) ** i) for i in range(12)))
    key(M, "steam", (0, 0))
    poses(bpy.data.objects["KIPAS_Rig"], (0, "POSE_Depan"), (4.75, "POSE_Depan"), (5.2, "POSE_Masuk_Angin"), (5.8, "POSE_Masuk_Angin"))
    key(K, "angin", (3.3, 0), (3.6, 1), (4.5, 1), (4.85, 0))
    key(K, "angin_fase", (3.3, 0), (4.9, 1))
    key(K, "putar", (0, 0), (3.1, .1), (4.6, .9), (5.8, 1))
    key(K, "kabur", (3.2, 0), (3.5, .5), (4.5, .5), (4.85, 0))
    for p, a, b in (("smile", .8, 0), ("frown", 0, 1), ("lesu", 0, 1), ("masuk_angin", 0, 1), ("mouth_open", .4, 0), ("blink", .1, .45)):
        key(K, p, (4.7, a), (5.1, b))
    key(K, "ingus", (5.0, 0), (5.75, 1))
    return 348


def mie():
    """Rapat di mi -> mundur -> sadar -> panik. Satu kamera tanpa cut."""
    R, rig = bpy.data.objects["MIE_Root"], bpy.data.objects["MIE_Rig"]
    rig.animation_data.action = None
    for t, a in ((0, "POSE_Netral"), (2.45, "POSE_Netral"), (2.95, "POSE_Panik"), (5., "POSE_Panik")):
        set_pose(rig, a)
        for b in rig.pose.bones:
            b.keyframe_insert("rotation_quaternion", frame=fr(t))
            b.keyframe_insert("location", frame=fr(t))
    c = S.camera
    c.parent = None
    cam.lens = 46
    for t, loc, tg in ((0, (-.10, -.44, 1.54), (-.02, -.12, 1.37)), (.7, (-.07, -.54, 1.53), (0, -.10, 1.36)), (2.2, (0, -2.1, 1.32), (0, 0, 1.22)), (3.0, (0, -2.0, 1.28), (0, 0, 1.23)), (5., (0, -1.6, 1.24), (0, 0, 1.25))):
        look(c, loc, tg)
        c.keyframe_insert("location", frame=fr(t))
        c.keyframe_insert("rotation_euler", frame=fr(t))
    key(R, "steam_phase", (0, 0), (5, .55))
    key(R, "steam", (0, .35))
    key(R, "noodle_sway", (0, 0), (1, .25), (1.9, -.2), (2.5, 0))
    key(R, "blink", (0, 1), (1.5, 1), (1.75, .45), (1.9, .9), (2.1, .25), (2.5, .25), (2.6, 1), (2.72, 0))
    key(R, "look_y", (2.1, 0), (2.3, 1), (2.6, 1), (2.75, 0))
    key(R, "worry", (1.6, .2), (2.8, 1))
    key(R, "panic", (2.62, 0), (2.85, 1))
    key(R, "noodle_shock", (2.6, 0), (2.8, 1), (3.0, .85), (3.3, .95), (5, .9))
    key(R, "mouth_open", (2.6, 0), (2.85, 1), (3.6, .8), (4, 1), (5, .85))
    key(R, "sweat", (3.2, 0), (3.6, 1))
    return 300


def duet():
    A, M = bpy.data.objects["SUNDEL_Root"], bpy.data.objects["MIE_Root"]
    A.location, A.rotation_euler = (.40, .10, 0), (0, 0, math.radians(-12))
    M.location, M.rotation_euler = (-.42, 0, 0), (0, 0, math.radians(14))
    A["look_x"] = -.8
    M["look_x"], M["worry"], M["sweat"] = .9, 1., 1.
    look(S.camera, (0, -5.2, 1.25), (0, 0, .90))
    S.render.resolution_x, S.render.resolution_y = 1080, 1350
    S.eevee.taa_render_samples = 32
    S.render.filepath = str(P / "qa/duet_sundel_mie.png")
    bpy.ops.render.render(write_still=True)


n = {"sundel": sundel, "mie": mie, "wowo": wowo, "pns": pns, "kipas": kipas, "kipas_sakit": kipas_sakit, "risoles": risoles, "ramen": ramen, "guling": guling, "badai": badai, "duet": duet}[MODE]()
if n:
    S.frame_start, S.frame_end, S.frame_step = 1, n, STEP
    D = P / "renders" / (f"motion_test_{MODE}" + ("_pratinjau" if STEP > 1 else ""))
    D.mkdir(parents=True, exist_ok=True)
    for f in D.glob("*.png"):
        f.unlink()
    S.render.filepath = str(D / "f")
    bpy.ops.render.render(animation=True)
print("DONE")
