import am3d
import math
root = am3d.new_asset("CeramicMug")

# Define materials
mug_mat = am3d.mat_ceramic(name="MugCeramic", color="#F2E6D9")

# Define dimensions in meters
R = 0.04  # radius of the mug
H = 0.09  # height of the mug
B = 0.08  # base size (width and depth)
H_handle = 0.08  # height of the handle
R_handle = 0.015  # radius of the handle

# Create the mug body
mug_body = am3d.vessel("Body", R, H, loc=(0, 0, H / 2), mat=mug_mat, bevel=0.003)

# Create the mug handle
handle_center = (0, R + 0.01, H / 2)
handle = am3d.arc("Handle", handle_center, R_handle, H_handle, mat=mug_mat, bevel=0.003)

# Add wear mark on the handle
wear_mark = am3d.box("WearMark", (0.005, 0.005, H_handle), loc=(0, R + 0.01, H / 2 + 0.005), mat=mug_mat, bevel=0.003)
wear_mark.scale = (1, 1, 0.5)
wear_mark.rotation_euler = (math.pi / 4, 0, 0)

# Create the mug base
base = am3d.box("Base", (B, B, 0.01), loc=(0, 0, -0.005), mat=mug_mat, bevel=0.003)

# Add glaze imperfections on the handle
imperfection = am3d.box("Imperfection", (0.005, 0.005, H_handle), loc=(0, R + 0.01, H / 2 + 0.005), mat=mug_mat, bevel=0.003)
imperfection.scale = (1, 1, 0.3)
imperfection.rotation_euler = (math.pi / 6, 0, 0)

# Anchor points
am3d.anchor("ANCHOR_MugTop", (0, 0, H))
am3d.anchor("ANCHOR_MugHandle", (0, R + 0.01, H / 2))

am3d.finish()