"""Uji pasang aset (bukan shot): blender -b --factory-startup -P scripts/qa_gabung.py -- <nama uji> ... ; hasil qa/tmp/aset/gabung__*.png. Contoh cara memakai pivot, fx, dan preset."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from aset_alat import *  # noqa: F401,F403
from mathutils import Matrix
KJ = AKAR / "Assets/kasus-gelap/jung-yoo-jung"; D = bpy.data


def ambil(f, *kol):
    with D.libraries.load(str(f), link=False) as (a, b): b.collections = [k for k in a.collections if (k in kol if kol else k.startswith(("SET_", "LGT_", "GRP_")))]; b.worlds = a.worlds if not kol else []
    for k in b.collections:
        if k.name not in [c.name for c in bpy.context.scene.collection.children]: bpy.context.scene.collection.children.link(k)
    if not kol: bpy.context.scene.world = b.worlds[0]
def aset(k): ambil(OUT / f"{k.split('_')[0]}_muridlespalsu.blend", k)
def di(o, loc, rz=0): o = D.objects[o]; o.location = loc; o.rotation_euler = (0, 0, R(rz)); return o
def preset(*p):
    for o in D.objects:
        if o.type == "LIGHT": o.hide_render = o.get("preset", "utama") not in ("utama",) + p
def kam(loc, tgt, lens): d = D.cameras.new("Q"); d.lens = lens; o = D.objects.new("Q", d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
def rebah(taksi, dorong=0.0):
    """Koper rebah melintang di bagasi; root koper tetap tegak di aspal supaya tetesan jatuh lurus."""
    bpy.context.view_layer.update(); t = D.objects[taksi].matrix_world; k = D.objects["PROP_koper"]; k.matrix_world = t @ Matrix.Translation((.198, 2.385, 0)); [setattr(D.objects[f'Koper_Tetes{i}_Pivot'].location, 'z', z) for i, z in enumerate((.29, .19, .07))]; bpy.context.view_layer.update(); m = Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))); D.objects["Koper_Pivot"].matrix_world = t @ Matrix.Translation((.33, 1.90 + dorong, .655)) @ m @ Matrix.Translation((0, .08, 0)); D.objects["Koper_Gagang_Pivot"].location.z = .29


def bagasi():
    ambil(OUT / "SET_jalan_malam.blend"); aset("VEH_taksi"); aset("PROP_koper"); di("VEH_taksi", (0, 1.9, 0), -90); D.objects["Taksi_Bagasi_Pivot"].rotation_euler.x = R(40); rebah("VEH_taksi", .06); fx("genangan"); fx("aliran"); preset("rem", "bagasi"); kam((3.75, .95, .34), (2.2, 1.62, .47), 38)
def angkat():
    ambil(OUT / "SET_jalan_malam.blend"); aset("VEH_taksi"); aset("PROP_koper"); aset("CHR_Sopir"); di("VEH_taksi", (0, 1.9, 0), -90); D.objects["Taksi_Bagasi_Pivot"].rotation_euler.x = R(62); di("SOPIR_Root", (3.05, 1.9, 0), -90); BC.apply_pose("SOPIR", "angkat"); fx("genangan", False); fx("tetes", False); di("PROP_koper", (2.52, 1.9, .58), 90); preset("rem", "bagasi"); kam((3.6, -1.5, 1.25), (2.5, 1.9, 1.0), 38)
def sopir():
    ambil(OUT / "SET_dalam_taksi.blend"); aset("CHR_Sopir"); di("SOPIR_Root", (.45, .02, -.02)); BC.apply_pose("SOPIR", "setir"); BC.set_fx("SOPIR", "ngantuk", True); kam((-.62, -1.02, 1.34), (.40, .0, 1.18), 28)
def rekam_spion():
    ambil(OUT / "SET_dalam_taksi.blend"); aset("CHR_Pelaku"); aset("PROP_koper"); di("PELAKU_Root", (-.32, 3.10, .0)); BC.apply_pose("PELAKU", "angkat"); di("PROP_koper", (.02, 2.72, .66)); D.objects["Koper_Gagang_Pivot"].location.z = .29; [fx(x, False) for x in ("tetes", "genangan", "basah")]; C.light("RimQA", "SPOT", (1.5, 1.95, 2.0), (-.1, 3, 1.2), 90, (.60, .74, 1), bpy.context.scene.collection, spot=60); d = D.cameras.new("Q"); o = D.objects.new("Q", d); bpy.context.scene.collection.objects.link(o); d.lens = 62; o.location = (0, -.25, 1.62); o.rotation_euler = (Vector((-.10, 3.0, 1.20)) - o.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
def spion():
    ambil(OUT / "SET_dalam_taksi.blend"); aset("CHR_Sopir"); di("SOPIR_Root", (.45, .02, -.02)); BC.apply_pose("SOPIR", "setir"); kam((.42, .42, 1.62), (.02, -.42, 1.63), 50)
def telepon():
    ambil(OUT / "SET_jalan_malam.blend"); aset("VEH_taksi"); aset("CHR_Sopir"); aset("PROP_hp_les"); di("VEH_taksi", (0, 1.9, 0), 0); fx("pintu"); di("SOPIR_Root", (1.24, 2.15, 0), 0); BC.apply_pose("SOPIR", "jongkok"); a = BC.POSES["telepon"]; [setattr(D.objects[f"SOPIR_{k}"], "rotation_euler", a[k]) for k in ("Head", "Shoulder_R", "Elbow_R")]; h = D.objects["PROP_hp_les"]; h.parent = D.objects["SOPIR_Elbow_R"]; h.location = (-.01, -.085, -.34); h.scale = (1.3,) * 3; ganti_gambar("IMG_HPLes_Layar", "hp_telepon"); kam((1.95, -.95, 1.12), (1.25, 1.9, .98), 45)
def koridor():
    ambil(KJ / "SET_koridor_apartemen.blend"); aset("CHR_Pelakuseragam"); di("PELAKUSERAGAM_Root", (-.35, 2.08, 0), -90); kam((1.0, .35, 1.25), (-.85, 2.15, 1.0), 26)
def bayangan():
    K.bersih(); c = C.new_col("X"); B("L", (0, 0, -.02), (6, 6, .04), W(.20, .18, .16), c); B("D", (0, 1.6, 1.5), (6, .06, 3.4), SF("DindingLes", (.50, .46, .38), "plaster", .92), c); aset("CHR_Pelaku"); aset("PROP_bayangan_dua"); di("PELAKU_Root", (-.55, .1, 0), 180); [setattr(o, "visible_shadow", False) for o in D.collections["CHR_Pelaku"].objects]; di("PROP_bayangan_dua", (.35, 1.565, 0)); C.light("A", "SPOT", (.5, -3, 1.3), (0, 1.6, 1.1), 500, (1, .78, .5), c, spot=52); kam((.9, -2.6, 1.35), (.0, 1.2, .95), 32)
def kaget():
    K.bersih(); c = C.new_col("X"); B("D", (0, 1.2, 1.5), (6, .06, 3.4), SF("DindingLes", (.40, .42, .44), "plaster", .92), c); aset("CHR_Sopir"); di("SOPIR_Root", (0, 0, 0)); BC.apply_pose("SOPIR", "bawa"); BC.set_expression("SOPIR", "kaget"); BC.set_fx("SOPIR", "basah", True); t = D.objects["SOPIR_Topi_Pivot"]; t.rotation_euler = (R(9), R(14), 0); C.light("A", "AREA", (-1.2, -1.6, 2), (0, 0, 1.1), 60, (1, .86, .7), c, .8); C.light("B", "AREA", (1.4, -.4, 1.2), (0, 0, 1), 26, (1, .16, .10), c, .6); kam((.35, -1.75, 1.05), (0, 0, 1.05), 34)
def jembatan(): ambil(OUT / "SET_jembatan_malam.blend"); aset("VEH_taksi"); di("VEH_taksi", (-3, -1.6, .025), 90); preset("rem"); kam((7.5, -13.5, 9.5), (-3.2, 7.5, 1.5), 28)
def liburan():
    K.bersih(); C.world((.42, .62, .82)); c = C.new_col("X"); B("L", (0, 0, -.02), (6, 6, .04), W(.62, .54, .40), c); aset("PROP_koper"); aset("PROP_topi_pantai"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; di("PROP_koper", (0, 0, 0)); h = di("PROP_topi_pantai", (0, 0, .66)); q = D.objects["KacamataPantai_Pivot"]; q.location = (-.02, -.165, .055); C.light("M", "SUN", (2, -3, 4), (0, 0, 0), 3.4, (1, .93, .80), c); kam((.75, -2.0, 1.15), (0, 0, .45), 50)
def ibu():
    ambil(OUT / "SET_ruang_makan.blend"); aset("CHR_Ibu"); aset("PROP_hp_ibu"); di("IBU_Root", (-.15, 2.40, 0)); BC.apply_pose("IBU", "sit"); [setattr(D.objects[f"IBU_{k}"], "rotation_euler", v) for k, v in dict(Head=(R(14), 0, 0), Shoulder_L=(R(-48), 0, R(-14)), Elbow_L=(R(-62), 0, R(-18)), Shoulder_R=(R(-46), 0, R(16)), Elbow_R=(R(-70), 0, R(22))).items()]; bpy.context.view_layer.update(); h = D.objects["PROP_hp_ibu"]; h.location = D.objects["ANCHOR_IBU_TanganL"].matrix_world.translation + Vector((-.02, -.02, -.03)); h.rotation_euler = (R(-28), 0, R(180)); h.scale = (1.3,) * 3; fx("buku_pr", False); fx("mata", False); D.objects["Kulkas_Pintu_Pivot"].rotation_euler.z = 0; preset("hangat"); kam((.62, .55, 1.38), (-.16, 2.3, 1.05), 40)
def dapur(): ambil(OUT / "SET_ruang_makan.blend"); preset("dapur"); kam((-1.15, .10, 1.30), (.62, 2.6, .92), 30)


sc0 = sys.argv[sys.argv.index("--") + 1:]
for n in sc0:
    bpy.ops.wm.read_homefile(use_factory_startup=True, use_empty=True); BC.C._MAT_CACHE.clear(); s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; s.render.resolution_x, s.render.resolution_y = (1125, 327) if n == "rekam_spion" else (360, 640); globals()[n](); s = bpy.context.scene
    s.render.filepath = str(AKAR / f"video/murid-les-palsu/qa/tmp/aset/gabung__{n}.png"); bpy.ops.render.render(write_still=True); print("@@ uji", n, flush=True)
    if n == "rekam_spion":
        im = D.images.load(s.render.filepath); w, h = im.size; import numpy as np; a = np.array(im.pixels[:]).reshape(h, w, 4)[:, ::-1]; im.pixels[:] = a.ravel(); im.filepath_raw = str(OUT / "tex/ui/spion.png"); im.file_format = "PNG"; im.save()
