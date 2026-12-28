"""Alat bantu penyusun shot tukang-ledeng. Waktu ditulis dalam detik VO global; frame scene mulai dari 1 di awal shot."""
import json, math, pathlib, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector
H = pathlib.Path(__file__).resolve().parent; A = H.parent / "assets"; UI = A / "tex/ui"
sys.path[:0] = [str(H), str(H.parents[1] / ".agents/skills/educational-3d-director/scripts")]
import build_characters_fb as BC, build_props as PP, build_characters as CH, compose_camera as cc, db_clay as C  # noqa: E402,E401
R = math.radians; V3 = Vector
WAKTU = {s["shot"]: s for s in json.loads((H.parent / "shot_timing.json").read_text(encoding="utf8"))}
KINI = {}; IK = {}  # IK: kunci lengan hasil raih(); pose() tidak boleh menimpanya


def ob(n): return bpy.data.objects[n]
def pos(n): bpy.context.view_layer.update(); return ob(n).matrix_world.translation.copy()
def F(t): return max(1, min(KINI["n"], round((t - KINI["t0"]) * 60) + 1))
def mulai(s, lokasi=None, dunia=None):
    w = WAKTU[s]; KINI.update(s=s, t0=w["start"], t1=w["end"], n=w["frame_end"] - w["frame_start"] + 1); IK.clear()
    if lokasi: bpy.ops.wm.open_mainfile(filepath=str(A / f"SET_{lokasi}.blend") if "/" not in lokasi else lokasi)
    else: C.clear_scene(); C.world(dunia or (.006, .007, .010))
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, KINI["n"]; sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    lembut("BEZIER"); return KINI["t0"], KINI["t1"]
def lembut(j): bpy.context.preferences.edit.keyframe_new_interpolation_type = j
def ambil(f, *n):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (a, b): b.collections = list(n)
    for c in b.collections: bpy.context.scene.collection.children.link(c)
    for q in n:
        if q in bpy.data.objects: ob(q).location = (0, 0, 0)
def tokoh(*n):
    ambil("CHR_tukangledeng", *n)
def sembunyi(*aw):
    for o in bpy.data.objects:
        if o.name.startswith(aw): o.hide_render = o.hide_viewport = True
def preset(*nama):
    for l in bpy.data.objects:
        if l.type == "LIGHT" and "preset" in l: l.hide_render = l.hide_viewport = l["preset"] not in ("utama", *nama)
def dunia(c, s=1): b = next(q for q in bpy.context.scene.world.node_tree.nodes if q.type == "BACKGROUND"); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = s
def lampu(n, jenis, loc, ke, e, w, size=.5, spot=60): return C.light(n, jenis, loc, ke, e, w, bpy.context.scene.collection, size, spot)


def k(n, t, loc=None, rot=None, sc=None):
    """Keyframe lokasi / rotasi (derajat) / skala objek pada detik VO t."""
    o = ob(n) if isinstance(n, str) else n; f = F(t)
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_mode = "XYZ"; o.rotation_euler = [R(q) for q in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; o.keyframe_insert("scale", frame=f)
def ada(n, t, ya):
    for o in ([ob(n)] if isinstance(n, str) else [n]):
        o.hide_render = o.hide_viewport = not ya; o.keyframe_insert("hide_render", frame=F(t)); o.keyframe_insert("hide_viewport", frame=F(t))
def energi(n, *kt):
    for t, e in kt: ob(n).data.energy = e; ob(n).data.keyframe_insert("energy", frame=F(t))
def layar(n, *urut):
    """Ganti gambar pada objek n: urut = [(detik, nama_png)]; tiap gambar jadi salinan objek yang muncul bergantian."""
    asal = ob(n); semua = []
    for i, (t, g) in enumerate(urut):
        q = next((x for x in semua if x["g"] == g), None)
        if q is None:
            q = asal if i == 0 else asal.copy()
            if i: q.data = asal.data.copy(); asal.users_collection[0].objects.link(q)
            m = q.data.materials[0].copy(); q.data.materials[0] = m; m.node_tree.nodes["IMAGE"].image = bpy.data.images.load(str(UI / f"{g}.png"), check_existing=True); q["g"] = g; semua.append(q)
    for i, (t, g) in enumerate(urut):
        for q in semua: ada(q, KINI["t0"] if i == 0 else t, q["g"] == g)


# ------------------------------------------------------------------ tokoh
def pose(P, nama, t, **tambah):
    BC.apply_pose(P, nama, F(t))
    for n, r in tambah.items(): k(f"{P}_{n}", t, rot=r)
def muka(P, e, t): BC.set_expression(P, e, F(t))
def raih(P, sisi, target, t, kutub=None):
    """IK dua ruas: telapak (sisi 'L'/'R') menuju titik dunia target. Kunci rotasi bahu dan siku."""
    f = F(t); bpy.context.scene.frame_set(f); sp, sh, el = (ob(f"{P}_{n}") for n in ("Spine", f"Shoulder_{sisi}", f"Elbow_{sisi}"))
    p = sp.matrix_world.inverted() @ V3(target) - sh.location; a, b = el.location.length, .225; d = max(.09, min(p.length, a + b - .004)); arah = p.normalized()
    kt = V3(kutub or ((.45 if sisi == "L" else -.45), .35, -1)); kt = (kt - arah * kt.dot(arah)).normalized(); ca = max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))
    d1 = arah * ca + kt * math.sqrt(1 - ca * ca); d2 = (arah * d - d1 * a).normalized(); q1 = el.location.normalized().rotation_difference(d1); q2 = V3((0, 0, -1)).rotation_difference(q1.inverted() @ d2)
    for o, q in ((sh, q1), (el, q2)): o.rotation_mode = "XYZ"; o.rotation_euler = q.to_euler("XYZ", o.rotation_euler); o.keyframe_insert("rotation_euler", frame=f); IK.setdefault(o.name, {})[f] = o.rotation_euler.copy()
    return (p.length - d) if p.length > d + .01 else 0
def ikut(P, sisi, n, ofs, t0, t1, langkah=.1):
    """Tangan mengikuti objek n (ofs di ruang lokal objek) sepanjang t0..t1."""
    t, jauh = t0, 0
    while t <= t1 + 1e-6: bpy.context.scene.frame_set(F(t)); jauh = max(jauh, raih(P, sisi, ob(n).matrix_world @ V3(ofs), t)); t += langkah
    if jauh > .03: print(f"@@ CATATAN {KINI['s']}: tangan {P}-{sisi} kurang {jauh*100:.0f} cm")
def mata(P, t): bpy.context.scene.frame_set(F(t)); return ob(f"{P}_Head").matrix_world @ V3((0, -.17, .235))


def kaki(P, sisi, target, t, b=.36):
    """IK tungkai: telapak kaki menuju titik dunia target, lutut ke depan."""
    f = F(t); bpy.context.scene.frame_set(f); pl, lg, kn = (ob(f"{P}_{n}") for n in ("Pelvis", f"Leg_{sisi}", f"Knee_{sisi}"))
    p = pl.matrix_world.inverted() @ V3(target) - lg.location; a = kn.location.length; d = max(.12, min(p.length, a + b - .004)); ar = p.normalized(); kt = V3((0, -1, .3)); kt = (kt - ar * kt.dot(ar)).normalized(); ca = max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))
    d1 = ar * ca + kt * math.sqrt(1 - ca * ca); d2 = (ar * d - d1 * a).normalized(); w1, w2 = (math.atan2(-q.y, -q.z) for q in (d1, d2)); w1, w2 = -w1, -w2
    for o, r in ((lg, w1), (kn, w2 - w1)): o.rotation_euler = (r, 0, 0); o.keyframe_insert("rotation_euler", frame=f); IK.setdefault(o.name, {})[f] = o.rotation_euler.copy()
# ------------------------------------------------------------------ kamera
def kamera(lensa, *kunci, f=2.8, fokus=None, goyang=0.0):
    """kunci = (detik, lokasi, target, u, v[, lensa]); target titik dunia atau nama objek. Subjek ditempatkan dengan compose_camera."""
    cd = bpy.data.cameras.new(f"CAM_{KINI['s']}"); cd.lens = lensa; cd.clip_start = .01; cd.clip_end = 200; o = bpy.data.objects.new(cd.name, cd); sc = bpy.context.scene; sc.collection.objects.link(o); sc.camera = o; cc.setup_guides(o)
    jejak = []
    for q in kunci:
        t, loc, tg, u, v = q[:5]; fr = F(t); sc.frame_set(fr); T = ob(tg).matrix_world.translation.copy() if isinstance(tg, str) else V3(tg)
        L = q[5] if len(q) > 5 and q[5] else lensa; jejak.append((fr, T)); cc.key_composed(o, fr, loc, T, u, v, lens=L)
        if len(q) > 6:  # q[6] = arah dunia yang harus tampak "atas" (kamera menengadah hampir tegak lurus)
            d = V3(((u - .5) * 20.25 / L, (v - .5) * 36 / L, -1)).normalized(); t_ = (T - V3(loc)).normalized(); z = -t_; x = V3(q[6]).cross(z).normalized(); m = Matrix((x, z.cross(x), z)).transposed()
            m = (m @ d).rotation_difference(t_).to_matrix() @ m; o.rotation_euler = m.to_euler(o.rotation_mode); o.keyframe_insert("rotation_euler", frame=fr)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = f; cd.dof.focus_distance = ((V3(fokus) if fokus is not None else T) - V3(loc)).length; cd.dof.keyframe_insert("focus_distance", frame=fr)
    for fr in range(1, KINI["n"] + 1, 6):  # subjek harus tetap di zona aman di antara kunci
        a = max((j for j in jejak if j[0] <= fr), key=lambda j: j[0]); b = min((j for j in jejak if j[0] >= fr), key=lambda j: j[0], default=a); w = min(1, (fr - a[0]) / max(1, b[0] - a[0])); w = w * w * (3 - 2 * w)
        sc.frame_set(fr); bpy.context.view_layer.update(); x, y, _ = world_to_camera_view(sc, o, a[1].lerp(b[1], w))
        if not (.06 <= x <= .86 and .34 <= y <= .91): print(f"@@ CATATAN {KINI['s']}: subjek keluar zona aman di frame {fr} ({x:.2f},{y:.2f})")
    if goyang:
        e = bpy.data.objects.new("CAM_Goyang", None); sc.collection.objects.link(e); o.parent = e; t = KINI["t0"]; i = 0
        while t < KINI["t1"]: k(e, t, loc=(goyang * math.sin(i * 2.1), goyang * .6 * math.sin(i * 1.3 + 1), goyang * math.sin(i * 1.7 + 2))); t += .22; i += 1
    return o
def simpan():
    for n, kf in IK.items():
        o = ob(n); o.animation_data_clear(); lalu = None
        for f in sorted(kf):
            e = kf[f].to_quaternion().to_euler("XYZ", lalu) if lalu else kf[f]; o.rotation_euler = e; o.keyframe_insert("rotation_euler", frame=f); lalu = e
    for m in bpy.data.materials:  # tembus cahaya kulit jadi merah tua berbintik di sisi gelap (uji S22, 24 Des)
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "BSDF_PRINCIPLED": n.inputs["Subsurface Weight"].default_value = 0
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 64; sc.frame_set(1); bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=str(H.parent / f"scenes/shot_{KINI['s']}.blend"), compress=True, relative_remap=True); print("@@ SCENE", KINI["s"], KINI["n"])
