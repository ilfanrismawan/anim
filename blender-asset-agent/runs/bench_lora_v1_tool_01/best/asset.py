import am3d

root = am3d.new_asset("ClawHammer")

# Material definitions
handle_mat = am3d.mat_wood("HandleWood", grain_axis="X")
head_mat = am3d.mat_metal("HeadMetal", color=(0.8, 0.65, 0.4), rough=0.2)

# Dimensions
handle_length = 0.30
handle_diameter = 0.015
head_width = 0.07
head_height = 0.15
head_thickness = 0.02

# Handle
am3d.cylinder("Handle", radius=handle_diameter / 2, depth=handle_length, loc=(0, 0, handle_length / 2), mat=handle_mat, bevel=0.004)

# Head
head_base = am3d.box("HeadBase", (head_width, head_height, head_thickness), loc=(0, 0, handle_length + head_thickness / 2), mat=head_mat, bevel=0.002)
am3d.rod("HandleShaft", (0, -head_height / 2, handle_length + head_thickness / 2), (0, -head_height / 2, handle_length + head_thickness / 2 + 0.01), radius=head_diameter / 2, mat=head_mat)

# Claw
claw_width = 0.03
claw_height = 0.05
claw_depth = 0.01
am3d.box("Claw", (claw_width, claw_height, claw_depth), loc=(head_width / 2 - claw_width / 2, -head_height / 2 + claw_height / 2, handle_length + head_thickness / 2 + 0.015), mat=head_mat)
am3d.box("Claw", (claw_width, claw_height, claw_depth), loc=(-head_width / 2 + claw_width / 2, -head_height / 2 + claw_height / 2, handle_length + head_thickness / 2 + 0.015), mat=head_mat)

# Anchor points
am3d.anchor("ANCHOR_Handle", (0, 0, handle_length))
am3d.anchor("ANCHOR_Claw", (head_width / 2 - claw_width / 2, -head_height / 2 + claw_height / 2, handle_length + head_thickness / 2 + 0.015))

am3d.finish()