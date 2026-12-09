"""Phase 6 observable-response helpers for shot scenes (non-destructive: only touches the shot file).
  place_cooker(offset)        move every cooker-space asset root by `offset` (e.g. onto KIT ANCHOR_CookerSpot)
  add_lamp_lights()           tiny point lights so the cook/warm lamps actually light the panel (follow lamp props)
  vent_steam_follows_lid()    the vent steam emitter rides on the lid hinge (lid-open shots)
  add_hand(ctrl, ...)         reuse Assets/02_human_hand.blend (appended copy), scale to ~19 cm, curl fingers,
                              index pad on the lever; HAND_Mount["approach"/"press"] animate it and drive ctrl["press"]
Lever geometry: ANCHOR_LeverPress sits on the lever top when lever_down = 0 (up); pressing lowers it ~13 mm."""
import math
import pathlib
import bpy
from mathutils import Vector, Matrix

HAND_FILE = pathlib.Path(r"D:\Anim\Assets\02_human_hand.blend")
HAND_SCALE = 0.045            # ~19 cm hand from the 4.3-unit source rig
PRESS_DROP = 0.013            # lever tip travel when pressed (25 deg about the pivot)
ROOT_BASE = {"RC_Root": (0, 0, 0), "POT_Root": (0, 0, 0.063), "HEAT_Root": (0, 0, 0.050), "SENS_Root": (0, 0, 0),
             "FOOD_Root": (0, 0, 0), "STEAM_Root": (0, 0, 0), "TRACE_Root": (0, 0, 0)}


def _obj(name):
    return bpy.data.objects.get(name)


def _drv(target, path, index, variables, expr):
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver; d.type = "SCRIPTED"
    for n, (idb, key) in variables.items():
        v = d.variables.new(); v.name = n; v.type = "SINGLE_PROP"
        v.targets[0].id = idb; v.targets[0].data_path = f'["{key}"]'
    d.expression = expr
    return fc


def place_cooker(offset):
    offset = Vector(offset)
    moved = []
    for name, base in ROOT_BASE.items():
        o = _obj(name)
        if o:
            o.location = Vector(base) + offset; moved.append(name)
    return moved


def add_lamp_lights(coll=None, energy=0.06):
    coll = coll or bpy.context.scene.collection
    r = _obj("RC_Root"); made = []
    for key, anchor, col in (("lamp_cook", "ANCHOR_LampCook", (1.0, 0.12, 0.04)), ("lamp_warm", "ANCHOR_LampWarm", (1.0, 0.6, 0.1))):
        a = _obj(anchor)
        if not (r and a):
            continue
        ld = bpy.data.lights.new(f"LGT_{key}", "POINT"); ld.color = col; ld.shadow_soft_size = 0.003
        try:
            ld.use_shadow = False
        except AttributeError:
            pass
        lo = bpy.data.objects.new(f"LGT_{key}", ld); coll.objects.link(lo)
        lo.parent = a; lo.location = (0, -0.004, 0)
        _drv(ld, "energy", None, {"v": (r, key)}, f"v*{energy}")
        made.append(lo.name)
    return made


def vent_steam_follows_lid():
    em, hinge = _obj("STEAM_Vent_Emitter"), _obj("RC_LidHinge")
    if not (em and hinge):
        return False
    bpy.context.view_layer.update()
    mw = em.matrix_world.copy(); em.parent = hinge; em.matrix_world = mw
    return True


def lid_open_steam(on=True):
    """Steam rising from the rice surface (inner emitter) for lid-open shots."""
    st = _obj("STEAM_Root")
    if st:
        st["inner"] = 1.0 if on else 0.0
    return bool(st)


def _polish_hand_materials():
    """Warm natural skin tone under AgX without plastic glare or dark muddiness."""
    skin = bpy.data.materials.get("HAND_Skin_WarmNeutral")
    if skin and skin.use_nodes:
        nt = skin.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.54
            bsdf.inputs["Specular IOR Level"].default_value = 0.36
            bsdf.inputs["Subsurface Weight"].default_value = 0.08
            bsdf.inputs["Subsurface Scale"].default_value = 0.03
        cr = nt.nodes.get("Color Ramp")
        if cr:
            elems = cr.color_ramp.elements
            if len(elems) >= 2:
                elems[0].color = (0.42, 0.23, 0.15, 1.0)
                elems[-1].color = (0.55, 0.33, 0.23, 1.0)


def add_hand(ctrl, coll=None, wrist_lift_deg=16.0, wrist_yaw_deg=24.0, approach_dist=0.10):
    """Append the hand, pose it, park it so the index pad meets ANCHOR_LeverPress at approach=1, press=0.
    Returns the HAND_Mount empty (animate its 'approach' and 'press')."""
    sc = bpy.context.scene
    coll = coll or sc.collection
    with bpy.data.libraries.load(str(HAND_FILE), link=False) as (src, dst):
        dst.collections = ["HAND_Asset"]
    hc = dst.collections[0]; coll.children.link(hc)
    _polish_hand_materials()
    rig, tp = _obj("HAND_Rig"), _obj("FINGER_TouchPoint")
    pb = rig.pose.bones
    # Natural relaxed cascade: index arches onto lever, other fingers tuck cleanly toward palm
    finger_curls = {
        "MIDDLE": ({"Base": -56, "Middle": -74, "Tip": -44}, -2.0),
        "RING":   ({"Base": -66, "Middle": -82, "Tip": -48}, -4.0),
        "LITTLE": ({"Base": -74, "Middle": -88, "Tip": -52}, -6.0),
    }
    for f, (curl, splay_z) in finger_curls.items():
        for seg, ang in curl.items():
            b = pb[f"{f}_{seg}"]; b.rotation_mode = "XYZ"
            b.rotation_euler = (math.radians(ang), 0, math.radians(splay_z if seg == "Base" else 0.0))
    for seg, ang in {"Base": -14, "Middle": -24, "Tip": -12}.items():          # flatter pad contact on lever
        b = pb[f"INDEX_{seg}"]; b.rotation_mode = "XYZ"; b.rotation_euler = (math.radians(ang), 0, 0)
    for seg, ang in {"Base": -16, "Middle": -22, "Tip": -14}.items():          # thumb relaxed without mesh twist
        b = pb[f"THUMB_{seg}"]; b.rotation_mode = "XYZ"; b.rotation_euler = (math.radians(ang), 0, 0)
    rig.scale = (HAND_SCALE,) * 3
    rig.rotation_euler = (math.radians(-wrist_lift_deg), 0, math.radians(wrist_yaw_deg))
    rig.location = (0, 0, 0)
    bpy.context.view_layer.update()
    target = _obj("ANCHOR_LeverPress").matrix_world.translation.copy()
    pad = tp.matrix_world.translation.copy()
    mount = bpy.data.objects.new("HAND_Mount", None); coll.objects.link(mount)
    mount.empty_display_size = 0.03
    mount["approach"] = 1.0; mount["press"] = 0.0
    for k, desc in (("approach", "0 = hand away (in front, raised), 1 = pad touching the lever"),
                    ("press", "0 = resting on the lever, 1 = lever pushed fully down (drives CTRL press)")):
        mount.id_properties_ui(k).update(min=0.0, max=1.0, description=desc)
    base = target - pad
    _drv(mount, "location", 0, {}, f"{base.x:.6f}")
    _drv(mount, "location", 1, {"a": (mount, "approach")}, f"{base.y:.6f} - (1-a)*{approach_dist}")
    _drv(mount, "location", 2, {"a": (mount, "approach"), "p": (mount, "press")},
         f"{base.z:.6f} + (1-a)*{approach_dist * 0.5} - p*{PRESS_DROP}")
    rig.parent = mount
    rig.location = (0, 0, 0)
    for o in hc.all_objects:   # hide the source's preview helpers if any slipped in
        if o.type in ("CAMERA", "LIGHT"):
            o.hide_render = True
    mount["show"] = 1
    mount.id_properties_ui("show").update(min=0, max=1, description="1 = hand rendered (only SHOT_19-style shots)")
    for o in hc.all_objects:
        if o.type == "MESH":
            _drv(o, "hide_render", None, {"s": (mount, "show")}, "s < 0.5")
    if ctrl is not None:
        _drv(ctrl, '["press"]', None, {"p": (mount, "press")}, "p")
    mount["source_asset"] = str(HAND_FILE); mount["note"] = "Appended copy of the reusable hand; source file untouched."
    return mount
