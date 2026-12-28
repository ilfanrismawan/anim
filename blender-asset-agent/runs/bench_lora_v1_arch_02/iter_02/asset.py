import am3d

root = am3d.new_asset("ConcreteStaircase")

# Materials
step_mat = am3d.mat_concrete("StepMaterial", color=(0.5, 0.49, 0.47), rough=0.6)
handrail_mat = am3d.mat_metal("HandrailMaterial", color=(0.8, 0.8, 0.82), brushed=True)

# Dimensions
step_width = 0.60
step_depth = 0.40
step_height = 0.15
handrail_radius = 0.015
handrail_thickness = 0.003

# Shift the entire staircase by +0.075 m in Z-axis to make it rest on the ground
for obj in root.children:
    obj.location.z += 0.075

# Step geometry
for i in range(5):
    step_loc = (0, -i * step_height, i * step_height / 2)
    am3d.box(f"Step{i}", (step_width, step_depth, step_height), loc=step_loc, mat=step_mat, bevel=0.01)

# Handrail geometry
handrail_start = (-handrail_radius, -4 * step_height, 0)
handrail_end = (-handrail_radius, 0, 2.5 * step_height)
am3d.rod("Handrail", handrail_start, handrail_end, radius=handrail_radius, mat=handrail_mat, bevel=0.001)

# Connect the handrail to the steps
for i in range(5):
    step_loc = (0, -i * step_height, i * step_height / 2)
    handrail_start = (-handrail_radius, -i * step_height, i * step_height / 2)
    handrail_end = (-handrail_radius, -i * step_height + step_height, i * step_height / 2)
    am3d.rod(f"HandrailConnection{i}", handrail_start, handrail_end, radius=handrail_radius, mat=handrail_mat, bevel=0.001)

# Anchors
am3d.anchor("ANCHOR_TopStep", (0, -4 * step_height, 2.5 * step_height / 2))
am3d.anchor("ANCHOR_BottomStep", (0, 0, 0))

am3d.finish()