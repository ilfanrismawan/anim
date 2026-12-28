import am3d

root = am3d.new_asset("Bookcase")

# Dimensions
W, D, H = 1.20, 0.80, 1.50  # width, depth, height
shelf_thickness = 0.025
back_panel_thickness = 0.025
side_panel_thickness = 0.025

# Materials
paint_mat = am3d.mat_wood("PaintedWood", grain_axis="Z")

# Back panel
back_panel = am3d.box("BackPanel", (W, D, back_panel_thickness), loc=(0, 0, H / 2 - back_panel_thickness / 2), mat=paint_mat, bevel=0.01)
am3d.move(back_panel, Vector((0, 0, 0.012)))

# Side panels
side_panel = am3d.box("SidePanel", (side_panel_thickness, D, H), loc=(-W / 2 + side_panel_thickness / 2, 0, H / 2 - back_panel_thickness / 2), mat=paint_mat, bevel=0.01)
am3d.mirror_x(side_panel)
am3d.move(side_panel, Vector((0, 0, 0.012)))

# Shelves
shelf_height = H / 3
for i in range(3):
    shelf_y = D / 2 - shelf_height * (i + 1) / 4
    shelf = am3d.box(f"Shelf{i}", (W, shelf_thickness, shelf_height), loc=(0, shelf_y, H / 2 - back_panel_thickness / 2 - shelf_height / 2), mat=paint_mat, bevel=0.01)
    am3d.move(shelf, Vector((0, 0, 0.012)))

# Anchors for shelves
for i in range(3):
    am3d.anchor(f"ANCHOR_Shelf{i}", (0, D / 2 - shelf_height * (i + 1) / 4, H / 2 - back_panel_thickness / 2 - shelf_height / 2))

# Finish
am3d.finish()