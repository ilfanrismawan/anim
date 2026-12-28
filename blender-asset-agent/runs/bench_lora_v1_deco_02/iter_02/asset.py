import am3d

root = am3d.new_asset("PictureFrame")

# Dimensions
frame_width = 0.60
frame_height = 0.40
frame_thickness = 0.025
easel_width = 0.15
easel_height = 0.10
easel_leg_height = 0.08

# Materials
frame_mat = am3d.mat_wood("FrameWood", grain_axis="X")
easel_mat = am3d.mat_metal("EaselMetal")

# Frame parts
am3d.box("Top", (frame_width, frame_height, frame_thickness), loc=(0, 0, frame_thickness / 2 + 0.096), mat=frame_mat, bevel=0.004)
am3d.box("Bottom", (frame_width, frame_height, frame_thickness), loc=(0, 0, -frame_thickness / 2 + 0.096), mat=frame_mat, bevel=0.004)
am3d.rod("LeftSide", (-frame_width / 2, 0, 0), (-frame_width / 2, 0, frame_height + frame_thickness + 0.096), 0.018, mat=frame_mat)
am3d.rod("RightSide", (frame_width / 2, 0, 0), (frame_width / 2, 0, frame_height + frame_thickness + 0.096), 0.018, mat=frame_mat)

# Easel stand
easel_leg_loc = (0, -easel_width / 2, -easel_leg_height)
am3d.rod("EaselLeg1", easel_leg_loc, (easel_leg_loc[0], easel_leg_loc[1], 0), 0.018, mat=easel_mat)
am3d.rod("EaselLeg2", (easel_width / 2, -easel_width / 2, -easel_leg_height), (easel_width / 2, -easel_width / 2, 0), 0.018, mat=easel_mat)
am3d.rod("EaselLeg3", easel_leg_loc, (-easel_leg_loc[0], easel_leg_loc[1], 0), 0.018, mat=easel_mat)
am3d.rod("EaselLeg4", (easel_width / 2, -easel_width / 2, -easel_leg_height), (-easel_width / 2, -easel_width / 2, 0), 0.018, mat=easel_mat)

# Easel top
am3d.box("EaselTop", (easel_width, easel_height, frame_thickness), loc=(0, -easel_width / 2, 0 + 0.096), mat=frame_mat, bevel=0.004)

# Anchors
am3d.anchor("ANCHOR_FrameTop", (0, 0, frame_height))
am3d.anchor("ANCHOR_EaselStand", (0, -easel_width / 2, 0))

am3d.finish()