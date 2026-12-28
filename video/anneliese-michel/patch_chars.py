import pathlib

p = pathlib.Path(r"D:\Anim\video\anneliese-michel\build_character_assets.py")
txt = p.read_text(encoding="utf-8")

# 1. Warna kulit lebih hangat
txt = txt.replace("(0.76, 0.58, 0.48)", "(0.68, 0.48, 0.36)")

# 2. Majukan stola Pastor, kerah Hakim, dan kemeja Dokter agar tidak tenggelam
txt = txt.replace("(-0.075, -0.11, 1.05)", "(-0.075, -0.175, 1.05)")
txt = txt.replace("(0.075, -0.11, 1.05)", "(0.075, -0.175, 1.05)")
txt = txt.replace("(0, -0.13, 1.32)", "(0, -0.185, 1.32)")
txt = txt.replace("(0, -0.125, 1.28)", "(0, -0.175, 1.28)")

# 3. Ganti kacamata Dokter jadi bingkai tipis berlubang (torus)
old_glass = '''        part_cyl(f"{name}_GlassL", (-0.042, -0.115, 1.595), 0.026, 0.008, m_glass, root, col, (math.radians(90), 0, 0))
        part_cyl(f"{name}_GlassR", (0.042, -0.115, 1.595), 0.026, 0.008, m_glass, root, col, (math.radians(90), 0, 0))'''
new_glass = '''        for gn, gx in (("L", -0.04), ("R", 0.04)):
            bpy.ops.mesh.primitive_torus_add(major_segments=28, minor_segments=12, major_radius=0.024, minor_radius=0.004, location=(gx, -0.118, 1.595), rotation=(math.radians(90), 0, 0))
            go = bpy.context.active_object; go.name = f"{name}_Glass{gn}"; go.data.materials.append(m_glass); smooth(go); go.parent = root; link_to_col(go, col)
        part_box(f"{name}_GlassBridge", (0.0, -0.118, 1.595), (0.032, 0.006, 0.006), m_glass, root, col)'''
txt = txt.replace(old_glass, new_glass)

# 4. Sambungkan bahu & siku dengan sendi bulat agar lengan tidak mengambang
old_arms = '''    for s, side in (("L", -1), ("R", 1)):
        part_cyl(f"{name}_UpperArm_{s}", (side * 0.23, 0, 1.20), 0.052, 0.30, m_top, root, col, (0, side * 0.14, 0))
        part_cyl(f"{name}_ForeArm_{s}", (side * 0.255, -0.02, 0.94), 0.044, 0.26, m_top, root, col, (0.14, side * 0.06, 0))
        part_sphere(f"{name}_Hand_{s}", (side * 0.26, -0.04, 0.79), (0.036, 0.045, 0.055), m_skin, root, col)'''
new_arms = '''    for s, side in (("L", -1), ("R", 1)):
        part_sphere(f"{name}_ShJoint_{s}", (side * 0.195, 0, 1.355), (0.058, 0.058, 0.058), m_top, root, col)
        part_cyl(f"{name}_UpperArm_{s}", (side * 0.215, 0, 1.21), 0.048, 0.28, m_top, root, col, (0, side * 0.10, 0))
        part_sphere(f"{name}_ElbJoint_{s}", (side * 0.23, -0.008, 1.07), (0.046, 0.046, 0.046), m_top, root, col)
        part_cyl(f"{name}_ForeArm_{s}", (side * 0.238, -0.025, 0.94), 0.041, 0.25, m_top, root, col, (0.12, side * 0.04, 0))
        part_sphere(f"{name}_Hand_{s}", (side * 0.242, -0.042, 0.80), (0.035, 0.044, 0.054), m_skin, root, col)'''
txt = txt.replace(old_arms, new_arms)

p.write_text(txt, encoding="utf-8")
print("[OK] build_character_assets.py berhasil dipatch ke v2.")
