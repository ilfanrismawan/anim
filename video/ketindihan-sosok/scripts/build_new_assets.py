"""Build the 3 NEW assets for ketindihan-sosok (Blender 5.2+, Eevee, meters, Z up, native 60 fps).

  PROP_cat_clay          -> assets/PROP_cat_clay.blend          (S08: clay cat asleep under the bed)
  FX_alarm_glow          -> assets/FX_alarm_glow.blend          (S11: schematic 'threat alarm' pulse in the brain)
  FX_culture_silhouettes -> assets/FX_culture_silhouettes.blend (S07A/B: two neutral, faceless folk silhouettes)

Reuses helpers from ../ketindihan/scripts (kt_common, kt_mats) READ-ONLY, and appends MAT_ShadowSmoke
from ../ketindihan/assets/FX_dream.blend so the silhouettes match FX_ShadowFigure. Source assets are never saved.

Usage (one asset per run):
  blender -b --python scripts/build_new_assets.py -- cat|alarm|silhouettes
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent
KT_SCRIPTS = PROJECT.parent / "ketindihan" / "scripts"
sys.path.insert(0, str(KT_SCRIPTS))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import kt_common as C  # noqa: E402

FPS = 60
OUT = PROJECT / "assets"
KT_ASSETS = PROJECT.parent / "ketindihan" / "assets"
deg = math.radians


def f_at(sec):
    return max(1, int(round(sec * FPS)))


def reset():
    sc = C.reset()
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    return sc


def attr(nt, name, loc):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = name
    a.location = loc
    return a


def mathn(nt, op, loc, a=None, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.location = loc
    n.use_clamp = clamp
    if a is not None:
        n.inputs[0].default_value = a
    if b is not None:
        n.inputs[1].default_value = b
    return n


def drive_expr(target, path, expr, src, props, index=None):
    """Scripted driver; `props` = list of custom-prop names on `src` exposed as variables."""
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for p in props:
        v = d.variables.new()
        v.name = p
        v.type = "SINGLE_PROP"
        v.targets[0].id = src
        v.targets[0].data_path = f'["{p}"]'
    d.expression = expr
    return fc


# =====================================================================================
# 1) PROP_cat_clay
# =====================================================================================
def clay_material(name, base, stripe=None, rough=0.68, sss=0.12):
    """Plasticine look: matte, light SSS, fingerprint bump (Noise + Voronoi), optional soft tabby bands."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    b.location = (500, 0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.03, 0.015, 0.008)
    b.inputs["Specular IOR Level"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-900, 0)
    if stripe:
        wave = C.node(nt, "ShaderNodeTexWave", loc=(-650, 250))
        wave.bands_direction = "X"
        wave.inputs["Scale"].default_value = 9.0
        wave.inputs["Distortion"].default_value = 3.0
        wave.inputs["Detail"].default_value = 1.5
        L.new(tc.outputs["Object"], wave.inputs["Vector"])
        r = C.ramp(nt, [(0.0, base), (0.55, base), (0.8, stripe)], loc=(-400, 250))
        L.new(wave.outputs["Fac"], r.inputs["Fac"])
        L.new(r.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*base, 1)
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-650, -100), Scale=60.0, Detail=3.0)
    vo = C.node(nt, "ShaderNodeTexVoronoi", loc=(-650, -300), Scale=35.0)
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    mix = mathn(nt, "MULTIPLY_ADD", (-400, -200), b=0.5)
    L.new(vo.outputs["Distance"], mix.inputs[0])
    L.new(nz.outputs["Fac"], mix.inputs[2])
    bump = C.node(nt, "ShaderNodeBump", loc=(200, -250), Strength=0.18, Distance=0.002)
    L.new(mix.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*base, 1)
    return m


def build_cat():
    reset()
    col = C.collection("PROP_cat_clay")
    root = C.empty("CAT_Root", col, kind="CIRCLE", size=0.2)
    C.prop(root, "breath_rate", 0.33, "Breaths per second (sleeping cat ~20/min)", 0.0, 2.0)
    C.prop(root, "breath_amount", 1.0, "0 = still, 1 = normal sleepy breathing", 0.0, 2.0)
    C.prop(root, "tail_sway", 1.0, "0 = still, 1 = slow tail-tip sway", 0.0, 2.0)

    fur = clay_material("MAT_CatClay", (0.78, 0.40, 0.14), stripe=(0.50, 0.20, 0.06))
    cream = clay_material("MAT_CatClayCream", (0.93, 0.80, 0.62))
    pink = clay_material("MAT_CatNose", (0.85, 0.42, 0.45), rough=0.55)
    dark = C.principled("MAT_CatLid", (0.04, 0.03, 0.03), rough=0.45)

    # Body: curled 'donut' loaf ~0.34 m long, 0.13 m high. Cat faces local -Y (front).
    body = C.prim("sphere", "CAT_Body", col, segments=32, ring_count=16, radius=1.0, location=(0, 0.01, 0.065))
    body.scale = (0.12, 0.155, 0.068)
    C.apply_scale(body)
    C.assign(body, fur)
    C.subsurf(body, 2)
    breather = C.empty("CAT_Breath", col, loc=(0, 0, 0), size=0.05)
    breather.parent = root
    body.parent = breather
    drive_expr(breather, "scale", "1 + 0.035*breath_amount*max(0, sin(frame/60*breath_rate*6.2832))",
               root, ["breath_rate", "breath_amount"], index=2)
    drive_expr(breather, "scale", "1 + 0.015*breath_amount*max(0, sin(frame/60*breath_rate*6.2832))",
               root, ["breath_rate", "breath_amount"], index=0)

    # Head tucked at the front-left, resting on the paws, chin down.
    head = C.prim("sphere", "CAT_Head", col, segments=32, ring_count=16, radius=1.0, location=(-0.035, -0.12, 0.075))
    head.scale = (0.068, 0.062, 0.056)
    C.apply_scale(head)
    C.assign(head, fur)
    C.subsurf(head, 2)
    head.parent = breather
    muzzle = C.prim("sphere", "CAT_Muzzle", col, segments=24, ring_count=12, radius=1.0, location=(-0.04, -0.172, 0.06))
    muzzle.scale = (0.032, 0.022, 0.02)
    C.apply_scale(muzzle)
    C.assign(muzzle, cream)
    C.subsurf(muzzle, 2)
    muzzle.parent = breather
    nose = C.prim("sphere", "CAT_Nose", col, segments=16, ring_count=8, radius=1.0, location=(-0.04, -0.192, 0.07))
    nose.scale = (0.009, 0.006, 0.006)
    C.apply_scale(nose)
    C.assign(nose, pink)
    nose.parent = breather
    for sx, nm in ((1, "L"), (-1, "R")):
        ear = C.prim("cone", f"CAT_Ear{nm}", col, vertices=16, radius1=0.026, radius2=0.004, depth=0.045,
                     location=(-0.035 + sx * 0.035, -0.11, 0.122))
        ear.rotation_euler = (deg(-12), deg(sx * 18), 0)
        C.assign(ear, fur)
        C.subsurf(ear, 1)
        ear.parent = breather
        inner = C.prim("cone", f"CAT_EarInner{nm}", col, vertices=12, radius1=0.016, radius2=0.002, depth=0.03,
                       location=(-0.035 + sx * 0.035, -0.118, 0.118))
        inner.rotation_euler = ear.rotation_euler
        C.assign(inner, pink)
        inner.parent = breather
        # Closed eyes = small curved lids (sleeping, calm). Never open, never glowing.
        lid = C.prim("torus", f"CAT_Lid{nm}", col, major_radius=0.011, minor_radius=0.0022,
                     major_segments=24, minor_segments=8, location=(-0.035 + sx * 0.024, -0.172, 0.088))
        lid.rotation_euler = (deg(90), 0, 0)
        lid.scale = (1.0, 0.55, 1.0)
        C.assign(lid, dark)
        lid.parent = breather
        # Front paws peeking under the chin
        paw = C.prim("sphere", f"CAT_Paw{nm}", col, segments=16, ring_count=8, radius=1.0,
                     location=(-0.035 + sx * 0.03, -0.17, 0.018))
        paw.scale = (0.022, 0.035, 0.016)
        C.apply_scale(paw)
        C.assign(paw, cream)
        C.subsurf(paw, 1)
        paw.parent = breather

    # Tail: bevelled bezier wrapping around the body front; tip sways via a hook-like empty.
    cu = bpy.data.curves.new("CAT_Tail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.019
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    pts = [(0.07, 0.15, 0.03), (0.13, 0.02, 0.025), (0.09, -0.12, 0.022), (0.02, -0.19, 0.02)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.bezier_points[-1].radius = 0.6
    tail = bpy.data.objects.new("CAT_Tail", cu)
    col.objects.link(tail)
    tail.parent = root
    C.assign(tail, fur)
    tip = C.empty("CAT_TailTip", col, loc=pts[-1], size=0.02)
    tip.parent = root
    hook = tail.modifiers.new("TipSway", "HOOK")
    hook.object = tip
    hook.falloff_type = "SMOOTH"
    hook.falloff_radius = 0.09
    hook.center = pts[-1]
    drive_expr(tip, "location", f"{pts[-1][0]} + 0.012*tail_sway*sin(frame/60*0.5*6.2832)",
               root, ["tail_sway"], index=0)

    C.empty("ANCHOR_CatHead", col, loc=(-0.035, -0.12, 0.08), size=0.03).parent = root
    for o in col.all_objects:
        if o.type in ("MESH", "CURVE"):
            o.visible_shadow = True
    C.stats(col)
    C.save(OUT / "PROP_cat_clay.blend")


# =====================================================================================
# 2) FX_alarm_glow
# =====================================================================================
def build_alarm():
    reset()
    col = C.collection("FX_alarm_glow")
    root = C.empty("ALARM_Root", col, kind="SPHERE", size=0.02)
    C.prop(root, "intensity", 1.0, "0 = off, 1 = full pulse (keyframe to switch the alarm on)", 0.0, 2.0)
    C.prop(root, "pulse_rate", 1.2, "Pulses per second (calm, not strobing; keep <= 2)", 0.0, 3.0)
    C.prop(root, "ring_size", 0.05, "Max radius of the expanding rings in m (brain at kid scale ~0.14 m wide)", 0.0, 0.5)
    C.prop(root, "time_offset", 0.0, "Seconds; shift the pulse phase per shot", -10.0, 10.0)

    # Core: soft emissive sphere with fresnel falloff. Colour = warm alert orange (not blood red).
    cm = bpy.data.materials.new("MAT_AlarmCore")
    cm.use_nodes = True
    cm.surface_render_method = "BLENDED"
    nt = cm.node_tree
    L = nt.links
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)
    em = nt.nodes.new("ShaderNodeEmission")
    em.location = (300, 100)
    em.inputs["Color"].default_value = (1.0, 0.13, 0.03, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.location = (300, -100)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (500, 0)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.location = (-400, 0)
    lw.inputs["Blend"].default_value = 0.5
    inv = mathn(nt, "SUBTRACT", (-200, 0), a=1.0, clamp=True)
    L.new(lw.outputs["Facing"], inv.inputs[1])
    glow = attr(nt, "fx_glow", (-400, -200))
    fac0 = mathn(nt, "MULTIPLY", (-100, -50), b=1.8, clamp=True)   # dense centre, soft fresnel edge
    L.new(inv.outputs[0], fac0.inputs[0])
    fac = mathn(nt, "MULTIPLY", (0, -50), clamp=True)
    L.new(fac0.outputs[0], fac.inputs[0])
    L.new(glow.outputs["Fac"], fac.inputs[1])
    st = mathn(nt, "MULTIPLY", (100, 200), b=1.5)   # saturated & <= 1.5 so AgX keeps the red (anti-blowout)
    L.new(glow.outputs["Fac"], st.inputs[0])
    L.new(st.outputs[0], em.inputs["Strength"])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(fac.outputs[0], mix.inputs[0])
    L.new(mix.outputs[0], out.inputs["Surface"])
    cm.diffuse_color = (1.0, 0.13, 0.03, 1)

    core = C.prim("ico", "ALARM_Core", col, subdivisions=3, radius=0.012, location=(0, 0, 0))
    C.assign(core, cm)
    core.parent = root
    core.visible_shadow = False
    C.prop(core, "fx_glow", 1.0, "driven: core brightness", 0.0, 2.0)
    drive_expr(core, '["fx_glow"]', "intensity*(0.75 + 0.25*sin((frame/60+time_offset)*pulse_rate*6.2832))",
               root, ["intensity", "pulse_rate", "time_offset"])

    # Rings: 3 thin shells expanding outward and fading (radar-like 'siaga'), staggered by 1/3 cycle.
    rm = bpy.data.materials.new("MAT_AlarmRing")
    rm.use_nodes = True
    rm.surface_render_method = "BLENDED"
    rm.use_backface_culling = False
    nt = rm.node_tree
    L = nt.links
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)
    em = nt.nodes.new("ShaderNodeEmission")
    em.location = (300, 100)
    em.inputs["Color"].default_value = (1.0, 0.22, 0.05, 1)
    em.inputs["Strength"].default_value = 1.3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.location = (300, -100)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (500, 0)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.location = (-400, 0)
    lw.inputs["Blend"].default_value = 0.25
    a = attr(nt, "fx_alpha", (-400, -200))
    rimp = mathn(nt, "POWER", (-200, 0), b=1.6)
    L.new(lw.outputs["Facing"], rimp.inputs[0])
    fac = mathn(nt, "MULTIPLY", (0, -50), clamp=True)
    L.new(rimp.outputs[0], fac.inputs[0])
    L.new(a.outputs["Fac"], fac.inputs[1])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(fac.outputs[0], mix.inputs[0])
    L.new(mix.outputs[0], out.inputs["Surface"])
    rm.diffuse_color = (1.0, 0.22, 0.05, 1)

    for i in range(3):
        ring = C.prim("sphere", f"ALARM_Ring{i}", col, segments=32, ring_count=16, radius=1.0)
        C.assign(ring, rm)
        ring.parent = root
        ring.visible_shadow = False
        C.prop(ring, "fx_alpha", 0.0, "driven: ring opacity", 0.0, 1.0)
        ph = f"fmod((frame/60+time_offset)*pulse_rate*0.5 + {i}/3.0 + 100.0, 1.0)"
        for ax in range(3):
            drive_expr(ring, "scale", f"max(0.001, ring_size*(0.25 + 0.75*{ph}))",
                       root, ["ring_size", "pulse_rate", "time_offset"], index=ax)
        drive_expr(ring, '["fx_alpha"]', f"intensity*0.9*pow(1-{ph}, 1.5)",
                   root, ["intensity", "pulse_rate", "time_offset"])

    # Small warm point light so the glow tints nearby brain tissue (<= 0.8 W, guardrail).
    ld = bpy.data.lights.new("ALARM_Light", "POINT")
    ld.color = (1.0, 0.3, 0.12)
    ld.shadow_soft_size = 0.01
    ld.use_shadow = False
    lo = bpy.data.objects.new("ALARM_Light", ld)
    col.objects.link(lo)
    lo.parent = root
    drive_expr(ld, "energy", "0.8*intensity*(0.75 + 0.25*sin((frame/60+time_offset)*pulse_rate*6.2832))",
               root, ["intensity", "pulse_rate", "time_offset"])
    C.stats(col)
    C.save(OUT / "FX_alarm_glow.blend")


# =====================================================================================
# 3) FX_culture_silhouettes
# =====================================================================================
def append_smoke_material(root):
    """Append MAT_ShadowSmoke from the ketindihan FX asset and retarget its time driver to `root`."""
    with bpy.data.libraries.load(str(KT_ASSETS / "FX_dream.blend"), link=False) as (src, dst):
        dst.materials = ["MAT_ShadowSmoke"]
    m = bpy.data.materials["MAT_ShadowSmoke"]
    ad = m.node_tree.animation_data
    if ad:
        for fc in ad.drivers:
            for v in fc.driver.variables:
                v.targets[0].id = root
                v.targets[0].data_path = '["time_scale"]'
            fc.driver.expression = "frame/60*0.45*var"   # native 60 fps (ketindihan used frame/30)
    # drop the orphan FX_Root object the append may have pulled in
    for o in list(bpy.data.objects):
        if o.name.startswith("FX_Root") and not o.users_collection:
            bpy.data.objects.remove(o)
    return m


def build_silhouettes():
    reset()
    col = C.collection("FX_culture_silhouettes")
    root = C.empty("SIL_Root", col, kind="SPHERE", size=0.1)
    C.prop(root, "time_scale", 1.0, "Speed multiplier of the smoke churn", 0.0, 5.0)
    smoke = append_smoke_material(root)

    def metaball(name, elems, loc, res=0.04):
        mb = bpy.data.metaballs.new(name)
        mb.resolution = res
        mb.render_resolution = res * 0.7
        o = bpy.data.objects.new(name, mb)
        col.objects.link(o)
        o.location = loc
        o.parent = root
        for (p, r, kind, size, stiff) in elems:
            e = mb.elements.new(type=kind)
            e.co = p
            e.radius = r
            e.stiffness = stiff
            if size:
                e.size_x, e.size_y, e.size_z = size
        mb.materials.append(smoke)
        o.visible_shadow = False
        C.prop(o, "fx_form", 1.0, "0 = dissolved/invisible, 1 = solid shape", 0.0, 1.0)
        C.prop(o, "fx_density", 0.95, "overall opacity", 0.0, 1.0)
        C.prop(o, "fx_rim", 0.4, "faint cool edge glow for readability", 0.0, 1.0)
        return o

    # Karabasan (Turkey): squat, heavy, crouching 'presser' ~1.15 m. Broad back, no face, no claws.
    KARA = [
        ((0, 0.10, 0.95), 0.22, "BALL", None, 2.0),                     # head sunk into shoulders
        ((0, 0.02, 0.78), 0.36, "ELLIPSOID", (1.6, 1.0, 0.75), 2.0),    # broad hunched back
        ((0, -0.02, 0.52), 0.38, "ELLIPSOID", (1.4, 1.0, 0.9), 2.0),    # heavy body
        ((0, 0.0, 0.25), 0.32, "ELLIPSOID", (1.3, 0.9, 0.8), 1.8),      # crouched haunches
        ((0.0, 0.0, 0.07), 0.2, "ELLIPSOID", (1.6, 1.0, 0.5), 1.2),     # smoky base
        ((0.3, 0.1, 0.55), 0.17, "ELLIPSOID", (0.8, 0.8, 2.2), 2.0),  # heavy arms reaching forward/down
        ((-0.3, 0.1, 0.55), 0.17, "ELLIPSOID", (0.8, 0.8, 2.2), 2.0),
    ]
    kara = metaball("SIL_Karabasan", KARA, (-1.2, 0, 0))
    kara.rotation_euler = (deg(-14), 0, 0)

    # Pandafeche (Abruzzo, Italy): tall, slender cloaked figure with a pointed hood ~1.9 m. No face, no cat features.
    PAND = [
        ((0, 0.0, 1.97), 0.11, "BALL", None, 2.0),                      # hood tip
        ((0, 0.0, 1.8), 0.21, "ELLIPSOID", (0.85, 0.85, 1.3), 2.0),     # hood
        ((0, 0.0, 1.56), 0.27, "ELLIPSOID", (1.25, 0.7, 0.8), 2.0),     # narrow shoulders
        ((0, 0.0, 1.27), 0.31, "ELLIPSOID", (0.95, 0.6, 1.3), 2.0),     # long cloak
        ((0, 0.0, 0.95), 0.33, "ELLIPSOID", (1.0, 0.62, 1.3), 2.0),
        ((0, 0.0, 0.62), 0.35, "ELLIPSOID", (1.1, 0.68, 1.2), 2.0),
        ((0, 0.0, 0.32), 0.36, "ELLIPSOID", (1.2, 0.75, 1.0), 1.8),     # cloak hem flare
        ((0, 0.0, 0.08), 0.24, "ELLIPSOID", (1.5, 0.9, 0.5), 1.2),
    ]
    pand = metaball("SIL_Pandafeche", PAND, (1.2, 0, 0))

    for o, h in ((kara, 1.0), (pand, 2.05)):
        C.empty(f"ANCHOR_{o.name}_Head", col, loc=(0, 0, h), size=0.05).parent = o
    root["note"] = ("Illustrative silhouettes for cultural interpretations of sleep paralysis (Jalal et al. 2015, 2021). "
                    "Neutral and faceless on purpose: no monster design, no mockery. The 3rd room (eureup-eureup) "
                    "uses ketindihan FX_ShadowFigure.")
    C.stats(col)
    C.save(OUT / "FX_culture_silhouettes.blend")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = argv[0] if argv else ""
    {"cat": build_cat, "alarm": build_alarm, "silhouettes": build_silhouettes}[which]()
