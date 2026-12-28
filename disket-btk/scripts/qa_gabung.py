"""Uji kecocokan ukuran tokoh + prop + lokasi (bukan shot): blender -b --factory-startup -P scripts/qa_gabung.py -- <uji> ... -> qa/tmp/GAB__*.png"""
import bpy, sys, math, pathlib
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = H.parent / "assets"; R = math.radians
import build_characters_fb as BC, build_props as P, build_characters as CH
class _O:  # selalu ambil bpy.data.objects terbaru (referensi lama membuat Blender crash setelah buka file)
    def __getitem__(s, k): return bpy.data.objects[k]
    def __iter__(s): return iter(bpy.data.objects)
    def new(s, *a): return bpy.data.objects.new(*a)
O = _O()
def ambil(f, *n):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (a, b): b.collections = list(n)
    for c in b.collections: bpy.context.scene.collection.children.link(c)
def ke(n, anc=None, loc=None, rz=0):
    if anc: O[n].location, O[n].rotation_euler = O[f"ANCHOR_{anc}"].matrix_world.translation, O[f"ANCHOR_{anc}"].matrix_world.to_euler()
    else: O[n].location, O[n].rotation_euler = loc, (0, 0, R(rz))
def foto(n, loc, tgt, lens, preset="utama", dunia=None):
    sc = bpy.context.scene; bpy.context.view_layer.update(); d = bpy.data.cameras.new("G"); d.lens = lens; d.clip_start = .01; o = O.new("G", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
    for l in O:
        if l.type == "LIGHT" and "preset" in l: l.hide_render = l["preset"] not in ("utama", preset)
    if dunia: next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (*dunia, 1)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.render.resolution_x, sc.render.resolution_y = 378, 672; sc.render.filepath = str(H.parent / f"qa/tmp/GAB__{n}.png"); bpy.ops.render.render(write_still=True); print("@@", n)
def buka(s): bpy.ops.wm.open_mainfile(filepath=str(A / f"SET_{s}.blend"))
def meja():
    buka("kantor_polisi"); ambil("CHR_disketbtk", "CHR_maneh"); ke("MANEH_Root", "Maneh_Duduk"); BC.apply_pose("MANEH", "sit"); foto("1_duduk", (.75, -1.9, 1.35), (1.1, .6, 1.0), 40); BC.apply_pose("MANEH", "idle"); ke("MANEH_Root", "Maneh_Papan"); foto("2_papan", (.0, -.6, 1.5), (-.9, 2.3, 1.45), 32)
def cctv():
    buka("toko_parkiran"); ambil("VEH_disketbtk", "VEH_jip"); ambil("CHR_disketbtk", "CHR_Pelaku", "CHR_Pegawai", "CHR_maneh"); ke("VEH_jip", "Jip_Parkir"); ke("PELAKU_Root", "Pelaku_CCTV"); BC.apply_pose("PELAKU", "idle"); ke("PEGAWAI_Root", "Pegawai"); ke("MANEH_Root", "Maneh_Tong"); foto("3_cctv", (.6, 6.0, 4.9), (-.2, 2.0, .7), 28, "malam"); foto("4_tong", (1.2, 2.6, 1.4), (1.8, 6.6, 1.2), 35, "siang", (.42, .55, .72))
def tangkap():
    buka("rumah_jalan"); O["JIP_Root"].location = O["ANCHOR_Jip_TepiJalan"].location; O["JIP_Root"].rotation_euler.z = R(90); ambil("CHR_disketbtk", "CHR_Pelaku", "CHR_Polisi1", "CHR_Polisi2"); [ke(f"{a}_Root", b) for a, b in (("PELAKU", "Pelaku"), ("POLISI1", "Polisi1"), ("POLISI2", "Polisi2"))]; foto("5_tangkap", (.3, -8.6, .7), (.4, -3.3, 1.05), 50, "sirene", (.03, .035, .07))
def disket():
    buka("kantor_polisi"); ambil("PROP_disketbtk", "PROP_disket", "PROP_tangan_maneh"); bpy.context.view_layer.update(); s = O["ANCHOR_SlotDisket"].matrix_world; t = s.translation; ks = s.to_3x3() @ Vector((0, 0, 1)); print("@@ arah slot", tuple(round(v, 2) for v in ks), tuple(round(v, 3) for v in t))
    # disket rebah, penutup logam masuk lebih dulu (sumbu +Z disket menjauh dari slot = -X dunia)
    O["PROP_disket"].matrix_world = __import__("mathutils").Matrix.Translation(t + Vector((-.028, 0, 0))) @ __import__("mathutils").Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_4x4()
    O["PROP_tangan_maneh"].location = t + Vector((-.215, .002, .018)); O["PROP_tangan_maneh"].rotation_euler = (0, 0, R(-90)); P.pose_tangan("TManeh", "jepit"); foto("6_disket", tuple(t + Vector((-.17, -.40, .10))), tuple(t + Vector((-.05, 0, .0))), 60)
def tangan():
    bpy.ops.wm.open_mainfile(filepath=str(A / "PROP_disketbtk.blend")); a, b = O["PROP_tangan_maneh"].location.copy(), O["PROP_tangan_sarung"].location.copy(); [setattr(c, "hide_render", not c.name.startswith(("PROP_tangan", "PROP_file"))) for c in bpy.context.scene.collection.children]
    O["PROP_tangan_maneh"].location = (0, 0, 0); O["PROP_tangan_sarung"].location = (.16, 0, 0); O["PROP_file_kertas"].location = (.08, .20, -.10); O["FileKertas_Pivot"].rotation_euler.z = R(180); O["FileKertas_Belakang"].data.materials[0].node_tree.nodes["IMAGE"].image = bpy.data.images.load(str(A / "tex/ui/catatan_dennis.png")); import db_clay as C; k = bpy.context.scene.collection; C.light("q1", "AREA", (-.4, -.3, .6), (.08, .05, 0), 5, (1, .93, .85), k, .3); C.light("q2", "AREA", (.6, -.2, .4), (.08, .05, 0), 2.5, (.7, .82, 1), k, .3); foto("7_tangan", (.08, -.30, .42), (.08, .10, .02), 50)
for n in sys.argv[sys.argv.index("--") + 1:]: globals()[n]()
