import am3d
root = am3d.new_asset("CeramicMug")

# Define materials
body_mat = am3d.mat_ceramic("BodyCeramic", color="#F2D9B5")
rim_mat = am3d.mat_ceramic("RimCeramic", color="#D9B98C")
handle_mat = am3d.mat_ceramic("HandleCeramic", color="#F2D9B5")

# Define dimensions in meters
W, D, H = 0.08, 0.08, 0.10  # width, depth, height in meters
R, D_H = 0.025, 0.04  # radius of handle, depth of handle

# Create the mug body
body = am3d.box("Body", (W, D, H), mat=body_mat, bevel=0.003)

# Create the rim
rim = am3d.box("Rim", (W, 0.005, 0.005), loc=(0, 0, H - 0.005), mat=rim_mat, bevel=0.003)
rim.scale = (1, 1, 0.5)  # Slightly reduce depth for wear and tear
rim.location.z -= 0.0025  # Slightly chipped rim

# Create the handle
handle = am3d.torus("Handle", R, D_H, mat=handle_mat, bevel=0.003)
handle.scale = (1, 1, 0.5)  # Slightly reduce depth for imperfection
handle.rotation_euler = (0, 0, 0.1)  # Slight curve to the handle

# Position the handle
handle.location = (0.04, 0, H / 2)

# Anchor points
am3d.anchor("ANCHOR_Bottom", (0, 0, 0))
am3d.anchor("ANCHOR_Top", (0, 0, H))
am3d.anchor("ANCHOR_Handle", (0.04, 0, H / 2))

am3d.finish()