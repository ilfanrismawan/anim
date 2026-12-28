import am3d
root = am3d.new_asset("Mug")
glaze = am3d.mat_ceramic("Glaze", "#F2D9B5")
accent = am3d.mat_ceramic("Accent", "#B5533C")
R, H = 0.04, 0.10
body = am3d.vessel("Body", radius=R, height=H, wall=0.004, top_scale=1.03, mat=glaze)
band = am3d.torus("Band", R * 1.03, 0.0025, loc=(0, 0, H - 0.008), mat=accent)
handle = am3d.arc("Handle", (R * 1.015, 0, H * 0.52), radius=0.026, thickness=0.0055, start_deg=-90, end_deg=90, plane="XZ", mat=glaze)
am3d.anchor("ANCHOR_Handle", (R + 0.03, 0, H * 0.52))
am3d.finish()
