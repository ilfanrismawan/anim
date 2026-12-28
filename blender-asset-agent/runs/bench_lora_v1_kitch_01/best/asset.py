import am3d

root = am3d.new_asset("CeramicTeapot")

# Teapot body
body_mat = am3d.mat_ceramic("BodyCeramic")
teapot_body = am3d.vessel("Body", radius=0.15, height=0.25, wall=0.004, loc=(0, 0, 0), mat=body_mat)

# Teapot spout
spout_mat = am3d.mat_ceramic("SpoutCeramic")
teapot_spout = am3d.arc("Spout", center=(0.15, -0.2, 0.125), radius=0.02, thickness=0.004, start_deg=-90, end_deg=0, plane='XZ', mat=spout_mat)

# Teapot handle
handle_mat = am3d.mat_ceramic("HandleCeramic")
teapot_handle = am3d.arc("Handle", center=(0.15, -0.2, 0.1), radius=0.01, thickness=0.004, start_deg=-90, end_deg=0, plane='XZ', mat=handle_mat)

# Teapot lid
lid_mat = am3d.mat_ceramic("LidCeramic")
teapot_lid = am3d.vessel("Lid", radius=0.125, height=0.05, wall=0.004, loc=(0, 0, 0.275), mat=lid_mat)

# Attachments
am3d.anchor("ANCHOR_Spout", (0.15, -0.2, 0.125))
am3d.anchor("ANCHOR_Handle", (0.15, -0.2, 0.1))

# Finalize
am3d.finish()