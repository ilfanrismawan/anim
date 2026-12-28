import am3d

root = am3d.new_asset("BarStool")

# Dimensions
seat_radius = 0.25
leg_length = 0.75
leg_thickness = 0.018
foot_ring_radius = 0.04
foot_ring_height = 0.02
chrome_mat = am3d.mat_metal("Chrome", color=(0.8, 0.8, 0.82), rough=0.3, brushed=True)
wood_mat = am3d.mat_wood("Wood", grain_axis="Z")

# Seat
seat = am3d.vessel("Seat", radius=seat_radius, height=0.05, wall=0.004, mat=wood_mat)

# Legs
leg1 = am3d.rod("Leg1", (0, -seat_radius + 0.02, 0), (0, -seat_radius + 0.02, leg_length), radius=leg_thickness, mat=chrome_mat)
leg2 = am3d.rod("Leg2", (seat_radius - 0.02, 0, 0), (seat_radius - 0.02, 0, leg_length), radius=leg_thickness, mat=chrome_mat)
leg3 = am3d.rod("Leg3", (0, seat_radius - 0.02, 0), (0, seat_radius - 0.02, leg_length), radius=leg_thickness, mat=chrome_mat)
leg4 = am3d.rod("Leg4", (-seat_radius + 0.02, 0, 0), (-seat_radius + 0.02, 0, leg_length), radius=leg_thickness, mat=chrome_mat)

# Foot ring
foot_ring = am3d.torus("FootRing", major=foot_ring_radius, minor=foot_ring_height / 2, mat=chrome_mat)

# Positioning
am3d.attach(leg1, seat)
am3d.attach(leg2, seat)
am3d.attach(leg3, seat)
am3d.attach(leg4, seat)
am3d.attach(foot_ring, seat, loc=(0, 0, -seat_radius + foot_ring_height / 2))

# Anchors
am3d.anchor("ANCHOR_Seat", (0, 0, 0.05))
am3d.anchor("ANCHOR_Leg1", (0, -seat_radius + 0.02, leg_length))
am3d.anchor("ANCHOR_Leg2", (seat_radius - 0.02, 0, leg_length))
am3d.anchor("ANCHOR_Leg3", (0, seat_radius - 0.02, leg_length))
am3d.anchor("ANCHOR_Leg4", (-seat_radius + 0.02, 0, leg_length))

# Apply wood grain texture to the seat
wood_mat.grain_scale = 15.0

# Ensure foot ring is visible
foot_ring.hide_viewport = False

am3d.finish()