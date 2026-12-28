import am3d

root = am3d.new_asset("ToyCar")

# Dimensions
body_length = 0.6
body_width = 0.25
body_height = 0.15
wheel_radius = 0.04
window_height = 0.1
headlight_diameter = 0.08

# Materials
body_mat = am3d.mat_plastic("BodyPlastic", color=(0.7, 0.2, 0.2))
wheel_mat = am3d.mat_metal("WheelMetal", color=(0.6, 0.6, 0.6), brushed=True)
window_mat = am3d.mat_glass("WindowGlass", tint=(1.0, 1.0, 1.0))

# Body
body = am3d.box("Body", (body_length, body_width, body_height), loc=(0, 0, body_height / 2), mat=body_mat, bevel=0.005)

# Wheels
front_left_wheel = am3d.rod("FrontLeftWheel", (-body_length / 4, -body_width / 4, 0), (0, 0, wheel_radius), radius=wheel_radius, mat=wheel_mat)
front_right_wheel = am3d.rod("FrontRightWheel", (-body_length / 4, body_width / 4, 0), (0, 0, wheel_radius), radius=wheel_radius, mat=wheel_mat)
rear_left_wheel = am3d.rod("RearLeftWheel", (body_length / 4, -body_width / 4, 0), (0, 0, wheel_radius), radius=wheel_radius, mat=wheel_mat)
rear_right_wheel = am3d.rod("RearRightWheel", (body_length / 4, body_width / 4, 0), (0, 0, wheel_radius), radius=wheel_radius, mat=wheel_mat)

# Windows
front_window = am3d.box("FrontWindow", (body_length - 0.02, window_height, 0.01), loc=(0, 0, body_height / 2 + window_height / 2), mat=window_mat)
rear_window = am3d.box("RearWindow", (body_length - 0.02, window_height, 0.01), loc=(0, 0, body_height / 2 - window_height / 2), mat=window_mat)

# Headlights
front_headlight = am3d.arc("FrontHeadlight", (0, -body_width / 4 + headlight_diameter / 2, body_height / 2 + headlight_diameter / 2), radius=headlight_diameter / 2, thickness=headlight_diameter / 10, mat=am3d.mat_glass("HeadlightGlass"))
rear_headlight = am3d.arc("RearHeadlight", (0, body_width / 4 - headlight_diameter / 2, body_height / 2 + headlight_diameter / 2), radius=headlight_diameter / 2, thickness=headlight_diameter / 10, mat=am3d.mat_glass("HeadlightGlass"))

# Move the object so that its lowest point is at z=0
body.location.z += 0.039

# Anchors
am3d.anchor("ANCHOR_FrontLeftWheel", (-body_length / 4, -body_width / 4, wheel_radius))
am3d.anchor("ANCHOR_FrontRightWheel", (-body_length / 4, body_width / 4, wheel_radius))
am3d.anchor("ANCHOR_RearLeftWheel", (body_length / 4, -body_width / 4, wheel_radius))
am3d.anchor("ANCHOR_RearRightWheel", (body_length / 4, body_width / 4, wheel_radius))

# Finish
am3d.finish()