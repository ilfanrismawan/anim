"""Uji tokoh + prop + lokasi (bukan shot): blender -b --factory-startup -P scripts/qa_gabung.py -- <uji> ... -> qa/tmp/GAB__*.png"""
import bpy, sys, pathlib
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = H.parent / "assets"
import build_characters as CH  # noqa: E402
BC = CH.BC; R = CH.R; ob = lambda n: bpy.data.objects[n]
def ambil(f, *n):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (a, b): b.collections = list(n)
    for c in b.collections: bpy.context.scene.collection.children.link(c)
def ke(n, anc, pose="idle", exp=None):
    bpy.context.view_layer.update(); r = ob(f"{n}_Root") if f"{n}_Root" in bpy.data.objects else ob(n); a = ob(f"ANCHOR_{anc}"); r.location = a.matrix_world.translation; r.rotation_euler = a.matrix_world.to_euler()
    if n != "VEH_becak": BC.apply_pose(n, pose)
    if exp: BC.set_expression(n, exp)
def foto(n, loc, tgt, lens, preset="utama", dunia=None, sembunyi=()):
    sc = bpy.context.scene; bpy.context.view_layer.update(); d = bpy.data.cameras.new("G"); d.lens = lens; d.clip_start = .01; o = bpy.data.objects.new("G", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
    for l in bpy.data.objects:
        if l.type == "LIGHT" and "preset" in l: l.hide_render = l["preset"] not in ("utama", preset)
    for c in bpy.data.collections: c.hide_render = c.name in sembunyi
    if dunia: next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (*dunia, 1)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 10; sc.render.resolution_x, sc.render.resolution_y = 378, 672; sc.render.filepath = str(H.parent / f"qa/tmp/GAB__{n}.png"); bpy.ops.render.render(write_still=True); print("@@", n)
def buka(s, *t): bpy.ops.wm.open_mainfile(filepath=str(A / f"SET_{s}.blend")); ambil("CHR_dukunas", *("CHR_" + q for q in t))
MALAM = (.010, .014, .028)
def becak():
    buka("jalan_desa", "maneh", "Penumpang"); ambil("VEH_becak", "VEH_becak"); ke("VEH_becak", "Becak_Jalan"); ke("MANEH", "Pengayuh", "kayuh"); ke("PENUMPANG", "Penumpang", "sit"); foto("1_becak", (-2.1, .6, 1.15), (-.5, -3, 1.0), 40, "sore"); foto("2_becak_belakang", (.75, -7.2, 1.3), (-.5, -2.6, 1.15), 40, "sore")
def antre():
    buka("jalan_desa", "Dukun", "Polisi1", "Polisi2", "Warga1", "Warga2", "Warga3"); ke("WARGA1", "Warga1", "sit"); ke("WARGA2", "Warga2"); ke("WARGA3", "Warga3"); ke("DUKUN", "Dukun_Pintu"); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.get("chr", "").startswith("POLISI")]; foto("3_antre", (-1.0, 4.6, 1.5), (4.4, 7.3, 1.5), 30, "pagi", (.42, .46, .48))
def tamu():
    buka("rumah_dukun", "Dukun", "Penumpang"); ke("DUKUN", "Dukun_Duduk", "sila"); ke("PENUMPANG", "Penumpang_Duduk", "sila"); foto("4_tamu", (.75, -1.75, 1.15), (-.2, .9, .72), 32)
def lapor():
    buka("kantor_polisi", "maneh", "Polisi1", "Polisi2"); ke("MANEH", "Maneh_Saksi", "sit"); ke("POLISI1", "Polisi_Meja", "sit"); ke("POLISI2", "Polisi2"); foto("5_lapor", (-1.35, -1.3, 1.35), (.55, .15, .85), 28, "siang")
def gali():
    buka("ladang_tebu", "Polisi1", "Polisi2"); ke("POLISI1", "Penggali1"); ke("POLISI2", "Penggali2"); foto("6_gali", (0, 1.4, 2.7), (.1, 7.4, .5), 26, "malam", MALAM, ("GRP_LadangUtuh", "GRP_42Lilin"))
def geledah():
    buka("rumah_dukun", "Polisi1"); [setattr(ob(f"Lemari_Pintu{s}_Pivot").rotation_euler, "z", R(a)) for s, a in (("L", -105), ("R", 105))]; ob("Peti_Tutup_Pivot").rotation_euler.x = R(-88); ke("POLISI1", "Polisi1"); foto("7_geledah", (-1.25, .75, 1.75), (-1.55, 2.05, 1.0), 32, "geledah")
def sidang():
    buka("pengadilan", "Dukun", "Hakim", "Polisi1", "Polisi2"); ke("DUKUN", "Dukun_Terdakwa", "sit"); ke("HAKIM", "Hakim2"); ke("POLISI1", "Polisi1"); ke("POLISI2", "Polisi2"); foto("8_sidang", (.5, -2.6, 1.6), (0, 2.6, 1.45), 26)
for n in sys.argv[sys.argv.index("--") + 1:]: globals()[n]()
