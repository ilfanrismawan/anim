"""Scene + animasi 43 shot, dikunci ke vo.mp3.
blender -b --factory-startup -P scripts/shots.py -- S01 S02 ... [--tanpa-render]  -> scenes/shot_Sxx.blend + qa/shots/Sxx_{0,1,2}.png (awal, reveal/tengah, akhir)
t = detik sejak awal shot; w(x) = detik VO -> t. Gerak = lapisan offset di atas pose (anim.py milik gali-terus), di-bake tiap 2 frame."""
import json, math, random, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import waktu_vo as W           # milik proyek ini; harus terimpor sebelum modul gali-terus
from ld_api import *  # noqa
import anim, compose_camera as cc
from anim import G, GF, L, LF, SK, SKF, K, MK, hidup, bicara, getar, jalan, tangan, ramp, halus, lenting, kamera, add, w
from mathutils import Vector as V
anim.KATA_ = W.kata(); ROOT = Path(r"D:\Anim\video\langkahi-dulu"); pi2 = 2*math.pi; sin = math.sin
RENC = json.loads((ROOT/"shot_plan.json").read_text(encoding="utf-8"))["shot"]; PLAN = {d["id"]: d for d in RENC}
H_ = dict(ECU=.78, CU=1.05, MCU=1.40, MS=1.80, MLS=2.45, FS=2.7, WS=3.3); TGT = {}
POSES.update({
 "pegang_depan": {"Shoulder_L": (-40, 0, 0), "Elbow_L": (-62, 0, -20), "Shoulder_R": (-40, 0, 0), "Elbow_R": (-62, 0, 20)},
 "gemetar_peluk": {"Shoulder_L": (-62, 0, -10), "Elbow_L": (-52, 0, -34), "Shoulder_R": (-62, 0, 10), "Elbow_R": (-52, 0, 34)},
 "duduk_depan": {**POSES["duduk"], "Shoulder_L": (-48, 0, 0), "Elbow_L": (-44, 0, -10), "Shoulder_R": (-48, 0, 0), "Elbow_R": (-44, 0, 10)},
 "minum_duduk": {**POSES["duduk"], "Shoulder_R": (-58, 0, 6), "Elbow_R": (-92, 0, 16)},
})
# ---------- alat
def up(): bpy.context.view_layer.update()
def baru(bg=(.02, .03, .06), k=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y, S.render.fps, S.render.fps_base = 1080, 1920, 60, 1.; S.eevee.taa_render_samples = 32
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"; o = bpy.data.worlds.new("w"); o.use_nodes = True; b = o.node_tree.nodes["Background"]; b.inputs[0].default_value = (*bg, 1); b.inputs[1].default_value = k; S.world = o
def lampu(loc, tgt, e, c=(1, .95, .88), s=1.5):
    l = bpy.data.lights.new("SHT_Lampu", "AREA"); l.energy, l.color, l.size = e, c, s; o = bpy.data.objects.new("SHT_Lampu", l); o.location, o.rotation_euler = loc, (V(tgt)-V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o
def hide(*aw):
    for o in bpy.data.objects:
        if o.name.startswith(aw) and o.type != "EMPTY": o.driver_remove("hide_render"); o.driver_remove("hide_viewport"); o.hide_render = o.hide_viewport = True
def pusat(*n): up(); ps = [O(x).matrix_world @ V(c) for x in n for c in O(x).bound_box]; return sum(ps, V())/len(ps)
def tgn(P, s): return pusat(f"{P}_Hand_{s}")
def mata(P): up(); return O(f"{P}_Head").matrix_world @ V((0, -.164, .236))
def diam(P, piv, *r): O(f"{P}_{piv}").rotation_euler = [R(a) for a in r]
def kam(tgt, yaw=0, z=None, H=None, loc=None, f=None, u=None, v=None, mm=None):
    """Kamera dari arah yaw (0 = depan, + = kanan). Lensa, ukuran, dan titik layar dari shot_plan kecuali ditimpa."""
    d = PLAN[anim.Z["id"]]; S = bpy.context.scene; m = re.search(r"\((0,\d+); (0,\d+)\)", d["subjek"]); u = u or float(m[1].replace(",", ".")); v = v or float(m[2].replace(",", "."))
    c = bpy.data.cameras.new("CAM"); c.lens, c.clip_start, c.clip_end = mm or d["lensa_mm"], .02, 200; o = bpy.data.objects.new("CAM", c); S.collection.objects.link(o); S.camera = o; tgt = V(tgt)
    if loc is None: D = (H or H_[d["ukuran"]])*c.lens/36; dz = z-tgt.z if z is not None else 0.; r = math.sqrt(max(.01, D*D-dz*dz)); loc = tgt+V((r*sin(R(yaw)), -r*math.cos(R(yaw)), dz))
    o.location = loc; cc.aim_at_screen(o, tgt, u, v); cc.setup_guides(o); TGT["t"], TGT["uv"] = tuple(tgt), (u, v)
    if f: c.dof.use_dof = True; c.dof.focus_distance = (tgt-V(loc)).length; c.dof.aperture_fstop = f
def mat(n, c, e=0., a=1.):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e; b.inputs["Alpha"].default_value = a
    if a < 1: m.surface_render_method = "BLENDED"
    return m
def bola(n, p, r, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=p); o = bpy.context.object; o.name = n; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def tampil(o, *ks):
    """ks = (t, terlihat)"""
    for t, y in ks:
        o.hide_render = o.hide_viewport = not y; f = max(1, round(t*60)+1); o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def hitam(t):
    """Potong ke hitam mulai t: bidang hitam menempel di depan lensa."""
    c = bpy.context.scene.camera; bpy.ops.mesh.primitive_plane_add(size=.4); o = bpy.context.object; o.name = "SHT_Hitam"; o.parent = c; o.location = (0, 0, -.03); o.data.materials.append(mat("HitamPekat", (0, 0, 0))); o.active_material.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; tampil(o, (0, False), (t, True))
def kelompok(nm, awalan, asal, loc, rot=(0, 0, 0)):
    """Kumpulkan benda yang menyatu di set ke satu empty, lalu pindahkan."""
    e = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(e); e.location = asal; up()
    for o in [o for o in bpy.data.objects if o.name.startswith(awalan)]: m = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = m
    e.location = loc; e.rotation_euler = [R(a) for a in rot]; up(); return e
def ikut(anak, induk): anim.tempel(anak, induk)
def sekop(P, root="SKP_Root", s="R", loc=(0, -.07, -1.), rot=(0, 0, 0)): up(); o = O(root); o.parent = O(f"{P}_Elbow_{s}"); o.matrix_parent_inverse.identity(); o.location = loc; o.rotation_euler = [R(a) for a in rot]
def merem(P):
    """Mata terpejam."""
    for s in "LR":
        if f"{P}_Eye_{s}" in bpy.data.objects: o = O(f"{P}_Eye_{s}"); o.scale.z *= .14
def nangis(P):
    """Ubah wajah ketawa jadi menangis meraung: alis miring, mata terpejam ke bawah, mulut menganga tinggi."""
    for q, x in (("L", 1), ("R", -1)):
        for n, r in ((f"{P}_EyeArc_Ketawa_{q}", None), (f"{P}_Brow_Ketawa_{q}", 26*x)):
            if n in bpy.data.objects:
                o = O(n)
                if r is None: o.rotation_euler.x += math.pi; o.location.z -= .012
                else: o.rotation_mode = "XYZ"; o.rotation_euler.y += R(r); o.location.z += .012
    for n, k in ((f"{P}_Mouth_Ketawa", (.80, 1, 1.55)), (f"{P}_Teeth_Ketawa", (.75, 1, .9)), (f"{P}_Tongue_Ketawa", (.85, 1, 1.4))):
        if n in bpy.data.objects: o = O(n); o.scale = [a*b for a, b in zip(o.scale, k)]; o.location.z += dict(M=-.016, T=0)[n.split("_")[1][0]] - (.024 if "Tongue" in n else 0)
def telunjuk(P, s="R"):
    up(); e, h = O(f"{P}_Elbow_{s}"), O(f"{P}_Hand_{s}"); c = pusat(h.name); d = (c-e.matrix_world.translation).normalized(); m = h.data.materials[0]
    for k in range(6): o = bola(f"SHT_Telunjuk{k}", c+d*(.045+.022*k), .030-.0012*k, m); ikut(o.name, e.name)
def balik(P, dari, ke, t0, t1, e=halus):
    """Pose dasar = `ke`; tampil sebagai pose `dari` sampai t0, lalu berpindah."""
    a, b = POSES[dari], POSES[ke]
    for p in PIVOTS:
        d = V(a.get(p, (0, 0, 0)))-V(b.get(p, (0, 0, 0)))
        if d.length: G(P, p, (t0, tuple(d)), (t1, (0, 0, 0)), e=e)
def lari(P, hz=2.7, amp=40):
    for s, q in (("L", 0), ("R", math.pi)):
        GF(P, f"Leg_{s}", lambda t, q=q: (-12+amp*sin(pi2*hz/2*t+q), 0, 0)); GF(P, f"Knee_{s}", lambda t, q=q: (18+62*max(0, sin(pi2*hz/2*t+q+1.9)), 0, 0)); GF(P, f"Shoulder_{s}", lambda t, q=q: (-amp*.95*sin(pi2*hz/2*t+q), 0, 0))
    LF(f"{P}_Pelvis", lambda t: (0, 0, .055*abs(sin(pi2*hz/2*t)))); GF(P, "Spine", lambda t: (0, 0, 7*sin(pi2*hz/2*t)))
def keprok(P, hz=2.4, f0=0.):
    q = lambda t: 38*(.5+.5*sin(pi2*hz*t-1.2+f0)); GF(P, "Shoulder_L", lambda t: (0, 0, q(t))); GF(P, "Shoulder_R", lambda t: (0, 0, -q(t)))
# ---------- 1 langkahi mayat ibu
def b_ambang(pintu=0): baru(); muat("SET_Ambang.blend"); kontrol("AMB_Root", pintu=pintu); tokoh("kamu_nikah", "ibu"); pose("IBU", "hadang"); muka("IBU", "marah")
def buket_nikah(): muat(GT/"PROP_Buket.blend") if (GT/"PROP_Buket.blend").exists() else muat(GT/"PROP_Makam.blend", "PROP_Buket")
def S01():
    b_ambang(); buket_nikah(); taruh("IBU_Root", (.10, 1.15, 0), -6); taruh("KAMUN_Root", (-.66, .45, 0), 122); pose("KAMUN", "pegang_depan"); up(); o = O("BUKET_Root"); o.location = (tgn("KAMUN", "L")+tgn("KAMUN", "R"))/2+V((.03, 0, .08)); o.rotation_euler = (R(12), R(10), 0); kam(mata("IBU"), 8, z=.6, H=3.75)
    hidup("IBU"); hidup("KAMUN", .4); GF("IBU", "Head", lambda t: (0, 0, 15*sin(pi2*1.5*t)*(1-halus((t-1.3)/.4)))); G("IBU", "Spine", (0, (0, 0, 0)), (w(.42), (0, 0, 0)), (w(.42)+.12, (9, 0, 0)), (1.9, (5, 0, 0)), e=lenting); G("KAMUN", "Spine", (w(.42), (0, 0, 0)), (w(.42)+.16, (-7, 0, 0)), (1.9, (-4, 0, 0))); kamera(ramp((0, 0), (1.9, .05)))
def S02():
    b_ambang(); taruh("IBU_Root", (.10, 1.05, 0), -14); pose("IBU", "tunjuk_bawah"); taruh("KAMUN_Root", (-.40, .02, 0), 160); kam(mata("IBU"), 6, z=1.42, H=1.35, f=3.5)
    hidup("IBU"); bicara("IBU", 1.9, 3.4, 1.3); a = w(2.50); G("IBU", "Shoulder_R", (0, (-34, 0, 0)), (a-.05, (-40, 0, 0)), (a+.10, (0, 0, 0)), (a+.3, (-8, 0, 0)), (a+.42, (0, 0, 0)), e=lenting); G("IBU", "Head", (0, (0, 0, -8)), (a, (0, 0, -8)), (a+.12, (8, 0, -4)), (1.5, (0, 0, -8))); kamera(ramp((0, 0), (1.6, .09)))
def S03():
    b_ambang(); hide("IBU_"); taruh("KAMUN_Root", (-.10, .55, 0), 10); kam(mata("KAMUN"), 0, H=1.45, f=4); hidup("KAMUN"); e = O("KAMUN_Spine").matrix_world
    d = [e @ V((q*.05, -.20, .335)) for q in (1, -1)]
    for s, p in zip("LR", d): tangan("KAMUN", s, (0, None), (.40, p), (.95, p), (1.35, None))
    G("KAMUN", "Head", (0, (0, 0, -8)), (.3, (0, 0, 0)), (.55, (0, 7, 0)), (.75, (0, -6, 0)), (.95, (0, 0, 0)), (1.25, (0, 0, 0)), (1.5, (22, 0, 24)), (1.88, (22, 0, 24))); LF("KAMUN_Spine", lambda t: (0, 0, .018*max(0, sin(pi2*1.1*t))*(t < .9)))
    kamera(ramp((0, 0), (1.9, .05)))
def S04():
    b_ambang(1); hide("IBU_"); muat("PROP_Kubur.blend", "PROP_Jenazah"); taruh("JNZ_Root", (0, 1.25, 0)); taruh("KAMUN_Root", (.04, 1.80, .02), 180); kam((0, 1.25, .30), 0, z=.25, H=3.5, u=.5, v=.40)
    L("KAMUN_Root", (0, (0, -1.18, 0)), (.25, (0, -1.12, 0)), (.85, (0, -.52, 0)), (1.05, (0, -.46, 0)), (1.65, (0, 0, 0)), (2.0, (0, .16, 0)))
    G("KAMUN", "Leg_L", (.10, (0, 0, 0)), (.42, (-82, 0, 0)), (.85, (-34, 0, 0)), (1.35, (6, 0, 0)), (1.75, (0, 0, 0))); G("KAMUN", "Knee_L", (.10, (0, 0, 0)), (.42, (78, 0, 0)), (.85, (4, 0, 0)), (1.6, (0, 0, 0)))
    G("KAMUN", "Leg_R", (.3, (0, 0, 0)), (.85, (34, 0, 0)), (1.25, (-70, 0, 0)), (1.65, (-10, 0, 0)), (1.95, (0, 0, 0))); G("KAMUN", "Knee_R", (.6, (0, 0, 0)), (.95, (30, 0, 0)), (1.25, (84, 0, 0)), (1.65, (8, 0, 0)), (1.95, (0, 0, 0)))
    G("KAMUN", "Shoulder_L", (0, (0, 0, 0)), (.5, (24, 0, 14)), (1.25, (-24, 0, 8)), (1.9, (0, 0, 0))); G("KAMUN", "Shoulder_R", (0, (0, 0, 0)), (.5, (-24, 0, -14)), (1.25, (24, 0, -8)), (1.9, (0, 0, 0))); LF("KAMUN_Pelvis", lambda t: (0, 0, .03*sin(math.pi*min(1, max(0, (t-.15)/.7)))+.03*sin(math.pi*min(1, max(0, (t-1.0)/.7))))); kamera(ramp((0, 0), (2.0, .04)))
# ---------- 2 DP motor
def b_teras(): baru((.45, .6, .75), .6); muat("SET_Teras.blend")
def S05():
    b_teras(); tokoh_gt("kakek"); taruh("KAKEK_Root", (.35, .72, .12), 4); pose("KAKEK", "minum_duduk"); muka("KAKEK", "senyum"); e = O("KAKEK_Head"); up(); m = e.matrix_world @ V((-.02, -.235, .115)); kelompok("CGK", ("TRS_Cangkir", "TRS_Kuping", "TRS_Teh"), (1.05, .72, .675), m+V((0, -.03, -.03)))
    q = m+V((-.06, -.13, -.30)); h = m+V((-.055, -.035, -.055)); d = q-h
    kam(mata("KAKEK"), 6, z=1.12, H=1.45, f=4); tangan("KAKEK", "R", (0, h), (.42, h), (.95, q), (1.4, q)); L("CGK", (0, (0, 0, 0)), (.42, (0, 0, 0)), (.95, d), (1.4, d)); add("CGK", "rotation_euler", ramp((0, (R(26), 0, 0)), (.4, (R(26), 0, 0)), (.65, (0, 0, 0)))); hidup("KAKEK"); G("KAKEK", "Head", (0, (-8, 0, 0)), (.4, (-8, 0, 0)), (.8, (0, 0, 0)), (1.35, (3, 8, 0))); kamera(ramp((0, 0), (1.4, .05)))
def S06():
    b_teras(); hide("TRS_Cangkir", "TRS_Kuping", "TRS_Teh", "TRS_Tatakan", "TRS_Kursi", "TRS_Bantal", "TRS_Sandar", "TRS_Kaki"); muat("PROP_Kertas.blend", "PROP_Kredit"); muat("PROP_Kecil.blend", "PROP_Cap"); tokoh("kamu"); c = V((1.05, .74, .632)); o = taruh("KRD_Root", c, (-90, 0, 0)); o.scale = (1.25,)*3; taruh("KAMU_Root", (1.02, 1.10, .12), 0); pose("KAMU", "idle"); diam("KAMU", "Spine", 42, 0, 0)
    p = c+V((.105, -.125, .008)); taruh("CAP_Root", p); a = w(10.24); n = a+.0; mm = mat("CapTinta", (.75, .03, .03)); bpy.ops.mesh.primitive_torus_add(major_radius=.034, minor_radius=.0035, location=p+V((0, 0, -.003))); t1 = bpy.context.object; t1.name = "SHT_Cap"; t1.scale.z = .3; t1.data.materials.append(mm); t2 = bola("SHT_CapT", p+V((0, 0, -.003)), .018, mm); t2.scale.z = .12; [tampil(x, (0, False), (n, True)) for x in (t1, t2)]
    f = ramp((0, (.05, .10, .20)), (a-.45, (.02, .03, .17)), (a-.10, (0, 0, .15)), (a, (0, 0, 0)), (a+.12, (0, 0, 0)), (a+.45, (.06, .08, .18)), (2.5, (.07, .10, .19))); LF("CAP_Root", f); H = p+V((0, .015, .155)); tangan("KAMU", "L", *[(x, H+f(x)) for x in (0, a-.45, a-.10, a, a+.12, a+.45, 2.5)]); getar("KRD_Root", a, a+.25, .004)
    kam(c+V((0, .02, 0)), 0, H=.74, z=1.42, u=.45, v=.60); kamera(ramp((0, 0), (1.4, .02), (2.4, .10)), None, ramp((0, (0, 0, 0)), (.4, (0, 0, 0)), (1.1, (0, -.03, 0))))
def b_motor(loc, rot, naik=True):
    b_teras(); muat("PROP_Motor.blend"); taruh("MOTOR_Root", loc, rot)
    if naik: tokoh("kamu"); r = R(rot); d = V((sin(r), -math.cos(r), 0)); taruh("KAMU_Root", V(loc)-d*.20, rot); pose("KAMU", "naik_motor"); up(); [tangan("KAMU", s, (0, O("MOTOR_Root").matrix_world @ V((q*.30, -.38, 1.10)))) for s, q in (("L", 1), ("R", -1))]
def S07():
    b_motor((0, -2.3, 0), 38); muka("KAMU", "senyum"); kam(mata("KAMU"), 26, z=.80, H=2.55, u=.44, v=.68); a = w(11.58); reveal("MOTOR_Root", a, .06, "lampu"); hidup("KAMU"); getar("MOTOR_Root", a, 6, .006, 14); getar("KAMU_Root", a, 6, .005, 14); getar("KAMU_Root", a, a+.35, .02, 9); G("KAMU", "Head", (0, (12, 0, 0)), (.3, (8, 0, 0)), (.6, (-6, 0, -20)), (1.4, (-4, 6, -26))); G("KAMU", "Spine", (0, (6, 0, 0)), (.6, (-5, 0, 0))); kamera(ramp((0, 0), (1.45, .06)))
def S08():
    b_motor((0, -5.6, 0), 180, False); tokoh_gt("kakek"); taruh("KAKEK_Root", (0, -1.15, 0), 0); pose("KAKEK", "melambai"); kam(mata("KAKEK"), loc=(0, -6.35, 1.52), u=.5, v=.60); a = w(13.26); hit = a+.20; MK("KAKEK", (0, "senyum"), (a-.10, "kaget")); hidup("KAKEK", kedip=False)
    g = lambda t: V((0, 3.35*min(1, max(0, t/hit))**2.4, 0)); LF("MOTOR_Root", g); kamera(None, g, None, .004); GF("KAKEK", "Elbow_R", lambda t: (0, 24*sin(pi2*2.4*t)*(t < a-.1), 0)); G("KAKEK", "Shoulder_L", (a-.1, (0, 0, 0)), (a+.08, (-70, 0, 20)), e=lenting); G("KAKEK", "Shoulder_R", (a-.1, (0, 0, 0)), (a+.08, (-60, -90, -10)), e=lenting); G("KAKEK", "Spine", (a-.1, (0, 0, 0)), (a+.08, (-12, 0, 0))); reveal("MOTOR_Root", .1, .3, "lampu"); hitam(hit)
# ---------- 3 katering
def b_ayah(): baru(); muat("SET_Kamar.blend"); tokoh("ayah"); taruh("AYAH_Root", (-.95, 1.02, .12)); pose("AYAH", "duduk_selonjor"); O("AYAH_Pelvis").location.z = .56
def S09():
    b_ayah(); muat(NISAN/"chr_pendukung"/"CHR_Pendukung_Nisan.blend", "CHR_dokter"); taruh("DOKTER_Root", (.10, .74, 0), -48); pose("DOKTER", "jelasin"); diam("AYAH", "Head", 8, 0, 22); kam(mata("AYAH"), 6, z=1.95, H=3.0, u=.32, v=.62); hidup("AYAH", napas=2); hidup("DOKTER", .4); bicara("DOKTER", 14.9, 16.7, .8)
    G("DOKTER", "Head", (0, (0, 0, 0)), (1.0, (4, 0, 0)), (1.9, (16, 0, 0)), (2.7, (18, 0, 0))); G("DOKTER", "Elbow_R", (.9, (0, 0, 0)), (1.2, (-14, 0, 0)), (1.6, (0, 0, 0)), (2.0, (-10, 0, 0))); G("AYAH", "Head", (1.7, (0, 0, 0)), (2.3, (18, 0, -14))); G("AYAH", "Spine", (1.7, (0, 0, 0)), (2.4, (9, 0, 0))); kamera(ramp((0, 0), (2.7, .06)))
def S10():
    b_ayah(); tokoh("kamu"); hide("AYAH_"); taruh("KAMU_Root", (.66, 1.18, 0), -28); muka("KAMU", "marah"); pose("KAMU", "idle"); kam(mata("KAMU"), 2, z=1.18, H=1.5, u=.63); p = V((.30, 1.78, 1.66)); a = w(17.10); tangan("KAMU", "R", (0, None), (a-.18, None), (a, p), (a+.13, p+V((0, -.10, 0))), (a+.24, p), (a+.37, p+V((0, -.10, 0))), (a+.48, p), e=halus); hidup("KAMU"); bicara("KAMU", 16.7, 17.6, 1.5); getar("KAMU_Root", a, 1.4, .012, 11); G("KAMU", "Spine", (0, (8, 0, 0)), (a, (-4, 0, 0)), (a+.15, (9, 0, 0))); kamera(ramp((0, -.22), (a-.05, -.18), (a+.10, .04), (1.1, .07)))
def S11():
    b_ayah(); tokoh("katering"); hide("AYAH_"); muat("PROP_Katering.blend", "PROP_Katering"); taruh("KTR_Root", (1.15, 2.22, 0)); taruh("KATERING_Root", (1.15, 2.66, 0)); muka("KATERING", "senyum"); a = w(18.20); kam((1.15, 2.05, .95), -12, z=1.35, H=2.7, u=.58, v=.55); reveal("KMR_Root", a, .28, "pintu"); hidup("KATERING"); G("KATERING", "Shoulder_R", (a+.5, (0, 0, 0)), (a+.85, (0, 128, 0)), e=lenting); GF("KATERING", "Elbow_R", lambda t: (0, (30+20*sin(pi2*2.5*t))*halus((t-a-.55)/.3), 0)); G("KATERING", "Head", (a+.4, (0, 0, 0)), (a+.8, (0, 9, 0))); kamera(ramp((0, 0), (a, 0), (2.0, .10)))
def S12():
    b_ayah(); muat("PROP_Katering.blend", "PROP_KotakSatu"); pose("AYAH", "duduk_selonjor"); O("AYAH_Pelvis").location.z = .56; taruh("AYAH_Root", (-.95, 1.02, .12), 10); k = taruh("KTS_Root", (-.70, .42, .92), (8, 0, 6)); kam(mata("AYAH"), 4, z=1.35, H=1.5, v=.68)
    for s, q in (("L", 1), ("R", -1)): tangan("AYAH", s, (0, V((-.70+q*.20, .46, .97))))
    hidup("AYAH", kedip=False); G("AYAH", "Head", (0, (26, 0, 10)), (.36, (26, 0, 10)), (.60, (0, 0, 14)), (.85, (0, 0, 14))); kamera(ramp((0, 0), (.85, .04)))
# ---------- 4 duda
def b_rumah(lmp=.6): baru(); muat(GT/"SET_Rumah.blend"); kontrol("RUMAH_Root", malam=1, lampu=lmp); muat(GT/"PROP_MejaMakan.blend"); hide("MJA_Jepit", "MJA_Cincin", "MJA_Permata", "MJA_Tudung", "MJA_Es", "KURSIB_Celemek", "KURSIB_Saku"); taruh("KURSIB_Root", (.42, .82, 0)); taruh("KURSI_Root", (-.45, .80, 0)); lampu((.4, -2.8, 2.2), (0, .3, 1.0), 45, (1, .82, .62))
def istri(): tokoh_gt("istri"); taruh("ISTRI_Root", (.42, .66, 0)); pose("ISTRI", "duduk_depan")
def suami(): tokoh("kamu"); taruh("KAMU_Root", (-.45, .66, 0)); pose("KAMU", "duduk_depan")
def S13():
    b_rumah(); istri(); hide("KURSI_", "MJA_Piring", "MJA_Garpu", "MJA_Gigi", "MJA_Pisau", "MJA_Selada"); muka("ISTRI", "marah"); muat("PROP_Kertas.blend", "PROP_SuratCerai"); s = taruh("SRT_Root", (.17, .02, .95), (-14, 0, -6)); s.scale = (1.35,)*3; kam(mata("ISTRI"), -4, z=1.35, H=1.55, u=.63, v=.68); d = V((0, .26, -.06)); f = ramp((0, d), (.30, d), (.62, (0, 0, 0)), e=lenting); LF("SRT_Root", f)
    for t_, q in (("L", 1), ("R", -1)): p = V((.17+q*.15, .06, .92)); tangan("ISTRI", t_, (0, p+d), (.30, p+d), (.62, p), (1.4, p))
    hidup("ISTRI"); bicara("ISTRI", 21.1, 22.0); G("ISTRI", "Head", (0, (10, 0, -8)), (.5, (0, 0, -8)), (1.4, (0, -6, -8))); kamera(ramp((0, 0), (1.4, .06)))
def kartu(n, loc, s=1.): muat("PROP_Kertas.blend", f"PROP_Kartu_{n}"); P = "KRT"+n[0].upper(); o = taruh(P+"_Root", loc); o.scale = (s,)*3; return P+"_Root"
def S14():
    b_rumah(); suami(); hide("KURSIB_", "MJA_Piring", "MJA_Garpu", "MJA_Gigi", "MJA_Pisau", "MJA_Selada"); k = kartu("cerai", (-.17, .32, 1.00), .95); O(k).rotation_euler = (0, 0, R(-6)); diam("KAMU", "Head", 6, 0, 14); kam(mata("KAMU"), 4, z=1.42, H=1.55, u=.32, v=.67); a = w(23.38); reveal(k, a, .02, "tanda"); LF(k, lambda t: (0, 0, .008*sin(pi2*.7*t))); SK(k, (0, -.98), (.25, -.98), (.50, 0), (a, 0), (a+.07, .10), (a+.2, 0), e=lenting); hidup("KAMU"); G("KAMU", "Head", (0, (12, 0, -18)), (.3, (12, 0, -18)), (.55, (0, 0, 0)), (a, (0, 0, 0)), (a+.12, (0, 0, 8)), (a+.24, (0, 0, -6)), (a+.38, (0, 0, 4)), (2.0, (0, 0, 0))); kamera(ramp((0, 0), (2.0, .06)))
def S15():
    b_rumah(); suami(); istri(); hide("MJA_Garpu", "MJA_Gigi", "MJA_Pisau"); a = w(25.66); k = kartu("mati", (-.42, .12, .98), 1.25); O(k).rotation_euler = (R(-6), 0, 0); kam((0, .5, 1.18), 0, z=1.0, H=3.0, u=.5, v=.60); reveal(k, a, .02, "tanda"); SK(k, (a, 0), (a+.08, .10), (a+.22, 0))
    for t_, q in (("L", 1), ("R", -1)): tangan("KAMU", t_, (0, V((-.42+q*.21, .16, .95))))
    MK("KAMU", (0, "neutral"), (a, "senyum")); MK("ISTRI", (0, "neutral"), (a+.12, "kaget")); hidup("KAMU"); hidup("ISTRI", .5); G("KAMU", "Head", (0, (10, 0, 0)), (a-.1, (10, 0, 0)), (a+.2, (0, 0, 26)), (2.2, (0, 0, 26))); G("ISTRI", "Head", (0, (14, 0, 0)), (.9, (14, 0, 0)), (1.2, (0, 0, -20)), (2.2, (0, 0, -24))); GF("ISTRI", "Elbow_R", lambda t: (-20*max(0, sin(pi2*1.2*t))*(t < .9), 0, 0)); K("RUMAH_Root", "lampu", lambda t: -.55 if t > a and (int((t-a)*15) % 3 == 0) and t < a+.6 else 0.); kamera(ramp((0, 0), (2.2, .06)))
# ---------- 5 dokter
def b_rs(): baru(); rumah_sakit(); muat(NISAN/"chr_pendukung"/"CHR_Pendukung_Nisan.blend", "CHR_dokter"); tokoh("kamu"); hide("RS_Ranjang", "RS_Kasur", "RS_Seprai", "RS_Bantal", "RS_Kaki", "RS_Roda", "RS_Sandaran", "RS_Infus", "RS_Selimut"); lampu((1.2, -3, 2.4), (0, 0, 1.2), 60, (1, .95, .9))
def S16(): b_rs(); taruh("DOKTER_Root", (.20, .15, 0), -14); taruh("KAMU_Root", (-.36, -.85, 0), 156); kam(mata("DOKTER"), 0, z=1.36, H=1.6, f=3.5); hidup("DOKTER"); hidup("KAMU", .5, kedip=False); bicara("DOKTER", 27.2, 29.3); G("DOKTER", "Head", (0, (6, 0, 0)), (.9, (0, 0, -8)), (1.9, (4, 6, -8)), (2.35, (20, 0, 0)), (3.05, (22, 0, 0))); G("DOKTER", "Spine", (2.0, (0, 0, 0)), (2.5, (9, 0, 0))); kamera(ramp((0, 0), (3.05, .10)))
def peluk(): pose("KAMU", "peluk"); pose("DOKTER", "idle")
def S17():
    b_rs(); peluk(); taruh("KAMU_Root", (-.17, -.03, 0), 90); taruh("DOKTER_Root", (.17, .25, 0), -90); diam("KAMU", "Head", 16, 0, -52); kam(mata("KAMU"), 8, z=1.35, H=1.95, u=.44); merem("KAMU"); L("KAMU_Root", (0, (-.38, 0, 0)), (.38, (0, 0, 0)), e=lenting); L("DOKTER_Root", (.30, (0, 0, 0)), (.42, (.05, 0, 0)), (.7, (0, 0, 0))); MK("DOKTER", (0, "neutral"), (.35, "kaget")) if any(o.get("chr") == "DOKTER" and o.get("expr") == "kaget" for o in bpy.data.objects) else None; hidup("DOKTER")
    G("KAMU", "Shoulder_L", (0, (20, 0, 50)), (.36, (0, 0, 0))); G("KAMU", "Shoulder_R", (0, (20, 0, -50)), (.36, (0, 0, 0))); LF("KAMU_Spine", lambda t: (0, 0, .014*abs(sin(pi2*2.6*t))*(t > .5))); GF("KAMU", "Head", lambda t: (6*abs(sin(pi2*2.6*t))*(t > .5), 0, 0)); kamera(ramp((0, 0), (1.5, .05)))
def S18():
    """Dilihat dari belakang dokter: lengan kiri Kamu melingkari dokter, HP di balik punggungnya; lengan kanan memeluk dari sisi satunya."""
    b_rs(); muat("PROP_Kertas.blend", "PROP_HPTransfer"); pose("KAMU", "peluk"); pose("DOKTER", "idle"); taruh("KAMU_Root", (.09, .27, 0), 4); diam("KAMU", "Spine", 9, 0, 0); taruh("DOKTER_Root", (-.15, 0, 0), 180); O("DOKTER_Root").location.z = -.07; muka("KAMU", "senyum"); a = w(32.38); kam(mata("KAMU"), 3, z=1.45, H=1.40, u=.56, v=.69)
    p = V((.13, -.265, 1.10)); o = taruh("HPT_Root", p, (-4, 0, 4)); o.scale = (1.45,)*3; d = V((.03, .03, -.10)); f = ramp((0, d), (a-.55, d), (a-.20, (0, 0, 0)), e=lenting); LF("HPT_Root", f); h = p+V((.055, .05, -.06)); tangan("KAMU", "L", (0, h+d), (a-.55, h+d), (a-.20, h), (2.3, h)); tangan("KAMU", "R", (0, V((-.14, .13, .92)))); reveal("HPT_Root", a, .05, "nyala")
    hidup("KAMU", napas=.5); bicara("KAMU", 30.8, 33.0, .8); hidup("DOKTER", .4, napas=.5, kedip=False); G("KAMU", "Head", (0, (0, 0, 6)), (a-.5, (0, 0, 6)), (a-.1, (12, 0, -4)), (a+.35, (0, 0, 0))); kamera(ramp((0, 0), (2.3, .07)))
# ---------- 6 arwah
def b_malam(): baru(); muat("SET_Kamar.blend"); kontrol("KMR_Root", malam=1, infus=0); tokoh("kamu", "arwah_istri"); lampu((.8, -2.2, 2.4), (0, .6, .9), 26, (.55, .68, 1), 1.2)
def tidur(): taruh("KAMU_Root", (-.95, -.10, .72), (-90, 0, 0)); pose("KAMU", "berbaring"); merem("KAMU"); O("KMR_Selimut").location.z += .27
def S19(): b_malam(); tidur(); taruh("ARWAH_Root", (.28, .10, .30), -40); kam(mata("ARWAH"), loc=(.95, -2.75, 2.55), u=.54, v=.63); hidup("ARWAH"); LF("ARWAH_Root", lambda t: (0, 0, .05*sin(pi2*.45*t))); L("ARWAH_Root", (0, (.75, .15, .06)), (1.5, (0, 0, 0))); GF("KAMU", "Spine", lambda t: (1.5*sin(pi2*.4*t), 0, 0)); G("ARWAH", "Head", (0, (10, 0, 20)), (1.6, (14, 0, -8))); kamera(ramp((0, 0), (2.07, .08)), ramp((0, (0, 0, .10)), (2.07, (0, 0, -.12))))
def S20(): b_malam(); hide("KAMU_"); taruh("ARWAH_Root", (.25, .55, .22), 0); lampu((.1, -.8, .55), (.25, .5, 1.5), 7, (.6, .78, 1), .4); kam(mata("ARWAH"), 0, z=1.38, H=1.25, u=.5); hidup("ARWAH", kedip=False); bicara("ARWAH", 35.2, 36.9); LF("ARWAH_Root", lambda t: (0, 0, .02*sin(pi2*.5*t))); G("ARWAH", "Head", (0, (12, 0, 0)), (.5, (2, 0, 0)), (1.2, (0, 9, 0)), (1.8, (0, 11, 0))); kamera(ramp((0, -.35), (1.8, .16)))
def S21():
    b_malam(); taruh("KAMU_Root", (-.85, .72, .12), 44); pose("KAMU", "duduk_selonjor"); O("KAMU_Pelvis").location.z = .56; merem("KAMU"); taruh("ARWAH_Root", (.10, .42, .16), -78); muat("PROP_Kecil.blend", "PROP_Bantal"); kam((-.36, .5, 1.18), 0, z=1.25, H=2.75, u=.5, v=.58); a = w(37.88)
    hit = V((-.12, .36, 1.25)); aw = V((-.98, .02, 1.42)); mid = V((-.55, -.02, 1.45)); f = ramp((0, aw+V((.12, .05, -.55))), (.30, aw+V((.12, .05, -.55))), (a-.22, aw), (a-.08, mid), (a, hit), (a+.14, hit+V((.10, .10, -.22))), (1.4, hit+V((.02, .02, -.42)))); O("BTL_Root").location = (0, 0, 0); LF("BTL_Root", f); add("BTL_Root", "rotation_euler", ramp((.3, (0, 0, R(30))), (a-.22, (0, R(-50), R(30))), (a, (0, R(38), R(50))), (1.4, (0, R(60), R(50)))))
    for s, o in (("L", V((-.12, .10, -.03))), ("R", V((-.16, -.03, -.03)))): tangan("KAMU", s, *[(t, f(t)+o) for t in (0, .30, a-.22, a-.08, a, a+.14, 1.4)])
    G("KAMU", "Spine", (0, (0, 0, 0)), (a-.22, (-6, 0, -22)), (a, (10, 0, 20)), (1.4, (10, 0, 14))); G("KAMU", "Head", (0, (10, 0, 0)), (a, (0, 0, -8)), (1.4, (16, 8, 0))); hidup("ARWAH", kedip=False); G("ARWAH", "Spine", (a-.02, (0, 0, 0)), (a+.06, (0, 18, 0))); MK("ARWAH", (0, "neutral"), (a-.06, "kaget"))
    for o in bpy.data.objects:
        if o.get("chr") == "ARWAH" and o.type == "MESH":
            v0 = not o.hide_render if "expr" not in o else o["expr"] == "kaget"
            if v0: tampil(o, (a+.05, True), (a+.08, False)) if "expr" in o else tampil(o, (0, True), (a+.08, False))
            elif "expr" in o: tampil(o, (a+.08, False))
    asap(V((.10, .42, 1.0)), a+.05, 26)
    kamera(ramp((0, 0), (1.4, .05)))
def asap(c, a, n, s=1., luas=.38):
    rnd = random.Random(5); m = mat("AsapArwah", (.70, .84, 1.), .35, .5)
    for i in range(n):
        p = c+V((rnd.uniform(-.16, .16), rnd.uniform(-.12, .12), rnd.uniform(-.75, .62)))*s; o = bola(f"SHT_Asap{i}", p, rnd.uniform(.09, .16)*s, m); d = V((rnd.uniform(-luas, luas), rnd.uniform(-.1, .1), rnd.uniform(.05, .45)))*s; T = rnd.uniform(.45, .85)
        SKF(o, lambda t, T=T: (V((1, 1, 1))*((.25+1.1*halus((t-a)/.16))*(1-halus((t-a-.10)/T))-1) if t >= a else V((-1, -1, -1)))); LF(o, lambda t, d=d: d*(1-math.exp(-3.2*max(0, t-a))))
def S22():
    b_malam(); hide("ARWAH_"); tidur(); muat("PROP_Kecil.blend", "PROP_Bantal"); taruh("BTL_Root", (-.93, .98, 1.00), (-80, 0, 8)); up(); lampu((-.6, .6, 2.6), (-.95, 1.2, .8), 16, (.7, .8, 1), .8); t0 = mata("KAMU"); kam(t0, loc=(-.95, t0.y-.62, 2.62), u=.5, v=.66, mm=50)
    for s, q in (("L", 1), ("R", -1)): tangan("KAMU", s, (0, V((-.95+q*.20, .98, 1.09))))
    asap(V((-.93, .95, 1.12)), -.1, 9, .5, .25); GF("KAMU", "Head", lambda t: (0, 4*sin(pi2*.8*t), 0)); LF("BTL_Root", lambda t: (0, 0, .012*sin(pi2*.8*t))); bicara("KAMU", 38.3, 39.2, .9); kamera(ramp((0, 0), (.9, .05)))
# ---------- 7 mertua
def b_makam(malam=0, **k): baru((.35, .42, .5) if not malam else (.015, .02, .04), .7); muat("SET_Makam.blend"); kontrol("MKMS_Root", malam=malam, **k)
def S23():
    b_makam(lubang2=0); tokoh("mertua_ibu", "pelayat", "kamu"); muat("PROP_Kecil.blend", "PROP_Payung"); taruh("MERTUAP_Root", (.02, .55, 0), -30); taruh("PYG_Root", (.12, .42, .06)); taruh("PELAYAT_Root", (-1.52, .70, 0), 34); taruh("KAMU_Root", (-1.45, 1.85, 0), 16); muka("KAMU", "ketawa"); kam((.12, .42, 1.62), 0, loc=(-.75, -4.7, .42), u=.66, v=.72); [hidup(P, i*.3, napas=2) for i, P in enumerate(("MERTUAP", "PELAYAT", "KAMU"))]; up(); p = tgn("MERTUAP", "R"); tangan("MERTUAP", "L", (0, V((.10, .40, 1.02)))); [G(P, "Head", (0, (14, 0, 0)), (1.4, (18, 0, 0))) for P in ("MERTUAP", "PELAYAT")]; hide("KAMU_"); kamera(ramp((0, 0), (1.4, .05)))
def S24():
    b_makam(lubang2=0); tokoh("kamu"); taruh("KAMU_Root", (-.1, -.4, 0), 0); muka("KAMU", "ketawa"); nangis("KAMU"); diam("KAMU", "Head", -10, 0, 0); kam(mata("KAMU"), 0, H=.95, u=.5, v=.62); m = mat("AirMata", (.35, .70, 1.), .25); e = O("KAMU_Head").matrix_world.copy()
    for q in (1, -1):
        for i in range(16):
            r = random.Random(i+50*q); o = bola(f"SHT_Air{q}{i}", e @ V((.072*q, -.19, .222)), r.uniform(.011, .019), m); vx, vy, vz = q*r.uniform(.42, .62), r.uniform(-.35, -.15), r.uniform(1.15, 1.45); T = .62
            LF(o, lambda t, i=i, vx=vx, vy=vy, vz=vz: (lambda u: (vx*u, vy*u, vz*u-2.45*u*u))((t+i*T/16) % T))
    GF("KAMU", "Head", lambda t: (5*sin(pi2*3.2*t), 0, 6*sin(pi2*1.3*t))); LF("KAMU_Spine", lambda t: (0, 0, .010*abs(sin(pi2*3.2*t)))); kamera(ramp((0, -.06), (1.57, .06)))
def S25():
    b_makam(); tokoh("mertua_ibu", "kamu"); nangis("KAMU"); muat("PROP_Kecil.blend", "PROP_Payung"); taruh("MERTUAP_Root", (1.72, .35, 0), -18); taruh("KAMU_Root", (0, .75, 0), 14); taruh("PYG_Root", (1.92, .30, .26)); tangan("MERTUAP", "L", (0, V((1.86, .24, 1.04)))); a = w(43.26); kam((.84, .5, .75), loc=(.35, -4.3, 2.95), u=.5, v=.58, mm=34); hidup("MERTUAP", .3); hidup("KAMU"); MK("KAMU", (0, "ketawa"), (a-.2, "senyum")); G("KAMU", "Head", (0, (14, 0, -30)), (a-.35, (14, 0, -30)), (a+.05, (0, 0, 34))); G("MERTUAP", "Head", (0, (10, 0, -10)), (a+.2, (10, 0, -10)), (a+.45, (0, 0, -34))); MK("MERTUAP", (0, "neutral"), (a+.40, "kaget")); f = ramp((0, (-1.25, 0, 0)), (a-.35, (-1.15, 0, 0)), (a+.10, (0, 0, 0))); kamera(ramp((0, .06), (a+.1, .02), (1.9, .05)), lambda t: f(t)*.8, f)
# ---------- 8 sekop
def b_gali(peti=True):
    b_makam(1, timbun1=0 if peti else 1, lubang2=0); tokoh("kamu"); muat("PROP_Kubur.blend", "PROP_Peti", "PROP_Sekop", "PROP_SekopPenyok"); O("SKPR_Root" if peti else "SKP_Root").location.x = 50
    if peti: tokoh("mertua_mayat"); kontrol("PETI_Root", tutup=0); taruh("PETI_Root", (-.9, 0, -.62)); taruh("MERTUAL_Root", (-.9, -.05, -.50)); pose("MERTUAL", "duduk_selonjor"); lampu((-1.0, -2.2, 2.2), (-.8, 0, .2), 34, (.75, .84, 1), 1.)
    else: O("PETI_Root").location.x = 50
def S26():
    b_gali(); taruh("KAMU_Root", (.22, -.05, 0), -80); sekop("KAMU"); pose("KAMU", "tegak_sekop" if "tegak_sekop" in POSES else "idle"); a = w(45.64); kam(mata("MERTUAL"), 12, z=1.75, H=2.35, u=.38, v=.60); G("MERTUAL", "Spine", (0, (-88, 0, 0)), (a-.10, (-88, 0, 0)), (a+.16, (6, 0, 0)), (a+.32, (0, 0, 0)), e=halus); MK("MERTUAL", (0, "neutral"), (a-.05, "kaget")); K("MKMS_Root", "malam", lambda t: 0.); hidup("KAMU"); MK("KAMU", (0, "neutral"), (a+.12, "kaget")); G("KAMU", "Head", (0, (28, 0, 0)), (2.2, (26, 0, 0))); G("KAMU", "Spine", (0, (10, 0, 0)), (a+.10, (10, 0, 0)), (a+.24, (-8, 0, 0)), e=lenting); getar("PETI_Root", .7, 1.1, .006, 12); getar("PETI_Root", a-.15, a+.2, .012, 12); kamera(ramp((0, 0), (a, .04), (a+.15, .10), (2.2, .11)))
def S27(): b_gali(); hide("KAMU_", "SKP_"); muka("MERTUAL", "senyum"); pose("MERTUAL", "duduk_selonjor"); kam(mata("MERTUAL"), 10, H=1.30, z=.62, u=.40); hidup("MERTUAL"); bicara("MERTUAL", 46.3, 47.6); G("MERTUAL", "Shoulder_L", (0, (0, 0, 0)), (.15, (0, 0, 0)), (.42, (0, -128, 0)), e=lenting); GF("MERTUAL", "Elbow_L", lambda t: (0, (-34+22*sin(pi2*2.6*t))*halus((t-.15)/.25), 0)); G("MERTUAL", "Head", (0, (-4, 0, 0)), (.4, (-12, 0, 22)), (1.3, (-12, 8, 24))); kamera(ramp((0, 0), (1.3, .06)))
def S28():
    b_gali(); hide("MERTUAL_"); taruh("KAMU_Root", (.02, -.05, 0), -90); muka("KAMU", "marah"); pose("KAMU", "ayun_sekop"); sekop("KAMU", rot=(0, 0, 90)); lampu((-1.6, -.9, .6), (0, 0, 1.4), 26, (1, .74, .46), .5); lampu((-1.0, .8, 2.6), (0, 0, 1.4), 40, (.6, .74, 1), .8); kam(mata("KAMU"), loc=(-1.30, -.16, .34), u=.52, v=.58); a = w(48.66); hit = a+.10
    diam("KAMU", "Shoulder_L", -40, 0, 30); diam("KAMU", "Elbow_L", -60, 0, 0)
    for s in "R": G("KAMU", f"Shoulder_{s}", (0, (30, 0, 0)), (a-.45, (26, 0, 0)), (a-.14, (-16, 0, 0)), (hit, (58, 0, 36))); G("KAMU", f"Elbow_{s}", (a-.14, (0, 0, 0)), (hit, (28, 0, 0)))
    G("KAMU", "Spine", (0, (0, 0, 0)), (a-.14, (-8, 0, 0)), (hit, (34, 0, 0))); hidup("KAMU", kedip=False); kamera(ramp((0, 0), (a-.14, .05), (hit, .10)), None, None, 0.); hitam(hit)
def S29():
    b_gali(False); taruh("KAMU_Root", (-.22, -1.75, 0), 8); o = taruh("SKPR_Root", (.16, -1.86, 1.72), (180, 0, 12)); kam(mata("KAMU"), 0, H=1.75, u=.36, v=.66); lampu((.8, -4.2, 2.3), (-.2, -1.7, 1.3), 48, (1, .80, .56), .8); tangan("KAMU", "L", (0, V((.13, -1.88, 1.00)))); up(); e = O("KAMU_Head").matrix_world.copy(); d = [e @ V((x, -.235, .30)) for x in (.02, -.13)]; tangan("KAMU", "R", (0, None), (.35, None), (.65, d[0]), (.95, d[1]), (1.25, None)); hidup("KAMU", napas=5); bicara("KAMU", 49.2, 51.4, .9); m = mat("Keringat", (.45, .78, 1.), .2)
    for i, (x, z, t0) in enumerate(((.10, .30, 0), (-.11, .27, .5), (.05, .33, 1.0))): b = bola(f"SHT_Keringat{i}", (0, 0, 0), .011, m); b.parent = O("KAMU_Head"); b.location = (x, -.165, z); LF(b, lambda t, t0=t0: (0, 0, -.10*((t+t0) % 1.5)/1.5))
    G("KAMU", "Head", (0, (12, 0, 0)), (1.2, (4, 0, 0)), (1.5, (0, 0, 14)), (2.3, (0, 7, 14))); kamera(ramp((0, 0), (2.3, .06)))
# ---------- 9 mantan di kulkas
def b_dapur(**k): baru(); muat("SET_DapurKanibul.blend"); kontrol("DPR_Root", **k); tokoh("kanibul")
def S30():
    b_dapur(); muat("PROP_Kertas.blend", "PROP_FotoMantan"); taruh("KANIBUL_Root", (-.42, .55, 0), 6); pose("KANIBUL", "bawa"); p = V((-.30, .10, 1.20)); taruh("FTM_Root", p, (-6, 8, 4)); [tangan("KANIBUL", s, (0, p+V((q*.17, .04, -.04)))) for s, q in (("L", 1), ("R", -1))]; kam(mata("KANIBUL"), -2, z=1.56, H=1.62, u=.36, v=.70); hidup("KANIBUL", napas=2.4); a = w(53.70)
    G("KANIBUL", "Head", (0, (4, 0, 0)), (.6, (6, -5, 0)), (1.4, (6, 5, 0)), (a, (6, -5, 0)), (a+.5, (18, 10, 10)), (3.1, (20, 10, 10))); add("FTM_Root", "rotation_euler", lambda t: V((0, R(4)*sin(pi2*.55*t), 0))); m = mat("AirMata", (.35, .70, 1.), .25); b = bola("SHT_Air", (0, 0, 0), .014, m); b.parent = O("KANIBUL_Head"); b.location = (.075, -.185, .205); LF(b, lambda t: (0, 0, -.11*halus((t-a)/.9))); SKF(b, lambda t: V((1, 1, 1))*(halus((t-a+.3)/.3)-1)); kamera(ramp((0, 0), (3.1, .10)))
def S31():
    b_dapur(); taruh("KANIBUL_Root", (.52, .34, 0), 132); up(); kam((1.20, 1.06, 1.25), 2, z=1.5, H=3.15, u=.66, v=.60); g = V((.89, .92, 1.15)); a = w(55.24); f = ramp((0, 0.), (a-.05, 0.), (1.06, .55)); K("DPR_Root", "buka", lambda t: f(t).x); q = lambda t: 1.9*f(t).x; piv = V((1.70, 1.06, 0))
    def h(t): b = q(t); d = g-piv; return piv+V((d.x*math.cos(b)-d.y*sin(b), d.x*sin(b)+d.y*math.cos(b), d.z))
    tangan("KANIBUL", "L", (0, None), (.12, None), (a-.10, h(0)), (a+.2, h(a+.2)), (.86, h(.86)), (1.06, h(.86))); hidup("KANIBUL"); G("KANIBUL", "Spine", (0, (0, 0, 0)), (.3, (-5, 0, 0)), (.6, (2, 0, 0))); kamera(ramp((0, 0), (1.06, .06)))
def S32():
    b_dapur(buka=1, dalam=1)
    for o in bpy.data.objects:
        if o.name.startswith(("DPR_Kotak", "DPR_Label")) and o.name.endswith(("paha", "lengan")) or o.name.startswith("DPR_Jepit"): o.location.z += .30
    taruh("KANIBUL_Root", (1.25, .30, 0), 180); pose("KANIBUL", "gemetar_peluk"); kam(mata("KANIBUL"), loc=(1.25, 2.80, 1.70), u=.5, v=.76); MK("KANIBUL", (0, "neutral"), (.26, "senyum")); hidup("KANIBUL", kedip=False); G("KANIBUL", "Head", (0, (0, 0, 0)), (.3, (12, 0, 0)), (.9, (12, 9, 0))); G("KANIBUL", "Spine", (0, (0, 0, 0)), (.4, (6, 0, 0))); kamera(ramp((0, 0), (.95, .03)))
# ---------- 10 restoran
def b_resto(**k): baru(); muat("SET_Restoran.blend"); kontrol("RST_Root", **k)
def S33(): b_resto(); tokoh("kanibul"); taruh("KANIBUL_Root", (-.66, .55, 0), 12); muka("KANIBUL", "senyum"); hide("RST_Meja", "RST_Piring", "RST_Gelas"); kam((0, 1.9, 2.15), 0, loc=(.05, -3.6, 1.45), u=.5, v=.66, mm=33); hidup("KANIBUL"); G("KANIBUL", "Spine", (.9, (0, 0, 0)), (1.35, (34, 0, 0)), (1.75, (34, 0, 0)), (2.2, (0, 0, 0))); G("KANIBUL", "Head", (0, (0, 0, 0)), (.9, (0, 0, 0)), (1.3, (6, 0, 0)), (2.3, (-4, 8, 0))); G("KANIBUL", "Shoulder_R", (.8, (0, 0, 0)), (1.3, (-52, 0, 18)), (1.8, (-52, 0, 18)), (2.2, (0, 0, 0))); G("KANIBUL", "Elbow_R", (.8, (0, 0, 0)), (1.3, (-70, 0, 40)), (1.8, (-70, 0, 40)), (2.2, (0, 0, 0))); g = ramp((0, (-.16, 0, 0)), (2.8, (.16, 0, 0))); kamera(ramp((0, 0), (2.8, .07)), g)
def S34():
    b_resto(); tokoh("kanibul"); taruh("KANIBUL_Root", (-.62, .10, 0), 0); muat("PROP_Kertas.blend", "PROP_Ulasan1"); pose("KANIBUL", "bawa"); p = V((-.60, -.42, 1.16)); taruh("ULS_Root", p, (-8, 0, 0)); [tangan("KANIBUL", s, (0, p+V((q*.155, .035, -.03)))) for s, q in (("L", 1), ("R", -1))]; lampu((.2, -2.2, 2.2), p, 22, (1, .92, .8), .8); muka("KANIBUL", "marah"); kam(p, 4, z=1.30, H=1.30, u=.5, v=.44, f=4); hidup("KANIBUL"); G("KANIBUL", "Head", (0, (24, 0, 0)), (.55, (24, 0, 0)), (.72, (4, 0, 0))); getar("ULS_Root", .45, 1.2, .004, 11); kamera(ramp((0, 0), (1.0, .08)))
def S35(): b_resto(didih=1); a = w(60.82); reveal("RST_Root", a-.05, .30, "buka"); kam((0, .50, 1.0), loc=(.08, -.62, 1.98), u=.5, v=.56); add("RST_Kacamata1", "location", lambda t: V((0, 0, .004*sin(pi2*1.2*t)))); kamera(ramp((0, 0), (.95, .10)))
# ---------- 11 dikejar
def b_hutan(): baru((.012, .020, .045)); muat(GT/"SET_Hutan.blend"); tokoh("kamu", "kanibul"); muat("PROP_Kecil.blend", "PROP_GarpuBesar", "PROP_PisauBesar")
def lintas(*roots, v=1.0):
    mid = anim.Z["n"]/120; g = lambda t: V((v*(t-mid), 0, 0)); [LF(r, g) for r in roots]; kamera(ramp((0, 0), (2*mid, .06)), g, g)
def alat(): tempel("GRP_Root", "KANIBUL", "R", (0, .12, -.17), (150, 0, 0)); tempel("PSU_Root", "KANIBUL", "L", (0, .12, -.17), (150, 0, 0))
def lampu_lari(x=0): return [lampu((x+.9, -2.4, 1.9), (x, 0, 1.2), 42, (.80, .88, 1), 1.), lampu((x-1.0, 1.4, 2.2), (x, 0, 1.2), 60, (.5, .68, 1), .9)]
def S36(): b_hutan(); taruh("KAMU_Root", (.25, -.35, 0), 56); muka("KAMU", "kaget"); fx("KAMU", "celemek"); pose("KAMU", "idle"); diam("KAMU", "Spine", 14, 0, 0); [diam("KAMU", f"Elbow_{s}", -80, 0, 0) for s in "LR"]; taruh("KANIBUL_Root", (-.85, 1.05, 0), 62); pose("KANIBUL", "idle"); alat(); muka("KANIBUL", "marah"); diam("KANIBUL", "Spine", 16, 0, 0); [diam("KANIBUL", f"Elbow_{s}", -95, 0, 0) for s in "LR"]; ls = lampu_lari(); up(); kam(mata("KAMU"), 0, z=.55, H=3.0, u=.52, v=.66); lari("KAMU"); lari("KANIBUL", 2.5, 34); G("KAMU", "Head", (0, (0, 0, 0)), (.6, (0, 0, -52)), (1.0, (0, 0, -52)), (1.3, (0, 0, 0))); lintas("KAMU_Root", "KANIBUL_Root", *ls)
def S37(): b_hutan(); hide("KAMU_"); taruh("KANIBUL_Root", (0, 0, 0), 50); pose("KANIBUL", "idle"); alat(); muka("KANIBUL", "marah"); diam("KANIBUL", "Spine", 14, 0, 0); [diam("KANIBUL", f"Elbow_{s}", -100, 0, 0) for s in "LR"]; ls = lampu_lari(); up(); kam(mata("KANIBUL"), 0, z=1.45, H=2.15, u=.45, v=.66); lari("KANIBUL", 2.6, 30); hidup("KANIBUL"); bicara("KANIBUL", 64.6, 65.5, 1.4); lintas("KANIBUL_Root", *ls, v=.8)
def S38():
    b_hutan(); hide("KAMU_", "GRP_", "PSU_"); muat("PROP_Kertas.blend", "PROP_Resep"); taruh("KANIBUL_Root", (-.30, .25, 0), 10); pose("KANIBUL", "bawa"); lampu_lari(); p = V((-.12, -.24, 1.13)); a = w(66.28); taruh("RSP_Root", p, (-10, 0, 4)).scale = (1.15,)*3; add("RSP_Root", "rotation_euler", ramp((0, (0, 0, R(180))), (a-.24, (0, 0, R(180))), (a+.02, (0, 0, 0)))); [tangan("KANIBUL", s, (0, p+V((q*.24, .03, -.05)))) for s, q in (("L", 1), ("R", -1))]; muka("KANIBUL", "marah"); O("RSP_Badan").data.materials[0] = mat("SampulResep", (.45, .03, .03)); kam(p, 0, z=1.18, H=1.45, u=.54, v=.47, mm=55); hidup("KANIBUL", napas=4); bicara("KANIBUL", 65.4, 66.9, 1.4); G("KANIBUL", "Head", (0, (0, 0, 0)), (a, (0, 0, 0)), (a+.12, (10, 0, 0)), (a+.24, (0, 0, 0)), (a+.36, (10, 0, 0)), (a+.5, (0, 0, 0))); kamera(ramp((0, 0), (1.4, .08)))
# ---------- 12 pembunuh, 13 penutup
def b_gang(): baru((.010, .014, .03)); gang(); tokoh("kamu", "teman"); tokoh_gt("psikopat")
def S39(): b_gang(); hide("KAMU_", "TEMAN_"); taruh("PSIKO_Root", (0, .9, 0), 0); pose("PSIKO", "tunjuk_depan"); kam(mata("PSIKO"), 0, z=1.05, H=1.75, u=.5); telunjuk("PSIKO"); hidup("PSIKO", kedip=False); bicara("PSIKO", 66.8, 68.2, .8); G("PSIKO", "Shoulder_R", (0, (40, 0, 0)), (w(67.38)-.2, (40, 0, 0)), (w(67.38), (14, 0, 0)), e=lenting); G("PSIKO", "Head", (0, (10, 0, 0)), (.5, (0, 0, 0)), (1.3, (0, 9, 0))); kamera(ramp((0, -.15), (1.4, .10)))
def S40(): b_gang(); taruh("KAMU_Root", (-.21, .75, 0), 42); taruh("TEMAN_Root", (.21, .75, 0), -42); [pose(P, "gemetar_peluk") for P in ("KAMU", "TEMAN")]; [muka(P, "kaget") for P in ("KAMU", "TEMAN")]; taruh("PSIKO_Root", (-.62, -.70, 0), 160); kam((V(mata("KAMU"))+V(mata("TEMAN")))/2, 0, z=1.45, H=1.75, u=.5, v=.66); [(hidup(P, i*.4), getar(f"{P}_Root", 0, 9, .005, 8)) for i, P in enumerate(("KAMU", "TEMAN"))]; GF("TEMAN", "Head", lambda t: (0, 0, 20*sin(pi2*1.7*t)*(t > .7))); a = w(68.94); G("KAMU", "Head", (0, (0, 0, -28)), (a, (0, 0, -28)), (a+.2, (0, 0, 14)), (1.8, (0, 0, 14))); kamera(ramp((0, 0), (1.8, .06)))
def S41(): b_gang(); hide("KAMU_", "TEMAN_"); taruh("PSIKO_Root", (.1, .9, 0), -10); pose("PSIKO", "nanya"); kam(mata("PSIKO"), -4, z=1.42, H=1.35); telunjuk("PSIKO"); hidup("PSIKO"); bicara("PSIKO", 70.0, 71.4, 1.2); GF("PSIKO", "Elbow_R", lambda t: (-22*max(0, sin(pi2*1.6*t)), 0, 0)); G("PSIKO", "Head", (0, (0, 0, 0)), (1.05, (0, 5, 0)), (1.2, (0, 0, -26))); kamera(ramp((0, 0), (1.35, .05)))
def S42():
    b_gang(); taruh("KAMU_Root", (-.62, .6, 0), 82); taruh("PSIKO_Root", (.66, .62, 0), -84); taruh("TEMAN_Root", (.26, .58, 0), 84); pose("KAMU", "dorong"); pose("TEMAN", "terdorong"); pose("PSIKO", "gemetar_peluk"); a = w(72.14); kam((.10, .6, 1.25), 0, z=1.0, H=3.35, u=.5, v=.60); balik("KAMU", "idle", "dorong", a-.16, a, halus); balik("TEMAN", "idle", "terdorong", a, a+.14); balik("PSIKO", "tunjuk_depan", "gemetar_peluk", a+.10, a+.30); L("TEMAN_Root", (0, (-.40, 0, 0)), (a-.02, (-.40, 0, 0)), (a+.22, (0, 0, 0)), e=lenting); L("KAMU_Root", (0, (-.10, 0, 0)), (a-.16, (-.12, 0, 0)), (a, (0, 0, 0))); L("PSIKO_Root", (a+.16, (0, 0, 0)), (a+.32, (.10, 0, 0)), (a+.7, (.05, 0, 0)))
    MK("KAMU", (0, "neutral"), (a+.35, "senyum")); MK("TEMAN", (0, "neutral"), (a+.03, "kaget")); MK("PSIKO", (0, "neutral"), (a+.22, "kaget")); [hidup(P, i*.3) for i, P in enumerate(("KAMU", "TEMAN", "PSIKO"))]; G("KAMU", "Head", (a+.3, (0, 0, 0)), (a+.55, (0, 0, -60))); kamera(ramp((0, 0), (1.5, .06)))
def S43():
    b_gang(); tokoh("mertua_mayat", "arwah_istri"); tokoh_gt("kakek"); hide("PSIKO_"); P = dict(KAMU=(0, -.15, 0), ARWAH=(-.44, 1.75, .62), KAKEK=(-.62, .70, 0), MERTUAL=(.62, .70, 0), TEMAN=(.46, 1.75, .50)); m = mat("BekasBan", (.012, .012, .014))
    for i, (p, l) in enumerate(P.items()): taruh(p+"_Root", l, -l[0]*14); pose(p, "keprok_tutup"); [diam(p, f"Shoulder_{s}", -46, 0, q*26) for s, q in (("L", -1), ("R", 1))]; [diam(p, f"Elbow_{s}", -64, 0, 0) for s in "LR"]; keprok(p, 2.4, i*.12); hidup(p, i*.3, kedip=p != "KAMU"); muka(p, "neutral")
    up()
    for i in range(7):
        for q in (-1, 1): z = .02+i*.045; bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = f"SHT_Ban{i}{q}"; o.data.materials.append(m); o.parent = O("KAKEK_Spine"); o.location = (.035+q*.030, -.150-.012*(1-((i-3)/3)**2), z); o.scale = (.045, .014, .022); o.rotation_euler = (0, R(q*24), 0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(.46, 1.75, .25)); o = bpy.context.object; o.name = "SHT_Peti"; o.scale = (.6, .6, .5); o.data.materials.append(mat("PetiKayu", (.16, .09, .05)))
    lampu((0, -2.6, 2.4), (0, .8, 1.2), 60, (1, .88, .72), 1.2); kam(mata("KAMU"), 0, z=1.62, H=2.45, u=.5, v=.57); bicara("KAMU", 72.8, 73.9, 1.2); kamera(ramp((0, -.45), (.14, .0), (1.0, .02)))
# ---------- jalankan
def main(ids, render):
    for sid in ids:
        t0 = time.time(); d = PLAN[sid]; n = d["akhir_frame"]-d["mulai_frame"]+1; anim.T.clear(); anim.Z.clear(); anim.Z.update(id=sid, awal=(d["mulai_frame"]-1)/60, n=n); anim.SH = sys.modules[__name__]
        globals()[sid](); up(); anim.bake(sid, TGT["t"], TGT["uv"]); S = bpy.context.scene; S.frame_start, S.frame_end = 1, n; S.name = f"shot_{sid}"
        rv = d["reveal"]; f = min(n, round((rv-anim.Z["awal"]+.35)*60)) if rv and rv-anim.Z["awal"] > .1 else n//2; f = dict(S08=44, S28=64).get(sid, f); S.frame_set(f)
        for i in bpy.data.images:
            if i.source == "FILE" and i.users and not i.packed_file: i.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"scenes"/f"shot_{sid}.blend"), compress=True)
        if render:
            S.render.resolution_percentage, S.eevee.taa_render_samples = 30, 6
            for i, q in enumerate((1, f, n)): S.frame_set(q); S.render.filepath = str(ROOT/"qa"/"shots"/f"{sid}_{i}.png"); bpy.ops.render.render(write_still=True)
        print(f"SHOT {sid} OK {n} frame, cek {f} {time.time()-t0:.0f}s", flush=True)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--")+1:]
    for x in [x for x in a if x[0] == "S"] or list(PLAN):
        try: main([x], "--tanpa-render" not in a)
        except Exception as e: import traceback; print(f"GAGAL {x} {type(e).__name__}: {e} | "+" <- ".join(f"{q.name}:{q.lineno}" for q in traceback.extract_tb(e.__traceback__)[-4:]), flush=True)
