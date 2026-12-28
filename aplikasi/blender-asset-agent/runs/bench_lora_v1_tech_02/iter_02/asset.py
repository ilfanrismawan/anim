import am3d
import math

root = am3d.new_asset("Laptop")

# Laptop dimensions
laptop_width = 0.45
laptop_height = 0.28
laptop_depth = 0.25
screen_thickness = 0.015
lid_thickness = 0.01
keyboard_thickness = 0.02
battery_thickness = 0.01

# Materials
base_mat = am3d.mat_wood("BaseWood", grain_axis="Z")
lid_mat = am3d.mat_metal("LidMetal", color=(0.8, 0.8, 0.82), brushed=True)
screen_mat = am3d.mat_glass("ScreenGlass", tint=(0.9, 0.95, 1.0))
keyboard_mat = am3d.mat_plastic("KeyboardPlastic", color=(0.8, 0.1, 0.1), rough=0.35)
battery_mat = am3d.mat_concrete("BatteryConcrete", color=(0.5, 0.49, 0.47))

# Base
base = am3d.box("Base", (laptop_width, laptop_height, laptop_depth), loc=(0, 0, 0), mat=base_mat, bevel=0.002)

# Lid
lid_angle = math.radians(110)
lid_x = laptop_width / 2 * math.cos(lid_angle)
lid_y = laptop_height / 2 * math.sin(lid_angle)
lid_z = laptop_depth + lid_thickness
lid = am3d.box("Lid", (lid_x, lid_y, lid_z), loc=(0, 0, laptop_depth), mat=lid_mat, bevel=0.002)

# Screen
screen_x = laptop_width - 2 * screen_thickness
screen_y = laptop_height - 2 * screen_thickness
screen_z = screen_thickness
screen = am3d.box("Screen", (screen_x, screen_y, screen_z), loc=(0, 0, lid_depth + screen_thickness / 2), mat=screen_mat, bevel=0.001)

# Keyboard
keyboard_x = laptop_width - 2 * keyboard_thickness
keyboard_y = keyboard_thickness
keyboard_z = laptop_height - 2 * keyboard_thickness
keyboard = am3d.box("Keyboard", (keyboard_x, keyboard_y, keyboard_z), loc=(0, 0, lid_depth + screen_thickness + keyboard_thickness / 2), mat=keyboard_mat, bevel=0.001)

# Battery
battery_x = battery_thickness
battery_y = laptop_height - 2 * battery_thickness
battery_z = laptop_width - 2 * battery_thickness
battery = am3d.box("Battery", (battery_x, battery_y, battery_z), loc=(-laptop_width / 2 + battery_thickness / 2, 0, lid_depth + screen_thickness + keyboard_thickness + battery_thickness / 2), mat=battery_mat, bevel=0.001)

# Attachments
am3d.anchor("ANCHOR_Screen", (0, 0, lid_depth + screen_thickness))
am3d.anchor("ANCHOR_Keyboard", (0, 0, lid_depth + screen_thickness + keyboard_thickness))
am3d.anchor("ANCHOR_Battery", (-laptop_width / 2 + battery_thickness / 2, 0, lid_depth + screen_thickness + keyboard_thickness + battery_thickness))

# Finish
am3d.finish()