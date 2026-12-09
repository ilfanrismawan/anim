"""CHR_ant_actions: reusable Actions for RIG_ant (CHR_ant appended, source untouched). In-place (no root travel);
shot assembly moves the rig along PATH_ant_trail / the sapling stem. 30 fps.
  ACT_walk_cycle      24 f, cyclic tripod gait (healthy ants on the trail)          S14, S16 (start)
  ACT_walk_erratic    96 f, 'drunkard's walk': irregular steps, head/body wobble   S01, S04  (claim c02)
  ACT_convulse_fall   40 f, spasm then topple onto the back and right itself        S04       (c02)
  ACT_climb_cycle     24 f, shorter/higher steps for climbing a stem (rig rotated)  S05       (c02)
  ACT_bite_lock       60 f, head dips, mandibles open wide then snap shut and stay  S07, S08  (c03, c05)
  ACT_dead_hang        1 f, rest pose after death: legs splayed/curled, jaw locked  S13       (c05)
Run: blender -b -P scripts/build_ant_actions.py
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from sz_common import reset, save
from sz_pose import LEGS, SIDES, reset_pose, gait, set_leg, set_rot, set_loc, key_all, noise1

PROJ = pathlib.Path(__file__).resolve().parents[1]
sc = reset()
with bpy.data.libraries.load(str(PROJ / "assets" / "CHR_ant.blend"), link=False) as (src, dst):
    dst.collections = ["CHR_ant"]
sc.collection.children.link(dst.collections[0])
rig = bpy.data.objects["RIG_ant"]
rig.animation_data_create()
PROPS = ("mandible_open", "antenna_lift", "gaster_tilt", "infection")


def new_action(name, cyclic=False):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data.action = act
    reset_pose(rig)
    return act


def finish(act, f0, f1, cyclic=False):
    act.frame_range = (f0, f1)
    act.use_frame_range = True
    act.use_cyclic = cyclic
    rig.animation_data.action = None


# ---- walk cycle ----
a = new_action("ACT_walk_cycle")
for f in range(1, 25, 2):
    gait(rig, (f - 1) / 24)
    rig["antenna_lift"] = 0.15 * math.sin(2 * math.pi * (f - 1) / 12); rig["mandible_open"] = 0.35
    key_all(rig, f, ("antenna_lift", "mandible_open"))
gait(rig, 0.0); rig["antenna_lift"] = 0.0; key_all(rig, 25, ("antenna_lift",))
finish(a, 1, 24, cyclic=True)

# ---- erratic walk (c02: random rather than directional walking) ----
a = new_action("ACT_walk_erratic")
phase = 0.0
for f in range(1, 97):
    speed = 1 / 24 * (0.55 + 0.45 * (1 + noise1(f * 0.07, 1.0)))  # stalls and lurches
    phase += speed
    jit = {(lg, sd): (0.5 * noise1(f * 0.05, i * 1.3), 0.12 * noise1(f * 0.03, i * 2.1))
           for i, (lg, (sd, _)) in enumerate([(l, s) for l in LEGS for s in SIDES])}
    if f % 2 == 1 or f == 96:
        gait(rig, phase, amp=0.3, lift=0.3, jitter=jit, body_roll=0.12 * noise1(f * 0.06, 4.0))
        set_rot(rig, "head", (0, 0, 1), 0.35 * noise1(f * 0.05, 7.0))
        set_rot(rig, "root", (0, 0, 1), 0.5 * noise1(f * 0.02, 9.0))  # heading wanders in place
        rig["antenna_lift"] = -0.4 + 0.35 * noise1(f * 0.11, 3.0)  # drooping, unsteady antennae
        rig["gaster_tilt"] = -0.2 + 0.15 * noise1(f * 0.08, 5.0)
        key_all(rig, f, ("antenna_lift", "gaster_tilt"))
finish(a, 1, 96)

# ---- convulse & fall (c02: repeated convulsions that make them fall down, then resume walking) ----
a = new_action("ACT_convulse_fall")
for f in range(1, 41):
    if f <= 14:  # spasm: fast, shrinking tremor of every leg
        k = 1 - f / 16
        for i, lg in enumerate(LEGS):
            for sd, s in SIDES:
                set_leg(rig, lg, sd, swing=0.35 * k * math.sin(f * 2.4 + i + s), lift=0.25 * k * math.sin(f * 3.1 + i), flex=0.4 * k)
        set_rot(rig, "head", (1, 0, 0), 0.25 * math.sin(f * 2.0))
        set_rot(rig, "root", (0, 1, 0), 0.0)
    elif f <= 26:  # topple sideways onto the back
        t = (f - 14) / 12
        for lg in LEGS:
            for sd, s in SIDES:
                set_leg(rig, lg, sd, flex=0.7 * t, lift=0.3 * t)  # legs curl in
        e = t * t * (3 - 2 * t)
        set_rot(rig, "root", (0, 1, 0), math.pi * e * 0.95)
        set_loc(rig, "root", (0, 0, 0.1 * math.sin(math.pi * e * 0.95) + 0.3 * e))  # pivot rises: lands on its back, not through the floor
    else:  # right itself
        t = (f - 26) / 14
        for lg in LEGS:
            for sd, s in SIDES:
                set_leg(rig, lg, sd, flex=0.7 * (1 - t), lift=0.3 * (1 - t), swing=0.3 * math.sin(f))
        e = 1 - t * t * (3 - 2 * t)
        set_rot(rig, "root", (0, 1, 0), math.pi * 0.95 * e)
        set_loc(rig, "root", (0, 0, 0.1 * math.sin(math.pi * e * 0.95) + 0.3 * e))
    key_all(rig, f)
finish(a, 1, 40)

# ---- climb cycle (rig is rotated onto the stem by the shot; shorter, higher steps) ----
a = new_action("ACT_climb_cycle")
for f in range(1, 25, 2):
    gait(rig, (f - 1) / 24, amp=0.22, lift=0.5)
    rig["antenna_lift"] = 0.3; key_all(rig, f, ("antenna_lift",))
gait(rig, 0.0, amp=0.22, lift=0.5); key_all(rig, 25, ("antenna_lift",))
finish(a, 1, 24, cyclic=True)

# ---- bite & lock (c03 underside vein bite, c05 lock-jaw) ----
a = new_action("ACT_bite_lock")
for f in (1, 10, 18, 22, 24, 30, 40, 60):
    reset_pose(rig)
    if f == 1:
        mo, head = 0.35, 0.0
    elif f <= 18:
        mo, head = 1.0, -0.25 * (f / 18)   # head dips toward the vein, jaws open wide
    elif f <= 24:
        mo, head = 0.0, -0.3                # snap shut
    else:
        mo, head = 0.0, -0.3                # locked; legs slowly relax
    relax = max(0.0, (f - 24) / 36)
    set_rot(rig, "head", (1, 0, 0), head)
    for lg in LEGS:
        for sd, s in SIDES:
            set_leg(rig, lg, sd, splay=0.5 * relax, flex=0.2 + 0.3 * relax)
    rig["mandible_open"] = mo
    rig["antenna_lift"] = -0.2 - 0.5 * relax
    key_all(rig, f, ("mandible_open", "antenna_lift"))
# hard snap: constant interpolation into the closing key
for fc in a.layers[0].strips[0].channelbag(a.slots[0]).fcurves if hasattr(a, "layers") and a.layers else a.fcurves:
    if fc.data_path == '["mandible_open"]':
        for kp in fc.keyframe_points:
            if kp.co.x in (18.0, 22.0):
                kp.interpolation = "LINEAR"
finish(a, 1, 60)

# ---- dead hang pose ----
a = new_action("ACT_dead_hang")
for lg in LEGS:
    for sd, s in SIDES:
        set_leg(rig, lg, sd, splay=0.6, flex=0.55, swing=0.15 if lg == "front" else (-0.15 if lg == "hind" else 0.0))
set_rot(rig, "head", (1, 0, 0), -0.3)
rig["mandible_open"] = 0.0; rig["antenna_lift"] = -0.8; rig["gaster_tilt"] = -0.3; rig["infection"] = 1.0
key_all(rig, 1, PROPS)
finish(a, 1, 1)

reset_pose(rig)
rig["mandible_open"] = 0.35; rig["antenna_lift"] = 0.0; rig["gaster_tilt"] = 0.0; rig["infection"] = 0.0
print("ACTIONS", [(x.name, tuple(x.frame_range), x.use_cyclic) for x in bpy.data.actions])
save(PROJ / "assets" / "CHR_ant_actions.blend")
