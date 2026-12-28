"""API Jule untuk scene builder (jalan di dalam Blender).
    import jule_api as J
    J.load_jule()                      # append CHR_jule dari assets/chr_jule/CHR_Jule_Pusar.blend
    J.pose("colok_pusar", f=120)       # pose (POSES_JULE atau pose foto-bertiga), opsional keyframe
    J.expr("kaget", f=120)             # neutral | kaget | ketawa | marah | jule_pout | cemberut
    J.attach_kabel()                   # append PROP_KabelPusar, tempel ke JULE_Pusar
    J.root()["glow"] = 1; J.root()["sein_L"] = 1
"""
import math
import sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
A = HERE.parent / "assets"
sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
R = math.radians

POSES_JULE = {
    "duduk_bersila": {"Pelvis_z": 0.30, "Spine": (R(6), 0, 0), "Leg_L": (R(-88), 0, R(38)), "Knee_L": (R(125), 0, R(-10)),
                      "Leg_R": (R(-88), 0, R(-38)), "Knee_R": (R(125), 0, R(10)),
                      "Shoulder_L": (R(-25), 0, R(10)), "Elbow_L": (R(-40), 0, 0), "Shoulder_R": (R(-25), 0, R(-10)), "Elbow_R": (R(-40), 0, 0)},
    "colok_pusar": {"Head": (R(22), 0, 0), "Spine": (R(8), 0, 0), "Shoulder_R": (R(-35), 0, R(-6)), "Elbow_R": (R(-85), 0, R(35)),
                    "Shoulder_L": (R(-30), 0, R(6)), "Elbow_L": (R(-80), 0, R(-35))},
    "panik": {"Spine": (R(-8), 0, 0), "Head": (R(-10), 0, 0), "Shoulder_L": (R(-10), 0, R(70)), "Elbow_L": (R(-80), 0, R(30)),
              "Shoulder_R": (R(-10), 0, R(-70)), "Elbow_R": (R(-80), 0, R(-30)), "Leg_L": (0, 0, R(6)), "Leg_R": (0, 0, R(-6))},
    "live": {"Head": (R(6), 0, R(-4)), "Shoulder_R": (R(-75), 0, R(-25)), "Elbow_R": (R(-80), 0, R(45)),
             "Shoulder_L": (R(-15), 0, R(5)), "Elbow_L": (R(-30), 0, 0)},
    "terkapar": {"Shoulder_L": (0, 0, R(75)), "Shoulder_R": (0, 0, R(-75)), "Elbow_L": (R(-20), 0, 0), "Elbow_R": (R(-20), 0, 0),
                 "Leg_L": (0, 0, R(12)), "Leg_R": (0, 0, R(-12)), "Head": (0, 0, R(18))},
}


def _bc():
    import build_characters as BC
    for k, v in POSES_JULE.items():
        BC.POSES.setdefault(k, v)
    return BC


def root():
    return bpy.data.objects["JULE_Root"]


def load_jule(scene=None):
    if "JULE_Root" not in bpy.data.objects:
        with bpy.data.libraries.load(str(A / "chr_jule/CHR_Jule_Pusar.blend"), link=False) as (src, dst):
            dst.collections = ["CHR_jule"]
        (scene or bpy.context.scene).collection.children.link(bpy.data.collections["CHR_jule"])
    return root()


def pose(name, f=None):
    _bc().apply_pose("JULE", name, f)


def expr(name, f=None):
    _bc().set_expression("JULE", name, f)


def append_props(names, scene=None):
    with bpy.data.libraries.load(str(A / "props_jule/PROP_Jule.blend"), link=False) as (src, dst):
        dst.collections = [n for n in names if n in src.collections]
        dst.objects = ["PROPS_Root"] if "PROPS_Root" not in bpy.data.objects else []
    sc = scene or bpy.context.scene
    if "PROPS_Root" in bpy.data.objects and not bpy.data.objects["PROPS_Root"].users_collection:
        sc.collection.objects.link(bpy.data.objects["PROPS_Root"])
    for n in names:
        if n in bpy.data.collections and n not in sc.collection.children:
            sc.collection.children.link(bpy.data.collections[n])
    return bpy.data.objects["PROPS_Root"]


def attach_kabel(scene=None):
    """PROP_KabelPusar menempel di pusar Jule (ikut gerak pelvis)."""
    append_props(["PROP_KabelPusar"], scene)
    pv = bpy.data.objects["KabelPusar_Pivot"]
    pz = bpy.data.objects["JULE_Pusar"]
    pv.parent = pz
    pv.matrix_parent_inverse.identity()
    pv.location = (0, -0.012, 0)     # sedikit di depan permukaan hoodie
    pv.scale = (2.2, 2.2, 2.2)        # skala chibi: kepala besar, colokan harus terbaca
    return pv
