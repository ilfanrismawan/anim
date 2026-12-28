import am3d

root = am3d.new_asset("PendantLamp")

# Materials
globe_mat = am3d.mat_glass("GlobeGlass", tint=(0.9, 0.95, 1.0))
cable_mat = am3d.mat_plastic("CablePlastic", color=(0.8, 0.1, 0.1), rough=0.35)

# Dimensions
globe_radius = 0.06
globe_height = 0.2
cable_length = 0.7
cable_radius = 0.004

# Globe
globe = am3d.vessel("Globe", radius=globe_radius, height=globe_height, wall=0.008, mat=globe_mat, parent=root)
am3d.move(globe, (0, 0, globe_height / 2))

# Cable
cable_start = (0, 0, globe_height / 2)
cable_end = (0, 0, -cable_length + globe_height / 2)
cable = am3d.rod("Cable", cable_start, cable_end, radius=cable_radius, mat=cable_mat, parent=root)

# Anchor for hanging
am3d.anchor("ANCHOR_GlobeHanger", (0, 0, globe_height / 2))

am3d.finish()