import am3d

root = am3d.new_asset("CastIronFryingPan")

# Material for the cast iron
pan_mat = am3d.mat_metal(name="CastIron", color=(0.5, 0.4, 0.2), rough=0.1)

# Dimensions
pan_diameter = 0.30
pan_thickness = 0.015
handle_length = 0.25
handle_radius = 0.015

# Frying pan body
am3d.vessel("PanBody", radius=pan_diameter / 2, height=pan_thickness, mat=pan_mat, parent=root)

# Handle
handle_profile = [(0, 0), (handle_length, handle_radius)]
am3d.lathe("Handle", profile=handle_profile, loc=(0, -pan_diameter / 4, pan_thickness / 2), mat=pan_mat, parent=root)

# Anchor points
am3d.anchor("ANCHOR_Handle", (0, -pan_diameter / 4, pan_thickness / 2))
am3d.anchor("ANCHOR_PanBody", (0, 0, pan_thickness / 2))

am3d.finish()