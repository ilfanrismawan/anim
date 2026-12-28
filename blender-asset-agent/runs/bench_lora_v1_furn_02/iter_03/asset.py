import am3d

root = am3d.new_asset("MidCenturyArmchair")

# Dimensions
W, D, H, T = 0.85, 0.60, 1.20, 0.04  # width, depth, height, seat thickness
leg_h = H - T

# Materials
frame_mat = am3d.mat_wood("FrameWood", grain_axis="Z")
seat_mat = am3d.mat_fabric("SeatFabric")

# Seat cushion
am3d.box("SeatCushion", (W - 0.04, D - 0.04, T), loc=(0, 0, leg_h + T / 2), mat=seat_mat, bevel=0.005)

# Legs
for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
    x, y = sx * (W / 2 - 0.04), sy * (D / 2 - 0.04)
    am3d.rod(f"Leg{i}", (x, y, 0.0), (x, y, leg_h), 0.018, mat=frame_mat)

# Seat frame
am3d.box("SeatFrame", (W - 0.02, D - 0.02, T + 0.04), loc=(0, 0, leg_h + T / 2 - 0.02), mat=frame_mat, bevel=0.005)

# Backrest
back_height = H - T - 0.15
back_width = W / 3
back_depth = D / 3
am3d.box("Backrest", (back_width, back_depth, back_height), loc=(0, 0, leg_h + T / 2 + back_height / 2), mat=frame_mat, bevel=0.005)

# Backrest joint
joint_width = 0.01
am3d.box("BackrestJoint", (back_width - 2 * joint_width, joint_width, back_height), loc=(0, 0, leg_h + T / 2 + back_height / 2), mat=frame_mat, bevel=0.005)

# Armrests
arm_width = W / 3
arm_length = H - T - 0.15
for i, (sx, sy) in enumerate([(1, 1), (-1, 1)]):
    x, y = sx * (W / 2 - arm_width / 2 - 0.04), sy * (D / 2 - 0.04)
    am3d.box(f"Armrest{i}", (arm_width, D - 0.08, arm_length), loc=(x, y, leg_h + T / 2 + arm_length / 2), mat=frame_mat, bevel=0.005)

# Anchor points
am3d.anchor("ANCHOR_Seat", (0, 0, H))
am3d.anchor("ANCHOR_Backrest", (0, 0, leg_h + T / 2 + back_height))

am3d.finish()