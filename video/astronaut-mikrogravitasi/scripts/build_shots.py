"""Phase 7 — build one .blend per shot (scenes/shots/SHOT_XX.blend): environment, lights, 9:16 camera rig.
Static sets are LINKED (collection instances, relative paths) so source assets are never modified.
Actors that later need posing/animation (astronaut, props, ball) are APPENDED copies (source untouched).
Usage: blender -b --factory-startup --python build_shots.py -- [SHOT_01 SHOT_05 ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix, Vector
import am_common as C

deg = math.radians
PROJ = C.PROJECT
OUT = PROJ / "scenes" / "shots"
PLAN = json.loads((PROJ / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
H = PLAN.get("render_handle_frames_recommended", 6)

SUN_DIR = Vector((1.0, -0.4, 0.3)).normalized()      # must match EARTH atmosphere node "SunDir"
R_EARTH_KM, ALT_KM = 6371.0, 420.0
STATION_EXAGGERATION = 5000.0                          # orbit-scale set only (documented)
RING_TILT = deg(28)
STATION_THETA = deg(-38)


# --------------------------------------------------------------------------- helpers
def new_shot_file(shot_id):
    C.reset()
    sc = bpy.context.scene
    sc.name = shot_id
    path = OUT / f"{shot_id}.blend"
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))     # saved first so library paths can be relative
    s = SHOTS[shot_id]
    n = s["duration_frames"]
    sc.frame_start, sc.frame_end = 1, n + 2 * H
    sc.render.fps = 30
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.use_stamp = False
    sc.render.image_settings.file_format = "PNG"
    sc.timeline_markers.new("IN", frame=H + 1)
    sc.timeline_markers.new("OUT", frame=H + n)
    sc["shot_id"] = shot_id
    sc["narration"] = s["narration"]
    sc["edit_frames"] = f"{H + 1}-{H + n} (handles {H} each side)"
    sc["master_timeline_frames"] = f'{s["start_frame"]}-{s["end_frame"]}'
    sc["overlay_policy"] = "No text/labels/subtitles in render; editorial finishing in CapCut only"
    return sc, path


def lib_path(asset_file):
    return str(PROJ / "assets" / asset_file)


def link_collections(asset_file, names):
    with bpy.data.libraries.load(lib_path(asset_file), link=True, relative=True) as (src, dst):
        missing = [n for n in names if n not in src.collections]
        assert not missing, f"{asset_file}: missing collections {missing}"
        dst.collections = list(names)
    return {c.name: c for c in dst.collections}


def append_collection(asset_file, name, target):
    with bpy.data.libraries.load(lib_path(asset_file), link=False) as (src, dst):
        dst.collections = [name]
    c = dst.collections[0]
    target.children.link(c)
    return c


def instance(coll, name, target, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = coll
    e.location, e.rotation_euler = loc, rot
    e.scale = (scale, scale, scale)
    target.objects.link(e)
    return e


def place(root_name, coll, loc, rot=(0, 0, 0), scale=1.0, pivot_offset=(0, 0, 0)):
    """Parent an appended asset root to a shot-level placement empty (non-destructive)."""
    root = bpy.data.objects[root_name]
    p = bpy.data.objects.new(f"PLACE_{root_name}", None)
    p.empty_display_size = 0.2
    coll.objects.link(p)
    p.location, p.rotation_euler, p.scale = loc, rot, (scale,) * 3
    root.parent = p
    root.location = Vector(pivot_offset)
    return p


def earth_adapter(coll, loc, scale, rot, atmo):
    """Local appended copy of earth_stylized (source file untouched). Shot-local changes only:
    transform, atmo_strength, and visible_shadow=False (Earth-scale self-shadow acne made the surface black)."""
    c = append_collection("earth_stylized.blend", "EARTH_stylized", coll)
    root = bpy.data.objects["EARTH_Root"]
    root.location, root.rotation_euler, root.scale = loc, rot, (scale,) * 3
    root["atmo_strength"] = atmo
    for n in ("EARTH_Surface", "EARTH_Clouds", "EARTH_Atmosphere"):
        bpy.data.objects[n].visible_shadow = False
    root["adapter"] = "phase7 local copy of assets/earth_stylized.blend; no shadow casting; per-set transform"
    return root


def world(sc, stars=0.0, color=(0.004, 0.005, 0.009), strength=1.0):
    w = bpy.data.worlds.new(f"WORLD_{sc.name}")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    if stars > 0:
        out = nt.nodes["World Output"]
        tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, 300))
        vo = C.node(nt, "ShaderNodeTexVoronoi", "Stars", (-700, 300), Scale=380.0)
        vo.feature = "F1"
        nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
        r = C.ramp(nt, [(0.0, (1, 1, 1)), (0.045, (0, 0, 0))], "StarSize", (-450, 350))
        nt.links.new(vo.outputs["Distance"], r.inputs["Fac"])
        sep = C.node(nt, "ShaderNodeSeparateColor", loc=(-450, 100))
        nt.links.new(vo.outputs["Color"], sep.inputs[0])
        g = C.ramp(nt, [(0.55, (0, 0, 0)), (1.0, (1, 1, 1))], "StarGate", (-250, 100))
        nt.links.new(sep.outputs[0], g.inputs["Fac"])
        mul = C.node(nt, "ShaderNodeMix", loc=(-50, 250)); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        nt.links.new(r.outputs["Color"], mul.inputs[6]); nt.links.new(g.outputs["Color"], mul.inputs[7])
        em = C.node(nt, "ShaderNodeEmission", loc=(150, 250))
        nt.links.new(mul.outputs[2], em.inputs["Color"])
        em.inputs["Strength"].default_value = stars
        add = C.node(nt, "ShaderNodeAddShader", loc=(350, 100))
        nt.links.new(bg.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    return w


def sun(coll, name, direction, energy, color=(1, 1, 1), angle=0.5):
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.color, d.angle = energy, color, deg(angle)
    o = bpy.data.objects.new(name, d)
    coll.objects.link(o)
    o.rotation_euler = Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()
    return o


def area(coll, name, loc, target, energy, size=1.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    coll.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera_rig(sc, coll, keys, lens, clip=(0.05, 500.0), dof=None, sensor=36.0):
    """keys: list of (frame, cam_loc, target_loc). Track-To target empty; Bezier eased keys."""
    sid = sc.name
    cd = bpy.data.cameras.new(f"CAM_{sid}")
    cd.lens, cd.sensor_width, cd.sensor_fit = lens, sensor, "HORIZONTAL"
    cd.clip_start, cd.clip_end = clip
    cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    coll.objects.link(cam)
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None)
    tgt.empty_display_type = "SPHERE"; tgt.empty_display_size = 0.1
    coll.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, cl, tl in keys:
        cam.location, tgt.location = cl, tl
        if len(keys) > 1:
            cam.keyframe_insert("location", frame=f)
            tgt.keyframe_insert("location", frame=f)
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_object = bpy.data.objects[dof[0]]
        cd.dof.aperture_fstop = dof[1]
    sc.camera = cam
    cam["lens_mm"] = lens
    cam["move"] = SHOTS[sid]["camera_move"]
    return cam, tgt


def ends(sc):
    return 1, sc.frame_end


# --------------------------------------------------------------------------- sets
def set_cabin(sc):
    coll_set = C.collection("SET_Cabin"); coll_act = C.collection("ACTORS"); coll_cam = C.collection("CAMERA_LIGHTS")
    names = ["CABIN_Wall_Deck", "CABIN_Wall_Overhead", "CABIN_Wall_Port", "CABIN_Wall_Starboard",
             "CABIN_Ends", "CABIN_Lights", "CABIN_Shell"]
    cols = link_collections("station_cabin_interior.blend", names)
    for n in names:
        instance(cols[n], f"SETI_{n}", coll_set)
    world(sc, color=(0.02, 0.022, 0.026), strength=0.6)
    area(coll_cam, "LGT_CabinFill", (-3.0, -0.4, 0.5), (1.0, 0, 0), 25, size=1.2, color=(0.9, 0.95, 1.0))
    append_collection("astronaut_generic.blend", "ASTRO_generic", coll_act)
    append_collection("floating_objects.blend", "PROPS_floating", coll_act)
    return coll_set, coll_act, coll_cam


def set_elevator(sc, front_wall=False):
    coll_set = C.collection("SET_Elevator"); coll_act = C.collection("ACTORS"); coll_cam = C.collection("CAMERA_LIGHTS")
    names = ["ELEV_Car", "ELEV_Shaft", "ELEV_SideWallL"] + (["ELEV_FrontWall"] if front_wall else [])
    cols = link_collections("elevator_analogy_set.blend", names)
    for n in names:
        instance(cols[n], f"SETI_{n}", coll_set)
    world(sc, color=(0.006, 0.007, 0.01), strength=1.0)
    area(coll_cam, "LGT_ShaftRim", (0.0, -2.5, 9.5), (0, 0, 5), 60, size=2.0, color=(0.7, 0.8, 1.0))
    area(coll_cam, "LGT_FrontSoft", (1.2, -3.0, 5.6), (0, 0, 5), 18, size=1.5, color=(1.0, 0.95, 0.9))
    append_collection("astronaut_generic.blend", "ASTRO_generic", coll_act)
    append_collection("ball.blend", "BALL", coll_act)
    return coll_set, coll_act, coll_cam


def set_near_orbit(sc):
    """Meters. Station at origin, Earth instance scaled x1e6 (1 BU = 1000 km) placed 420 km below."""
    coll_set = C.collection("SET_NearOrbit"); coll_cam = C.collection("CAMERA_LIGHTS")
    s = link_collections("orbital_station_generic.blend", ["STATION_generic"])["STATION_generic"]
    earth_adapter(coll_set, loc=(0, 0, -(R_EARTH_KM + ALT_KM) * 1000.0), scale=1e6, rot=deg3(-80, 0, 200), atmo=0.35)
    carrier = bpy.data.objects.new("ORBIT_Carrier", None)
    carrier.empty_display_type = "ARROWS"; carrier.empty_display_size = 10
    coll_set.objects.link(carrier)
    carrier["note"] = "Station + camera ride this empty; Earth stays fixed (true scale)."
    st = instance(s, "SETI_Station", coll_set)
    st.parent = carrier
    world(sc, stars=1.2, color=(0.0, 0.0, 0.0), strength=1.0)
    sun(coll_cam, "LGT_Sun", SUN_DIR, 4.5)
    sun(coll_cam, "LGT_Earthshine", (0, 0, -1), 0.35, color=(0.55, 0.7, 1.0), angle=60)
    sc.view_settings.exposure = -0.3
    return coll_set, carrier, coll_cam


def ring_frame():
    """Orbit-scale frame (BU): ring tilted about X; returns station pos P, tangent T, outward N, ring normal B."""
    R = Matrix.Rotation(RING_TILT, 3, "X")
    r = R_EARTH_KM / 1000 + ALT_KM / 1000
    P = R @ Vector((math.cos(STATION_THETA), math.sin(STATION_THETA), 0)) * r
    T = (R @ Vector((-math.sin(STATION_THETA), math.cos(STATION_THETA), 0))).normalized()
    N = P.normalized()
    B = (R @ Vector((0, 0, 1))).normalized()
    return P, T, N, B, r


def set_orbit_scale(sc, ring=True, exaggeration=STATION_EXAGGERATION):
    """BU = 1000 km. Earth at origin, true-scale altitude, station exaggerated x5000 (stylized marker)."""
    coll_set = C.collection("SET_OrbitScale"); coll_cam = C.collection("CAMERA_LIGHTS")
    s = link_collections("orbital_station_generic.blend", ["STATION_generic"])["STATION_generic"]
    earth_adapter(coll_set, loc=(0, 0, 0), scale=1.0, rot=deg3(0, 0, 0), atmo=1.0)
    P, T, N, B, r = ring_frame()
    st = instance(s, "SETI_Station", coll_set, loc=P, scale=1e-6 * exaggeration)
    rot = Matrix((T, N.cross(T), N)).transposed()            # columns: X=velocity, Y, Z=outward (-Z nadir)
    st.rotation_euler = rot.to_euler()
    st["scale_exaggeration"] = f"x{exaggeration:.0f} (true size would be invisible)"
    if ring:
        bpy.ops.curve.primitive_bezier_circle_add(radius=r)
        og = bpy.context.active_object
        og.name = "ORBIT_PathRing"
        C._link(og, coll_set)
        og.rotation_euler = (RING_TILT, 0, 0)
        og.data.bevel_depth = 0.0028
        og.data.resolution_u = 64
        C.assign(og, C.principled("MAT_OrbitPathRing", (1, 1, 1), emit=(0.65, 0.82, 1.0), emit_strength=2.5))
        og.visible_shadow = False
        og["note"] = "3D path line = conceptual orbit visualization (diegetic mechanism, not a 2D overlay)"
    world(sc, stars=1.5, color=(0.0, 0.0, 0.0), strength=1.0)
    sun(coll_cam, "LGT_Sun", SUN_DIR, 4.5)
    sc.view_settings.exposure = -0.2
    return coll_set, coll_cam, (P, T, N, B, r)


# --------------------------------------------------------------------------- shots
def deg3(a, b, c):
    return (deg(a), deg(b), deg(c))


COM = (0, 0, -0.95)   # astronaut root offset so PLACE empty sits near the body's centre of mass


def shot_01():
    sc, path = new_shot_file("SHOT_01")
    cs, ca, cc = set_cabin(sc)
    place("ASTRO_Root", ca, (0.35, 0.05, 0.0), deg3(12, -18, -68), pivot_offset=COM)
    place("PROP_Pen_Root", ca, (1.3, -0.4, 0.45), deg3(20, 35, 60), pivot_offset=(0.25, 0, 0))
    place("PROP_Notebook_Root", ca, (1.7, 0.38, -0.25), deg3(35, -20, 15))
    place("PROP_WaterBlob_Root", ca, (0.95, 0.45, 0.5), pivot_offset=(-0.25, 0, 0))
    camera_rig(sc, cc, [(1, (-2.0, -0.42, -0.2), (0.5, 0.05, 0.05))], 18, clip=(0.02, 60))
    return sc, path


def shot_05():
    sc, path = new_shot_file("SHOT_05")
    cs, ca, cc = set_cabin(sc)
    place("ASTRO_Root", ca, (0.15, 0.0, 0.2), deg3(8, 0, 90), pivot_offset=COM)
    place("PROP_Pen_Root", ca, (1.5, 0.3, -0.5), deg3(10, 60, 20), pivot_offset=(0.25, 0, 0))
    place("PROP_Notebook_Root", ca, (3.2, -0.3, 0.3), deg3(10, 20, 40))
    place("PROP_WaterBlob_Root", ca, (3.0, 0.4, -0.2), pivot_offset=(-0.25, 0, 0))
    camera_rig(sc, cc, [(1, (-0.85, -0.4, 0.62), (1.5, 0.05, -0.95))], 20, clip=(0.02, 60))
    return sc, path


def shot_10():
    sc, path = new_shot_file("SHOT_10")
    cs, ca, cc = set_cabin(sc)
    place("ASTRO_Root", ca, (0.4, 0.0, -0.05), deg3(-8, 12, 125), pivot_offset=COM)
    place("PROP_Pen_Root", ca, (1.15, -0.4, 0.35), deg3(40, 10, 70), pivot_offset=(0.25, 0, 0))
    place("PROP_Notebook_Root", ca, (0.95, 0.45, -0.45), deg3(25, 40, -30))
    place("PROP_WaterBlob_Root", ca, (1.45, 0.15, 0.15), pivot_offset=(-0.25, 0, 0))
    camera_rig(sc, cc, [(1, (1.95, 0.5, 0.45), (0.55, -0.05, -0.1))], 20, clip=(0.02, 60))
    return sc, path


def shot_15():
    sc, path = new_shot_file("SHOT_15")
    cs, ca, cc = set_cabin(sc)
    place("ASTRO_Root", ca, (0.2, 0.05, 0.15), deg3(-15, 10, 55), pivot_offset=COM)
    place("PROP_Pen_Root", ca, (1.0, -0.45, 0.5), deg3(10, 80, 0), pivot_offset=(0.25, 0, 0))
    place("PROP_Notebook_Root", ca, (-1.4, 0.4, 0.4), deg3(60, 10, 10))
    place("PROP_WaterBlob_Root", ca, (0.95, 0.3, -0.3), pivot_offset=(-0.25, 0, 0))
    camera_rig(sc, cc, [(1, (1.7, -0.45, -0.68), (0.25, 0.1, 0.25))], 18, clip=(0.02, 60))
    return sc, path


def shot_16():
    sc, path = new_shot_file("SHOT_16")
    cs, ca, cc = set_cabin(sc)
    place("ASTRO_Root", ca, (0.0, 0.25, -0.5), deg3(0, 0, 0), pivot_offset=COM)
    place("PROP_WaterBlob_Root", ca, (0.0, -0.22, 0.2), pivot_offset=(-0.25, 0, 0))
    place("PROP_Pen_Root", ca, (-0.12, -0.42, 0.38), deg3(15, 30, 10), pivot_offset=(0.25, 0, 0))
    place("PROP_Notebook_Root", ca, (-0.9, -0.35, 0.55), deg3(25, 40, -30))
    a, b = ends(sc)
    camera_rig(sc, cc, [(a, (0.5, -0.38, 0.22), (0.0, -0.14, 0.19)), (b, (1.15, -0.42, 0.26), (0.0, -0.14, 0.19))], 50,
               clip=(0.01, 40), dof=("PLACE_PROP_WaterBlob_Root", 2.8))
    return sc, path


def shot_06():
    sc, path = new_shot_file("SHOT_06")
    cs, ca, cc = set_elevator(sc)
    place("ASTRO_Root", ca, (-0.15, 0.1, 4.82), deg3(0, 0, -15), scale=0.8, pivot_offset=COM)
    place("BALL_Root", ca, (0.33, -0.18, 5.0))
    a, b = ends(sc)
    camera_rig(sc, cc, [(a, (-0.8, -2.35, 5.0), (0.0, 0.0, 4.95)), (b, (0.4, -2.35, 5.0), (0.05, 0.0, 4.95))], 28,
               clip=(0.05, 60))
    return sc, path


def shot_07():
    sc, path = new_shot_file("SHOT_07")
    cs, ca, cc = set_elevator(sc)
    place("ASTRO_Root", ca, (-0.15, 0.1, 4.82), deg3(0, 0, -15), scale=0.8, pivot_offset=COM)
    place("BALL_Root", ca, (0.33, -0.18, 5.0))
    camera_rig(sc, cc, [(1, (0.62, -1.25, 5.3), (0.18, -0.08, 4.72))], 35, clip=(0.02, 60))
    return sc, path


def shot_08():
    sc, path = new_shot_file("SHOT_08")
    cs, ca, cc = set_elevator(sc)
    place("ASTRO_Root", ca, (-0.15, 0.1, 4.82), deg3(0, 0, -15), scale=0.8, pivot_offset=COM)
    place("BALL_Root", ca, (0.33, -0.18, 5.0))
    a, b = ends(sc)
    camera_rig(sc, cc, [(a, (0.0, -2.3, 5.1), (0.0, 0.0, 5.05)), (b, (0.0, -10.5, 6.6), (0.0, 0.0, 6.4))], 30,
               clip=(0.05, 80))
    return sc, path


def shot_02():
    sc, path = new_shot_file("SHOT_02")
    cs, carrier, cc = set_near_orbit(sc)
    a, b = ends(sc)
    camera_rig(sc, cc, [(a, (56, -8, 10), (0, 0, -2)), (b, (37, -5, 7), (0, 0, -1))], 28, clip=(0.5, 3e7))
    return sc, path


def shot_03():
    sc, path = new_shot_file("SHOT_03")
    cs, carrier, cc = set_near_orbit(sc)
    camera_rig(sc, cc, [(1, (-36, -30, 26), (0, 0, -6))], 24, clip=(0.5, 3e7))
    return sc, path


def shot_11():
    sc, path = new_shot_file("SHOT_11")
    cs, carrier, cc = set_near_orbit(sc)
    a, b = ends(sc)
    v = 7660.0                                    # m/s, approx ISS-class orbital speed (NASA)
    TIME_LAPSE = 60.0                             # user-approved exaggeration so forward motion reads on screen
    dur = (b - a) / 30.0
    # Equivalent relative motion without huge coordinates: station + camera stay at the origin and the
    # Earth turns under them about its own centre (angle = v * t * TIME_LAPSE / orbit radius).
    r_orbit = (R_EARTH_KM + ALT_KM) * 1000.0
    ang = v * dur * TIME_LAPSE / r_orbit
    earth = bpy.data.objects["EARTH_Root"]
    pivot = bpy.data.objects.new("ORBIT_EarthTurn", None)
    pivot.empty_display_type = "ARROWS"; pivot.empty_display_size = 1e5
    cs.objects.link(pivot)
    pivot.location = earth.location.copy()
    earth.parent = pivot
    earth.location = (0, 0, 0)
    prefs = bpy.context.preferences.edit
    old_interp = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"          # constant orbital speed, no easing
    pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert("rotation_euler", frame=a)
    pivot.rotation_euler = (0, -ang, 0); pivot.keyframe_insert("rotation_euler", frame=b)  # surface slides toward -X
    prefs.keyframe_new_interpolation_type = old_interp
    cam, tgt = camera_rig(sc, cc, [(1, (-8, -17, -11), (8, 0, -4.0))], 18, clip=(0.5, 3e7))
    cam.parent = carrier; tgt.parent = carrier
    carrier["speed_mps"] = v
    pivot["time_lapse"] = TIME_LAPSE
    pivot["note"] = f"Time-lapse x{TIME_LAPSE:.0f} (stylized): Earth turns {math.degrees(ang):.2f} deg over the shot"
    sc["time_lapse"] = f"x{TIME_LAPSE:.0f}"
    return sc, path


def shot_13():
    sc, path = new_shot_file("SHOT_13")
    cs, carrier, cc = set_near_orbit(sc)
    camera_rig(sc, cc, [(1, (-42, -6, 48), (12, 0, -22))], 22, clip=(0.5, 3e7))
    return sc, path


def shot_17():
    sc, path = new_shot_file("SHOT_17")
    cs, carrier, cc = set_near_orbit(sc)
    camera_rig(sc, cc, [(1, (30, -37, 15), (0, 0, -3))], 26, clip=(0.5, 3e7))
    return sc, path


def orbit_cam(P, T, N, B, local):
    """local = (t, n, b) offsets in the station's orbital frame -> world BU."""
    return P + T * local[0] + N * local[1] + B * local[2]


def shot_04():
    sc, path = new_shot_file("SHOT_04")
    cs, cc, (P, T, N, B, r) = set_orbit_scale(sc)
    a, b = ends(sc)
    look = P - N * 0.12
    c0 = orbit_cam(P, T, N, B, (-0.32, 0.03, 0.62))
    c1 = orbit_cam(P, T, N, B, (-0.08, 0.03, 0.66))
    camera_rig(sc, cc, [(a, c0, look), (b, c1, look)], 45, clip=(0.0005, 300))
    return sc, path


def shot_09():
    sc, path = new_shot_file("SHOT_09")
    cs, cc, (P, T, N, B, r) = set_orbit_scale(sc)
    a, b = ends(sc)
    c0 = orbit_cam(P, T, N, B, (-0.28, 0.1, 0.22))
    iso = (Vector((0, 0, 0)) + (N * 0.55 + B * 0.6 - T * 0.58).normalized() * 24.0)
    camera_rig(sc, cc, [(a, c0, P), (b, iso, Vector((0, 0, 0)))], 35, clip=(0.0005, 300))
    return sc, path


def shot_12():
    sc, path = new_shot_file("SHOT_12")
    cs, cc, (P, T, N, B, r) = set_orbit_scale(sc, exaggeration=15000.0)
    a, b = ends(sc)
    side = (SUN_DIR - B * SUN_DIR.dot(B)).normalized()
    side = (Matrix.Rotation(deg(-40), 3, B) @ side).normalized()      # day side, terminator just visible
    low = side * 21.0 + B * 1.5
    high = (side * 0.55 + B * 0.85).normalized() * 21.0
    camera_rig(sc, cc, [(a, low, Vector((0, 0, 0))), (b, high, Vector((0, 0, 0)))], 35, clip=(0.0005, 300))
    return sc, path


def shot_14():
    sc, path = new_shot_file("SHOT_14")
    cs, cc, (P, T, N, B, r) = set_orbit_scale(sc, exaggeration=15000.0)
    a, b = ends(sc)
    focus = P * 0.93
    d0 = (N * 0.5 + T * 0.6 + B * 0.5).normalized() * 8.5
    d1 = (N * 0.5 + T * 0.35 + B * 0.65).normalized() * 8.5
    camera_rig(sc, cc, [(a, focus + d0, focus), (b, focus + d1, focus)], 35, clip=(0.0005, 300))
    return sc, path


def shot_18():
    sc, path = new_shot_file("SHOT_18")
    cs, cc, (P, T, N, B, r) = set_orbit_scale(sc)
    a, b = ends(sc)
    c0 = orbit_cam(P, T, N, B, (0.9, 0.35, -0.6))
    far = (N * 0.6 + T * 0.35 - B * 0.35).normalized() * 22.0
    camera_rig(sc, cc, [(a, c0, P), (b, far, Vector((0, 0, -1.6)))], 35, clip=(0.0005, 300))
    return sc, path


BUILDERS = {f"SHOT_{int(k[-2:]):02d}": v for k, v in globals().items() if k.startswith("shot_") and callable(v)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or sorted(BUILDERS)
    for sid in ids:
        sc, path = BUILDERS[sid]()
        sc.frame_set(sc.frame_start + (sc.frame_end - sc.frame_start) // 2)
        bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=True, compress=True)
        print("SHOT_SAVED", sid, path, "frames", sc.frame_start, sc.frame_end)


main()
