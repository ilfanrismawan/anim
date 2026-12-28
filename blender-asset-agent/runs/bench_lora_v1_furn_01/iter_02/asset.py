import am3d
import math

root = am3d.new_asset("SmallRoundCoffeeTable")

# Dimensions
table_radius = 0.45
leg_height = 0.60
leg_thickness = 0.02
top_thickness = 0.01
table_top_radius = table_radius - leg_thickness / 2

# Materials
table_mat = am3d.mat_wood("TableWood", grain_axis="Z")
leg_mat = am3d.mat_metal("LegMetal")

# Table top
am3d.vessel("Top", radius=table_top_radius, height=top_thickness, loc=(0, 0, leg_height + top_thickness / 2), mat=table_mat, bevel=0.01)

# Legs
for i in range(3):
    angle = i * (2 * math.pi / 3)
    x = table_radius * math.cos(angle)
    y = table_radius * math.sin(angle)
    am3d.rod(f"Leg{i}", (x, y, 0), (x, y, leg_height), radius=leg_thickness, mat=leg_mat)

# Centering the legs
center_leg = am3d.rod("CenterLeg", (-table_radius + leg_thickness / 2, 0, 0), (-table_radius + leg_thickness / 2, 0, leg_height), radius=leg_thickness, mat=leg_mat)
am3d.attach(center_leg, root)

# Anchor for the top surface
am3d.anchor("ANCHOR_TopSurface", (0, 0, leg_height + top_thickness))

# Finish building
am3d.finish()