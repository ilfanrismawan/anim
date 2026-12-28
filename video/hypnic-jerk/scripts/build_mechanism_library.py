import os
import math
import bpy
import bmesh

PROJECT_DIR = r"D:\Anim\video\hypnic-jerk"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
QA_DIR = os.path.join(PROJECT_DIR, "qa")
BLEND_OUT = os.path.join(ASSETS_DIR, "mechanism_library.blend")
QA_PNG_OUT = os.path.join(QA_DIR, "mechanism_lineup.png")
FPS = 60
USE_VOLUME_HAZE = False

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.1

    world = bpy.data.worlds.new("World_Mech_Studio")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.035, 0.042, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 0.5
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def make_clay_mat(name, color, roughness=0.68, sss=0.0, bump_str=0.045, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None: mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if sss > 0:
        set_input_safe(bsdf, ["Subsurface Weight", "Subsurface"], sss)
        set_input_safe(bsdf, ["Subsurface Scale"], 0.015)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 35.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=2.2):
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None: mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    set_input_safe(bsdf, ["Emission Color", "Emission"], (*color, 1.0))
    set_input_safe(bsdf, ["Emission Strength"], strength)
    bsdf.inputs["Roughness"].default_value = 0.20
    return mat


def add_subsurf(obj, level=2):
    m = obj.modifiers.new("Subsurf", "SUBSURF")
    m.levels = level
    m.render_levels = level
    for p in obj.data.polygons:
        p.use_smooth = True


def add_bevel(obj, width=0.015, segments=3):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segments
    for p in obj.data.polygons:
        p.use_smooth = True


def make_root(name, loc, col):
    r = bpy.data.objects.new(name, None)
    r.location = loc
    link_to_col(r, col)
    return r


def add_curve_tube(name, points, radius, mat, col, parent):
    cdata = bpy.data.curves.new(name, type="CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = radius
    cdata.bevel_resolution = 6
    cdata.use_fill_caps = True

    spline = cdata.splines.new("NURBS")
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True

    spline.order_u = min(4, len(points))
    spline.use_smooth = True
    obj = bpy.data.objects.new(name, cdata)
    obj.data.materials.append(mat)
    obj.parent = parent
    link_to_col(obj, col)
    return obj


# 1. BUILDING LEDGE (S01)
def build_building_ledge(loc=(-2.4, 0.0, 0.0)):
    col = make_collection("Prop_Building_Ledge")
    root = make_root("BuildingLedge_Root", loc, col)

    mat_conc = make_clay_mat("Mat_Clay_Concrete", (0.20, 0.22, 0.26), roughness=0.78, bump_str=0.06)
    mat_trim = make_clay_mat("Mat_Clay_LedgeTrim", (0.30, 0.32, 0.36), roughness=0.72, bump_str=0.04)
    mat_win = make_emissive_mat("Mat_City_Window", (1.0, 0.80, 0.42), strength=1.8)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.45))
    b = bpy.context.active_object; b.name = "Building_Block"; b.scale = (0.85, 0.65, 0.90)
    b.data.materials.append(mat_conc); add_bevel(b, 0.02, 2); b.parent = root; link_to_col(b, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.92))
    t = bpy.context.active_object; t.name = "Building_Parapet"; t.scale = (0.92, 0.72, 0.08)
    t.data.materials.append(mat_trim); add_bevel(t, 0.015, 2); t.parent = root; link_to_col(t, col)

    for row in range(3):
        for col_i in (-0.22, 0.0, 0.22):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(col_i, -0.33, 0.22 + row * 0.24))
            w = bpy.context.active_object; w.name = f"Bld_Win_{row}_{col_i:.2f}"
            w.scale = (0.12, 0.02, 0.14)
            w.data.materials.append(mat_win); w.parent = root; link_to_col(w, col)
    return root


# 2. BRAIN & CONTROL ROOM ALARM (Distinct Clay Gyri Folds + Metallic Siren Base)
def build_brain_control(loc=(-1.2, 0.0, 0.0)):
    col = make_collection("Mech_Brain_ControlRoom")
    root = make_root("BrainControl_Root", loc, col)

    mat_brain = make_clay_mat("Mat_Clay_Brain", (0.90, 0.48, 0.54), roughness=0.58, sss=0.22, bump_str=0.04)
    mat_gyri = make_clay_mat("Mat_Clay_BrainGyri", (0.94, 0.55, 0.60), roughness=0.56, sss=0.22, bump_str=0.03)
    mat_desk = make_clay_mat("Mat_Control_Console", (0.15, 0.18, 0.23), roughness=0.45, bump_str=0.02, metallic=0.3)
    mat_metal = make_clay_mat("Mat_Siren_Base", (0.12, 0.13, 0.16), roughness=0.30, bump_str=0.01, metallic=0.85)
    mat_btn_g = make_emissive_mat("Mat_Btn_Green", (0.18, 0.92, 0.38), strength=1.5)
    mat_alarm = make_emissive_mat("Mat_Alarm_Red", (0.98, 0.05, 0.03), strength=3.0)

    # Cerebral hemispheres (flattened bottom, brain proportion)
    for side, sx in (("L", -0.115), ("R", 0.115)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(sx, 0.06, 0.72))
        h = bpy.context.active_object; h.name = f"Brain_Hemi_{side}"
        h.scale = (0.125, 0.23, 0.15)
        h.data.materials.append(mat_brain); add_subsurf(h, 2)
        h.parent = root; link_to_col(h, col)

        # Wavy clay gyri folds across each hemisphere
        s = -1.0 if side == "L" else 1.0
        add_curve_tube(
            f"Brain_Gyri_Top_{side}",
            [
                (s * 0.05, -0.14, 0.76),
                (s * 0.14, -0.08, 0.85),
                (s * 0.07, 0.04, 0.88),
                (s * 0.16, 0.14, 0.84),
                (s * 0.06, 0.24, 0.74),
            ],
            0.026, mat_gyri, col, root,
        )
        add_curve_tube(
            f"Brain_Gyri_Side_{side}",
            [
                (s * 0.16, -0.12, 0.69),
                (s * 0.23, -0.02, 0.76),
                (s * 0.22, 0.09, 0.68),
                (s * 0.21, 0.20, 0.74),
            ],
            0.025, mat_gyri, col, root,
        )
        add_curve_tube(
            f"Brain_Gyri_Front_{side}",
            [
                (s * 0.04, -0.16, 0.67),
                (s * 0.13, -0.16, 0.73),
                (s * 0.19, -0.09, 0.66),
            ],
            0.023, mat_gyri, col, root,
        )

    # Cerebellum + Brainstem
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=(0.0, 0.20, 0.56))
    cb = bpy.context.active_object; cb.name = "Brain_Cerebellum"
    cb.scale = (0.14, 0.09, 0.065); cb.data.materials.append(mat_brain); add_subsurf(cb, 2); cb.parent = root; link_to_col(cb, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.05, depth=0.22, location=(0.0, 0.11, 0.48))
    stem = bpy.context.active_object; stem.name = "Brain_Stem"
    stem.data.materials.append(mat_brain); add_subsurf(stem, 2); stem.parent = root; link_to_col(stem, col)

    # Control Console Desk
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.25, 0.20))
    c = bpy.context.active_object; c.name = "Control_Console"; c.scale = (0.72, 0.30, 0.36)
    c.data.materials.append(mat_desk); add_bevel(c, 0.02, 2); c.parent = root; link_to_col(c, col)

    # Siren Metallic Base + Red Dome
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.095, depth=0.045, location=(0.0, -0.25, 0.40))
    sb = bpy.context.active_object; sb.name = "Alarm_Base"
    sb.data.materials.append(mat_metal); add_bevel(sb, 0.008, 2); sb.parent = root; link_to_col(sb, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.070, depth=0.11, location=(0.0, -0.25, 0.47))
    al = bpy.context.active_object; al.name = "Alarm_Beacon"
    al.data.materials.append(mat_alarm); add_bevel(al, 0.028, 3); al.parent = root; link_to_col(al, col)

    for bx in (-0.23, -0.15, 0.15, 0.23):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.024, location=(bx, -0.28, 0.39))
        b = bpy.context.active_object; b.name = f"Console_Btn_{bx:.2f}"
        b.data.materials.append(mat_btn_g); b.parent = root; link_to_col(b, col)
    return root


# 3. STYLIZED CLAY HEART (Single Seamless Sculpted BMesh)
def build_heart(loc=(0.0, 0.0, 0.0)):
    col = make_collection("Mech_Heart_Clay")
    root = make_root("Heart_Root", loc, col)

    mat_heart = make_clay_mat("Mat_Clay_Heart", (0.84, 0.11, 0.14), roughness=0.50, sss=0.22, bump_str=0.03)
    mat_vessel = make_clay_mat("Mat_Clay_Vessel", (0.60, 0.08, 0.13), roughness=0.54, bump_str=0.025)

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Flatten front-to-back
        y *= 0.62
        # Taper bottom into rounded heart tip
        if z < 0.0:
            t = max(0.03, (z + 1.0) ** 0.78)
            x *= t
            y *= t
        else:
            # Widen upper lobes & carve smooth V-cleft at top center
            x *= (1.0 + 0.24 * z)
            cleft = 0.34 * math.exp(-((x * 4.0) ** 2)) * (z ** 1.2)
            z -= cleft
        v.co.x = x * 0.26
        v.co.y = y * 0.24
        v.co.z = z * 0.27 + 0.50

    mesh = bpy.data.meshes.new("Heart_Clay_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    heart_obj = bpy.data.objects.new("Heart_Clay_Body", mesh)
    heart_obj.data.materials.append(mat_heart)
    add_subsurf(heart_obj, 2)
    heart_obj.parent = root
    link_to_col(heart_obj, col)

    # Top Aorta Tubes
    for vx, vz, ang in ((-0.055, 0.75, 12), (0.065, 0.73, -15)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.040, depth=0.16, location=(vx, 0.0, vz), rotation=(0, math.radians(ang), 0))
        v = bpy.context.active_object; v.name = f"Heart_Vessel_{vx:.2f}"
        v.data.materials.append(mat_vessel); add_bevel(v, 0.01, 2); v.parent = root; link_to_col(v, col)
    return root


# 4. SPINE & ELECTRIC NERVE SIGNAL (S12)
def build_spine_nerve(loc=(1.2, 0.0, 0.0)):
    col = make_collection("Mech_Spine_NervePath")
    root = make_root("SpineNerve_Root", loc, col)

    mat_bone = make_clay_mat("Mat_Clay_Bone", (0.84, 0.81, 0.74), roughness=0.68, bump_str=0.03)
    mat_nerve = make_clay_mat("Mat_Nerve_Cord", (0.20, 0.45, 0.78), roughness=0.50, bump_str=0.02)
    mat_spark = make_emissive_mat("Mat_Electric_Spark", (1.0, 0.85, 0.18), strength=3.0)

    for i in range(8):
        z = 0.12 + i * 0.115
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.095, depth=0.075, location=(0.0, 0.0, z))
        v = bpy.context.active_object; v.name = f"Vertebra_{i:02d}"
        v.data.materials.append(mat_bone); add_bevel(v, 0.018, 2); v.parent = root; link_to_col(v, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.025, depth=0.95, location=(0.0, -0.09, 0.52))
    cord = bpy.context.active_object; cord.name = "Nerve_Cord"
    cord.data.materials.append(mat_nerve); cord.parent = root; link_to_col(cord, col)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.065, location=(0.0, -0.09, 0.78))
    orb = bpy.context.active_object; orb.name = "Nerve_Impulse_Orb"
    orb.data.materials.append(mat_spark); add_subsurf(orb, 1); orb.parent = root; link_to_col(orb, col)
    return root


# 5. STYLIZED TREE BRANCH (S11)
def build_tree_branch(loc=(2.4, 0.0, 0.0)):
    col = make_collection("Prop_Tree_Branch")
    root = make_root("TreeBranch_Root", loc, col)

    mat_bark = make_clay_mat("Mat_Clay_Bark", (0.26, 0.16, 0.10), roughness=0.80, bump_str=0.07)
    mat_leaf = make_clay_mat("Mat_Clay_Foliage", (0.16, 0.38, 0.20), roughness=0.72, bump_str=0.05)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.14, depth=1.0, location=(-0.28, 0.0, 0.50))
    tr = bpy.context.active_object; tr.name = "Tree_Trunk"
    tr.data.materials.append(mat_bark); add_bevel(tr, 0.02, 2); tr.parent = root; link_to_col(tr, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.075, depth=0.82, location=(0.12, 0.0, 0.62), rotation=(0.0, math.radians(82), 0.0))
    br = bpy.context.active_object; br.name = "Tree_Branch_Main"
    br.data.materials.append(mat_bark); add_bevel(br, 0.02, 2); br.parent = root; link_to_col(br, col)

    for i, (lx, lz, sc) in enumerate(((-0.22, 0.96, 0.24), (0.05, 0.88, 0.18), (0.36, 0.72, 0.16))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1.0, location=(lx, 0.0, lz))
        lf = bpy.context.active_object; lf.name = f"Tree_Foliage_{i}"
        lf.scale = (sc, sc * 0.9, sc * 0.85); lf.data.materials.append(mat_leaf); add_subsurf(lf, 2)
        lf.parent = root; link_to_col(lf, col)
    return root


def setup_qa_studio():
    col_qa = make_collection("QA_Mech_Studio")
    mat_floor = make_clay_mat("Mat_Studio_Floor", (0.10, 0.11, 0.14), roughness=0.82, bump_str=0.02)
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object; fl.name = "QA_Floor"; fl.data.materials.append(mat_floor); link_to_col(fl, col_qa)

    def add_area(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc; lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        link_to_col(lo, col_qa)

    add_area("QA_Key", (-2.5, -3.8, 3.4), (55, 0, -28), 340.0, 2.2, (1.0, 0.94, 0.86))
    add_area("QA_Fill", (3.2, -3.2, 2.2), (68, 0, 35), 115.0, 2.8, (0.76, 0.86, 1.0))
    add_area("QA_Rim", (0.0, 3.2, 3.0), (128, 0, 0), 340.0, 2.0, (0.60, 0.78, 1.0))

    cam_d = bpy.data.cameras.new("QA_Mech_Cam")
    cam_d.lens = 32.0
    cam = bpy.data.objects.new("QA_Mech_Cam", cam_d)
    cam.location = (0.0, -7.8, 1.35)
    cam.rotation_euler = (math.radians(83), 0.0, 0.0)
    link_to_col(cam, col_qa)
    bpy.context.scene.camera = cam


def safe_render_png(filepath):
    if os.path.exists(filepath):
        os.remove(filepath)
    tmp = filepath + ".tmp.png"
    bpy.context.scene.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    if os.path.exists(tmp):
        os.replace(tmp, filepath)


def main():
    reset_scene()
    build_building_ledge()
    build_brain_control()
    build_heart()
    build_spine_nerve()
    build_tree_branch()
    setup_qa_studio()

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    safe_render_png(QA_PNG_OUT)
    print(f"[OK] Saved polished mechanism library : {BLEND_OUT}")
    print(f"[OK] Rendered QA lineup               : {QA_PNG_OUT}")


if __name__ == "__main__":
    main()

