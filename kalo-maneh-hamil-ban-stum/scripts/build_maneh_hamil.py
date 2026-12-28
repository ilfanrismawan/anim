"""Maneh (tokoh mie ayam episode 1) versi hamil ban stum -> assets/maneh_hamil/CHR_MieAyam_Hamil.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_maneh_hamil.py
Membuka ../ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend (sumber tidak diubah), menambah
custom property MIE_Root["hamil"] (1 = perut ban stum, 0 = kempes setelah ban stum gugur), lalu menyimpan salinan.
Shape key 'hamil' membentuk perut silinder melintang (sumbu X) seperti PROP_BanStum dilihat dari samping."""
import math
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend"
OUT = HERE.parent / "assets/maneh_hamil"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
ROOT = bpy.data.objects["MIE_Root"]
ROOT["hamil"] = 1.
ROOT.id_properties_ui("hamil").update(min=0., max=1., soft_min=0., soft_max=1., default=1., description="perut ban stum (0 = kempes)")


def sm(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


ZC, RZ, D = .690, .175, .235               # pusat, tinggi perut, tonjolan ke depan (revisi 19 Des: perut hamil besar & bulat)


def bulge(c):
    q = (c.z - ZC) / RZ
    fz = math.sqrt(max(0, 1 - q * q)) ** .8                                 # penampang bulat (silinder dari samping)
    fx = 1 - sm(.05, .23, abs(c.x))                                         # bulat ke samping (bukan silinder datar)
    fy = sm(-.01, .07, -c.y)                                                # hanya sisi depan
    side = .25 * fz * sm(.05, .15, abs(c.x)) * (1 - sm(.15, .22, abs(c.x)))  # sedikit melebar ke samping
    return c.__class__((c.x + (side * .05 if c.x > 0 else -side * .05), c.y - D * fz * fx * fy, c.z + .02 * fz * fx * fy))


for n in ("MIE_Hoodie", "MIE_Hoodie_Kantong", "MIE_TaliHoodie_L", "MIE_TaliHoodie_R", "MIE_Hoodie_RibBawah"):
    o = bpy.data.objects[n]
    if not o.data.shape_keys:
        o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="hamil", from_mix=False)
    for v, d in zip(o.data.vertices, sk.data):
        d.co = bulge(v.co)
    fc = sk.driver_add("value")
    dr = fc.driver
    dr.type = "AVERAGE"
    var = dr.variables.new()
    var.targets[0].id = ROOT
    var.targets[0].data_path = '["hamil"]'

# ---------------------------------------------------------------- pose baru untuk storyboard v2
import sys
sys.path.insert(0, str(HERE))
import char_lib as LB
from mathutils import Matrix, Vector as V
LB.RIG = RIG = bpy.data.objects["MIE_Rig"]
keep = RIG.animation_data.action if RIG.animation_data else None


def drop(dz, dy=0.):
    """Geser seluruh badan (tulang pelvis) di ruang armature."""
    LB.upd()
    pb = RIG.pose.bones["pelvis"]
    pb.matrix = Matrix.Translation(V((0, dy, dz))) @ pb.matrix
    LB.upd()


# POSE_Lari: langkah lari mengejar (kaki kiri di depan, tangan berayun berlawanan), badan condong ke depan
LB.clear()
drop(-.03)
LB.rot("spine", x=12)
LB.rot("chest", x=6)
LB.rot("head", x=-10)
LB.aim("thigh.L", (0, -.75, -.65))
LB.aim("shin.L", (0, .10, -1))
LB.aim("foot.L", (0, -1, -.15))
LB.aim("thigh.R", (0, .45, -.90))
LB.aim("shin.R", (0, .95, -.30))
LB.aim("foot.R", (0, .55, -.85))
LB.aim("upperarm.R", (-.25, -.70, -.55))
LB.aim("forearm.R", (.05, -.55, .80))
LB.aim("upperarm.L", (.30, .65, -.70))
LB.aim("forearm.L", (.10, -.10, -1))
LB.curl("L", 55, 70)
LB.curl("R", 55, 70)
LB.store("POSE_Lari")

# POSE_Peluk: berlutut, memeluk ban stum di depan dada (ban stum dipasang di scene, ±(0, -.17, .44))
LB.clear()
drop(-.255)
LB.rot("spine", x=14)
LB.rot("chest", x=8)
LB.rot("head", x=2, z=8)
for s, k in (("L", 1), ("R", -1)):
    LB.aim("thigh." + s, (k * .10, -.18, -1))
    LB.aim("shin." + s, (0, 1, -.06))
    LB.aim("foot." + s, (0, .35, -1))
    LB.aim("upperarm." + s, (k * .25, -.80, -.55))
    LB.aim("forearm." + s, (-k * .95, -.30, .05))
    LB.curl(s, 30, 35, 1)
LB.store("POSE_Peluk")

# POSE_DudukSantai: duduk di tanah bersandar (ke tank), kaki selonjor, tangan kanan memegang kaleng oli di mulut
# (kaleng dipasang di scene pada tulang hand.R; tangan kiri bertumpu di tanah)
LB.clear()
drop(-.40, .05)
LB.rot("spine", x=-14)
LB.rot("chest", x=-6)
LB.rot("head", x=-6, z=-10)
for s, k in (("L", 1), ("R", -1)):
    LB.aim("thigh." + s, (k * .18, -1, .06))
    LB.aim("shin." + s, (k * .10, -1, -.12))
    LB.aim("foot." + s, (k * .25, -.35, 1))
LB.aim("thigh.L", (.30, -1, .22))
LB.aim("shin.L", (.05, -.35, -1))
LB.aim("upperarm.R", (-.30, -.55, -.75))
LB.aim("forearm.R", (.45, -.45, .78))
LB.aim("hand.R", (.35, -.2, .9), (0, 1, 0))
LB.curl("R", 70, 80)
LB.aim("upperarm.L", (.45, .35, -.80))
LB.aim("forearm.L", (.20, .30, -.93))
LB.curl("L", 10, 15)
LB.store("POSE_DudukSantai")

if keep:
    RIG.animation_data.action = keep                                   # pose default file tetap seperti semula
ROOT["style"] = "clay/stylized; karakter fiksi; varian hamil ban stum dari tokoh mie ayam ep.1"
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "CHR_MieAyam_Hamil.blend"), compress=True, copy=False)
print("BUILT maneh hamil")
