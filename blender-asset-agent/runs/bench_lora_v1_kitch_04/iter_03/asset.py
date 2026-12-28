import am3d

root = am3d.new_asset("WoodenCuttingBoard")

# Dimensions
W, D, H, T = 0.80, 0.605, 0.1125, 0.025  # Width, Depth, Height, Thickness
JUICE_GROOVE_WIDTH = 0.04
JUICE_GROOVE_DEPTH = 0.01
HANGING_HOLE_RADIUS = 0.02
HANGING_HOLE_HEIGHT = 0.03

# Materials
board_mat = am3d.mat_wood("BoardWood", grain_axis="X")
groove_mat = am3d.mat_plastic("GroovePlastic", color="#FFFFFF")

# Cutting board top
am3d.box("Top", (W, D, T), loc=(0, 0, H / 2), mat=board_mat, bevel=0.004)

# Juice groove
groove_depth = JUICE_GROOVE_DEPTH
groove_width = JUICE_GROOVE_WIDTH
am3d.box("JuiceGroove", (W - 2 * groove_width, groove_depth, T), loc=(0, 0, H / 2 + groove_depth / 2), mat=groove_mat, bevel=0.004)

# Hanging hole
hole_radius = HANGING_HOLE_RADIUS
hole_height = HANGING_HOLE_HEIGHT
am3d.arc("HangingHole", (W / 2 - groove_width / 2, D / 2 - groove_width / 2, H + hole_height), radius=hole_radius, thickness=T, start_deg=-90, end_deg=90, plane='XZ', mat=groove_mat)

# Adjust lowest point to z=0
am3d.box("Ground", (W, D, T), loc=(0, 0, -T / 2), mat=board_mat, bevel=0.004)

# Connect parts
am3d.attach(root.children["Top"], root)
am3d.attach(root.children["JuiceGroove"], root)
am3d.attach(root.children["HangingHole"], root)

# Anchor points
am3d.anchor("ANCHOR_TopSurface", (0, 0, H))
am3d.finish()