import am3d

root = am3d.new_asset("MetalToolbox")

# Toolbox dimensions
W, D, H = 0.5, 0.4, 0.6  # width, depth, height
H_LATCH = 0.1  # height of the latch
H_HANDLE = 0.08  # height of the handle

# Materials
toolbox_mat = am3d.mat_metal("ToolboxMetal", color=(0.75, 0.75, 0.75), rough=0.2)
latch_mat = am3d.mat_metal("LatchMetal", color=(0.8, 0.8, 0.8))
handle_mat = am3d.mat_plastic("HandlePlastic", color=(0.9, 0.1, 0.1), rough=0.35)

# Toolbox body
body = am3d.box("Body", (W, D, H), mat=toolbox_mat, bevel=0.004)
am3d.subdivide(body, levels=2)  # Smooth the edges

# Latches
latch_width = W / 2 - 0.02
for i in range(2):
    x = (-1 + 2 * i) * latch_width / 2
    latch = am3d.box(f"Latch{i}", (latch_width, H_LATCH, 0.05), loc=(x, D / 2 - 0.01, H - H_LATCH), mat=latch_mat, bevel=0.004)
    am3d.attach(latch, body)

# Handle
handle_length = W + 0.02
handle = am3d.rod("Handle", (W / 2, D / 2 + H_HANDLE / 2, 0.0), (W / 2, D / 2 + H_HANDLE / 2 + handle_length, 0.0), radius=0.015, mat=handle_mat)
am3d.attach(handle, body)

# Adjust positions to ensure the toolbox rests on the ground
body.location.z += 0.3

# Connect latches to the body
latch1 = bpy.data.objects["Latch0"]
latch2 = bpy.data.objects["Latch1"]
latch1.location.z -= H_LATCH / 2 + 0.005
latch2.location.z -= H_LATCH / 2 + 0.005

# Add details and texture to the toolbox
am3d.subdivide(body, levels=2)  # Smooth the edges further for better detail
body.scale = (1.01, 1.01, 1.01)  # Slightly scale up to add some thickness

# Anchors
am3d.anchor("ANCHOR_Top", (0, 0, H))
am3d.anchor("ANCHOR_Handle", (W / 2, D / 2 + H_HANDLE / 2 + handle_length, 0.0))

am3d.finish()