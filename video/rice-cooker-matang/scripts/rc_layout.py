"""Shared circuit layout (cooker space, metres) so the 3D wires (thermo_sensor.blend) and the schematic
current tracer (circuit_tracer.blend) follow exactly the same path. Pure Python + mathutils, no bpy.

Circuit (simplified series loop, schematic): cord -> supply wire -> fixed pad A -> bridge (moving contact)
-> fixed pad B -> heater wire -> terminal 1 -> heating element ring -> terminal 2 -> return wire -> cord.
The keep-warm circuit is not modelled (claim C7 held)."""
import math
from mathutils import Vector

CONTACT_Y = -0.095
ARM_PIVOT_Z = 0.020
MOV_Z = ARM_PIVOT_Z - 0.0030            # moving bridge centre (cook)
FIX_TOP = MOV_Z - 0.00125               # fixed pad top = bridge bottom when closed
FIX_Z = FIX_TOP - 0.00125               # fixed pad centre
PAD_X = 0.0055                          # pads at x = -PAD_X (A, supply) and +PAD_X (B, heater)
HEATER_FLOOR = 0.050
ELEMENT_Z = HEATER_FLOOR - 0.0015       # element ring centre height (heater_plate.blend)
ELEMENT_R = 0.060
TERM_X, TERM_Y = 0.012, -0.060
TERM_BOTTOM = HEATER_FLOOR - 0.018      # terminal bottom z
CORD_IN = Vector((0.0, 0.128, 0.035))

SUPPLY = [CORD_IN + Vector((-0.004, 0, 0)), Vector((-0.008, 0.100, 0.012)), Vector((-0.016, -0.030, 0.011)),
          Vector((-PAD_X - 0.002, -0.086, FIX_Z - 0.002)), Vector((-PAD_X, CONTACT_Y, FIX_Z - 0.0012))]
HEATER = [Vector((PAD_X, CONTACT_Y, FIX_Z - 0.0012)), Vector((PAD_X + 0.003, -0.086, FIX_Z)),
          Vector((0.011, -0.072, 0.024)), Vector((TERM_X, TERM_Y, TERM_BOTTOM))]
RETURN = [Vector((-TERM_X, TERM_Y, TERM_BOTTOM)), Vector((-0.020, -0.030, 0.013)), Vector((-0.002, 0.100, 0.013)),
          CORD_IN + Vector((0.004, 0, 0))]


def catmull(points, per_seg=12):
    """Centripetal-ish uniform Catmull-Rom through the points (endpoints duplicated)."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(per_seg):
            t = k / per_seg
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(Vector(points[-1]))
    return out


def resample(points, step):
    """Even spacing along the polyline (keeps dashes evenly spaced)."""
    out = [Vector(points[0])]
    carry = 0.0
    for a, b in zip(points, points[1:]):
        seg = (b - a).length
        d = step - carry
        while d <= seg:
            out.append(a.lerp(b, d / seg))
            d += step
        carry = seg - (d - step)
    if (out[-1] - points[-1]).length > 1e-6:
        out.append(Vector(points[-1]))
    return out


def element_arc(n=96):
    """Ring from terminal 1 (x=+TERM_X) the long way round to terminal 2 (x=-TERM_X)."""
    a0 = math.atan2(TERM_Y, TERM_X)                  # about -78.7 deg
    a1 = math.atan2(TERM_Y, -TERM_X) + 2 * math.pi    # about 258.7 deg
    return [Vector((ELEMENT_R * math.cos(a0 + (a1 - a0) * i / n), ELEMENT_R * math.sin(a0 + (a1 - a0) * i / n), ELEMENT_Z))
            for i in range(n + 1)]


def full_path(step=0.0015):
    """Ordered (point, kind) list for the whole loop; kind in {'wire','contact','element','terminal'}."""
    pieces = []
    pieces += [(p, "wire") for p in catmull(SUPPLY)]
    pieces += [(Vector((-PAD_X, CONTACT_Y, MOV_Z)), "contact"), (Vector((PAD_X, CONTACT_Y, MOV_Z)), "contact")]
    pieces += [(p, "wire") for p in catmull(HEATER)]
    pieces += [(Vector((TERM_X, TERM_Y, ELEMENT_Z - 0.006)), "terminal")]
    pieces += [(p, "element") for p in element_arc()]
    pieces += [(Vector((-TERM_X, TERM_Y, ELEMENT_Z - 0.006)), "terminal")]
    pieces += [(p, "wire") for p in catmull(RETURN)]
    # resample piecewise so each kind keeps its radius but spacing stays even
    pts = [p for p, _ in pieces]
    kinds = [k for _, k in pieces]
    even = resample(pts, step)
    out = []
    j = 0
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + (b - a).length)
    s = 0.0
    for i, p in enumerate(even):
        s = i * step
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        out.append((p, kinds[min(j + 1, len(kinds) - 1)]))
    return out, acc[-1]
