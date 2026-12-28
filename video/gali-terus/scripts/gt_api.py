"""API shot gali-terus: muat aset, pose, ekspresi, reveal. Import dari skrip shot."""
import math
from pathlib import Path
import bpy
import mathutils
R = math.radians
ROOT = Path(r"D:\Anim\video\gali-terus"); A = ROOT / "assets"; NISAN = Path(r"D:\Anim\video\jule-nyemil-batu-nisan\assets")
PIVOTS = ["Pelvis", "Spine", "Head", "Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R", "Leg_L", "Leg_R", "Knee_L", "Knee_R"]
POSES = {
 "idle": {},
 "gali": {"Spine": (30, 0, 0), "Head": (-6, 0, 0), "Shoulder_L": (-52, 0, 14), "Elbow_L": (-32, 0, 0), "Shoulder_R": (-26, 0, -14), "Elbow_R": (-58, 0, 0), "Leg_L": (-16, 0, 0), "Knee_L": (16, 0, 0), "Leg_R": (12, 0, 0)},
 "nanya": {"Head": (-16, 0, 10), "Shoulder_R": (-70, 0, -8), "Elbow_R": (-30, 0, 0)},
 "bawa": {"Shoulder_L": (-38, 0, 0), "Elbow_L": (-72, 0, -14), "Shoulder_R": (-38, 0, 0), "Elbow_R": (-72, 0, 14)},
 "kaget": {"Spine": (-6, 0, 0), "Head": (-6, 0, 0), "Shoulder_L": (-20, 0, 55), "Elbow_L": (-110, 0, 20), "Shoulder_R": (-20, 0, -55), "Elbow_R": (-110, 0, -20)},
 "duduk": {"Pelvis_z": .47, "Leg_L": (-90, 0, 3), "Knee_L": (90, 0, 0), "Leg_R": (-90, 0, -3), "Knee_R": (90, 0, 0), "Shoulder_L": (-35, 0, 5), "Elbow_L": (-45, 0, 0), "Shoulder_R": (-35, 0, -5), "Elbow_R": (-45, 0, 0)},
 "ngumpet": {"Pelvis_z": .24, "Spine": (14, 0, 0), "Leg_L": (-128, 0, 3), "Knee_L": (140, 0, 0), "Leg_R": (-128, 0, -3), "Knee_R": (140, 0, 0), "Shoulder_L": (-12, 0, 0), "Elbow_L": (-62, 0, -16), "Shoulder_R": (-12, 0, 0), "Elbow_R": (-62, 0, 16)},
 "sembunyi_belakang": {"Shoulder_L": (38, 0, 0), "Elbow_L": (-34, 0, -40), "Shoulder_R": (38, 0, 0), "Elbow_R": (-34, 0, 40), "Head": (0, 8, 0)},
 "minum": {"Shoulder_R": (-58, 0, 6), "Elbow_R": (-92, 0, 16)},
 "jelasin": {"Shoulder_R": (-46, 0, -16), "Elbow_R": (-74, 0, 0), "Shoulder_L": (-20, 0, 6), "Elbow_L": (-70, 0, -20), "Head": (6, 0, 0)},
 "keprok_buka": {"Shoulder_L": (-62, 0, 14), "Elbow_L": (-34, 0, 0), "Shoulder_R": (-62, 0, -14), "Elbow_R": (-34, 0, 0)},
 "keprok_tutup": {"Shoulder_L": (-62, 0, -26), "Elbow_L": (-34, 0, 0), "Shoulder_R": (-62, 0, 26), "Elbow_R": (-34, 0, 0)},
}
def O(n): return bpy.data.objects[n]
def muat(blend, *cols):
    """Append collection dan tautkan ke scene."""
    p = blend if Path(blend).is_absolute() else A / blend
    with bpy.data.libraries.load(str(p), link=False) as (s, d): d.collections = [c for c in s.collections if not cols or c in cols]
    for c in d.collections:
        if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
def tokoh(*nama): muat("CHR_galiterus.blend", *["CHR_gt_" + n for n in nama])
def taruh(root, loc, rot=0):
    o = O(root); o.location = loc; o.rotation_euler = [R(a) for a in (rot if isinstance(rot, tuple) else (0, 0, rot))]; return o
def pose(P, nama, f=None):
    ps = POSES[nama]
    for pv in PIVOTS:
        o = O(f"{P}_{pv}"); o.rotation_euler = [R(a) for a in ps.get(pv, (0, 0, 0))]
        if f is not None: o.keyframe_insert("rotation_euler", frame=f)
    pel = O(f"{P}_Pelvis"); pel.location.z = ps.get("Pelvis_z", .72)
    if f is not None: pel.keyframe_insert("location", frame=f)
def muka(P, e, f=None):
    """neutral | kaget | ketawa | marah | senyum"""
    for o in bpy.data.objects:
        if o.get("chr") == P and "expr" in o:
            o.hide_render = o.hide_viewport = o["expr"] != e
            if f is not None: o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def kontrol(root, **kv):
    f = kv.pop("f", None); o = O(root)
    for k, v in kv.items():
        if k not in o: raise KeyError(f"{root} tidak punya kontrol {k}")
        o[k] = float(v)
        if f is not None: o.keyframe_insert(f'["{k}"]', frame=f)
    o.update_tag()
def reveal(root, mulai_dtk, durasi_dtk=.6, kunci="reveal", fps=60):
    """Tertutup sampai mulai_dtk, lalu terbuka pelan. mulai_dtk = awal KATA punchline dari timing Whisper."""
    a = max(1, round(mulai_dtk*fps)); kontrol(root, **{kunci: 0}, f=1); kontrol(root, **{kunci: 0}, f=a); kontrol(root, **{kunci: 1}, f=a+max(1, round(durasi_dtk*fps)))
def halaman(bersih=True):
    """Halaman belakang (dipakai ulang). bersih=True menyembunyikan kuburan bawaan supaya tidak membocorkan punchline."""
    muat(NISAN/"sets"/"SET_KuburanBelakang.blend")
    if bersih:
        for o in bpy.data.objects:
            if o.name.startswith(("KUB_Nisan", "KUB_Gundukan", "KUB_Remah", "KUB_Bunga")): o.hide_render = o.hide_viewport = True
def lubangi(tanah="KUB_Lahan"):
    m = O(tanah).modifiers.new("Lubang", "BOOLEAN"); m.operation, m.object, m.solver = "DIFFERENCE", O("GAL_Pemotong"), "EXACT"
def rumah_sakit():
    """Ruang RS polos: papan, monitor kipas angin, dan cincin pemindai milik video lama disembunyikan."""
    muat(NISAN/"sets"/"SET_RumahSakit.blend"); r = O("RS_Root"); r["sinar"] = 0.
    d = O("RS_BelakangAtas"); bpy.context.view_layer.update(); z = max((d.matrix_world @ mathutils.Vector(c)).z for c in d.bound_box)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z-.01)); p = bpy.context.object; p.name, p.scale = "RS_PlafonTambahan", (d.dimensions.x, 5.2, 1); m = bpy.data.materials.new("RS_PlafonM"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.72, .75, .78, 1); p.data.materials.append(m)
    for o in bpy.data.objects:
        if o.name.startswith(("RS_Papan", "RS_Monitor", "RS_Cincin", "RS_Alarm", "RS_Layar", "RS_Pindai", "RS_Sinar", "RS_Kabel")): o.hide_render = o.hide_viewport = True
def kunci_sebagian(adegan, awal_shot, ada, fps=60):
    """Seperti kunci_vo, tapi hanya untuk root yang ada di scene. Wajah yang disembunyikan di shot tetap tersembunyi."""
    import waktu_vo as W
    fr = lambda t: round((t-awal_shot)*fps)+1
    for root, k, a, b, t, d in W.KUNCI[adegan]:
        if root in ada: kontrol(root, **{k: a}, f=fr(t)); kontrol(root, **{k: b}, f=max(fr(t)+1, fr(t+d)))
    for P, a, b, t in W.MUKA.get(adegan, []):
        if P+"_Root" in ada and not O(P+"_HeadMesh").hide_render: muka(P, a, f=fr(0)); muka(P, b, f=fr(t))
    if adegan in W.SEMBUNYI and "GAL_Root" in ada:
        awalan, t = W.SEMBUNYI[adegan]
        for o in bpy.data.objects:
            if o.name.startswith(awalan) and not o.hide_render:
                for h, f in ((True, fr(0)), (False, fr(t))): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
def kunci_vo(adegan, awal_shot, fps=60):
    """Kunci semua reveal adegan ke VO. awal_shot = detik VO di frame 1 shot ini. Sebelum punchline tertutup, sesudahnya terbuka."""
    import waktu_vo as W
    kunci_sebagian(adegan, awal_shot, {k[0] for k in W.KUNCI[adegan]} | {m[0]+"_Root" for m in W.MUKA.get(adegan, [])}, fps)
