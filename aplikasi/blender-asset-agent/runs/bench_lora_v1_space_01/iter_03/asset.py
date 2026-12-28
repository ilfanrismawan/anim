import am3d

root = am3d.new_asset("SmallCubeSatellite")

# Define dimensions and materials
sat_size = 0.5
panel_size = (0.4, 0.1)
antenna_height = 0.2
antenna_radius = 0.02
body_mat = am3d.mat_wood("BodyWood", grain_axis="Z")
panel_mat = am3d.mat_metal("PanelMetal", color=(0.8, 0.8, 0.8))
antenna_mat = am3d.mat_plastic("AntennaPlastic", color=(0.6, 0.1, 0.1))

# Main cube
am3d.box("Cube", (sat_size, sat_size, sat_size), mat=body_mat, parent=root)

# Solar panels
for i in range(2):
    for j in range(2):
        x = (i - 0.5) * panel_size[0]
        y = (j - 0.5) * panel_size[1]
        am3d.box(f"Panel_{i}_{j}", (panel_size[0], panel_size[1], 0.01), loc=(x, y, sat_size / 2 + 0.25), mat=panel_mat, parent=root)

# Antenna
am3d.rod("Antenna", (0, 0, -sat_size / 2), (0, 0, -sat_size / 2 + antenna_height), radius=antenna_radius, mat=antenna_mat, parent=root)
am3d.arc("AntennaHandle", (0, 0, -sat_size / 2 + antenna_height), radius=antenna_radius * 1.5, thickness=antenna_radius / 4, start_deg=-90, end_deg=90, plane='YZ', mat=antenna_mat, parent=root)

# Anchors
am3d.anchor("ANCHOR_Cube", (0, 0, sat_size / 2 + 0.25))
am3d.anchor("ANCHOR_Antenna", (0, 0, -sat_size / 2 + antenna_height))

am3d.finish()