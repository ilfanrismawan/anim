"""Cook behaviour controller + wiring for shot scenes (non-destructive: only adds drivers/nodes in the shot scene).

One parameter, CTRL_Cook["cook_t"] (0..1 story time), derives every physical state so all shots stay causally
consistent (claims C1-C4):
  water_level  1 -> 0 between t=0.10 and 0.75   (absorbed + boiled off)
  rice_swell   0 -> 1 between t=0.10 and 0.70
  boil         ramps in 0.05-0.15, fades as the free water runs out
  temp         0.2 cold -> 0.6 boiling plateau (held while water remains) -> 1.0 at t=0.85 (hotter than boiling)
  attached     1 until t=0.85, then 0 (magnet lets go -> lever up, cook heater off, warm lamp on)
  steam        = boil
`temp` is a display scale for the heat colour, not degrees; the video never states a number.
Shots that need a different pace key cook_t; bullet-time shots hold cook_t constant.
Usage inside a shot-building script:
    import rc_behavior as RB
    ctrl = RB.make_controller(collection)
    RB.wire(ctrl)                # wires whatever assets are present in the file
"""
import bpy

C01 = "min(1, max(0, {}))"


def _clamp(x):
    return C01.format(x)


WL = _clamp("(0.75 - t)/0.65")
FORMULAS = {
    "water_level": WL,
    "rice_swell": _clamp("(t - 0.10)/0.60"),
    "boil": f"{_clamp('(t - 0.05)/0.10')} * min(1, 4*{WL})",
    "temp": f"0.2 + 0.4*{_clamp('t/0.15')} + 0.4*{_clamp('(t - 0.75)/0.10')} - 0.25*{_clamp('(t - 0.87)/0.13')}",
    # Phase 6: pressing the lever (p) pushes the magnet back on without rewinding the cooking story
    "attached": f"max(p, 1 - {_clamp('(t - 0.85)/0.01')})",
}
# Phase 6: steam_boost (sb) = burst when the lid is opened on hot cooked rice
FORMULAS["steam"] = f"max(sb, {FORMULAS['boil']})"


def _prop(o, key, val, desc, mn=0.0, mx=1.0):
    o[key] = val
    o.id_properties_ui(key).update(description=desc, min=mn, max=mx)


def _drv(target, path, index, src, src_key, expr="var"):
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for v in list(d.variables):
        d.variables.remove(v)
    v = d.variables.new(); v.name = "var"; v.type = "SINGLE_PROP"
    v.targets[0].id = src; v.targets[0].data_path = f'["{src_key}"]'
    d.expression = expr
    return fc


def make_controller(coll, name="CTRL_Cook"):
    ctrl = bpy.data.objects.get(name)
    if ctrl is None:
        ctrl = bpy.data.objects.new(name, None)
        ctrl.empty_display_type = "SPHERE"; ctrl.empty_display_size = 0.02
        coll.objects.link(ctrl)
    _prop(ctrl, "cook_t", 0.0, "Story time of the cooking process (0 = start, 1 = warm mode)")
    _prop(ctrl, "press", 0.0, "Lever pressed by the user (1 = magnet pushed back on; SHOT_19/20)")
    _prop(ctrl, "steam_boost", 0.0, "Extra steam when the lid opens on hot rice (SHOT_04)")
    for key, expr in FORMULAS.items():
        _prop(ctrl, key, 0.0, f"Derived from cook_t: {expr}")
        fc = ctrl.driver_add(f'["{key}"]')
        d = fc.driver; d.type = "SCRIPTED"
        for vn, src in (("t", "cook_t"), ("p", "press"), ("sb", "steam_boost")):
            if vn == "t" or f"{vn}," in expr or f"{vn})" in expr or f"({vn}" in expr:
                v = d.variables.new(); v.name = vn; v.type = "SINGLE_PROP"
                v.targets[0].id = ctrl; v.targets[0].data_path = f'["{src}"]'
        d.expression = expr
    ctrl["science_note"] = "Derived states encode claims C1-C4; temp is a display scale, not degrees."
    return ctrl


def evaluate(cook_t, press=0.0, steam_boost=0.0):
    """Pure-Python mirror of FORMULAS (for tests/reports)."""
    env = {"t": cook_t, "p": press, "sb": steam_boost, "min": min, "max": max}
    return {k: eval(e, {"__builtins__": {}}, env) for k, e in FORMULAS.items()}


def _find(prefix):
    return [o for o in bpy.data.objects if o.name == prefix or o.name.startswith(prefix + ".")]


def heat_overlay(mat, ctrl, key="temp", zmask=None, gain=1.0):
    """Add an explanatory heat glow to an existing Principled material (keeps its other links/drivers).
    zmask=(z_full, z_zero): object-space Z range where the glow fades out (pot bottom only)."""
    nt = mat.node_tree
    if "HeatValue" in nt.nodes:
        return
    b = nt.nodes.get("Principled BSDF")
    if b is None or b.inputs["Emission Strength"].links:
        return
    val = nt.nodes.new("ShaderNodeValue"); val.name = val.label = "HeatValue"; val.location = (-1600, 600)
    _drv(val.outputs[0], "default_value", None, ctrl, key)
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-1350, 650)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.55; cr.elements[0].color = (1.0, 0.42, 0.02, 1)   # Phase 7: more saturated (AgX desaturates)
    cr.elements[1].position = 1.00; cr.elements[1].color = (1.0, 0.08, 0.00, 1)
    nt.links.new(val.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.location = (-1350, 450)
    sub.inputs[1].default_value = 0.50; sub.use_clamp = True   # plateau (0.6) = faint, >boiling (1.0) = strong
    nt.links.new(val.outputs[0], sub.inputs[0])
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.location = (-1150, 450)
    k.inputs[1].default_value = 6.0 * gain
    nt.links.new(sub.outputs[0], k.inputs[0])
    out = k.outputs[0]
    if zmask:
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1600, 300)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-1450, 300)
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.location = (-1300, 300)
        mr.inputs["From Min"].default_value = zmask[0]; mr.inputs["From Max"].default_value = zmask[1]
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.location = (-1000, 400)
        nt.links.new(out, mm.inputs[0]); nt.links.new(mr.outputs["Result"], mm.inputs[1])
        out = mm.outputs[0]
    nt.links.new(out, b.inputs["Emission Strength"])


def wire(ctrl):
    """Connect every known asset root present in the current file to the controller."""
    wired = []
    for o in _find("FOOD_Root"):
        for k in ("water_level", "rice_swell", "boil"):
            _drv(o, f'["{k}"]', None, ctrl, k); wired.append(f"{o.name}.{k}")
    for o in _find("STEAM_Root"):
        _drv(o, '["steam"]', None, ctrl, "steam"); wired.append(f"{o.name}.steam")
    for o in _find("SENS_Root"):
        _drv(o, '["attached"]', None, ctrl, "attached"); wired.append(f"{o.name}.attached")
    for o in _find("RC_Root"):
        _drv(o, '["lever_down"]', None, ctrl, "attached")
        _drv(o, '["lamp_cook"]', None, ctrl, "attached")
        _drv(o, '["lamp_warm"]', None, ctrl, "attached", "1 - var"); wired.append(f"{o.name}.lever/lamps")
    for o in _find("TRACE_Root"):   # Phase 5: current shown only while the bridge contact is closed
        _drv(o, '["flow"]', None, ctrl, "attached"); wired.append(f"{o.name}.flow")
    for o in _find("HEAT_Root"):
        _drv(o, '["glow"]', None, ctrl, "attached"); wired.append(f"{o.name}.glow")
    for o in _find("MICRO_Root"):
        _drv(o, '["boil"]', None, ctrl, "boil"); _drv(o, '["heat"]', None, ctrl, "temp"); wired.append(f"{o.name}.boil/heat")
    for o in _find("GRAIN_Root"):
        _drv(o, '["swell"]', None, ctrl, "rice_swell"); _drv(o, '["water_level"]', None, ctrl, "water_level")
        wired.append(f"{o.name}.swell/water")
    for m in bpy.data.materials:
        base = m.name.split(".")[0]
        if base in ("MAT_POT_Outer", "MAT_POT_Inner", "MAT_CutFace_Pot"):   # cut faces carry the cutter material
            heat_overlay(m, ctrl, zmask=(0.068, 0.082)); wired.append(m.name)
        elif base in ("MAT_HEAT_Plate", "MAT_CutFace_Heater"):
            heat_overlay(m, ctrl, gain=0.5); wired.append(m.name)
        elif base in ("MAT_SENS_Cap", "MAT_SENS_SpecialMetal"):
            heat_overlay(m, ctrl, gain=1.0); wired.append(m.name)
    return wired
