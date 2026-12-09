"""Extra framings for polish_after (in addition to the same-camera set). Improved composition, not the original cameras."""
EXTRA = {
    "duo_exterior": [
        ("extra_duo_hingestrip_open", {"fold": 0}, (0.0, -0.10, 0.12), (0, 0, 0.0), 45),
        ("extra_duo_hingestrip_half", {"fold": 0.5}, (0.0, -0.12, 0.10), (0, 0, 0.01), 45),
        ("extra_duo_hingestrip_closed", {"fold": 1}, (0.0, -0.10, 0.12), (0, 0, 0.0), 45),
        ("extra_duo_glow_default", {"fold": 0, "inner_glow": 1.2}, (0.0, -0.20, 0.30), (0, 0, 0), 40),
        ("extra_duo_glow_max", {"fold": 0, "inner_glow": 10}, (0.0, -0.20, 0.30), (0, 0, 0), 40),
    ],
    "fold_layers_concept": [
        ("extra_layers_flat_close", {"fold": 0}, (1.0, -3.0, 1.1), (0.9, 0, 0.0), 55),
        ("extra_layers_half_close", {"fold": 0.5}, (1.0, -3.2, 1.0), (0.6, 0, 0.5), 45),
        ("extra_layers_folded_close", {"fold": 1}, (1.2, -3.2, 1.2), (0.5, 0, 0.9), 45),
        ("extra_layers_folded_glow0", {"fold": 1, "adhesive_glow": 0.0, "panel_glow": 0.0}, (1.2, -3.2, 1.2), (0.5, 0, 0.9), 45),
    ],
    "hinge_concept": [
        ("extra_hinge_gears_open", {"fold": 0}, (0.6, -2.6, 1.4), (0, -1.33, 0.05), 45),
        ("extra_hinge_gears_half", {"fold": 0.5}, (0.6, -2.6, 1.4), (0, -1.33, 0.1), 45),
        ("extra_hinge_gears_closed", {"fold": 1}, (0.6, -2.6, 1.4), (0, -1.33, 0.05), 45),
        ("extra_hinge_front_open", {"fold": 0}, (0.0, -5.5, 2.4), (0, 0, 0.0), 35),
        ("extra_hinge_flat_side", {"fold": 0}, (0.0, -6.0, 0.0), (0, 0, 0.0), 60),
    ],
}
