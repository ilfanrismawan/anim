"""Phase 7 (cinematography): one self-contained scene per shot -> scenes/shot_SXX.blend (60 fps timeline).
- APPENDS only what each shot needs (asset files untouched); shot-scoped placement/lighting lives here.
- All keys are authored in SECONDS (F(t) = 1 + round(t*60)); rig Actions (30-fps authored) play via NLA, scale x2.
- Timing = shot_plan.json duration_s (VO-locked). No text/overlays (subtitles & labels are CapCut-only).
Usage: blender -b -P scripts/build_shot_scenes.py -- [S01 S02 ...]   (no ids = all shots)
"""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sz_look as LK  # noqa: E402

PROJ = LK.PROJ
A = PROJ / "assets"
FPS = LK.FPS
PLAN = json.loads((PROJ / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
NOTES = {}
deg = math.radians


def F(t):
    return 1 + int(round(t * FPS))


# ------------------------------------------------------------------ world helpers (same functions as the set builder)
def ground_z(x, y):
    return (0.9 * math.sin(x * 0.045 + 0.7) * math.cos(y * 0.038) + 0.45 * math.sin(x * 0.13 + y * 0.09)
            + 0.18 * math.sin(x * 0.41) * math.sin(y * 0.37))


def trail_xy(t):
    return Vector((-55 + 110 * t, 14 * math.sin(t * math.pi * 1.4) - 10, 0))


def trail_pt(t):
    p = trail_xy(t); p.z = ground_z(p.x, p.y) - 0.15  # trail groove
    return p


TRAIL_LEN = sum((trail_xy((k + 1) / 400) - trail_xy(k / 400)).length for k in range(400))
# hero sapling placement: ant's bite point hangs ~1 cm beside the trail (claim c12: cadavers next to trails)
BITE_LOCAL = Vector((2.87, 5.80, 25.05))  # ATT_bite_vein inside CHR_ant_dead_stalk / PROP_sapling (sapling at origin)
_tb = trail_xy(0.55) + Vector((0, 1.0, 0))
HERO_XY = Vector((_tb.x - BITE_LOCAL.x, _tb.y - BITE_LOCAL.y, 0))
HERO_ROOT = Vector((HERO_XY.x, HERO_XY.y, ground_z(HERO_XY.x, HERO_XY.y)))


def fresh(mood):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    LK.apply_look(sc, mood)
    return sc


def append(blend, colls=(), objects=(), actions=(), worlds=False, link_to_scene=True):
    with bpy.data.libraries.load(str(A / blend), link=False) as (src, dst):
        dst.collections = list(colls); dst.objects = list(objects); dst.actions = list(actions)
        if worlds:
            dst.worlds = list(src.worlds)[:1]
    if link_to_scene:
        for c in dst.collections:
            if c.name not in bpy.context.scene.collection.children:
                bpy.context.scene.collection.children.link(c)
    return dst


def rig_in(coll):
    for o in coll.all_objects:
        if o.type == "ARMATURE":
            return o


def action(name):
    if name not in bpy.data.actions:
        append("CHR_ant_actions.blend", actions=[name], link_to_scene=False)
    return bpy.data.actions[name]


def play(rig, act_name, start_s, repeat=1.0, speed=1.0, track=None):
    """Action authored at 30 fps -> NLA strip scaled to the 60-fps timeline (scale = 2/speed)."""
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = None
    act = action(act_name)
    tr = track or ad.nla_tracks.new()
    st = tr.strips.new(act_name, F(start_s), act)
    if hasattr(st, "action_slot") and act.slots:
        st.action_slot = act.slots[0]
    st.scale = (FPS / 30.0) / speed
    st.repeat = repeat
    st.extrapolation = "HOLD_FORWARD" if len(tr.strips) > 1 else "HOLD"
    return tr


def key(idb, path, pairs, interp="BEZIER"):
    """pairs: [(seconds, value)]; path like 'location' or '["prop"]'."""
    for t, v in pairs:
        if path.startswith('["'):
            idb[path[2:-2]] = v
        else:
            setattr(idb, path, v)
        idb.keyframe_insert(path, frame=F(t))
    for fc in _fcurves(idb):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out or list(getattr(act, "fcurves", []))


def gn_input(obj, name, value):
    md = [m for m in obj.modifiers if m.type == "NODES"][0]
    ident = [i.identifier for i in md.node_group.interface.items_tree if getattr(i, "in_out", "") == "INPUT" and i.name == name][0]
    getattr(md.properties.inputs, ident).value = value


def look_quat(loc, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
    return q @ Quaternion((0, 0, 1), deg(roll))


def camera(sc, sid, keys, lens=35.0, lens_keys=None, focus=None, fstop=None, clip=0.01, interp="BEZIER"):
    """keys: [(t, loc, target[, roll_deg])]. Rotation baked as quaternions (supports dutch roll)."""
    cd = bpy.data.cameras.new(f"CAM_{sid}"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
    cd.clip_start = clip; cd.clip_end = 8000; cd.lens = lens
    cam = bpy.data.objects.new(f"CAM_{sid}", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.rotation_mode = "QUATERNION"
    fo = bpy.data.objects.new(f"CAM_{sid}_Focus", None); sc.collection.objects.link(fo)
    prev = None
    for k in keys:
        t, loc, tgt = k[0], Vector(k[1]), Vector(k[2]); roll = k[3] if len(k) > 3 else 0.0
        cam.location = loc; q = look_quat(loc, tgt, roll)
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=F(t)); cam.keyframe_insert("rotation_quaternion", frame=F(t))
        fo.location = tgt; fo.keyframe_insert("location", frame=F(t))
    for fc in _fcurves(cam) + _fcurves(fo):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
    for t, mm in (lens_keys or []):
        cd.lens = mm; cd.keyframe_insert("lens", frame=F(t))
    if fstop:
        cd.dof.use_dof = True; cd.dof.focus_object = focus or fo; cd.dof.aperture_fstop = fstop
    return cam


def lights_coll(sc):
    c = bpy.data.collections.new("SHOT_lights"); sc.collection.children.link(c)
    return c


def forest(sc, dapple=False, sun_elev=58, sun_az=35, energy=3.6):
    append("SET_forest_floor.blend", colls=["SET_forest_floor", "SET_rainforest_bg"])
    for n in ("LGT_preview_sun",):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    lc = lights_coll(sc)
    LK.sun(lc, "SHOT_Sun", sun_elev, sun_az, energy, (1.0, 0.92, 0.78))
    f = LK.sun(lc, "SHOT_SkyFill", 70, sun_az + 160, 0.6, (0.6, 0.75, 1.0), angle_deg=40)
    f.data.use_shadow = False
    if dapple:
        LK.canopy_dapple(lc, center=(0, 0))
    return lc


def hero(stage=1.0, infection=1.0, keep_dead_pose=True):
    """CHR_ant_dead_stalk group moved to HERO_ROOT (beside the trail). Returns rig."""
    d = append("CHR_ant_dead_stalk.blend", colls=["SET_hero_deadant"])
    coll = d.collections[0]
    root = bpy.data.objects.new("HERO_root", None); bpy.context.scene.collection.objects.link(root)
    for o in list(coll.all_objects):
        if o.parent is None:
            o.parent = root
    root.location = HERO_ROOT
    rig = bpy.data.objects["RIG_ant"]
    rig["fungus_stage"] = stage; rig["infection"] = infection
    if not keep_dead_pose:
        rig.animation_data.action = None
    bpy.context.view_layer.update()
    return rig, root


def new_ant(infection=0.0):
    d = append("CHR_ant.blend", colls=["CHR_ant"])
    rig = rig_in(d.collections[0]); rig["infection"] = infection
    return rig


def walk_path(rig, pts_fn, t0, t1, u0, u1, step=0.1, lift=0.0, yaw_fn=None):
    """Move a rig along pts_fn(u) (u0->u1) between seconds t0..t1; heading follows the path."""
    n = max(2, int((t1 - t0) / step) + 1)
    for i in range(n):
        a = i / (n - 1); t = t0 + (t1 - t0) * a; u = u0 + (u1 - u0) * a
        p = pts_fn(u); q = pts_fn(u + 1e-3 * (1 if u1 >= u0 else -1))
        d = q - p
        yaw = math.atan2(d.y, d.x) - math.pi / 2 + (yaw_fn(t) if yaw_fn else 0.0)
        rig.location = p + Vector((0, 0, lift)); rig.rotation_euler = (0, 0, yaw)
        rig.keyframe_insert("location", frame=F(t)); rig.keyframe_insert("rotation_euler", frame=F(t))
    for fc in _fcurves(rig):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def trail_u(t):  # trail param from arc length (BU)
    return t / TRAIL_LEN


def finish(sc, sid, note):
    s = SHOTS[sid]
    sc.frame_start, sc.frame_end = 1, int(round(s["duration_s"] * FPS))
    sc["shot_id"] = sid; sc["narration"] = s["narration"]; sc["vo_cut_s"] = str(s.get("vo_cut_s"))
    sc["fps_note"] = f"{FPS} fps; keys in seconds; NLA rig actions scale x2"
    sc["phase7_note"] = note
    NOTES[sid] = note
    out = PROJ / "scenes" / f"shot_{sid}.blend"; out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", sid, sc.frame_end, "frames", out)


def xray_void(sc, key_loc=(1.5, -1.5, 2.0), center=(0, 0.05, 0.15)):
    lc = lights_coll(sc)
    c = Vector(center); base = Vector((0, 0.05, 0.15))
    off = lambda p: c + (Vector(p) - base)
    LK.area(lc, "SHOT_Key", off(key_loc), c, 60, (1.0, 0.95, 0.9), size=1.5)
    LK.area(lc, "SHOT_Rim", off((-1.2, 1.6, 0.8)), c, 40, (0.5, 0.7, 1.0), size=1.0)
    LK.area(lc, "SHOT_Fill", off((0, -2.0, -0.5)), c, 8, (0.7, 0.8, 1.0), size=2.0)
    return lc


# ================================================================== SHOTS
def S01(sid, dur):
    """ECU ground-level tracking: erratic legs (hook). Ends on the head turning toward the lens."""
    sc = fresh("forest"); forest(sc)
    ant = new_ant(infection=0.25)
    play(ant, "ACT_walk_erratic", 0.0, repeat=2)
    u0 = 0.40; u1 = u0 + trail_u(4.2)
    walk_path(ant, trail_pt, 0.0, dur, u0, u1)
    keys = []
    for i in range(6):
        a = i / 5; t = dur * a; u = u0 + (u1 - u0) * a
        p = trail_pt(u); d = (trail_pt(u + 1e-3) - p).normalized(); side = d.cross(Vector((0, 0, 1)))
        if a < 0.6:   # beside the front legs, ant's eye level
            loc = p + side * 1.25 + d * 0.9 + Vector((0, 0, 0.16)); tgt = p + d * 0.15 + Vector((0, 0, 0.1))
        else:         # swing to the front: head fills frame
            b = (a - 0.6) / 0.4
            loc = p + side * (1.25 - 1.0 * b) + d * (0.9 + 0.7 * b) + Vector((0, 0, 0.16 + 0.06 * b)); tgt = p + d * 0.36 + Vector((0, 0, 0.16))
        keys.append((t, loc, tgt))
    camera(sc, sid, keys, lens=50, fstop=2.8)
    finish(sc, sid, "Frame 1 sudah aksi: kaki semut melangkah acak, kamera setinggi mata semut lalu berputar ke depan kepala.")


def S02(sid, dur):
    sc = fresh("forest"); forest(sc, sun_elev=62)
    ant = new_ant(infection=0.2); play(ant, "ACT_walk_cycle", 0.0, repeat=6)
    walk_path(ant, trail_pt, 0.0, dur, 0.30, 0.30 + trail_u(4.0))
    p = trail_pt(0.31)
    camera(sc, sid, [(0, p + Vector((-4, -9, 2.4)), p + Vector((0, 6, 1.0))),
                     (dur, p + Vector((-5, -11, 9.0)), p + Vector((25, 320, 170)))], lens=18, interp="BEZIER")
    finish(sc, sid, "Low angle dari lantai hutan, crane naik memperlihatkan batang raksasa berbanir; semut kecil di sepertiga bawah (kabut world dihapus: membuat frame hitam).")


def S03(sid, dur):
    sc = fresh("forest"); forest(sc, sun_elev=65)
    ant = new_ant(infection=0.0); play(ant, "ACT_walk_cycle", 0.0, repeat=5, speed=0.5)
    u0 = 0.62; walk_path(ant, trail_pt, 0.0, dur, u0, u0 + trail_u(1.6))
    pm = trail_pt(u0 + trail_u(0.8))
    append("FX_spores.blend", colls=["FX_spores"])
    em = bpy.data.objects["FX_spores_drift"]; bpy.data.objects["FX_spores_discharge"].hide_render = True
    em.location = pm + Vector((0, 0, 1.6))
    for k, v in (("Count", 26), ("Spawn Radius", 0.45), ("Size", 0.016), ("Drift Down", 0.42), ("Turbulence", 0.25),
                 ("Floor", -1.42), ("Lifetime", 30.0), ("Release Window", 0.3)):
        gn_input(em, k, v)
    key(em, '["spore_time"]', [(0, 0.2), (dur, 0.2 + dur)], "LINEAR")
    camera(sc, sid, [(0, pm + Vector((0.05, -0.25, 2.7)), pm + Vector((0, 0, 1.4))),
                     (dur, pm + Vector((0.1, -0.6, 7.5)), pm + Vector((0, 0, 0.1)))],
           lens=60, lens_keys=[(0, 85), (dur, 50)], fstop=2.8)
    finish(sc, sid, "Top-down: mulai makro pada spora (bola cahaya hangat) lalu tarik mundur memperlihatkan semut. Rute masuk tubuh TIDAK digambarkan (c18).")


def S04(sid, dur):
    sc = fresh("forest"); forest(sc)
    u_c = 0.22
    for i in range(5):  # healthy ants in a line (walk away from the nest along the trail)
        a = new_ant(0.0); play(a, "ACT_walk_cycle", -0.13 * i, repeat=10)
        uu = u_c - trail_u(5.0) + trail_u(1.6 * i)
        walk_path(a, trail_pt, 0.0, dur, uu, uu + trail_u(1.6 * dur))
    sick = new_ant(0.45)
    tr = play(sick, "ACT_walk_erratic", 0.0, repeat=1)
    play(sick, "ACT_convulse_fall", 3.4, track=tr)
    p0 = trail_pt(u_c); d = (trail_pt(u_c + 1e-3) - p0).normalized(); side = d.cross(Vector((0, 0, -1)))

    def off_trail(u):  # veers off the trail sideways, wandering
        base = p0 + d * (u * 4.0) + side * (u * u * 3.2) + side * 0.4 * math.sin(u * 7)
        base.z = ground_z(base.x, base.y)
        return base
    walk_path(sick, off_trail, 0.0, 3.4, 0.0, 1.0)
    c = trail_pt(u_c + trail_u(1.0))
    camera(sc, sid, [(0, c + side * 2.0 + Vector((0, 0, 0)) + Vector((-3.0, -8.0, 13.0)), c + side * 1.6),
                     (dur, c + side * 2.0 + Vector((-3.0, -8.0, 13.0)), c + side * 1.6)], lens=40, fstop=8)
    finish(sc, sid, "High angle terkunci: barisan semut sehat di jalur, satu semut menyimpang sempoyongan lalu kejang & jatuh.")


def S05(sid, dur):
    sc = fresh("forest"); forest(sc)
    append("PROP_sapling.blend", colls=["PROP_sapling"])
    bpy.data.objects["PROP_sapling_root"].location = HERO_ROOT
    H = 38.0
    def stem_axis(z):
        return HERO_ROOT + Vector((0.8 * math.sin(z / H * 2.2), 0.5 * math.sin(z / H * 3.1 + 1.0), z))
    def stem_r(z):
        return 0.32 + (0.07 - 0.32) * z / H
    dcam = Vector((0.3, -1, 0)).normalized()  # ant's back faces the camera side
    ant = new_ant(0.5); play(ant, "ACT_climb_cycle", 0.0, repeat=6)
    for i in range(8):
        t = dur * i / 7; z = 1.5 + 4.2 * i / 7
        X = Vector((0, 0, 1)).cross(dcam).normalized()
        R = Matrix((X, Vector((0, 0, 1)), dcam)).transposed()   # columns: X, Y(head up), Z(dorsal out)
        ant.matrix_world = Matrix.Translation(stem_axis(z) + dcam * stem_r(z)) @ R.to_4x4()
        ant.keyframe_insert("location", frame=F(t)); ant.keyframe_insert("rotation_euler", frame=F(t))
    keys = []
    for i in range(4):
        t = dur * i / 3; z = 1.5 + 4.2 * i / 3
        keys.append((t, stem_axis(z) + dcam * 6.5 + Vector((1.8, 0, -1.0 + 0.3 * i)), stem_axis(z + 0.6), 10.0))
    camera(sc, sid, keys, lens=40, fstop=4.0)
    finish(sc, sid, "Dutch 10 derajat, tilt naik mengikuti semut memanjat batang semai.")


def S06(sid, dur):
    sc = fresh("forest"); forest(sc)
    rig, root = hero(stage=0.0, infection=0.3)
    key(rig, '["mandible_open"]', [(0, 0.6), (dur, 0.6)])
    stem = HERO_ROOT
    bite = bpy.data.objects["ATT_bite_vein"].matrix_world.translation.copy()
    b = Vector((bite.x - stem.x, bite.y - stem.y, 0)).normalized()
    v = Vector((b.y, -b.x, 0))  # view direction (perpendicular to stem->bite)
    append("PROP_ruler.blend", colls=["PROP_ruler"])
    rb = bpy.data.objects["ruler_body"]
    rr = bpy.data.objects.new("RULER_root", None); sc.collection.objects.link(rr); rb.parent = rr
    rpos = stem - b * 3.5; rpos.z = ground_z(rpos.x, rpos.y)
    toward_cam = -v
    Xn, Zn = Vector((0, 0, 1)), toward_cam
    Yn = Zn.cross(Xn)
    rr.matrix_world = Matrix.Translation(rpos) @ Matrix((Xn, Yn, Zn)).transposed().to_4x4()
    mid = (stem + bite) / 2; mid.z = 15.0
    camera(sc, sid, [(0, mid - v * 66 + Vector((0, 0, 2)), mid), (dur, mid - v * 64 + Vector((0, 0, 2)), mid)], lens=35, fstop=11)
    finish(sc, sid, "Profil samping: penggaris kayu (prop diegetik) berdiri di samping semai; semut di bawah daun setinggi ~25 cm.")


def _leaf_frame():
    leaf = bpy.data.objects["LEAF_target"]
    m = (leaf.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    bite = bpy.data.objects["ATT_bite_vein"].matrix_world.translation.copy()
    return bite, m


def S07(sid, dur):
    sc = fresh("noon"); forest(sc, sun_elev=84, sun_az=10, energy=4.5)
    rig, root = hero(stage=0.0, infection=0.3, keep_dead_pose=False)
    play(rig, "ACT_bite_lock", 2.0 - 21 / 30)
    bite, m = _leaf_frame()
    side = m.cross(Vector((0, 0, 1))).normalized()
    camera(sc, sid, [(0, bite + side * 2.6 + m * 0.8 + Vector((0, 0, -2.6)), bite + Vector((0, 0, -0.3))),
                     (dur, bite + side * 1.05 + m * 0.25 + Vector((0, 0, -0.9)), bite + Vector((0, 0, -0.12)))], lens=50, fstop=2.0)
    finish(sc, sid, "Worm's-eye dari bawah daun, matahari tengah hari tembus daun; rahang mengatup & terkunci di detik ~2.")


def _cutaway_at_bite(sc):
    append("PROP_sapling.blend", colls=["PROP_sapling"])
    bpy.data.objects["PROP_sapling_root"].location = HERO_ROOT
    d = append("CHR_ant_cutaway.blend", colls=["CHR_ant", "CHR_ant_internal"])
    rig = bpy.data.objects["RIG_ant"]
    pl = append("CHR_ant_dead_stalk.blend", objects=["PLACE_ant_bite"], link_to_scene=False).objects[0]
    rig.matrix_world = Matrix.Translation(HERO_ROOT) @ pl.matrix_basis  # unlinked object: matrix_world is not evaluated
    rig.animation_data_create(); rig.animation_data.action = action("ACT_dead_hang")
    a = rig.animation_data.action
    if a.slots:
        rig.animation_data.action_slot = a.slots[0]
    bpy.context.view_layer.update()
    return rig


def S08(sid, dur):
    sc = fresh("noon"); sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    rig = _cutaway_at_bite(sc)
    xray_void(sc, center=rig.matrix_world @ Vector((0, 0.4, 0.15)))
    for k, v in (("mandible_open", 0.0), ("fungus_amount", 0.25), ("infection", 0.6)):
        rig[k] = v
    key(rig, '["shell_reveal"]', [(0.2, 0.0), (1.3, 0.92)])
    key(rig, '["muscle_atrophy"]', [(0.9, 0.0), (2.5, 1.0)])
    M = rig.matrix_world
    hc = M @ Vector((0, 0.44, 0.13))
    bite_z = bpy.data.objects["ATT_bite_vein"].matrix_world.translation.z
    keys = []
    for i in range(5):  # half orbit on the DORSAL side (the ventral side faces the leaf)
        a = deg(80 - 30 * i / 4); r = 0.95 - 0.2 * i / 4  # side view: mandible-muscle fan + jaws on the vein
        loc = M @ Vector((r * math.sin(a), 0.42 + r * math.cos(a), 0.22))
        loc.z = min(loc.z, bite_z - 0.2)  # never above the leaf blade
        keys.append((dur * i / 4, loc, hc))
    camera(sc, sid, keys, lens=55, fstop=4.0)
    finish(sc, sid, "X-ray dari samping kepala (busur kecil + push-in): kepala utuh dgn rahang di urat, cangkang memudar, kipas otot rahang mengecil & menggelap (atrofi).")


def S09(sid, dur):
    sc = fresh("xray")
    append("CHR_ant_cutaway.blend", colls=["CHR_ant", "CHR_ant_internal"])
    rig = bpy.data.objects["RIG_ant"]; xray_void(sc)
    rig.animation_data_create(); rig.animation_data.action = action("ACT_dead_hang")
    if rig.animation_data.action.slots:
        rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    rig["infection"] = 0.6
    key(rig, '["shell_reveal"]', [(0.1, 0.0), (1.4, 0.85)])
    key(rig, '["explode"]', [(0.5, 0.0), (2.0, 0.7)])
    key(rig, '["fungus_amount"]', [(0.3, 0.0), (2.2, 1.0)])
    camera(sc, sid, [(0, (1.45, -1.05, 0.75), (0, 0.02, 0.17)), (dur, (1.7, 0.35, 0.62), (0, 0.06, 0.17))], lens=45, fstop=5.6)
    finish(sc, sid, "Exploded view: cangkang tubuh terbuka berlapis, sel jamur muncul di dalam; dolly samping tiga perempat.")


def S10(sid, dur):
    sc = fresh("micro")
    LK.world_fog(sc, 0.004, (0.9, 0.35, 0.3))
    append("ASSET_muscle_fungus_network.blend", colls=["ASSET_muscle_fungus_network"])
    c = bpy.data.objects["CTRL_network"]
    key(c, '["network_growth"]', [(0.0, 0.5), (dur, 1.0)])
    key(c, '["cell_glow"]', [(0.0, 0.25), (dur, 0.45)])
    lc = lights_coll(sc)
    rail = lambda x: Vector((x, 14 + 7 * math.sin(x * 0.02), 40 + 4 * math.cos(x * 0.025)))
    lamp = LK.point(lc, "SHOT_Endoscope", rail(30), 9000, (1.0, 0.85, 0.75), radius=2.0)
    LK.area(lc, "SHOT_Back", (160, 10, 140), (160, 10, 0), 4e5, (1.0, 0.5, 0.45), size=200)
    keys = []
    for i in range(6):
        x = 20 + 190 * i / 5; t = dur * i / 5
        p = rail(x) + Vector((0, 0, 3.0)); keys.append((t, p, Vector((x + 60, 9, 14))))
        lamp.location = p + Vector((0, 0, 6)); lamp.keyframe_insert("location", frame=F(t))
    camera(sc, sid, keys, lens=24, fstop=4.0, clip=0.1, interp="LINEAR")
    finish(sc, sid, "Micro fly-through (1 BU = 1 um) di atas berkas serat otot; sel jamur kuning pucat tersambung tabung kecil, jaring 'memeluk' otot.")


def section_cut(mat_name, z_above, y_front=99.0):
    """Cutaway convention (shot-scoped, scene copy only): fragments above world Z, or in front of world Y
    (between the camera and the brain), are not drawn. Cells beside/behind/below the brain stay."""
    m = bpy.data.materials[mat_name]; nt, L = m.node_tree, m.node_tree.links
    ms = [n for n in nt.nodes if n.bl_idname == "ShaderNodeMixShader"][0]
    src = ms.inputs[0].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = z_above
    ly = nt.nodes.new("ShaderNodeMath"); ly.operation = "LESS_THAN"; ly.inputs[1].default_value = y_front
    keep = nt.nodes.new("ShaderNodeMath"); keep.operation = "MULTIPLY"
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    L.new(geo.outputs["Position"], sep.inputs[0]); L.new(sep.outputs[2], lt.inputs[0]); L.new(sep.outputs[1], ly.inputs[0])
    L.new(lt.outputs[0], keep.inputs[0]); L.new(ly.outputs[0], keep.inputs[1])
    L.new(src, mu.inputs[0]); L.new(keep.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], ms.inputs[0])


def S11(sid, dur):
    sc = fresh("xray")
    append("CHR_ant_cutaway.blend", colls=["CHR_ant", "CHR_ant_internal"])
    rig = bpy.data.objects["RIG_ant"]; xray_void(sc, key_loc=(0.8, 1.6, 1.6))
    for k, v in (("shell_reveal", 1.0), ("fungus_amount", 1.0), ("infection", 0.6)):
        rig[k] = v
    key(rig, '["brain_glow"]', [(0.0, 0.0), (1.1, 0.0), (1.8, 1.0), (dur, 1.0)])
    section_cut("MAT_fungus_hyphal_body", z_above=0.205, y_front=0.352)  # shot-scoped section: hide cells ABOVE the brain so it reads
    camera(sc, sid, [(0, (0.0, 0.66, 0.5), (0, 0.33, 0.19)), (2.4, (0.0, 0.78, 0.62), (0, 0.33, 0.19)),
                     (dur, (0.0, 0.92, 0.78), (0, 0.33, 0.18))], lens=50, fstop=5.6)
    finish(sc, sid, "Atas-depan ke otak: otak bersih berpendar biru dingin sejak ~1,8 dtk, sel jamur menumpuk di LUAR otak (payoff + beat INNAMMAA).")


def S12(sid, dur):
    sc = fresh("xray")
    append("CHR_ant_signal.blend", colls=["CHR_ant", "CHR_ant_internal", "FX_signal_pulse"])
    rig = bpy.data.objects["RIG_ant"]; xray_void(sc, key_loc=(-1.6, -0.6, 1.8))
    for k, v in (("shell_reveal", 0.85), ("fungus_amount", 0.5), ("doubt", 1.0), ("infection", 0.6)):
        rig[k] = v
    key(rig, '["pulse_t"]', [(0.4, 0.0), (3.8, 1.2)], "LINEAR")
    play(rig, "ACT_walk_cycle", 1.9, repeat=4, speed=0.6)
    camera(sc, sid, [(0, (-1.75, 0.0, 0.42), (0, 0.04, 0.15)), (dur, (-1.55, 0.45, 0.36), (-0.25, 0.25, 0.08))], lens=42, fstop=8)
    finish(sc, sid, "Profil samping: denyut cahaya dari jaringan jamur DADA merambat ke kaki, lalu pecah berkedip di ujung = 'ilmuwan masih nyari tau'.")


def S13(sid, dur):
    sc = fresh("timelapse")
    forest(sc, dapple=False)
    for n in ("SHOT_Sun", "SHOT_SkyFill"):
        bpy.data.objects[n].hide_render = True
    d = append("FX_daynight.blend", colls=["LGT_daynight"], worlds=True)
    sc.world = d.worlds[0]
    c = bpy.data.objects["CTRL_daynight"]
    key(c, '["day_time"]', [(0, 0.55), (dur, 3.55)], "LINEAR")
    rig, root = hero(stage=0.0, infection=1.0)
    key(rig, '["fungus_stage"]', [(0, 0.0), (1.2, 0.0), (5.0, 1.0)])
    lcn = lights_coll(sc)
    LK.sun(lcn, "SHOT_MoonFill", 40, -60, 0.9, (0.55, 0.65, 1.0), angle_deg=8)  # night stays readable
    bite = bpy.data.objects["ATT_bite_vein"].matrix_world.translation
    LK.area(lcn, "SHOT_NightBounce", bite + Vector((3, -3, -6)), bite, 3000, (0.45, 0.55, 1.0), size=6)  # lights the leaf UNDERSIDE
    M = rig.matrix_world
    camera(sc, sid, [(0, M @ Vector((2.6, -0.9, 3.4)), M @ Vector((0, 0.0, 1.1))),
                     (dur, M @ Vector((2.6, -0.9, 3.4)), M @ Vector((0, 0.0, 1.1)))], lens=40, fstop=5.6)
    finish(sc, sid, "Time-lapse terkunci dari belakang kepala: 3 siklus siang-malam, benang jamur lalu tangkai tumbuh dari belakang kepala.")


def S14(sid, dur):
    sc = fresh("forest"); forest(sc)
    rig, root = hero(stage=1.0, infection=1.0)
    asc = bpy.data.objects["ATT_ascoma"].matrix_world.translation.copy()
    append("FX_spores.blend", colls=["FX_spores"])
    em = bpy.data.objects["FX_spores_discharge"]; bpy.data.objects["FX_spores_drift"].hide_render = True
    em.location = asc; em.rotation_euler = (0, 0, 0)
    gn_input(em, "Floor", -(asc.z - ground_z(asc.x, asc.y)) + 0.05)
    key(em, '["spore_time"]', [(0, 0.0), (dur, dur)], "LINEAR")
    for i in range(3):
        a = new_ant(0.0); play(a, "ACT_walk_cycle", -0.2 * i, repeat=8)
        uu = 0.55 - trail_u(3.5 - 1.7 * i)
        walk_path(a, trail_pt, 0.0, dur, uu, uu + trail_u(1.5 * dur))
    land = Vector((asc.x, asc.y, ground_z(asc.x, asc.y)))
    side = Vector((0.6, -1, 0)).normalized()
    camera(sc, sid, [(0, asc + side * 3.0 + Vector((0, 0, 0.6)), asc + Vector((0, 0, -0.4))),
                     (dur * 0.55, asc + side * 6.0 + Vector((0, 0, -10)), asc + Vector((0, 0, -14))),
                     (dur, land + side * 7.0 + Vector((0, 0, 2.2)), land + Vector((0, 0, 0.2)))], lens=35, fstop=4.0)
    finish(sc, sid, "Crane turun dari bantalan spora mengikuti spora jatuh ke jalur semut di bawahnya (bangkai di samping jalur).")


def shoes(sc, at, yaw):
    c = bpy.data.collections.new("PROP_shoes_shot"); sc.collection.children.link(c)
    sole = bpy.data.materials.new("MAT_shoe_sole"); sole.use_nodes = True
    sole.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.85, 0.82, 1)
    up = bpy.data.materials.new("MAT_shoe_upper"); up.use_nodes = True
    up.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.2, 0.35, 1)
    for i, dx in enumerate((-6.0, 6.0)):
        bpy.ops.mesh.primitive_cube_add(size=1); s = bpy.context.active_object; s.name = f"shoe_sole_{i}"
        s.scale = (10.5, 28, 3.0); s.location = (dx, 0, 1.5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); u = bpy.context.active_object; u.name = f"shoe_upper_{i}"
        u.scale = (5.0, 12.5, 4.2); u.location = (dx, -2.5, 5.2)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); hl = bpy.context.active_object; hl.name = f"shoe_ankle_{i}"
        hl.scale = (4.8, 5.5, 7.5); hl.location = (dx, 7.5, 7.5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12); tc = bpy.context.active_object; tc.name = f"shoe_toecap_{i}"
        tc.scale = (5.0, 4.5, 2.8); tc.location = (dx, -11.0, 3.4)
        for o, m in ((s, sole), (u, up), (hl, up), (tc, sole)):
            for cc in list(o.users_collection):
                cc.objects.unlink(o)
            c.objects.link(o); o.data.materials.append(m)
            bv = o.modifiers.new("Bevel", "BEVEL"); bv.width = 1.2; bv.segments = 4
    r = bpy.data.objects.new("SHOES_root", None); sc.collection.objects.link(r)
    for o in c.objects:
        o.parent = r
    r.location = at; r.rotation_euler = (0, 0, yaw)


def S15(sid, dur):
    sc = fresh("forest"); forest(sc, sun_elev=55)
    p = trail_pt(0.36)
    for i in range(3):
        a = new_ant(0.0); play(a, "ACT_walk_cycle", -0.3 * i, repeat=8)
        uu = 0.33 + trail_u(1.4 * i); walk_path(a, trail_pt, 0.0, dur, uu, uu + trail_u(1.4 * dur))
    at = p + Vector((-2, 30, 0)); at.z = ground_z(at.x, at.y)
    shoes(sc, at, deg(180))
    camera(sc, sid, [(0, at + Vector((-45, 40, 48)), at + Vector((0, -22, 3))), (dur, at + Vector((-45, 40, 47)), at + Vector((0, -22, 3)))],
           lens=24, fstop=16)
    finish(sc, sid, "Sudut manusia jongkok (~50 cm): sepatu (placeholder primitif) di depan, jalur semut kecil di belakang - dunia manusia aman & tenang.")


def S16(sid, dur):
    sc = fresh("forest"); forest(sc)
    ant = new_ant(infection=0.15)
    tr = play(ant, "ACT_walk_cycle", 0.0, repeat=2)
    play(ant, "ACT_walk_erratic", 1.6, track=tr)
    u0 = 0.40 - trail_u(3.0); u1 = 0.40
    walk_path(ant, trail_pt, 0.0, dur, u0, u1)
    p_end = trail_pt(u1); d = (trail_pt(u1 + 1e-3) - p_end).normalized(); side = d.cross(Vector((0, 0, 1)))
    p_beg = trail_pt(u0)
    camera(sc, sid, [(0, p_beg + side * 2.4 + d * 1.6 + Vector((0, 0, 0.3)), p_beg + Vector((0, 0, 0.1))),
                     (dur, p_end + side * 1.25 + d * 0.9 + Vector((0, 0, 0.16)), p_end + d * 0.15 + Vector((0, 0, 0.1)))],
           lens=50, fstop=2.8)
    finish(sc, sid, "Loop: semut sehat mulai melangkah aneh; komposisi akhir sama dengan frame pertama S01 (match-cut).")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    for sid in ids:
        globals()[sid](sid, SHOTS[sid]["duration_s"])
    nf = PROJ / "scenes" / "phase7_notes.json"
    old = json.loads(nf.read_text(encoding="utf-8")) if nf.exists() else {}
    old.update(NOTES)
    nf.write_text(json.dumps(dict(sorted(old.items())), ensure_ascii=False, indent=1), encoding="utf-8")
