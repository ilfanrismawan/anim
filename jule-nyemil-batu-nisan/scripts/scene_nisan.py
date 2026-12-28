"""Penyusun scene per shot (di dalam Blender): muat aset baru & lama, pose dua jenis rig, kamera dari shot_plan.json, cahaya per waktu.
Kamera memakai compose_camera.aim_at_screen, jadi posisi subjek di layar selalu mengikuti storyboard."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Euler, Matrix, Vector as V
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.append(r"D:\Anim\.agents\skills\educational-3d-director\scripts")
import compose_camera as CC  # noqa: E402
import nisan_api as N  # noqa: E402
R = math.radians
D = Path(r"D:\Anim")
A = ROOT / "assets"
FILE = {
    "CHR_jule": A / "chr_jule/CHR_Jule_Nisan.blend", "CHR_dokter": A / "chr_pendukung/CHR_Pendukung_Nisan.blend", "CHR_petugas": A / "chr_pendukung/CHR_Pendukung_Nisan.blend",
    "PROP_Akuarium": A / "props/PROP_Akuarium.blend", "SET_RumahSakit": A / "sets/SET_RumahSakit.blend", "SET_Kelurahan": A / "sets/SET_Kelurahan.blend", "SET_KuburanBelakang": A / "sets/SET_KuburanBelakang.blend",
    "CHR_ibu": D / "jule-ngecas-pusar/assets/chr_pendukung/CHR_Pendukung.blend", "CHR_bapak": D / "jule-ngecas-pusar/assets/chr_pendukung/CHR_Pendukung.blend",
    "CHR_Kipas": D / "ketika-maneh-jadi-mie-ayam/assets/kipas/CHR_Kipas.blend", "PROP_HP_Kipas": D / "ketika-maneh-jadi-mie-ayam/assets/kipas/CHR_Kipas.blend",
    "CHR_PakWowo": D / "Assets/characters/CHR_Seri.blend", "SET_kamar_gamer": D / "tidur-duluan/assets/SET_tidur.blend",
    "ENV_Luar": A / "sets/ENV_Sekitar.blend", "ENV_HiasKamar": A / "sets/ENV_Sekitar.blend", "ENV_Plafon": A / "sets/ENV_Sekitar.blend",
    **{k: A / "props/PROP_Tambahan.blend" for k in ("PROP_Nyamuk", "PROP_Sendok", "PROP_Senter", "PROP_SelimutNisan")}}
PLAN = {s["id"]: s for s in json.loads((ROOT / "shot_plan.json").read_text(encoding="utf8"))["shots"]}


def O(n):
    return bpy.data.objects[n]


def segar():
    bpy.context.view_layer.update()


def baru(bg=(.02, .025, .045), k=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "BLENDER_EEVEE"
    S.render.fps, S.render.fps_base = 60, 1.
    S.render.resolution_x, S.render.resolution_y = 1080, 1920
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
    S.render.film_transparent = False
    langit(bg, bg, k)


def langit(bawah, atas, k=1., bintang=0., awan=None):
    """Dunia gradasi vertikal (cakrawala -> zenit), dengan awan tipis dan bintang supaya langit tidak polos."""
    w = bpy.data.worlds.new("Langit")
    w.use_nodes = True
    nt = w.node_tree
    n = nt.nodes
    b = n["Background"]
    tc, sp, rp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .0, (*bawah, 1), .45, (*atas, 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs[0])
    if awan:
        mp, no, rr, mx = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeMix")
        mp.inputs["Scale"].default_value = (2.2, 2.2, 7.)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.6, 7
        rr.color_ramp.elements[0].position, rr.color_ramp.elements[1].position = .46, .74
        mx.data_type = "RGBA"; mx.inputs[7].default_value = (*awan, 1)
        nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"]); nt.links.new(no.outputs[0], rr.inputs[0])
        nt.links.new(rr.outputs[0], mx.inputs[0]); nt.links.new(rp.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs[0])
    if bintang:
        vo, lt, ad, mu = n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeMath"), n.new("ShaderNodeMix"), n.new("ShaderNodeMath")
        vo.inputs["Scale"].default_value = 46
        lt.operation, lt.inputs[1].default_value, mu.operation, mu.inputs[1].default_value = "LESS_THAN", .075, "MULTIPLY", bintang
        ad.data_type, ad.blend_type = "RGBA", "ADD"; ad.inputs[7].default_value = (.8, .88, 1, 1)
        src = b.inputs[0].links[0].from_socket
        nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"]); nt.links.new(vo.outputs["Distance"], lt.inputs[0]); nt.links.new(lt.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[0])
        nt.links.new(src, ad.inputs[6]); nt.links.new(ad.outputs[2], b.inputs[0])
    b.inputs[1].default_value = k
    bpy.context.scene.world = w


def muat(*cols):
    for c in cols:
        p = FILE.get(c, A / "props/PROP_Nisan.blend")
        with bpy.data.libraries.load(str(p), link=False) as (s, d):
            assert c in s.collections, (c, p)
            d.collections = [c]
        bpy.context.scene.collection.children.link(d.collections[0])
    segar()


def taruh(root, loc, rot=(0, 0, 0), sc=None):
    o = O(root)
    o.location, o.rotation_euler = loc, Euler([R(a) for a in rot])
    if sc:
        o.scale = (sc,) * 3
    segar()


def taruh_pusat(root, pusat, rot, titik):
    """Putar root lalu geser sehingga titik lokal `titik` jatuh di `pusat`."""
    e = Euler([R(a) for a in rot])
    taruh(root, V(pusat) - e.to_matrix() @ V(titik), rot)


def sembunyi(cond):
    for o in bpy.data.objects:
        if cond(o.name):
            o.hide_render = True


def jule(pose, expr, loc=(0, 0, 0), rot=(0, 0, 0), **k):
    N.pose("JULE", pose) if isinstance(pose, str) else pose_dict("JULE", pose)
    N.expr("JULE", expr)
    for a, b in k.items():
        N.set("JULE_Root", a, b)
    taruh("JULE_Root", loc, rot)


def pose_dict(P, d):
    BC = N._bc()
    BC.POSES["_sementara"] = d
    BC.apply_pose(P, "_sementara")


def gabung(*ps, **k):
    BC = N._bc()
    d = {}
    for p in ps:
        d.update(BC.POSES[p])
    d.update({a: tuple(R(x) for x in b) if isinstance(b, tuple) else b for a, b in k.items()})
    return d


def T(induk, p=(0, 0, 0)):
    """Titik dunia dari koordinat lokal induk."""
    segar()
    return O(induk).matrix_world @ V(p)


MATA, MULUT, DAHI, HIDUNG = (0, -.27, .225), (0, -.28, .09), (0, -.28, .37), (0, -.30, .16)


# ---------- rig bertulang (ibu, bapak, Pak Wowo): arah tulang dalam ruang rig, depan = -Y, L = +X
def arah(P, tulang, d):
    rig = O(f"{P}_Rig")
    segar()
    pb = rig.pose.bones[tulang]
    b = pb.bone
    q = (b.tail_local - b.head_local).normalized().rotation_difference(V(d).normalized())
    m = q.to_matrix().to_4x4() @ b.matrix_local.to_3x3().to_4x4()
    m.translation = pb.head
    pb.matrix = m
    segar()


def putar(P, tulang, a):
    pb = O(f"{P}_Rig").pose.bones[tulang]
    segar()
    pb.matrix = pb.matrix @ Matrix.Rotation(R(a), 4, "Y")
    segar()


POSE = {
    "berdiri": {},
    "bungkuk": dict(spine=(0, -.55, 1), neck=(0, -.8, .8), head=(0, -.75, 1), upperarm_L=(.25, -.5, -1), forearm_L=(.0, -.6, -.8), upperarm_R=(-.25, -.5, -1), forearm_R=(0, -.6, -.8)),
    "gotong": dict(spine=(0, -.22, 1), upperarm_R=(-.55, -.25, -.8), forearm_R=(-1, -.1, -.05), hand_R=(-1, -.1, .3), upperarm_L=(-.05, -.75, -.65), forearm_L=(-1, -.35, -.05), hand_L=(-1, -.1, .3),
                   thigh_L=(0, -.6, -1), shin_L=(0, .1, -1), thigh_R=(0, .45, -1), shin_R=(0, .9, -.8)),
    "duduk": dict(thigh_L=(.12, -1, .05), shin_L=(0, -.35, -1), thigh_R=(-.12, -1, .05), shin_R=(0, -.35, -1)),
    "ulur": dict(upperarm_R=(-.15, -.8, -.45), forearm_R=(0, -1, .05), hand_R=(0, -1, .05)),
    "sendok": dict(spine=(0, -.5, 1), neck=(0, -.7, .9), head=(0, -.7, 1), upperarm_R=(-.35, -.75, -.6), forearm_R=(.25, -.75, .45), hand_R=(.2, -.8, .1), upperarm_L=(.25, -.4, -1), forearm_L=(0, -.6, -.8)),
    "senter": dict(upperarm_R=(-.35, -.5, -.8), forearm_R=(.1, -1, .15), hand_R=(.1, -1, .05), upperarm_L=(.6, -.15, -.5), forearm_L=(-.25, -.25, 1), hand_L=(-.5, .1, 1)),
    "tepuk": dict(upperarm_L=(.35, -.55, -.7), forearm_L=(-.75, -.55, .55), hand_L=(-.5, -.4, .8), upperarm_R=(-.35, -.55, -.7), forearm_R=(.75, -.55, .55), hand_R=(.5, -.4, .8)),
    "hormat": dict(spine=(0, -.2, 1), upperarm_L=(.3, -.25, -1), forearm_L=(-.8, -.5, -.1), upperarm_R=(-.3, -.25, -1), forearm_R=(.8, -.5, -.1)),
}
URUT = ("spine", "neck", "head", "upperarm", "forearm", "hand", "thigh", "shin")


def orang(P, *pose, loc=(0, 0, 0), rz=0., ganti=None, **face):
    ad = O(f"{P}_Rig").animation_data
    if ad:                                  # aksi bawaan (WOWO) menimpa pose saat render; driver tetap
        ad.action = None
        for t in ad.nla_tracks:
            t.mute = True
    for pb in O(f"{P}_Rig").pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    d = {}
    for p in pose:
        d.update(POSE[p])
    d.update(ganti or {})
    taruh(f"{P}_Root", loc, (0, 0, rz))
    for k in sorted(d, key=lambda x: URUT.index(x.split("_")[0])):
        if k.replace("_", ".") in O(f"{P}_Rig").pose.bones:
            arah(P, k.replace("_", "."), d[k])
    for k, v in face.items():
        O(f"{P}_Root")[k] = float(v)
    O(f"{P}_Root").update_tag()
    segar()


def tulang(P, b, ujung=True):
    segar()
    rig = O(f"{P}_Rig")
    pb = rig.pose.bones[b]
    return rig.matrix_world @ (pb.tail if ujung else pb.head)


def wajah(P):
    """Titik di antara kedua mata."""
    h = tulang(P, "head", False)
    m = O(f"{P}_Rig").matrix_world.to_3x3() @ O(f"{P}_Rig").pose.bones["head"].matrix.to_3x3() @ O(f"{P}_Rig").data.bones["head"].matrix_local.to_3x3().inverted()
    z = .17 if P != "WOWO" else .16
    return h + m @ V((0, -.13, z))


# ---------- kamera & cahaya
BOLEH = ("SET_", "Hias_", "Env_", "Plafon_", "LED_", "POSTER", "CLOCK", "SHELF", "DESK", "CHAIR", "FAN_", "RS_Belakang", "RS_Kiri", "RS_Kanan", "RS_Pilar", "KEL_Belakang", "KEL_Kiri", "KEL_Kanan", "KEL_Daun", "KEL_Pot", "KUB_Pagar", "KUB_Daun", "KUB_Rumput")


KAM = {}                                    # argumen kamera terakhir; dibaca anim_lib untuk gerak kamera


def kamera(sid, t, az=0., el=0., h=1.35, roll=0., tembus=True, lensa=None, uv=None):
    """t = titik subjek; az derajat dari depan (-Y), + ke kanan (+X); h = tinggi bidang frame di jarak subjek (m)."""
    p = PLAN[sid]
    S = bpy.context.scene
    c = bpy.data.cameras.new("CAM_" + sid)
    c.lens, c.clip_start, c.clip_end = lensa or p["lens_mm"], .01, 200
    o = bpy.data.objects.new("CAM_" + sid, c)
    S.collection.objects.link(o)
    S.camera = o
    d = h * c.lens / 36
    t = V(t)
    o.location = t + d * V((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
    segar()
    u, v = CC.aim_at_screen(o, t, *(uv or p["subject_screen_pos"]), roll_deg=roll)[:2]
    KAM.clear(); KAM.update(sid=sid, o=o, t=t.copy(), az=az, el=el, h=h, roll=roll, uv=tuple(uv or p["subject_screen_pos"]), tembus=tembus)
    c.dof.use_dof = p["shot_size"] in ("ECU", "CU", "MCU")
    c.dof.focus_distance, c.dof.aperture_fstop = d, 2.8 if d > 1 else 5.6
    segar()
    if tembus:                                  # dinding di antara kamera dan subjek disembunyikan
        tembusi(o.location, t, d)
    print(f"KAMERA {sid} lokasi {tuple(round(x, 2) for x in o.location)} uv ({u:.2f},{v:.2f})")
    return o


def tembusi(loc, t, d):
    for _ in range(25):
        dg = bpy.context.evaluated_depsgraph_get()
        hit, _p, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, loc, (t - loc).normalized(), distance=d - .25)
        if not hit or not ob.name.startswith(BOLEH):
            break
        O(ob.name).hide_render = O(ob.name).hide_viewport = True
        segar()


def lampu(loc, tgt, e, c=(1, 1, 1), s=.8, kind="AREA"):
    l = bpy.data.lights.new("Lampu", kind)
    l.energy, l.color = e, c
    if kind == "AREA":
        l.size = s
    elif kind == "SUN":
        l.angle = R(s)
    else:
        l.shadow_soft_size = s
    o = bpy.data.objects.new("Lampu", l)
    o.location, o.rotation_euler = loc, (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    return o


def tiga(t, az=-35, key=28, kc=(1, .84, .66), rim=40, rc=(.42, .58, 1), fill=7, fc=(.6, .7, 1), r=1.5):
    """Key, rim, fill relatif terhadap subjek (az seperti kamera)."""
    t = V(t)
    def p(a, el, d):
        return t + d * V((math.sin(R(a)) * math.cos(R(el)), -math.cos(R(a)) * math.cos(R(el)), math.sin(R(el))))
    lampu(p(az, 35, r), t, key, kc, .7); lampu(p(az + 190, 40, r), t, rim, rc, .5); lampu(p(-az + 10, 5, r * 1.2), t, fill, fc, 1.2)
