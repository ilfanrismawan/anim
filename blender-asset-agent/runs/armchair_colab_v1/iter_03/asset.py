import am3d

root = am3d.new_asset("MidCenturyArmchair")

# Dimensions
seat_w = 0.75
seat_d = 0.45
seat_h = 0.25
back_h = 0.60
leg_h = 0.80
back_thickness = 0.03
leg_radius = 0.015

# Materials
wood_mat = am3d.mat_wood("Wood", grain_axis="Z")
fabric_mat = am3d.mat_fabric("Fabric")

# Seat frame
seat_frame = am3d.box("SeatFrame", (seat_w, seat_d, back_thickness), loc=(0, 0, back_h / 2 + back_thickness / 2), mat=wood_mat)
am3d.subdivide(seat_frame, levels=1)

# Seat cushion
cushion = am3d.box("Cushion", (seat_w - 0.04, seat_d - 0.04, seat_h), loc=(0, 0, back_h / 2 + back_thickness / 2 + seat_h / 2), mat=fabric_mat)
am3d.subdivide(cushion, levels=1)

# Backrest
backrest = am3d.box("Backrest", (seat_w, back_h, back_thickness), loc=(0, 0, back_h / 2), mat=wood_mat)
am3d.subdivide(backrest, levels=1)

# Legs
leg_loc = [(seat_w / 2 - leg_radius, seat_d / 2 - leg_radius, 0),
           (seat_w / 2 - leg_radius, -seat_d / 2 + leg_radius, 0),
           (-seat_w / 2 + leg_radius, seat_d / 2 - leg_radius, 0),
           (-seat_w / 2 + leg_radius, -seat_d / 2 + leg_radius, 0)]
for loc in leg_loc:
    am3d.rod("Leg", loc, (loc[0], loc[1], leg_h), leg_radius * 2, mat=wood_mat)

# Adjust positions to ensure proper connection
cushion.location.z -= seat_h / 2 + back_thickness / 2
backrest.location.z += back_thickness / 2

# Anchor points
am3d.anchor("ANCHOR_Seat", (0, 0, back_h / 2 + seat_h))
am3d.anchor("ANCHOR_Backrest", (0, 0, back_h / 2))

am3d.finish()