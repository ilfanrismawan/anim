"""Build elevator_analogy_set.blend (meters). Thought-experiment set for 'falling together in a lift'.
ELEV_Root.car_height drives the car (keyframe it for the imagined fall). Front wall / side wall live in
their own collections so shots can hide them for a cutaway. No signage or text."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import am_common as C
from am_common import deg

C.reset()
top = C.collection("ELEV_analogy")
c_car = C.collection("ELEV_Car", top); c_front = C.collection("ELEV_FrontWall", top)
c_sideL = C.collection("ELEV_SideWallL", top); c_shaft = C.collection("ELEV_Shaft", top)

CAR_Z = 4.0; W, D, H = 1.6, 1.5, 2.3; SH_H = 14.0
root = C.empty("ELEV_Root", top, kind="CUBE", size=0.5)
C.prop(root, "car_height", CAR_Z, "Car floor height in shaft (m); keyframe for the imagined fall", 0.0, SH_H - H - 0.5)
root["disclaimer"] = "Thought experiment (perumpamaan) only; not a depiction of a real elevator accident"
car = C.empty("ELEV_Car", c_car, loc=(0, 0, CAR_Z), parent=root, kind="ARROWS", size=0.4)
C.drive(car, "location", 2, root, "car_height")

M = {
    "steel": C.principled("MAT_Elev_BrushedSteel", (0.66, 0.67, 0.69), rough=0.38, metal=0.55),
    "floor": C.principled("MAT_Elev_Floor", (0.13, 0.13, 0.14), rough=0.8),
    "ceil": C.principled("MAT_Elev_Ceiling", (0.85, 0.85, 0.83), rough=0.5),
    "light": C.principled("MAT_Elev_Light", (1, 1, 1), emit=(1.0, 0.96, 0.88), emit_strength=6.0),
    "rail": C.principled("MAT_Elev_Handrail", (0.85, 0.75, 0.45), rough=0.25, metal=1.0),
    "panel": C.principled("MAT_Elev_ButtonPanel", (0.2, 0.2, 0.22), rough=0.4, metal=0.6),
    "btn": C.principled("MAT_Elev_Button", (0.9, 0.9, 0.9), rough=0.3, emit=(1.0, 0.7, 0.3), emit_strength=2.0),
    "concrete": C.principled("MAT_Elev_Concrete", (0.42, 0.41, 0.4), rough=0.92),
    "beam": C.principled("MAT_Elev_Beam", (0.2, 0.22, 0.25), rough=0.5, metal=0.8),
    "cable": C.principled("MAT_Elev_Cable", (0.15, 0.15, 0.16), rough=0.4, metal=0.9),
    "cw": C.principled("MAT_Elev_Counterweight", (0.5, 0.35, 0.1), rough=0.6, metal=0.4),
}

def box(name, coll, loc, dims, mat, parent, bev=0.01):
    o = C.prim("cube", name, coll, size=1.0, location=loc)
    o.scale = dims; C.apply_scale(o); C.assign(o, mat)
    if bev: C.bevel(o, bev, 2)
    C.keep_parent(o, parent); return o

z0 = CAR_Z; t = 0.05
# car shell
box("ELEV_Floor", c_car, (0, 0, z0 - t / 2), (W, D, t), M["floor"], car)
box("ELEV_Ceiling", c_car, (0, 0, z0 + H + t / 2), (W, D, t), M["ceil"], car)
box("ELEV_LightPanel", c_car, (0, 0, z0 + H - 0.01), (W * 0.6, D * 0.55, 0.02), M["light"], car, 0)
box("ELEV_WallBack", c_car, (0, D / 2 + t / 2, z0 + H / 2), (W, t, H), M["steel"], car)
box("ELEV_WallR", c_car, (W / 2 + t / 2, 0, z0 + H / 2), (t, D, H), M["steel"], car)
box("ELEV_WallL", c_sideL, (-W / 2 - t / 2, 0, z0 + H / 2), (t, D, H), M["steel"], car)
# front wall: jambs + header + closed doors
dw = 0.9
for s in (1, -1):
    box(f"ELEV_FrontJamb{'R' if s > 0 else 'L'}", c_front, (s * (dw / 2 + (W - dw) / 4), -D / 2 - t / 2, z0 + H / 2),
        ((W - dw) / 2, t, H), M["steel"], car)
    box(f"ELEV_Door{'R' if s > 0 else 'L'}", c_front, (s * dw / 4, -D / 2 - t * 0.5, z0 + 1.05),
        (dw / 2 - 0.01, t * 0.8, 2.1), M["steel"], car)
box("ELEV_FrontHeader", c_front, (0, -D / 2 - t / 2, z0 + 2.1 + (H - 2.1) / 2), (dw, t, H - 2.1), M["steel"], car)
# interior details
rail = C.prim("cyl", "ELEV_Handrail", c_car, vertices=16, radius=0.02, depth=W - 0.3, location=(0, D / 2 - 0.06, z0 + 0.95),
              rotation=(0, deg(90), 0))
C.assign(rail, M["rail"]); C.keep_parent(rail, car)
for x in (-(W - 0.4) / 2, (W - 0.4) / 2):
    st = C.prim("cyl", f"ELEV_RailPost{x:+.2f}", c_car, vertices=12, radius=0.012, depth=0.06,
                location=(x, D / 2 - 0.03, z0 + 0.95), rotation=(deg(90), 0, 0))
    C.assign(st, M["rail"]); C.keep_parent(st, car)
box("ELEV_ButtonPanel", c_car, (W / 2 - 0.005, -D / 2 + 0.3, z0 + 1.2), (0.02, 0.16, 0.42), M["panel"], car, 0.004)
for i in range(6):
    bt = C.prim("cyl", f"ELEV_Button{i}", c_car, vertices=16, radius=0.018, depth=0.01,
                location=(W / 2 - 0.018, -D / 2 + 0.3 + (0.04 if i % 2 else -0.04), z0 + 1.05 + (i // 2) * 0.1),
                rotation=(0, deg(90), 0))
    C.assign(bt, M["btn"]); C.keep_parent(bt, car)
# car exterior frame + cables
box("ELEV_Crosshead", c_car, (0, 0, z0 + H + 0.2), (W + 0.2, 0.18, 0.18), M["beam"], car)
for s in (1, -1):
    box(f"ELEV_Stile{'R' if s > 0 else 'L'}", c_car, (s * (W / 2 + 0.1), 0, z0 + H / 2 + 0.1), (0.1, 0.16, H + 0.4), M["beam"], car)
for i, x in enumerate((-0.12, 0.0, 0.12)):
    L = SH_H - (z0 + H + 0.3)
    cb = C.prim("cyl", f"ELEV_Cable{i}", c_car, vertices=8, radius=0.012, depth=L, location=(x, 0, z0 + H + 0.3 + L / 2))
    C.assign(cb, M["cable"]); C.keep_parent(cb, car)
    cb["note"] = "Cables are car children; scale Z per shot if the car moves far (or hide for the thought-experiment)"
# shaft (static)
SW, SD = 2.2, 2.1
box("ELEV_ShaftBack", c_shaft, (0, SD / 2 + 0.1, SH_H / 2), (SW + 0.4, 0.2, SH_H), M["concrete"], root, 0)
for s in (1, -1):
    box(f"ELEV_ShaftSide{'R' if s > 0 else 'L'}", c_shaft, (s * (SW / 2 + 0.1), 0, SH_H / 2), (0.2, SD + 0.4, SH_H), M["concrete"], root, 0)
    box(f"ELEV_GuideRail{'R' if s > 0 else 'L'}", c_shaft, (s * (W / 2 + 0.2), 0, SH_H / 2), (0.05, 0.1, SH_H), M["steel"], root, 0)
box("ELEV_ShaftPit", c_shaft, (0, 0, -0.1), (SW + 0.4, SD + 0.4, 0.2), M["concrete"], root, 0)
box("ELEV_ShaftTop", c_shaft, (0, 0, SH_H + 0.1), (SW + 0.4, SD + 0.4, 0.2), M["concrete"], root, 0)
box("ELEV_Counterweight", c_shaft, (-(SW / 2 - 0.08), 0.55, 8.5), (0.12, 0.6, 1.3), M["cw"], root)
# interior light for Eevee
ld = bpy.data.lights.new("ELEV_CarLight", "POINT"); ld.energy = 60; ld.shadow_soft_size = 0.4; ld.color = (1, 0.96, 0.9)
lo = bpy.data.objects.new("ELEV_CarLight", ld); c_car.objects.link(lo); lo.location = (0, 0, z0 + H - 0.25)
C.keep_parent(lo, car)
# anchors (children of the car so they fall with it)
for name, loc in (("ANCHOR_CarFloor", (0, 0, z0)), ("ANCHOR_BallStart", (0.35, -0.25, z0 + 1.1)),
                  ("ANCHOR_KidStand", (-0.2, 0.1, z0)), ("ANCHOR_CarCenter", (0, 0, z0 + H / 2))):
    C.empty(name, c_car, loc=loc, parent=None, size=0.1)
    C.keep_parent(bpy.data.objects[name], car)
C.empty("ANCHOR_CamFrontCutaway", top, loc=(0, -3.6, z0 + 1.3), parent=root, size=0.2)

C.stats(top)
C.save(C.ASSETS / "elevator_analogy_set.blend")
