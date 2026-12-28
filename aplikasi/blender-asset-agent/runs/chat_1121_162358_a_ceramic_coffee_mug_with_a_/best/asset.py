import am3d
root = am3d.new_asset("CeramicCoffeeMug")

# Materials
body_mat = am3d.mat_ceramic("BodyCeramic", color=(1.0, 1.0, 1.0))
handle_mat = am3d.mat_ceramic("HandleCeramic", color=(1.0, 1.0, 1.0))

# Dimensions in meters
body_radius = 0.10
body_height = 0.20
handle_radius = 0.02
handle_height = 0.15
base_radius = 0.10

# Body
am3d.cylinder("Body", body_radius, body_height, loc=(0, 0, body_height / 2), mat=body_mat, bevel=0.002, parent=root)

# Handle
handle_offset = 0.05
handle_loc = (handle_radius + handle_offset, 0, body_height / 2 - handle_height / 2)
am3d.cylinder("Handle", handle_radius, handle_height, loc=handle_loc, mat=handle_mat, bevel=0.002, parent=root)

# Base
base_loc = (0, 0, -base_radius / 2)
am3d.cylinder("Base", base_radius, base_radius * 2, loc=base_loc, mat=body_mat, bevel=0.002, parent=root)

# Slight asymmetry in the handle
am3d.mirror_x(root.children["Handle"])
am3d.array(root.children["Handle"], count=2, offset=(0.001, 0, 0))

# Rounded edges on the base
am3d.subdivide(root.children["Base"], levels=1)

# Anchors
am3d.anchor("ANCHOR_Bottom", (0, 0, -base_radius / 2))
am3d.anchor("ANCHOR_Top", (0, 0, body_height / 2))
am3d.anchor("ANCHOR_Handle", handle_loc)

am3d.finish()