"""Uji tokoh + prop + lokasi (bukan shot): blender -b --factory-startup -P scripts/qa_gabung.py -- <uji> ... -> qa/tmp/GAB__*.png"""
import bpy, sys, pathlib
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = H.parent / "assets"
import build_characters as CH, build_props as PR  # noqa: E402,E401
BC, R = CH.BC, CH.R; ob = lambda n: bpy.data.objects[n]; MALAM, PAGI = (.010, .014, .028), (.36, .40, .45)
def ambil(f, *n):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (a, b): b.collections = list(n)
    for c in b.collections: bpy.context.scene.collection.children.link(c)
def buka(s, chr=(), prop=()): bpy.ops.wm.open_mainfile(filepath=str(A / f"SET_{s}.blend")); chr and ambil("CHR_tukangledeng", *("CHR_" + q for q in chr)); prop and ambil("PROP_tukangledeng", *("PROP_" + q for q in prop))
def ke(P, anc, pose="idle", exp=None):
    bpy.context.view_layer.update(); r = ob(f"{P}_Root") if f"{P}_Root" in bpy.data.objects else ob(P); a = ob(f"ANCHOR_{anc}") if isinstance(anc, str) else None; r.location = a.matrix_world.translation if a else anc; r.rotation_euler = a.matrix_world.to_euler() if a else (0, 0, 0)
    if not P.startswith("PROP_"): BC.apply_pose(P, pose)
    if exp: BC.set_expression(P, exp)
def tempel(p, anc, s=1): o = ob(p); o.parent = ob(anc); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (s,) * 3
def foto(n, loc, tgt, lens, preset="utama", dunia=None, sembunyi=("GRP_BingkaiJendela",)):
    sc = bpy.context.scene; d = bpy.data.cameras.new("G"); d.lens = lens; d.clip_start = .01; o = bpy.data.objects.new("G", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
    for l in bpy.data.objects:
        if l.type == "LIGHT" and "preset" in l: l.hide_render = l["preset"] not in ("utama", preset)
    for c in bpy.data.collections: c.hide_render = c.name in sembunyi
    if dunia: next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND").inputs[0].default_value = (*dunia, 1)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 10; sc.render.resolution_x, sc.render.resolution_y = 378, 672; sc.render.filepath = str(H.parent / f"qa/tmp/GAB__{n}.png"); bpy.ops.render.render(write_still=True); print("@@", n)
def senter(P, sisi, arah): bpy.context.view_layer.update(); h = ob(f"{P}_Hand_{sisi}").matrix_world.translation; o = ob("PROP_senter"); o.location = h; o.rotation_euler = (Vector(arah) - h).to_track_quat("-Y", "Z").to_euler()


def s01():
    buka("halaman", ["maneh"], ["senter"]); ke("MANEH", "Maneh_Belakang", "jongkok", "kaget"); ob("MANEH_Root").location = (-.18, .84, 0); ob("Saluran_Tutup_Pivot").parent.rotation_euler.z = R(-90); ob("Saluran_Tutup_Pivot").rotation_euler.x = R(-55)
    bpy.context.view_layer.update(); n = ob("MANEH_Nose").matrix_world.translation; print("@@ sisa", round(CH.raih("MANEH", "L", n + Vector((0, -.07, -.03)), 35), 3)); CH.raih("MANEH", "R", (-.42, .30, .42)); senter("MANEH", "R", (0, 0, 0)); foto("s01", (.12, -1.55, .30), (.02, .55, .52), 32, "malam", MALAM)
def s02():
    buka("potongan_pipa", ["maneh"]); ke("MANEH", "Maneh_Atas", "jongkok", "kaget"); ob("MANEH_Root").location = (0, .50, 0); ob("MANEH_Spine").rotation_euler.x = R(62); ob("MANEH_Head").rotation_euler.x = R(22); ob("Sumur_TutupGeser").location.x = .75; foto("s02", (0, -.02, -1.45), (0, .02, 1), 34, "penuh", (.40, .50, .66), ("GRP_SumurBelah",))
def s03():
    buka("halaman", ["Pelaku"], ["cangkir_hijau"]); ke("PELAKU", "Penghuni_Pintu", "cangkir"); tempel("PROP_cangkir_hijau", "ANCHOR_Cangkir", 1.25); foto("s03", (.35, -.9, 1.45), (1.60, 3, 1.38), 50, "malam", MALAM)
    c = ob("PROP_cangkir_hijau"); bpy.context.view_layer.update(); t = c.matrix_world.translation; foto("s33", t + Vector((-.55, -1.3, .18)), t + Vector((0, 0, .06)), 60, "malam", MALAM)
def s13(): buka("halaman", ["Pelaku"]); ke("PELAKU", "Pelaku_Tangga"); foto("s13", (-3.35, .72, .30), (-.65, 1.88, .50), 62, "malam", MALAM)
def s14():
    buka("halaman", ["maneh", "Atasan"], ["kotak_alat"]); ke("MANEH", "Maneh_Saluran", "jongkok", "neutral"); ke("ATASAN", "Atasan"); ke("PROP_kotak_alat", "Kotak_Alat"); PR.set_air("jernih"); ob("Saluran_Tutup_Pivot").rotation_euler.x = R(-70); foto("s14", (1.9, -2.6, 1.35), (.05, .3, .72), 34, "pagi", PAGI); foto("s16", (.12, -.10, 2.6), (.12, -.02, 0), 38, "pagi", PAGI)
def s17():
    buka("halaman", ["Pelaku"], ["ember"]); ke("PELAKU", "Pelaku_Jongkok", "jongkok"); ob("PELAKU_Root").location = (-.72, .1, 0); ob("PELAKU_Root").rotation_euler.z = R(90); ob("Saluran_Tutup_Pivot").rotation_euler.x = R(-100); ke("PROP_ember", (.05, -.65, 0)); foto("s17", (.55, 2.55, 4.7), (-.55, .55, .25), 28, "malam", MALAM, ())
def s18(): buka("potongan_pipa", ["maneh"], ["senter"]); ke("MANEH", "Maneh_Dalam", "idle", "marah"); CH.raih("MANEH", "R", (6.0, -.30, 1.0)); senter("MANEH", "R", (6.49, .78, 1.28)); foto("s18", (6.05, -2.3, 1.38), (6.10, .3, 1.28), 46, "belah", None, ("GRP_SumurPenuh",))
def s10():
    buka("koridor", ["Penghuni1", "Penghuni2", "Penghuni3"])
    for i in "123": ke(f"PENGHUNI{i}", f"Antre{i}", "antre")
    foto("s10", (.85, -.6, 1.35), (-.05, 2.2, 1.05), 34, "mandi", None, ("GRP_Loteng",))
    ke("PENGHUNI1", "Penghuni_Tangga1", "bahu"); ke("PENGHUNI2", "Penghuni_Tangga2", "bahu"); foto("s25", (9.0, -1.3, 1.75), (9.0, .9, 1.45), 40, "loteng", None, ("GRP_Mandi",))
def s26(): buka("koridor", ["Polisi1", "Polisi2"]); ke("POLISI1", "Polisi_Tunggu1"); ke("POLISI2", "Polisi_Tunggu2"); foto("s26", (9.8, -.4, 3.9), (8.95, 3.5, 2.5), 30, "tunggu", None, ("GRP_Mandi",))
def s21(): buka("halaman", ["maneh"], ["bilik_telepon"]); ke("PROP_bilik_telepon", (0, -3.2, 0)); ke("MANEH", (0, -3.28, .08), "idle", "kaget"); [setattr(o, "hide_render", True) for o in ob("Bilik_Pintu_Pivot").children_recursive]; ob("Bilik_Gagang_Pivot").hide_render = True; bpy.context.view_layer.update(); CH.raih("MANEH", "R", ob("MANEH_Ear_R").matrix_world.translation + Vector((-.05, -.05, -.06)), -40); foto("s21", (.75, -5.2, 1.5), (.02, -3.2, 1.28), 55, "malam", MALAM)
def s27():
    buka("kantor_polisi", ["maneh", "Pelaku", "Polisi1"], ["map"]); ke("PELAKU", "Pelaku_Duduk", "sit"); ke("POLISI1", "Polisi_Duduk", "catat"); [setattr(ob(f"POLISI1_{k}"), "rotation_euler", v) for k, v in BC.POSES["sit"].items() if k.startswith(("Leg", "Knee"))]; ob("POLISI1_Pelvis").location.z = .47; ke("MANEH", (9, 9, 0)); foto("s27", (-1.75, -.35, 1.32), (.62, .28, 1.08), 42, "tanya"); foto("s28", (-1.0, -2.0, 1.2), (-.95, .3, 1.0), 45, "tanya")
    ke("PROP_map", "Map_Meja"); foto("s35", (-.50, -.42, 1.28), (-.26, .16, .76), 60, "tanya"); ob("MANEH_Root").location = (-1.0, -.9, 0); BC.apply_pose("MANEH", "topi_dada"); CH.topi(False, True); ob("PELAKU_Root").location = ob("POLISI1_Root").location = (9, 9, 0); foto("s23", (-.75, -2.6, 1.2), (-.8, -.9, 1.1), 60, "tanya")
def s34(): buka("kantor_polisi", (), ["surat", "tangan_pelaku", "cangkir_hijau"]); ke("PROP_surat", (-.30, .2, .758)); ke("PROP_cangkir_hijau", (-.10, .27, .758)); ke("PROP_tangan_pelaku", (-.24, .03, .825)); ob("PROP_tangan_pelaku").rotation_euler.z = R(24); foto("s34", (-.24, .17, 1.75), (-.24, .18, .76), 70, "tanya")
def s04(): bpy.ops.wm.read_factory_settings(use_empty=True); PR.C.clear_scene(); PR.C.world((.30, .33, .38)); c = PR.C.new_col("X"); ambil("PROP_tukangledeng", "PROP_kloset", "PROP_ayam_goreng"); ke("PROP_kloset", (0, 0, 0)); ke("PROP_ayam_goreng", (0, -.02, .36)); ob("PROP_ayam_goreng").rotation_euler = (0, R(28), R(35)); PR.C.light("K", "AREA", (-1, -1.5, 2), (0, 0, .4), 60, (1, .9, .78), c, 1); foto("s04", (.35, -1.0, 1.35), (0, .05, .42), 50)
for n in sys.argv[sys.argv.index("--") + 1:]: globals()[n]()
