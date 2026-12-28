"""Build Phase 2 Non-Destructive Source Adapter: SET_room_and_money_adapter.blend
Imports Assets/low_poly_living_room/scene.gltf (0.01 scale -> 4m x 4m x 2.45m) and
Assets/indonesian_money_100k_rupiah_stacked/scene.gltf (0.0065 scale -> ~0.16m x 0.073m)
without modifying source files. Adds Indonesian room wooden table, warm desk lamp,
locked bedroom door backdrop, and a single animatable 100k bill for SHOT_02.
Controls on ROOM_Root:
  - time_of_day (0.0..1.0, default 0.0) -> 0=night mystery, 1=warm bright morning
  - lamp_warmth (0.0..2.0, default 1.0) -> warm desk lamp power multiplier
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import tf_common as C

deg = C.deg
WORKSPACE = C.PROJECT.parent


def import_gltf_under(filepath, coll, parent, scale_val, loc=(0, 0, 0), rot=(0, 0, 0), prefix="IMP"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(filepath))
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    holder = C.empty(f"{prefix}_Holder", coll, loc, parent=parent, size=0.15)
    holder.scale = (scale_val, scale_val, scale_val)
    holder.rotation_euler = rot
    for o in added:
        C.link_to(o, coll)
    for r in roots:
        r.parent = holder
    return holder, added


def build():
    C.reset(fps=60)
    coll = C.collection("SET_room_and_money_adapter")
    root = C.empty("ROOM_Root", coll, (0, 0, 0), kind="ARROWS", size=0.35)
    C.prop(root, "time_of_day", 0.0, "0=night mystery, 1=bright warm morning", 0.0, 1.0)
    C.prop(root, "lamp_warmth", 1.0, "Warm table lamp energy multiplier", 0.0, 2.5)

    # 1. Non-destructive GLTF imports at calibrated metric scales
    lr_path = WORKSPACE / "Assets" / "low_poly_living_room" / "scene.gltf"
    import_gltf_under(lr_path, coll, root, 0.01, loc=(0, 0, 0), prefix="GLTF_LivingRoom")

    rp_path = WORKSPACE / "Assets" / "indonesian_money_100k_rupiah_stacked" / "scene.gltf"
    # Table top will be at Z = 0.56m
    rupiah_holder, _ = import_gltf_under(
        rp_path, coll, root, 0.0065, loc=(-0.10, -0.04, 0.562), rot=(0, 0, deg(14)), prefix="GLTF_RupiahStack"
    )

    # 2. Wooden coffee/study table at center of orange rug (0, 0, 0)
    mat_table = C.principled("MAT_RoomTeakTable", (0.28, 0.14, 0.06), rough=0.52)
    mat_brass = C.principled("MAT_RoomBrass", (0.85, 0.65, 0.22), rough=0.30, metal=0.90)
    mat_door = C.principled("MAT_RoomDoor", (0.22, 0.12, 0.06), rough=0.62)
    mat_shade = C.principled("MAT_LampShade", (0.95, 0.82, 0.54), rough=0.65,
                             emit=(1.0, 0.72, 0.35), emit_strength=1.4)
    mat_bill = C.principled("MAT_Bill100k_Pink", (0.82, 0.36, 0.40), rough=0.72)

    top = C.prim("cube", "ROOM_TableTop", coll, parent=root, size=1.0, location=(0, 0, 0.54))
    top.scale = (0.95, 0.58, 0.04)
    C.bevel(top, 0.008, 2)
    C.assign(top, mat_table)
    for sx in (-0.42, 0.42):
        for sy in (-0.23, 0.23):
            leg = C.prim("cube", f"ROOM_TableLeg_{sx:+.2f}_{sy:+.2f}", coll, parent=root, size=1.0,
                         location=(sx, sy, 0.26))
            leg.scale = (0.045, 0.045, 0.52)
            C.assign(leg, mat_table)

    # 3. Warm table lamp on right side of table (key visual for SHOT_17 & SHOT_01)
    lamp_base = C.prim("cyl", "ROOM_LampBase", coll, parent=root, vertices=24, radius=0.07, depth=0.03,
                       location=(0.30, 0.12, 0.575))
    C.assign(lamp_base, mat_brass)
    lamp_stem = C.prim("cyl", "ROOM_LampStem", coll, parent=root, vertices=16, radius=0.012, depth=0.22,
                       location=(0.30, 0.12, 0.69))
    C.assign(lamp_stem, mat_brass)
    lamp_shade = C.prim("cone", "ROOM_LampShade", coll, parent=root, vertices=24, radius1=0.11, radius2=0.055,
                        depth=0.13, location=(0.30, 0.12, 0.83))
    C.assign(lamp_shade, mat_shade)

    lamp_ld = bpy.data.lights.new("ROOM_TableLampLight", "POINT")
    lamp_ld.color = (1.0, 0.78, 0.46)
    lamp_ld.shadow_soft_size = 0.08
    lamp_light = bpy.data.objects.new("ROOM_TableLampLight", lamp_ld)
    lamp_light.location = (0.30, 0.12, 0.77)
    coll.objects.link(lamp_light)
    C.keep_parent(lamp_light, root)
    C.drive(lamp_ld, "energy", None, root, "lamp_warmth", "16.0 * var")

    # Day/morning window fill light driven by time_of_day
    day_ld = bpy.data.lights.new("ROOM_MorningFill", "AREA")
    day_ld.color = (1.0, 0.96, 0.88)
    day_ld.size = 1.6
    day_light = bpy.data.objects.new("ROOM_MorningFill", day_ld)
    day_light.location = (-1.1, -0.6, 1.8)
    day_light.rotation_euler = (deg(55), 0, deg(-35))
    coll.objects.link(day_light)
    C.keep_parent(day_light, root)
    C.drive(day_ld, "energy", None, root, "time_of_day", "120.0 * var")

    # 4. Locked wooden door prop cleanly placed in a matching right-side wall (in front of bed, no intersection)
    mat_wall = C.principled("MAT_RoomSideWall", (0.58, 0.60, 0.64), rough=0.85)
    side_wall = C.prim("cube", "ROOM_RightSideWall", coll, parent=root, size=1.0, location=(1.48, 0.45, 1.22))
    side_wall.scale = (0.06, 3.20, 2.44)
    C.assign(side_wall, mat_wall)
    door_frame = C.prim("cube", "ROOM_DoorFrame", coll, parent=root, size=1.0, location=(1.42, -0.20, 1.04), rotation=(0, 0, deg(90)))
    door_frame.scale = (0.92, 0.08, 2.04)
    C.assign(door_frame, mat_table)
    door_leaf = C.prim("cube", "ROOM_LockedDoor", coll, parent=root, size=1.0, location=(1.40, -0.20, 1.02), rotation=(0, 0, deg(90)))
    door_leaf.scale = (0.82, 0.05, 1.94)
    C.assign(door_leaf, mat_door)
    door_lock = C.prim("cube", "ROOM_DoorLockPlate", coll, parent=root, size=1.0, location=(1.36, -0.50, 0.98), rotation=(0, 0, deg(90)))
    door_lock.scale = (0.05, 0.03, 0.14)
    C.assign(door_lock, mat_brass)
    door_knob = C.prim("sphere", "ROOM_DoorKnob", coll, parent=root, segments=16, ring_count=10,
                       radius=0.03, location=(1.33, -0.50, 1.01))
    C.assign(door_knob, mat_brass)

    # 5. Single animatable 100k rupiah bill for SHOT_02
    bill = C.prim("cube", "PROP_FloatingBill_100k", coll, parent=root, size=1.0, location=(0.06, -0.02, 0.60))
    bill.scale = (0.15, 0.068, 0.002)
    C.assign(bill, mat_bill)

    # Named focal & placement anchors
    C.empty("ANCHOR_TableTop", coll, (0, 0, 0.56), parent=root, size=0.15)
    C.empty("ANCHOR_Cashbox", coll, (0.06, -0.02, 0.56), parent=root, size=0.12)
    C.empty("ANCHOR_ObserverStand", coll, (-0.35, 0.65, 0.0), parent=root, size=0.2)
    C.empty("EMPTY_cashbox_modern", coll, (0.06, -0.02, 0.62), parent=root, size=0.15)
    C.empty("EMPTY_floating_bill", coll, (0.06, -0.02, 0.60), parent=root, size=0.12)
    C.empty("EMPTY_warm_lamp", coll, (0.30, 0.12, 0.78), parent=root, size=0.15)

    C.stats(coll)
    C.save_blend(C.ASSETS / "SET_room_and_money_adapter.blend")


if __name__ == "__main__":
    build()
