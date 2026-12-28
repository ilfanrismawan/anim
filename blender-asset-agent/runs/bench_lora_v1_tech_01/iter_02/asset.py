import am3d

root = am3d.new_asset("RetroRadio")

# Dimensions
radio_w, radio_d, radio_h = 0.5, 0.4, 0.25
speaker_r, speaker_h = 0.1, 0.05
knob_d, knob_h = 0.03, 0.1

# Materials
body_mat = am3d.mat_wood("BodyWood", grain_axis="Z")
speaker_mat = am3d.mat_metal("SpeakerMetal", color=(0.8, 0.8, 0.82))
knob_mat = am3d.mat_plastic("KnobPlastic", color=(0.8, 0.1, 0.1), rough=0.35)

# Body
am3d.box("Body", (radio_w, radio_d, radio_h), loc=(0, 0, radio_h / 2), mat=body_mat, bevel=0.004)

# Speaker grille
grille_w, grille_d = radio_w - 0.02, radio_d - 0.02
am3d.box("Grille", (grille_w, grille_d, speaker_h), loc=(0, 0, radio_h / 2 + speaker_h / 2), mat=speaker_mat, bevel=0.004)

# Speaker
speaker = am3d.vessel("Speaker", radius=speaker_r, height=speaker_h, wall=0.004, base=0.006, loc=(0, 0, radio_h / 2 + speaker_h / 2), mat=speaker_mat, steps=64)

# Knobs
knob1 = am3d.arc("Knob1", center=(0, -radio_d / 2 + knob_d / 2), radius=knob_d / 2, thickness=knob_d / 4, start_deg=-90, end_deg=90, plane='XZ', mat=knob_mat, parent=root)
knob2 = am3d.arc("Knob2", center=(0, radio_d / 2 - knob_d / 2), radius=knob_d / 2, thickness=knob_d / 4, start_deg=-90, end_deg=90, plane='XZ', mat=knob_mat, parent=root)

# Anchors
am3d.anchor("ANCHOR_Knob1", (0, -radio_d / 2 + knob_d / 2), root)
am3d.anchor("ANCHOR_Knob2", (0, radio_d / 2 - knob_d / 2), root)

am3d.finish()