# Iteration 2: fixes from the checks (legs reach the ground, every part has a material) plus craft upgrades:
# splayed tapered legs with rubber feet, a dished seat with a rounded rim, a brushed-steel foot ring with joints.
import math

import am3d

root = am3d.new_asset("Stool")
oak = am3d.mat_wood("Oak", light=(0.55, 0.36, 0.18), dark=(0.30, 0.17, 0.07))               # legs: grain along rod
oak_board = am3d.mat_wood("OakBoard", light=(0.55, 0.36, 0.18), dark=(0.30, 0.17, 0.07), grain_axis="X")
steel = am3d.mat_metal("BrushedSteel", rough=0.28)
rubber = am3d.material("Rubber", (0.03, 0.03, 0.03), rough=0.9)

seat_h = 0.46
# seat: lathe profile gives a slight dish and a rounded edge
profile = [(0.0, seat_h - 0.012), (0.10, seat_h - 0.010), (0.165, seat_h - 0.004), (0.172, seat_h + 0.006),
           (0.170, seat_h + 0.022), (0.160, seat_h + 0.028), (0.10, seat_h + 0.022), (0.0, seat_h + 0.020)]
am3d.lathe("Seat", profile, mat=oak_board)
am3d.anchor("ANCHOR_Seat", (0, 0, seat_h + 0.022))

foot_r, top_r, ring_h = 0.20, 0.115, 0.17
for i in range(4):
    a = math.radians(45 + 90 * i)
    bottom = (foot_r * math.cos(a), foot_r * math.sin(a), 0.012)
    top = (top_r * math.cos(a), top_r * math.sin(a), seat_h - 0.012)
    am3d.rod(f"Leg{i}", bottom, top, 0.017, mat=oak)
    am3d.cylinder(f"Foot{i}", 0.02, 0.012, loc=(bottom[0], bottom[1], 0.006), mat=rubber)
    # ring joint where the steel ring meets the leg
    t = ring_h / (seat_h - 0.012)
    jx, jy = bottom[0] + (top[0] - bottom[0]) * t, bottom[1] + (top[1] - bottom[1]) * t
    am3d.sphere(f"RingJoint{i}", 0.012, loc=(jx, jy, ring_h), mat=steel)

ring_r = foot_r + (top_r - foot_r) * (ring_h / (seat_h - 0.012))
am3d.torus("FootRing", ring_r, 0.007, loc=(0, 0, ring_h), mat=steel)
am3d.anchor("ANCHOR_FootRest", (0, -ring_r, ring_h))
am3d.finish()
