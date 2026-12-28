import am3d

root = am3d.new_asset("TerracottaPot")

# Materials
pot_mat = am3d.mat_ceramic("PotMaterial", color=(0.9, 0.88, 0.82))
saucer_mat = am3d.mat_concrete("SaucerMaterial", color=(0.5, 0.49, 0.47))

# Dimensions
pot_radius = 0.15
pot_height = 0.30
saucer_radius = pot_radius * 1.2
saucer_thickness = 0.02

# Pot
am3d.vessel("Pot", radius=pot_radius, height=pot_height, mat=pot_mat, parent=root)

# Saucer
saucer_loc = (0, 0, -pot_height)
saucer_radius_small = saucer_radius * 0.95
saucer_height_small = saucer_thickness
am3d.vessel("Saucer", radius=saucer_radius_small, height=saucer_height_small, mat=saucer_mat, loc=saucer_loc, parent=root)

# Connect the pot to the saucer by moving the pot down
pot_loc = (0, 0, -pot_height + saucer_thickness)
am3d.move("Pot", pot_loc)

# Anchor for attaching the saucer to the pot
am3d.anchor("ANCHOR_Saucer", (0, 0, -pot_height))

# Finish building the asset
am3d.finish()