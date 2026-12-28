import am3d

root = am3d.new_asset("GlassWaterBottle")

# Materials
bottle_mat = am3d.mat_glass("BottleGlass", tint=(0.9, 0.95, 1.0))
cap_mat = am3d.mat_metal("CapMetal", color=(0.8, 0.8, 0.82), rough=0.3)

# Dimensions
bottle_radius = 0.04
bottle_height = 0.25
cap_radius = 0.015
cap_height = 0.02

# Bottle
am3d.vessel("Bottle", radius=bottle_radius, height=bottle_height, wall=0.004, loc=(0, 0, bottle_height / 2), mat=bottle_mat)

# Cap
cap_base = am3d.circle("CapBase", radius=cap_radius + 0.001, loc=(0, 0, cap_height / 2), scale=(1, 1, 1), mat=cap_mat)
am3d.cylinder("CapScrew", radius=0.005, depth=cap_height - 0.002, loc=(0, 0, cap_height / 4), rot=(math.pi / 2, 0, 0), mat=cap_mat)
am3d.rod("CapHandle", (0, 0, 0), (0, 0, cap_height - 0.01), radius=0.005, mat=cap_mat)

# Attachments
am3d.anchor("ANCHOR_CapScrew", (0, 0, bottle_height / 2 + cap_height / 4))
am3d.finish()