"""API Jule nisan untuk penyusun scene (di dalam Blender):
    import nisan_api as N
    N.load("chr_jule/CHR_Jule_Nisan.blend", "CHR_jule")     # atau aset lain: N.load("props/PROP_Nisan.blend", "PROP_KTP")
    N.pose("JULE", "kaku", f=1); N.expr("JULE", "kaget", f=1)
    N.set("JULE_Root", "marmer", 1, f=120)                  # semua kontrol 0..1 di <ASET>_Root
P = JULE | DOKTER | PETUGAS."""
import math
import sys
from pathlib import Path
import bpy

A = Path(__file__).resolve().parent.parent / "assets"
sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
sys.path.insert(1, r"D:\Anim\video\jule-ngecas-pusar\scripts")
R = math.radians
POSES = {
    "kaku": {"Shoulder_L": (0, 0, R(3)), "Shoulder_R": (0, 0, R(-3))},                     # rebah lurus: JULE_Root rotasi (-90,0,90) = telentang, kepala ke -X
    "gigit_nisan": {"Head": (R(8), 0, 0), "Spine": (R(5), 0, 0), "Shoulder_R": (R(-62), 0, R(20)), "Elbow_R": (R(-98), 0, R(8)),
                    "Shoulder_L": (R(-62), 0, R(-20)), "Elbow_L": (R(-98), 0, R(-8))},
    "pidato": {"Head": (R(-6), 0, 0), "Shoulder_R": (R(-120), 0, R(-18)), "Elbow_R": (R(-45), 0, 0), "Shoulder_L": (R(-35), 0, R(8)), "Elbow_L": (R(-60), 0, 0)},
    "melayang": {"Spine": (R(5), 0, 0), "Head": (R(-6), 0, R(6)), "Shoulder_L": (R(-20), 0, R(48)), "Elbow_L": (R(-30), 0, 0),
                 "Shoulder_R": (R(-20), 0, R(-48)), "Elbow_R": (R(-30), 0, 0)},
    "tolak": {"Head": (0, 0, R(14)), "Shoulder_R": (R(-78), 0, R(-6)), "Elbow_R": (R(-62), 0, 0), "Shoulder_L": (R(-78), 0, R(6)), "Elbow_L": (R(-62), 0, 0)},
}


def _bc():
    import build_characters as BC
    import jule_api
    for k, v in {**jule_api.POSES_JULE, **POSES}.items():
        BC.POSES.setdefault(k, v)
    return BC


def load(rel, *cols):
    with bpy.data.libraries.load(str(A / rel), link=False) as (src, dst):
        dst.collections = [c for c in cols if c in src.collections]
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    return dst.collections


def pose(P, name, f=None):
    _bc().apply_pose(P, name, f)


def expr(P, name, f=None):
    _bc().set_expression(P, name, f)


def set(root, key, value, f=None):  # noqa: A001
    o = bpy.data.objects[root]
    o[key] = float(value)
    if f is not None:
        o.keyframe_insert(f'["{key}"]', frame=f)
    o.update_tag()
