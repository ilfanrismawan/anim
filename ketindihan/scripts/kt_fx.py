"""Shot helpers for FX_dream.blend (append-only; source assets untouched)."""
import math
import bpy
from mathutils import Vector
import kt_pose as P


def append_fx():
    coll = P.append_collection("FX_dream.blend", "FX_dream")
    with bpy.data.libraries.load(str(P.ASSETS / "FX_dream.blend"), link=False) as (src, dst):
        dst.materials = [m for m in src.materials if m == "MAT_DreamGhost" and m not in bpy.data.materials]
    return coll


def _face_toward(obj, target):
    """Rotate obj about Z so its local -Y (front) points at target (XY plane)."""
    d = Vector(target) - obj.matrix_world.translation
    obj.rotation_euler.z = math.atan2(d.x, -d.y)


def place_shadow_figure(anchor="ANCHOR_DarkCorner", look_at="ANCHOR_SleepHead", form=1.0, density=0.95, rim=0.4):
    bpy.context.view_layer.update()
    fig = bpy.data.objects["FX_ShadowFigure"]
    a = bpy.data.objects[anchor].matrix_world.translation
    fig.location = (a.x, a.y, 0.0)
    bpy.context.view_layer.update()
    _face_toward(fig, bpy.data.objects[look_at].matrix_world.translation)
    fig["fx_form"], fig["fx_density"], fig["fx_rim"] = form, density, rim
    return fig


def place_chest_weight(form=1.0, density=0.9):
    bpy.context.view_layer.update()
    cw = bpy.data.objects["FX_ChestWeight"]
    c = bpy.data.objects["ANCHOR_Chest"].matrix_world.translation
    cw.location = c + Vector((0, -0.16, 0.07))
    cw["fx_form"], cw["fx_density"] = form, density
    return cw


def set_stream(start, end, **inputs):
    """start/end: world positions. inputs: Count, Speed, Grow, Arc, Spread, Size (GN modifier inputs)."""
    bpy.data.objects["FX_Stream_Start"].location = Vector(start)
    bpy.data.objects["FX_Stream_End"].location = Vector(end)
    so = bpy.data.objects["FX_DreamStream"]
    ident = eval(so["gn_inputs"])
    mod = so.modifiers["GN_DreamStream"]
    for k, v in inputs.items():
        getattr(mod.properties.inputs, ident[k]).value = v
    return so


def make_dream_projection(density=0.6):
    """Append a second CHR_kid and turn every visible part into the glowing dream ghost.
    Returns (root, rig) of the copy (names get a '.001' style suffix)."""
    before = set(bpy.data.objects)
    P.append_collection("CHR_kid.blend", "CHR_kid")
    new = [o for o in bpy.data.objects if o not in before]
    ghost = bpy.data.materials["MAT_DreamGhost"]
    root = next(o for o in new if o.name.startswith("KID_Root"))
    rig = next(o for o in new if o.name.startswith("KID_Rig"))
    for o in new:
        if o.type == "MESH":
            o.data = o.data.copy()
            o.data.materials.clear(); o.data.materials.append(ghost)
            o["fx_density"] = density
            o.visible_shadow = False
    root.users_collection[0].name = "CHR_kid_dream"
    return root, rig


def pose_running(rig_name, facing=(0, -1, 0), phase=0.0):
    """Simple stylised run pose in WORLD directions; facing = run direction (horizontal).
    phase 0..1 swaps the stride (animate by keying two phases)."""
    f = Vector(facing).normalized(); up = Vector((0, 0, 1)); side = f.cross(up).normalized()   # side = character's right
    sw = math.cos(phase * 2 * math.pi)
    A = P.aim_bone
    A("spine", (f * 0.25 + up).normalized(), rig_name)
    A("neck", (f * 0.15 + up), rig_name); A("head", (f * 0.1 + up), rig_name)
    for s, sign in (("L", -1), ("R", 1)):          # L is on the character's left = -side
        k = sw * (1 if s == "L" else -1)
        A(f"thigh.{s}", (-up * 0.8 + f * 1.1 * k + side * 0.08 * sign), rig_name)
        A(f"shin.{s}", (-up - f * (1.3 if k < 0 else 0.1)), rig_name)
        A(f"foot.{s}", (f - up * 0.3), rig_name)
        A(f"upperarm.{s}", (-up - f * 1.0 * k + side * 0.25 * sign), rig_name)
        A(f"forearm.{s}", (f + up * 0.4 - f * 0.3 * k), rig_name)
        A(f"hand.{s}", (f + up * 0.2), rig_name)
