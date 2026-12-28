import am3d
root = am3d.new_asset("WoodenSideTable")

# Dimensions
W, D, H, T = 0.60, 0.40, 0.80, 0.025  # width, depth, total height, top thickness
leg_h = H - T
drawer_h = 0.15
drawer_w = 0.25
drawer_d = 0.05
leg_thickness = 0.02
drawer_thickness = 0.015

# Materials
top_mat = am3d.mat_wood("TopWood", grain_axis="X")
leg_mat = am3d.mat_wood("LegWood", grain_axis="Z")
drawer_mat = am3d.mat_wood("DrawerWood", grain_axis="Y")

# Top
am3d.box("Top", (W, D, T), loc=(0, 0, leg_h + T / 2), mat=top_mat, bevel=0.004)

# Legs
inset = 0.04
for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
    x, y = sx * (W / 2 - inset), sy * (D / 2 - inset)
    am3d.rod(f"Leg{i}", (x, y, 0.0), (x, y, leg_h), leg_thickness, mat=leg_mat)

# Drawer
drawer_y = -D / 2 + drawer_d / 2
am3d.box("Drawer", (drawer_w, drawer_d, drawer_h), loc=(0, drawer_y, leg_h - drawer_h / 2), mat=drawer_mat, bevel=0.004)
am3d.rod("DrawerHandle", (0, drawer_y - drawer_d / 2 - 0.02, leg_h - drawer_h / 2), (0, drawer_y - drawer_d / 2 - 0.02, leg_h - drawer_h / 2 + 0.02), 0.01, mat=leg_mat)

# Anchor points
am3d.anchor("ANCHOR_TopSurface", (0, 0, H))
am3d.anchor("ANCHOR_DrawerHandle", (0, drawer_y - drawer_d / 2 - 0.02, leg_h - drawer_h / 2 + 0.02))

am3d.finish()