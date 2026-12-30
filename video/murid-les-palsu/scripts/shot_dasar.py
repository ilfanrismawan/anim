"""Alat penyusun shot murid-les-palsu. Waktu = detik VO final (voice_over_final.wav); g(t) mengubah waktu rekaman asli. Frame scene mulai dari 1.
Lensa dan posisi subjek (u, v) dibaca dari tabel buat_storyboard.py, jadi kamera selalu sama dengan storyboard."""
import json, pathlib, re, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[3] / ".agents/skills/educational-3d-director/scripts")]
from aset_alat import *  # noqa: F401,F403
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion
import compose_camera as cc  # noqa: E402
from data_vo import g  # noqa: E402
PJ = pathlib.Path(__file__).resolve().parents[1]; AS = AKAR / "Assets"; V3 = Vector; D = bpy.data
KJ, DB, TL = "kasus-gelap/jung-yoo-jung", "disket-btk/assets", "tukang-ledeng/assets"
WAKTU = {s["shot"]: s for s in json.loads((PJ / "shot_timing.json").read_text(encoding="utf8"))}
_t = re.search(r'T = """\n(.*?)\n"""', (PJ / "scripts/buat_storyboard.py").read_text(encoding="utf8"), re.S)[1].splitlines()
SB = {f"S{i + 1:02d}": (float(q[8]), *map(float, q[10].split(","))) for i, b in enumerate(_t) for q in [b.split("|")]}
KINI, IK = {}, {}
MALAM = (.60, .74, 1); HANGAT = (1, .80, .56); MERAH = (1, .10, .06)


def ob(n): return D.objects[n]
def pos(n): bpy.context.view_layer.update(); return ob(n).matrix_world.translation.copy()
def F(t): return max(1, min(KINI["n"], round((t - KINI["t0"]) * 60) + 1))
def lembut(j="BEZIER"): bpy.context.preferences.edit.keyframe_new_interpolation_type = j
def mulai(s, lokasi=None, dunia=(.006, .007, .010)):
    """lokasi = 'kamar_les' (set proyek) atau path relatif Assets/ tanpa .blend; None = panggung kosong."""
    w = WAKTU[s]; KINI.update(s=s, t0=w["start"], t1=w["end"], n=w["frame_end"] - w["frame_start"] + 1); IK.clear(); C._MAT_CACHE.clear()
    if lokasi: bpy.ops.wm.open_mainfile(filepath=str(AS / f"{lokasi}.blend" if "/" in lokasi else OUT / f"SET_{lokasi}.blend"))
    else: C.clear_scene(); C.world(dunia)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, KINI["n"]; r = sc.render; r.fps, r.fps_base = 60, 1.0; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    for o in [o for o in D.objects if o.type == "CAMERA"]: D.objects.remove(o)
    lembut(); return KINI["t0"], KINI["t1"]
def ambil(f, *n):
    with D.libraries.load(str(f), link=False) as (a, b): b.collections = list(n)
    assert all(b.collections), n
    for c in b.collections: bpy.context.scene.collection.children.link(c)
def aset(*n):
    """Ambil koleksi proyek ini; properti dan kendaraan diletakkan di origin tanpa rotasi."""
    for q in n:
        ambil(OUT / f"{q.split('_')[0]}_muridlespalsu.blend", q)
        if q in D.objects: ob(q).location = (0, 0, 0); ob(q).rotation_euler = (0, 0, 0)
def polisi(*n): ambil(AS / DB / "CHR_disketbtk.blend", *n)
def di(n, loc, rz=0, s=None):
    o = ob(n); o.location = loc; o.rotation_euler = (0, 0, R(rz))
    if s: o.scale = (s,) * 3
    return o
def sembunyi(*aw):
    for o in D.objects:
        if o.name.startswith(aw): o.hide_render = o.hide_viewport = True
def hilang(*n):
    for q in n: D.collections[q].hide_render = D.collections[q].hide_viewport = True
def preset(*nama):
    for l in D.objects:
        if l.type == "LIGHT" and "preset" in l: l.hide_render = l.hide_viewport = l["preset"] not in ("utama", *nama)
def dunia(c, s=1): b = next(q for q in bpy.context.scene.world.node_tree.nodes if q.type == "BACKGROUND"); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = s
def lampu(n, jenis, loc, ke, e, w=(1, 1, 1), size=.5, spot=60): return C.light(n, jenis, loc, ke, e, w, bpy.context.scene.collection, size, spot)
def kol(): return bpy.context.scene.collection


# ------------------------------------------------------------------ kunci gerak
def k(n, t, loc=None, rot=None, sc=None):
    o = ob(n) if isinstance(n, str) else n; f = F(t)
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_mode = "XYZ"; o.rotation_euler = [R(q) for q in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; o.keyframe_insert("scale", frame=f)
def geser(n, t, dx=0, dy=0, dz=0, **x):
    """Kunci lokasi relatif terhadap posisi awal objek (disimpan sekali)."""
    o = ob(n); a = o.get("asal") or list(o.location); o["asal"] = a; k(o, t, loc=(a[0] + dx, a[1] + dy, a[2] + dz), **x)
def ada(o, t, ya): o = ob(o) if isinstance(o, str) else o; o.hide_render = o.hide_viewport = not ya; o.keyframe_insert("hide_render", frame=F(t)); o.keyframe_insert("hide_viewport", frame=F(t))
def energi(n, *kt):
    for t, e in kt: ob(n).data.energy = e; ob(n).data.keyframe_insert("energy", frame=F(t))
def layar(n, *urut):
    """Ganti gambar pada layar n: urut = (detik, nama_png). Tiap gambar satu salinan objek yang muncul bergantian."""
    asal = ob(n); semua = {}
    for i, (t, q) in enumerate(urut):
        if q in semua: continue
        o = asal if not semua else asal.copy()
        if semua: o.data = asal.data.copy(); asal.users_collection[0].objects.link(o)
        m = asal.data.materials[0].copy(); o.data.materials[0] = m; m.node_tree.nodes["IMAGE"].image = D.images.load(str(P.UI / f"{q}.png"), check_existing=True); semua[q] = o
    for i, (t, q) in enumerate(urut):
        for nama, o in semua.items(): ada(o, KINI["t0"] if i == 0 else t, nama == q)
def getar(n, t0, t1, amp=.0012, rot=.8):
    o = ob(n); a = o.location.copy(); r = [math.degrees(q) for q in o.rotation_euler]; t, i = t0, 0
    while t < t1: s = 1 if i % 2 else -1; k(o, t, loc=(a.x + s * amp, a.y, a.z), rot=(r[0], r[1], r[2] + s * rot)); t += .034; i += 1
    k(o, t1, loc=a, rot=r)


# ------------------------------------------------------------------ tokoh
def letak(Q, loc, rz=0, ps="idle", **tambah): di(f"{Q}_Root", loc, rz); pose(Q, ps, KINI["t0"], **tambah)
def pose(Q, nama, t, **tambah):
    BC.apply_pose(Q, nama, F(t))
    for n, r in tambah.items(): k(f"{Q}_{n}", t, rot=r)
def muka(Q, e, t): BC.set_expression(Q, e, F(t))
def raih(Q, sisi, target, t, kutub=None):
    """IK dua ruas: telapak menuju titik dunia target; kunci rotasi bahu dan siku."""
    f = F(t); bpy.context.scene.frame_set(f); sp, sh, el = (ob(f"{Q}_{n}") for n in ("Spine", f"Shoulder_{sisi}", f"Elbow_{sisi}"))
    p = sp.matrix_world.inverted() @ V3(target) - sh.location; a, b = el.location.length, .235; d = max(.09, min(p.length, a + b - .004)); arah = p.normalized()
    kt = V3(kutub or ((.45 if sisi == "L" else -.45), .35, -1)); kt = (kt - arah * kt.dot(arah)).normalized(); ca = max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))
    d1 = arah * ca + kt * math.sqrt(1 - ca * ca); d2 = (arah * d - d1 * a).normalized(); q1 = el.location.normalized().rotation_difference(d1); q2 = V3((0, 0, -1)).rotation_difference(q1.inverted() @ d2)
    for o, q in ((sh, q1), (el, q2)): o.rotation_mode = "XYZ"; o.rotation_euler = q.to_euler("XYZ", o.rotation_euler); o.keyframe_insert("rotation_euler", frame=f); IK.setdefault(o.name, {})[f] = o.rotation_euler.copy()
    s = max(0, p.length - d)
    if s > .04: print(f"@@ CATATAN {KINI['s']}: tangan {Q}-{sisi} kurang {s * 100:.0f} cm")
def ikut(Q, sisi, n, ofs, t0, t1, kutub=None, langkah=.1):
    t = t0
    while t <= t1 + 1e-6: bpy.context.scene.frame_set(F(t)); raih(Q, sisi, ob(n).matrix_world @ V3(ofs), t, kutub); t += langkah
def mata(Q, t): bpy.context.scene.frame_set(F(t)); return ob(f"{Q}_Head").matrix_world @ V3((0, -.17, .23))
def kepala(Q, t, *l): bpy.context.scene.frame_set(F(t)); return ob(f"{Q}_Head").matrix_world @ V3(l)
def kedip(Q, *ts):
    for t in ts:
        for o in [o for o in D.objects if o.name.startswith(f"{Q}_Eye")]:
            s = o.scale.copy(); i = max(range(3), key=lambda a: abs((o.matrix_world.to_3x3() @ V3([1 if a == c else 0 for c in range(3)])).normalized().z))
            for d, m in ((0, 1), (.05, .12), (.11, 1)): z = s.copy(); z[i] *= m; o.scale = z; o.keyframe_insert("scale", frame=F(t + d))
            o.scale = s


def tangan_mulus(P0, basah=False, renggang=5):
    """Satukan ruas jari jadi satu tangan plastisin (voxel remesh) supaya tidak seperti tangan manekin. Panggil setelah posenya jadi."""
    import bmesh
    for i, j in enumerate(("Telunjuk", "Tengah", "Manis", "Kelingking")): ob(f"{P0}_{j}0_Pivot").rotation_euler.z += R((1.5 - i) * renggang)
    bpy.context.view_layer.update(); L = [o for o in D.objects if o.type == "MESH" and o.name.startswith(P0 + "_") and not any(q in o.name for q in ("Lengan", "Manset", "Jatuh"))]; inti = [o for o in L if "_Film" not in o.name]; r = ob(P0 + "_Root") if P0 + "_Root" in D.objects else inti[0].parent
    while r.name.endswith("_Pivot"): r = r.parent
    inv = r.matrix_world.inverted(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in inti: e = o.evaluated_get(dg); q = D.meshes.new_from_object(e); q.transform(inv @ o.matrix_world); bm.from_mesh(q); D.meshes.remove(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new(P0 + "_Mulus"); bm.to_mesh(me); bm.free(); m = next(o for o in inti if "Telapak" in o.name).data.materials[0].copy(); me.materials.clear(); me.materials.append(m); n = D.objects.new(P0 + "_Mulus", me); L[0].users_collection[0].objects.link(n); n.parent = r
    x = n.modifiers.new("R", "REMESH"); x.mode = "VOXEL"; x.voxel_size = .0022; x.use_smooth_shade = True; y = n.modifiers.new("S", "SMOOTH"); y.factor, y.iterations = .5, 7
    if basah: b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .16; b.inputs["Coat Weight"].default_value = .8; b.inputs["Coat Roughness"].default_value = .05; [m.node_tree.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = (.24, .165, .125, 1)
    for o in L: o.hide_render = o.hide_viewport = True
    return n


def darah():
    """Cairan koper = merah tua (permintaan pemilik 30 Des: yang hitam kelihatan seperti oli). Dipanggil build_shots.py sebelum simpan; aset library tetap netral.
    Tangan di S06-S08 masih samar karena di VO you baru mengira air; paling jelas mulai S09 'beureum'."""
    awal = KINI["s"] in ("S06", "S07", "S08"); W = {"CairanGelap": ((.080, .0035, .004), .06), "RiakAir": ((.15, .012, .012), .05), "KulitBasah": ((.250, .112, .082), .0) if awal else ((.15, .009, .008), .03)}
    if KINI["s"] == "S07": W["CairanGelap"] = ((.06, .020, .017), .0)     # tetes dari jari: belum terbaca merah
    for m in D.materials:
        n = next((q for q in W if q in m.name), None)
        if not n or not m.node_tree: continue
        w, e = W[n]; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); [m.node_tree.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = (*w, 1); b.inputs["Emission Color"].default_value = (*w, 1); b.inputs["Emission Strength"].default_value = e
    for o in D.objects:                                             # tangan S07: kulit normal, bercak basah merah tua di telapak dan jari
        if KINI["s"] in ("S07", "S08", "S09") and o.name.endswith("_Mulus"): bercak(o.data.materials[0], (.56, .33, .225) if KINI["s"] == "S07" else (.72, .47, .34))
    for n in ("KulitBasah",):
        for m in D.materials:
            if n in m.name and m.node_tree: bercak_film(m)


def bercak_film(m):
    """Lapisan basah di tangan bulat (S06, S38): bercak, bukan sarung tangan penuh."""
    N_, K_ = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N_ if q.type == "BSDF_PRINCIPLED"); tc = N_.new("ShaderNodeTexCoord"); ns = N_.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.5; ns.inputs["Detail"].default_value = 2.5; ns.inputs["Distortion"].default_value = .7; K_.new(tc.outputs["Object"], ns.inputs["Vector"])
    a = N_.new("ShaderNodeMapRange"); a.interpolation_type = "SMOOTHSTEP"; K_.new(ns.outputs[0], a.inputs["Value"]); a.inputs["From Min"].default_value, a.inputs["From Max"].default_value, a.inputs["To Max"].default_value = .47, .54, .95; [K_.remove(l) for l in list(b.inputs["Alpha"].links)]; K_.new(a.outputs[0], b.inputs["Alpha"])


def tangan_rinci(Q, t, sk=1.2, pandang=None):
    """Ganti tangan bulat tokoh dengan tangan berjari (dari PROP_tangan_you), telapak ke atas/kamera menurut pose di detik t."""
    aset("PROP_tangan_you"); fx("tangan_basah", False); L = [(s, tangan_mulus(n)) for s, n in (("R", "YouKa"), ("L", "YouKi"))]; bpy.context.scene.frame_set(F(t)); bpy.context.view_layer.update()
    for o in D.objects:
        if o.type == "MESH" and (o.name.startswith(("YouKa_Lengan", "YouKi_Lengan", "YouKa_Manset", "YouKi_Manset", "YouKa_Jatuh", "YouKi_Jatuh", f"{Q}_Basah_", f"{Q}_Hand_"))): o.hide_render = o.hide_viewport = True
    for s, n in L:
        e = ob(f"{Q}_Elbow_{s}"); q = e.matrix_world.to_quaternion(); y = q @ V3((0, 0, -1)); w = e.matrix_world @ V3((0, 0, -.185)); u = V3((0, 0, 1)) if pandang is None else (V3(pandang) - w).normalized() * .55 + V3((0, 0, .6)); u = (u - y * u.dot(y)).normalized(); z = -u; x = y.cross(z); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = w
        n.parent = e; n.matrix_parent_inverse = Matrix(); n.matrix_basis = e.matrix_world.inverted() @ m @ Matrix.Diagonal((sk if s == "R" else -sk, sk, sk, 1))


def bercak(m, warna):
    N_, K_ = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N_ if q.type == "BSDF_PRINCIPLED"); [K_.remove(l) for l in list(b.inputs["Base Color"].links)]
    def baru(t, **w):
        n = N_.new(t); [setattr(n, a, v) for a, v in w.items()]; return n
    tc = baru("ShaderNodeTexCoord"); xyz = baru("ShaderNodeSeparateXYZ"); K_.new(tc.outputs["Object"], xyz.inputs[0]); ns = baru("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 21; ns.inputs["Detail"].default_value = 2.5; ns.inputs["Distortion"].default_value = .7; K_.new(tc.outputs["Object"], ns.inputs["Vector"])
    y = baru("ShaderNodeMapRange"); K_.new(xyz.outputs["Y"], y.inputs["Value"]); [setattr(y.inputs[q], "default_value", v) for q, v in (("From Min", -.03), ("From Max", .06), ("To Min", -.30), ("To Max", .02))]      # pergelangan bersih
    j = baru("ShaderNodeMath", operation="ADD"); K_.new(ns.outputs[0], j.inputs[0]); K_.new(y.outputs[0], j.inputs[1]); a = baru("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); K_.new(j.outputs[0], a.inputs["Value"]); a.inputs["From Min"].default_value, a.inputs["From Max"].default_value = .47, .56
    c = baru("ShaderNodeMix", data_type="RGBA"); K_.new(a.outputs[0], c.inputs[0]); c.inputs[6].default_value = (*warna, 1); c.inputs[7].default_value = (.17, .016, .014, 1) if KINI["s"] == "S09" else (.250, .112, .082, 1); K_.new(c.outputs[2], b.inputs["Base Color"])
    r = baru("ShaderNodeMapRange"); K_.new(a.outputs[0], r.inputs["Value"]); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .62, .16; K_.new(r.outputs[0], b.inputs["Roughness"]); w = baru("ShaderNodeMath", operation="MULTIPLY"); K_.new(a.outputs[0], w.inputs[0]); w.inputs[1].default_value = .7; K_.new(w.outputs[0], b.inputs["Coat Weight"])


# ------------------------------------------------------------------ kamera
def kamera(*kunci, f=2.8, fokus=None, goyang=0.0, atas=None):
    """kunci = (detik, lokasi, target[, u, v]); target titik dunia atau nama objek. atas = arah dunia yang tampak 'atas' untuk kamera tegak lurus ke bawah."""
    L, u0, v0 = SB[KINI["s"]]; cd = D.cameras.new(f"CAM_{KINI['s']}"); cd.lens = L; cd.clip_start, cd.clip_end = .01, 200; o = D.objects.new(cd.name, cd); sc = bpy.context.scene; sc.collection.objects.link(o); sc.camera = o; cc.setup_guides(o); jejak = []
    for q in kunci:
        t, loc, tg = q[:3]; u, v = q[3:5] if len(q) > 3 else (u0, v0); fr = F(t); sc.frame_set(fr); bpy.context.view_layer.update(); T_ = ob(tg).matrix_world.translation.copy() if isinstance(tg, str) else V3(tg); jejak.append((fr, T_, u, v)); cc.key_composed(o, fr, loc, T_, u, v)
        if atas:
            d = V3(((u - .5) * 20.25 / L, (v - .5) * 36 / L, -1)).normalized(); t_ = (T_ - V3(loc)).normalized(); z = -t_; x = V3(atas).cross(z).normalized(); m = Matrix((x, z.cross(x), z)).transposed()
            for _ in range(4): m = (m @ d).rotation_difference(t_).to_matrix() @ m
            o.rotation_euler = m.to_euler(o.rotation_mode); o.keyframe_insert("rotation_euler", frame=fr)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = f; cd.dof.focus_distance = ((V3(fokus) if fokus is not None else T_) - V3(loc)).length; cd.dof.keyframe_insert("focus_distance", frame=fr)
    for fr in range(1, KINI["n"] + 1, 6):
        a = max((j for j in jejak if j[0] <= fr), key=lambda j: j[0]); b = min((j for j in jejak if j[0] >= fr), key=lambda j: j[0], default=a); w = min(1, (fr - a[0]) / max(1, b[0] - a[0])); w = w * w * (3 - 2 * w); sc.frame_set(fr); x, y, _ = world_to_camera_view(sc, o, a[1].lerp(b[1], w))
        if not (.06 <= x <= .86 and .34 <= y <= .91): print(f"@@ CATATAN {KINI['s']}: subjek keluar zona aman di frame {fr} ({x:.2f},{y:.2f})")
    if goyang:
        e = D.objects.new("CAM_Goyang", None); sc.collection.objects.link(e); o.parent = e; t = KINI["t0"]; i = 0
        while t < KINI["t1"]: k(e, t, loc=(goyang * math.sin(i * 2.1), goyang * .6 * math.sin(i * 1.3 + 1), goyang * math.sin(i * 1.7 + 2))); t += .22; i += 1
    return o
def tampak(n, u, v, t):
    """Laporkan bila titik penting kedua (objek atau koordinat) tidak dekat (u, v) storyboard."""
    sc = bpy.context.scene; sc.frame_set(F(t)); p = ob(n).matrix_world.translation if isinstance(n, str) else V3(n); x, y, _ = world_to_camera_view(sc, sc.camera, p); print(f"@@ POSISI {KINI['s']} {n if isinstance(n, str) else 'titik'}: ({x:.2f},{y:.2f}) rencana ({u},{v})")
def simpan():
    for n, kf in IK.items():
        o = ob(n); o.animation_data_clear(); lalu = None
        for f in sorted(kf): e = kf[f].to_quaternion().to_euler("XYZ", lalu) if lalu else kf[f]; o.rotation_euler = e; o.keyframe_insert("rotation_euler", frame=f); lalu = e
    for m in D.materials:  # tembus cahaya kulit jadi bintik merah di sisi gelap (temuan tukang-ledeng)
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == "BSDF_PRINCIPLED": n.inputs["Subsurface Weight"].default_value = 0
    for im in D.images:
        if im.source == "FILE" and im.filepath and not im.packed_file: im.pack()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 64; sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(PJ / f"scenes/shot_{KINI['s']}.blend"), compress=True); print("@@ SCENE", KINI["s"], KINI["n"], flush=True)
def diam(frames=None):
    """Tiga gambar diam 360x640 (awal, tengah, akhir) dari scene yang baru disusun."""
    sc = bpy.context.scene; r = sc.render; r.resolution_percentage = 33; sc.eevee.taa_render_samples = 8; r.use_persistent_data = True; r.image_settings.file_format = "PNG"
    for i, f in enumerate(frames or (1, KINI["n"] // 2 + 1, KINI["n"])): sc.frame_set(f); r.filepath = str(PJ / f"qa/diam/{KINI['s']}_{i}.png"); bpy.ops.render.render(write_still=True)
