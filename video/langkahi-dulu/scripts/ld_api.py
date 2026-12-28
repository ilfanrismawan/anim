"""API shot langkahi-dulu: gt_api (gali-terus) dengan folder aset proyek ini + pose tambahan."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, r"D:\Anim\video\gali-terus\scripts"); sys.path.insert(0, r"D:\Anim\.agents\skills\educational-3d-director\scripts")
import gt_api
from gt_api import *  # noqa
A = gt_api.A = Path(r"D:\Anim\video\langkahi-dulu\assets"); GT = Path(r"D:\Anim\video\gali-terus\assets")
GANG = Path(r"D:\Anim\Assets\merinding\assets\gang_malam_set.blend")
def tokoh(*n): muat("CHR_langkahidulu.blend", *["CHR_ld_"+x for x in n])
def tokoh_gt(*n): muat(GT/"CHR_galiterus.blend", *["CHR_gt_"+x for x in n])        # istri, kakek, psikopat
def gang():
    """Gang malam yang sudah ada di repo + lampu tokoh, karena set aslinya terlalu gelap untuk layar HP."""
    muat(GANG)
    for n, l, t, e, c, u in (("Kunci", (1.0, -1.2, 2.9), (0, .9, 1.0), 95, (1, .78, .50), .7), ("Rim", (-1.1, 3.4, 2.8), (0, .8, 1.1), 130, (.45, .62, 1), .9), ("Isi", (-1.2, -2.8, 1.6), (0, .8, 1.0), 32, (.55, .68, 1), 1.6)):
        d = bpy.data.lights.new("GNG_"+n, "AREA"); d.energy, d.color, d.size = e, c, u; o = bpy.data.objects.new("GNG_"+n, d); bpy.context.scene.collection.objects.link(o); o.location = l; o.rotation_euler = (mathutils.Vector(t)-mathutils.Vector(l)).to_track_quat("-Z", "Y").to_euler()
def fx(P, nama, on=True):
    for o in bpy.data.objects:
        if o.get("chr") == P and o.get("fx") == nama: o.hide_render = o.hide_viewport = not on
def tempel(prop_root, P, tangan="R", loc=(0, -.05, -.24), rot=(0, 0, 0), s=1.):
    """Pasang properti ke tangan tokoh."""
    o = O(prop_root); o.parent = O(f"{P}_Elbow_{tangan}"); o.matrix_parent_inverse.identity(); o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.scale = (s,)*3; return o
POSES.update({
 "hadang": {"Shoulder_L": (0, -82, 0), "Shoulder_R": (0, 82, 0), "Elbow_L": (0, -8, 0), "Elbow_R": (0, 8, 0), "Head": (-4, 0, 0)},
 "tunjuk_bawah": {"Spine": (8, 0, 0), "Shoulder_R": (-42, 0, -6), "Elbow_R": (-6, 0, 0), "Shoulder_L": (0, 0, 30), "Elbow_L": (-60, 0, -60)},
 "tunjuk_depan": {"Shoulder_R": (-86, 0, -4), "Elbow_R": (-4, 0, 0)},
 "melangkah": {"Spine": (4, 0, 0), "Leg_L": (-66, 0, 0), "Knee_L": (52, 0, 0), "Leg_R": (12, 0, 0), "Shoulder_L": (24, 0, 8), "Shoulder_R": (-26, 0, -8), "Elbow_R": (-60, 0, 0)},
 "melambai": {"Shoulder_R": (0, 128, 0), "Elbow_R": (0, 38, 0), "Head": (0, 6, 0)},
 "naik_motor": {"Pelvis_z": .80, "Spine": (8, 0, 0), "Leg_L": (-72, 0, 16), "Knee_L": (78, 0, 0), "Leg_R": (-72, 0, -16), "Knee_R": (78, 0, 0), "Shoulder_L": (-56, 0, 14), "Elbow_L": (-24, 0, 0), "Shoulder_R": (-56, 0, -14), "Elbow_R": (-24, 0, 0)},
 "berbaring": {"Shoulder_L": (-6, 0, 6), "Shoulder_R": (-6, 0, -6)},
 "duduk_selonjor": {"Pelvis_z": .16, "Leg_L": (-88, 0, 3), "Leg_R": (-88, 0, -3), "Knee_L": (4, 0, 0), "Knee_R": (4, 0, 0), "Spine": (4, 0, 0)},
 "ayun_sekop": {"Spine": (-8, 0, 0), "Shoulder_L": (-128, 0, 24), "Elbow_L": (-42, 0, 0), "Shoulder_R": (-128, 0, -24), "Elbow_R": (-42, 0, 0), "Head": (12, 0, 0)},
 "dorong": {"Spine": (16, 0, 0), "Shoulder_L": (-94, 0, 8), "Elbow_L": (-4, 0, 0), "Shoulder_R": (-94, 0, -8), "Elbow_R": (-4, 0, 0), "Leg_L": (-22, 0, 0), "Leg_R": (22, 0, 0), "Knee_R": (12, 0, 0)},
 "terdorong": {"Spine": (-14, 0, 0), "Head": (-10, 0, 0), "Shoulder_L": (-60, 0, 60), "Elbow_L": (-20, 0, 0), "Shoulder_R": (-60, 0, -60), "Elbow_R": (-20, 0, 0), "Leg_L": (-34, 0, 0), "Knee_L": (30, 0, 0)},
 "lari": {"Spine": (16, 0, 0), "Head": (-8, 0, 0), "Shoulder_L": (-62, 0, 0), "Elbow_L": (-80, 0, 0), "Shoulder_R": (46, 0, 0), "Elbow_R": (-80, 0, 0), "Leg_R": (-62, 0, 0), "Knee_R": (70, 0, 0), "Leg_L": (34, 0, 0), "Knee_L": (50, 0, 0)},
 "peluk": {"Shoulder_L": (-78, 0, -26), "Elbow_L": (-48, 0, -30), "Shoulder_R": (-78, 0, 26), "Elbow_R": (-48, 0, 30), "Head": (4, 0, 14)},
})
