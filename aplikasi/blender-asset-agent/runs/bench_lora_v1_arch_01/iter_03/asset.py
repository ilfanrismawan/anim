import am3d
import math

root = am3d.new_asset("WoodenFrontDoor")

# Dimensions
frame_width = 1.20
frame_height = 2.00
panel_width = 1.00
panel_height = 1.80
handle_radius = 0.025
handle_length = 0.15

# Materials
frame_mat = am3d.mat_wood("FrameWood", grain_axis="Z")
panel_mat = am3d.mat_wood("PanelWood", grain_axis="X")
handle_mat = am3d.mat_metal("HandleMetal")

# Frame
am3d.box("Frame", (frame_width, frame_height, 0.02), loc=(0, 0, 0), mat=frame_mat, bevel=0.01)

# Panels
panel_thickness = 0.04
am3d.box("PanelLeft", (panel_width, panel_height, panel_thickness), loc=(-frame_width / 2 + panel_width / 2, 0, panel_thickness / 2), mat=panel_mat, bevel=0.01)
am3d.box("PanelRight", (panel_width, panel_height, panel_thickness), loc=(frame_width / 2 - panel_width / 2, 0, panel_thickness / 2), mat=panel_mat, bevel=0.01)

# Handle
handle_offset = frame_width / 2 - handle_radius * 2
am3d.arc("Handle", (0, 0, 0), radius=handle_radius, thickness=handle_radius * 2, start_deg=-45, end_deg=45, plane='XZ', mat=handle_mat)

# Position the handle on the right panel
handle_loc = (-frame_width / 2 + panel_width / 2 + handle_offset, 0, panel_thickness / 2)
am3d.attach(am3d.mirror_x(am3d.array(am3d.rotate(am3d.find(root, "Handle"), (0, 0, math.pi / 4)), count=1, offset=(handle_length, 0, 0))), am3d.find(root, "PanelRight"))

# Anchors
am3d.anchor("ANCHOR_Handle", handle_loc)

am3d.finish()