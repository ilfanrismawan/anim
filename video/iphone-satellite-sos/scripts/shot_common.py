"""Shared staging helpers for shot scripts (import only)."""
import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ASSETS, SCENES = ROOT / "assets", ROOT / "scenes"


def new_scene(name, f1, samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = name
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng; break
        except Exception:
            pass
    sc.render.fps, sc.frame_start, sc.frame_end = 60, 1, f1  # project is native 60 fps
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "Medium High Contrast"
    return sc


def append(blend, collections=(), worlds=(), actions=()):
    with bpy.data.libraries.load(str(ASSETS / blend), link=False) as (src, dst):
        dst.collections = list(collections); dst.worlds = list(worlds); dst.actions = list(actions)
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    return dst


def env_mountain(dusk=0.18, sat_glow=0.0):
    d = append("env_mountain_v2.blend", ["ENV_Mountain", "ENV_Sky"], ["ENV_World_Sky"])
    bpy.context.scene.world = d.worlds[0]
    env = bpy.data.objects["ENV_Root"]
    env["dusk"], env["sat_glow"] = dusk, sat_glow
    return env


def hiker(action):
    append("char_hiker_v2.blend", ["CHAR_Hiker"], actions=[action])
    rig = bpy.data.objects["HIKER_Rig"]
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[action]
    return rig


def phone_in_hand(ui=None, slide=0.0):
    """Phone + SOS UI (phone_ui_sos_v2 keeps PHONEUI_SOS_Root parented to PHONE_Root); phone follows ANCHOR_PhoneGrip.
    slide: metres along the phone's own up axis (+Z) so the hand holds the lower part and the screen centre stays clear."""
    append("phone_ui_sos_v2.blend", ["ASSET_Phone", "ASSET_PhoneUI_SOS"])
    proot = bpy.data.objects["PHONE_Root"]
    grip = empty("PHONE_GripFollow")
    con = grip.constraints.new("COPY_TRANSFORMS"); con.target = bpy.data.objects["ANCHOR_PhoneGrip"]
    proot.parent = grip; proot.location = (0, 0, slide); proot.rotation_euler = (0, 0, 0)
    uiroot = bpy.data.objects["PHONEUI_SOS_Root"]
    for k, v in (ui or {}).items():
        uiroot[k] = float(v)
    return proot, uiroot


def ground_z(x, y, name="ENV_Terrain"):
    ter = bpy.data.objects[name]
    bpy.context.view_layer.update()
    inv = ter.matrix_world.inverted()
    ok, loc, n, i = ter.ray_cast(inv @ Vector((x, y, 300)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (ter.matrix_world @ loc).z if ok else 0.0


def camera(name, lens, clip_start=0.01, clip_end=3000):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end, cd.sensor_fit = lens, clip_start, clip_end, "AUTO"
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc
    bpy.context.scene.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e


def ease_all(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return
    act = ad.action
    fcs = list(getattr(act, "fcurves", []) or [])
    if not fcs and hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcs.extend(bag.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"


def save(name):
    sc = bpy.context.scene
    sc["overlays_in_blender"] = "none"
    sc["timing_status"] = "provisional (no VO yet)"
    SCENES.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / f"{name}.blend"), check_existing=False)
    print("SAVED", SCENES / f"{name}.blend")


def macro_shadows(max_res=0.0001, filter_radius=2.0, pool="1024"):
    """Close-up / macro shots: default light shadow texel (1 mm) shows stair-stepping on hands/phone; tighten it."""
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.shadow_maximum_resolution = max_res
            o.data.shadow_filter_radius = filter_radius
    try:
        sc.eevee.shadow_pool_size = pool
    except Exception:
        pass
    sc.eevee.shadow_resolution_scale = 1.0


def conform_trail(step=0.5, lift=0.06, name="ENV_Trail"):
    """Shot-level fix: the asset trail is a coarse strip that floats/sinks between its few samples (gaps visible
    from high angles). Rebuild it as a dense strip draped on the terrain and hide the original. Asset untouched."""
    import bmesh
    old = bpy.data.objects.get(name)
    if not old:
        return None
    ter = bpy.data.objects["ENV_Terrain"]
    me = old.data
    # centre line + half-width from the original quad pairs (vertices were added left/right in order)
    vs = [old.matrix_world @ v.co for v in me.vertices]
    pairs = [(vs[i], vs[i + 1]) for i in range(0, len(vs) - 1, 2)]
    centres = [((a + b) / 2, (b - a).length / 2) for a, b in pairs]
    pts = []
    for (c0, w0), (c1, w1) in zip(centres, centres[1:]):
        n = max(1, int((c1 - c0).length / step))
        for k in range(n):
            t = k / n
            pts.append((c0.lerp(c1, t), w0 + (w1 - w0) * t))
    pts.append(centres[-1])
    bm = bmesh.new(); prev = None
    for i, (c, w) in enumerate(pts):
        nxt = pts[min(i + 1, len(pts) - 1)][0]; prv = pts[max(i - 1, 0)][0]
        d = (nxt - prv); d.z = 0
        if d.length < 1e-6:
            continue
        side = Vector((-d.y, d.x, 0)).normalized()
        row = []
        for s_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
            p = c + side * (w * s_)
            row.append(bm.verts.new((p.x, p.y, ground_z(p.x, p.y) + lift)))
        if prev:
            for j in range(4):
                bm.faces.new((prev[j], prev[j + 1], row[j + 1], row[j]))
        prev = row
    new_me = bpy.data.meshes.new(name + "_Conformed"); bm.to_mesh(new_me); bm.free()
    for m in me.materials:
        new_me.materials.append(m)
    ob = bpy.data.objects.new(name + "_Conformed", new_me)
    for c in old.users_collection:
        c.objects.link(ob)
    old.hide_render = True; old.hide_viewport = True
    return ob


def raise_then_lower_phone(rig, keys, arm_deg=-55.0, head_deg=-18.0):
    """Shot-level pose animation on a copy of the current action: both upper arms swing forward/up (phone held high)
    and the head tips up, then back to the base hold pose. keys: [(frame, amount 0..1)]."""
    from mathutils import Matrix
    sc = bpy.context.scene
    act = rig.animation_data.action.copy(); act.name = rig.animation_data.action.name + "_Shot"
    rig.animation_data.action = act
    sc.frame_set(1)
    bones = ["upperarm.L", "upperarm.R", "head"]
    base = {b: rig.pose.bones[b].rotation_quaternion.copy() for b in bones}
    for f, amt in keys:
        for b in bones:
            rig.pose.bones[b].rotation_quaternion = base[b]
        bpy.context.view_layer.update()
        for b, deg in (("upperarm.L", arm_deg), ("upperarm.R", arm_deg), ("head", head_deg)):
            pb = rig.pose.bones[b]
            M = pb.matrix.copy(); h = M.translation.copy()
            R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg * amt), 4, "X") @ Matrix.Translation(-h)
            pb.matrix = R @ M
            bpy.context.view_layer.update()
        for b in bones:
            rig.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f)
    ease_all(rig)
    return act


def capsule(name, a, b, r, mat, segments=12):
    """Simple capsule mesh object between points a and b (world space)."""
    import bmesh
    from mathutils import Matrix
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r, radius2=r, depth=d.length)
    for end in (-d.length / 2, d.length / 2):
        sph = bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=8, radius=r)
        bmesh.ops.translate(bm, vec=(0, 0, end), verts=sph["verts"])
    bmesh.ops.convex_hull(bm, input=bm.verts)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob
