import am3d

root = am3d.new_asset("DeskLamp")

# Dimensions
base_diameter = 0.15
base_height = 0.08
arm_length = 0.60
arm_radius = 0.02
shade_radius = 0.04
shade_height = 0.15

# Materials
base_mat = am3d.mat_concrete("BaseMaterial", color=(0.5, 0.49, 0.47))
arm_mat = am3d.mat_metal("ArmMaterial", color=(0.8, 0.8, 0.82), brushed=True)
shade_mat = am3d.mat_glass("ShadeMaterial", tint=(0.9, 0.95, 1.0))

# Base
base = am3d.vessel("Base", radius=base_diameter / 2, height=base_height, mat=base_mat, parent=root)
am3d.anchor("ANCHOR_Base", (0, 0, base_height / 2), root)

# Arm
arm = am3d.rod("Arm", (0, 0, -base_height / 2), (0, 0, arm_length - base_height / 2), radius=arm_radius, mat=arm_mat, parent=root)
am3d.anchor("ANCHOR_Arm", (0, 0, arm_length / 2), root)

# Shade
shade = am3d.vessel("Shade", radius=shade_radius, height=shade_height, wall=0.004, base=0.006, top_scale=1.0, mat=shade_mat, parent=root)
am3d.attach(shade, arm)  # Attach shade to the top of the arm

# Shift parts that reach z=-0.040 by +0.040 m in Z
base.location.z += 0.040
arm.location.z += 0.040
shade.location.z += 0.040

am3d.finish()