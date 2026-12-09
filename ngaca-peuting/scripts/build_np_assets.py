"""Build new reusable assets for 'Ngaca Peuting' -> assets/PROP_ngaca.blend (Blender 5.2, Eevee, clay/stylized).

Collections:
  PROP_mirror        wall mirror (frame + deep liner + faint glass sheen) + MIRROR_Cutter (boolean hole helper, never renders)
  PROP_vanity        small dressing table under the mirror + set dressing (comb, bottle, brush)
  PROP_key           motorcycle key with fob (S15, Arabic line 'Aina al-miftaahu')
  PROP_calendar      desk calendar with 3D '2010' page (S03A)
  PROP_booth         one test booth of the 2010 study: chair, mirror on stand, 25 W bulb, kitchen timer (S03B)
  MASKS              clay 'reflection faces' (head centre = MASK_<key>_Root origin, face looks toward -Y)

Mirror local frame: origin = mirror centre on the wall's inner face; +Y points into the room; the glass/mirror plane is at
local y = MIRROR_DEPTH (-0.15, i.e. behind the wall face) so a mirrored copy of the room can be placed behind it.
No text overlays: the only text is diegetic 3D print ('2010', '25W').
Usage: blender -b --python scripts/build_np_assets.py"""
import math
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import np_build as C

deg = math.radians
MIRROR_W, MIRROR_H, MIRROR_DEPTH = 0.66, 1.00, -0.15


# ------------------------------------------------------------------ materials
def clay(name, color, rough=0.68, sss=0.0, bump=0.06, scale=55.0):
    """Matte plasticine: Noise+Voronoi fingerprint bump, optional light subsurface for skin."""
    m = C.principled(name, color, rough=rough)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.02
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, -300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -250), Scale=scale, Detail=4.0)
    vo = C.node(nt, "ShaderNodeTexVoronoi", loc=(-700, -500), Scale=scale * 2.2)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mix = C.node(nt, "ShaderNodeMath", loc=(-480, -350))
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(vo.outputs["Distance"], mix.inputs[0])
    mix.inputs[1].default_value = 0.35
    nt.links.new(nz.outputs["Fac"], mix.inputs[2])
    bp = C.node(nt, "ShaderNodeBump", loc=(-260, -350), Strength=bump, Distance=0.02)
    nt.links.new(mix.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(name, color=(0.30, 0.17, 0.09)):
    m = C.principled(name, color, rough=0.55)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1000, 0))
    wv = C.node(nt, "ShaderNodeTexWave", loc=(-800, 0), Scale=6.0, Distortion=6.0, Detail=3.0)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-800, -250), Scale=40.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = C.ramp(nt, [(0.0, tuple(c * 0.7 for c in color)), (1.0, tuple(min(1, c * 1.35) for c in color))], loc=(-550, 0))
    nt.links.new(wv.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bp = C.node(nt, "ShaderNodeBump", loc=(-300, -250), Strength=0.08)
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


MAT = {}


def mats():
    MAT["frame"] = wood("NP_MirrorFrameWood", (0.26, 0.13, 0.07))
    MAT["liner"] = C.principled("NP_MirrorLiner", (0.05, 0.035, 0.03), rough=0.8)
    g = C.principled("NP_MirrorGlassSheen", (0.75, 0.82, 0.9), rough=0.06, alpha=0.07)
    g.use_backface_culling = False
    MAT["glass"] = g
    MAT["table"] = wood("NP_VanityWood", (0.42, 0.26, 0.14))
    MAT["metal"] = C.principled("NP_Metal", (0.75, 0.75, 0.78), rough=0.3, metal=1.0)
    MAT["black"] = C.principled("NP_BeadBlack", (0.01, 0.01, 0.012), rough=0.08, coat=0.6)
    MAT["white"] = C.principled("NP_Catchlight", (1, 1, 1), rough=0.2, emit=(1, 1, 1), emit_strength=0.6)
    MAT["paper"] = clay("NP_Paper", (0.86, 0.83, 0.74), rough=0.8, bump=0.03, scale=120)
    MAT["ink"] = C.principled("NP_InkRed", (0.65, 0.05, 0.04), rough=0.6)
    MAT["ink_dark"] = C.principled("NP_InkDark", (0.06, 0.06, 0.08), rough=0.6)
    MAT["bulb"] = C.principled("NP_BulbGlass", (1.0, 0.85, 0.55), rough=0.2, emit=(1.0, 0.72, 0.38), emit_strength=1.2)
    MAT["cord"] = C.principled("NP_Cord", (0.03, 0.03, 0.03), rough=0.6)
    MAT["teal"] = clay("NP_ClayTeal", (0.15, 0.45, 0.45))
    MAT["red"] = clay("NP_ClayRed", (0.75, 0.15, 0.12))
    MAT["yellow"] = clay("NP_ClayYellow", (0.95, 0.75, 0.2))
    MAT["pink"] = clay("NP_ClayPink", (0.95, 0.55, 0.62))
    MAT["ivory"] = clay("NP_ClayIvory", (0.92, 0.88, 0.78))
    MAT["dark"] = clay("NP_ClayMouth", (0.12, 0.03, 0.04), rough=0.5)


# ------------------------------------------------------------------ helpers
def sph(name, coll, loc, scale, mat, parent, segs=32):
    o = C.prim("sphere", name, coll, segments=segs, ring_count=segs // 2, radius=1.0, location=loc)
    o.scale = scale
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o


def box(name, coll, loc, dims, mat, parent, bev=0.004):
    o = C.prim("cube", name, coll, size=1.0, location=loc)
    o.scale = dims
    C.apply_scale(o)
    if bev:
        C.bevel(o, bev, 2)
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o


def cyl(name, coll, loc, r, depth, mat, parent, rot=(0, 0, 0), verts=32):
    o = C.prim("cyl", name, coll, vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o


def cone(name, coll, loc, r1, r2, depth, mat, parent, rot=(0, 0, 0)):
    o = C.prim("cone", name, coll, vertices=24, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o


def torus(name, coll, loc, R, r, mat, parent, rot=(0, 0, 0)):
    o = C.prim("torus", name, coll, major_radius=R, minor_radius=r, major_segments=40, minor_segments=12,
               location=loc, rotation=rot)
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o


def text3d(name, coll, body, loc, size, mat, parent, rot=(deg(90), 0, 0), extrude=0.0012):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_line = 1.4
    o = bpy.data.objects.new(name, cu)
    coll.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    C.keep_parent(o, parent)
    return o


def bead_eyes(key, coll, root, x=0.045, y=-0.112, z=0.02, r=0.021):
    for s in (1, -1):
        e = sph(f"MASK_{key}_Eye{'L' if s > 0 else 'R'}", coll, (s * x, y, z), (r, r * 0.8, r), MAT["black"], root, 24)
        cl = sph(f"MASK_{key}_Catch{'L' if s > 0 else 'R'}", coll, (s * x - 0.006, y - r * 0.75, z + 0.008),
                 (0.005, 0.003, 0.005), MAT["white"], root, 12)
        e.visible_shadow = cl.visible_shadow = False


def brows(key, coll, root, mat, x=0.045, z=0.058, y=-0.112, tilt=12, w=0.022, t=0.006):
    for s in (1, -1):
        b = box(f"MASK_{key}_Brow{'L' if s > 0 else 'R'}", coll, (s * x, y, z), (w, 0.008, t), mat, root, 0.002)
        b.rotation_euler = (0, s * deg(-tilt), 0)


def mouth(key, coll, root, z=-0.06, y=-0.118, w=0.03, h=0.008):
    return sph(f"MASK_{key}_Mouth", coll, (0, y, z), (w, 0.01, h), MAT["dark"], root, 24)


# ------------------------------------------------------------------ masks
def mask_root(key, coll, x):
    r = C.empty(f"MASK_{key}_Root", coll, loc=(0, 0, 0), size=0.12)
    r["lineup_x"] = x
    return r


def build_masks(coll):
    skin_dad = clay("NP_SkinDad", (0.72, 0.47, 0.34), sss=0.08)
    skin_gma = clay("NP_SkinGrandma", (0.86, 0.66, 0.55), sss=0.08)
    skin_baby = clay("NP_SkinBaby", (0.96, 0.74, 0.64), sss=0.1)
    hair_black = clay("NP_HairBlack", (0.04, 0.035, 0.035), rough=0.75)
    hair_grey = clay("NP_HairGrey", (0.72, 0.72, 0.74), rough=0.75)
    cat_o = clay("NP_CatOrange", (0.95, 0.5, 0.16))
    cream = clay("NP_Cream", (0.96, 0.9, 0.8))
    pig = clay("NP_Pig", (0.95, 0.6, 0.64))
    pig_d = clay("NP_PigSnout", (0.98, 0.7, 0.74))
    lion = clay("NP_Lion", (0.93, 0.68, 0.3))
    mane = clay("NP_Mane", (0.62, 0.3, 0.1))
    dog = clay("NP_Dog", (0.58, 0.38, 0.22))
    dog_d = clay("NP_DogEar", (0.32, 0.19, 0.1))
    tan = clay("NP_Tan", (0.86, 0.7, 0.5))
    donkey = clay("NP_Donkey", (0.55, 0.53, 0.56))
    donkey_l = clay("NP_DonkeyMuzzle", (0.82, 0.8, 0.8))
    bug = clay("NP_Bug", (0.5, 0.17, 0.1))
    bug_d = clay("NP_BugStripe", (0.25, 0.07, 0.05))
    mon = clay("NP_Monster", (0.42, 0.24, 0.58))
    mon_d = clay("NP_MonsterWart", (0.3, 0.6, 0.42))

    # parent (dad, 'kolotna')
    k = "parent"; r = mask_root(k, coll, 0)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.135, 0.135, 0.16), skin_dad, r)
    sph(f"MASK_{k}_Hair", coll, (0, 0.025, 0.07), (0.142, 0.13, 0.11), hair_black, r)
    for s in (1, -1):
        sph(f"MASK_{k}_Ear{s}", coll, (s * 0.133, 0.0, 0.0), (0.02, 0.03, 0.04), skin_dad, r)
        m = sph(f"MASK_{k}_Mustache{s}", coll, (s * 0.024, -0.126, -0.04), (0.03, 0.012, 0.011), hair_black, r)
        m.rotation_euler = (0, s * deg(-14), 0)
    bead_eyes(k, coll, r, z=0.025)
    brows(k, coll, r, hair_black, z=0.066, w=0.028, t=0.009, tilt=-6)
    sph(f"MASK_{k}_Nose", coll, (0, -0.138, -0.005), (0.022, 0.02, 0.026), skin_dad, r)
    mouth(k, coll, r, z=-0.075, y=-0.122, w=0.028)

    # grandma ('nenek-nenek')
    k = "grandma"; r = mask_root(k, coll, 1)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.13, 0.13, 0.145), skin_gma, r)
    sph(f"MASK_{k}_Hair", coll, (0, 0.03, 0.06), (0.138, 0.125, 0.1), hair_grey, r)
    sph(f"MASK_{k}_Bun", coll, (0, 0.08, 0.13), (0.055, 0.05, 0.05), hair_grey, r)
    bead_eyes(k, coll, r, z=0.015, r=0.017)
    for s in (1, -1):
        torus(f"MASK_{k}_Glass{s}", coll, (s * 0.045, -0.13, 0.015), 0.03, 0.0035, MAT["metal"], r, rot=(deg(90), 0, 0))
        sph(f"MASK_{k}_Cheek{s}", coll, (s * 0.07, -0.098, -0.03), (0.025, 0.012, 0.018), pig, r)
    cyl(f"MASK_{k}_Bridge", coll, (0, -0.133, 0.02), 0.003, 0.03, MAT["metal"], r, rot=(0, deg(90), 0))
    brows(k, coll, r, hair_grey, z=0.055, tilt=-10)
    sph(f"MASK_{k}_Nose", coll, (0, -0.135, -0.02), (0.02, 0.018, 0.022), skin_gma, r)
    mouth(k, coll, r, z=-0.07, y=-0.118, w=0.03, h=0.006)

    # baby ('anak kecil')
    k = "baby"; r = mask_root(k, coll, 2)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.14, 0.135, 0.135), skin_baby, r)
    torus(f"MASK_{k}_Curl", coll, (0, -0.01, 0.14), 0.018, 0.005, hair_black, r, rot=(deg(90), 0, 0))
    bead_eyes(k, coll, r, x=0.05, y=-0.118, z=0.0, r=0.027)
    for s in (1, -1):
        sph(f"MASK_{k}_Cheek{s}", coll, (s * 0.075, -0.1, -0.045), (0.03, 0.015, 0.022), pig, r)
        sph(f"MASK_{k}_Ear{s}", coll, (s * 0.137, 0, -0.01), (0.018, 0.028, 0.035), skin_baby, r)
    brows(k, coll, r, hair_black, x=0.05, z=0.045, w=0.016, t=0.004, tilt=-8)
    torus(f"MASK_{k}_Pacifier", coll, (0, -0.145, -0.06), 0.022, 0.006, MAT["teal"], r, rot=(deg(90), 0, 0))
    cyl(f"MASK_{k}_PacifierShield", coll, (0, -0.135, -0.06), 0.03, 0.008, MAT["yellow"], r, rot=(deg(90), 0, 0))

    # cat ('ucing')
    k = "cat"; r = mask_root(k, coll, 3)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.14, 0.12, 0.12), cat_o, r)
    for s in (1, -1):
        cone(f"MASK_{k}_Ear{s}", coll, (s * 0.08, 0.0, 0.115), 0.045, 0.004, 0.09, cat_o, r, rot=(0, s * deg(20), 0))
        cone(f"MASK_{k}_EarIn{s}", coll, (s * 0.08, -0.012, 0.108), 0.028, 0.003, 0.06, pig, r, rot=(0, s * deg(20), 0))
        sph(f"MASK_{k}_Muzzle{s}", coll, (s * 0.024, -0.105, -0.035), (0.03, 0.025, 0.025), cream, r)
        for i, a in enumerate((-12, 0, 12)):
            w = cyl(f"MASK_{k}_Whisker{s}{i}", coll, (s * 0.085, -0.115, -0.03 + i * 0.008), 0.0015, 0.08, MAT["ivory"], r,
                    rot=(0, deg(90), s * deg(10)))
            w.rotation_euler = (0, deg(90) + s * deg(a), s * deg(8))
    bead_eyes(k, coll, r, x=0.048, y=-0.1, z=0.022, r=0.022)
    cone(f"MASK_{k}_Nose", coll, (0, -0.132, -0.008), 0.012, 0.002, 0.014, pig, r, rot=(deg(180), 0, 0))

    # pig ('babi')
    k = "pig"; r = mask_root(k, coll, 4)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.14, 0.13, 0.125), pig, r)
    cyl(f"MASK_{k}_Snout", coll, (0, -0.135, -0.025), 0.045, 0.045, pig_d, r, rot=(deg(90), 0, 0))
    for s in (1, -1):
        sph(f"MASK_{k}_Nostril{s}", coll, (s * 0.016, -0.158, -0.025), (0.008, 0.004, 0.013), MAT["dark"], r, 16)
        e = cone(f"MASK_{k}_Ear{s}", coll, (s * 0.085, -0.02, 0.105), 0.04, 0.005, 0.07, pig, r, rot=(deg(-35), s * deg(25), 0))
    bead_eyes(k, coll, r, x=0.05, y=-0.11, z=0.035, r=0.018)

    # lion ('singa')
    k = "lion"; r = mask_root(k, coll, 5)
    for i in range(16):
        a = 2 * math.pi * i / 16
        sph(f"MASK_{k}_Mane{i:02d}", coll, (0.145 * math.cos(a), 0.035, 0.145 * math.sin(a)), (0.065, 0.05, 0.065), mane, r, 20)
    sph(f"MASK_{k}_Head", coll, (0, -0.01, 0), (0.125, 0.115, 0.125), lion, r)
    for s in (1, -1):
        sph(f"MASK_{k}_Muzzle{s}", coll, (s * 0.026, -0.11, -0.045), (0.032, 0.026, 0.026), cream, r)
        sph(f"MASK_{k}_Ear{s}", coll, (s * 0.1, 0.0, 0.1), (0.03, 0.02, 0.03), lion, r)
    bead_eyes(k, coll, r, x=0.045, y=-0.112, z=0.025, r=0.019)
    brows(k, coll, r, mane, z=0.06, tilt=8)
    sph(f"MASK_{k}_Nose", coll, (0, -0.135, -0.012), (0.022, 0.014, 0.014), MAT["dark"], r)

    # dog ('anjing')
    k = "dog"; r = mask_root(k, coll, 6)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0.01), (0.125, 0.125, 0.13), dog, r)
    sph(f"MASK_{k}_Snout", coll, (0, -0.12, -0.035), (0.055, 0.08, 0.05), tan, r)
    sph(f"MASK_{k}_Nose", coll, (0, -0.198, -0.015), (0.022, 0.016, 0.017), MAT["black"], r)
    sph(f"MASK_{k}_Tongue", coll, (0, -0.16, -0.08), (0.018, 0.02, 0.012), pig, r)
    for s in (1, -1):
        e = sph(f"MASK_{k}_Ear{s}", coll, (s * 0.125, 0.0, -0.01), (0.03, 0.055, 0.09), dog_d, r)
        e.rotation_euler = (0, s * deg(-15), 0)
    bead_eyes(k, coll, r, x=0.045, y=-0.11, z=0.04, r=0.019)
    brows(k, coll, r, dog_d, z=0.075, tilt=-14)

    # donkey ('goblok' visual pun)
    k = "donkey"; r = mask_root(k, coll, 7)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0.02), (0.11, 0.12, 0.14), donkey, r)
    sph(f"MASK_{k}_Muzzle", coll, (0, -0.09, -0.08), (0.08, 0.09, 0.07), donkey_l, r)
    for s in (1, -1):
        e = sph(f"MASK_{k}_Ear{s}", coll, (s * 0.06, 0.02, 0.2), (0.03, 0.02, 0.1), donkey, r)
        e.rotation_euler = (0, s * deg(18), 0)
        sph(f"MASK_{k}_Nostril{s}", coll, (s * 0.03, -0.17, -0.06), (0.01, 0.006, 0.014), MAT["dark"], r, 16)
        box(f"MASK_{k}_Tooth{s}", coll, (s * 0.012, -0.172, -0.118), (0.02, 0.008, 0.026), MAT["ivory"], r, 0.003)
    sph(f"MASK_{k}_Tuft", coll, (0, -0.02, 0.15), (0.04, 0.05, 0.03), MAT["ink_dark"], r)
    bead_eyes(k, coll, r, x=0.06, y=-0.085, z=0.05, r=0.02)

    # bedbug ('bangsat' = kepinding: visual pun)
    k = "bedbug"; r = mask_root(k, coll, 8)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.13, 0.12, 0.13), bug, r)
    for i, z in enumerate((-0.06, -0.01, 0.04)):
        torus(f"MASK_{k}_Stripe{i}", coll, (0, 0.0, z), 0.13 * math.sqrt(max(0.05, 1 - (z / 0.13) ** 2)), 0.006, bug_d, r)
    for s in (1, -1):
        cyl(f"MASK_{k}_Antenna{s}", coll, (s * 0.035, -0.06, 0.16), 0.004, 0.09, bug_d, r, rot=(deg(-20), s * deg(25), 0))
        sph(f"MASK_{k}_AntTip{s}", coll, (s * 0.055, -0.075, 0.2), (0.012, 0.012, 0.012), bug_d, r, 16)
        cone(f"MASK_{k}_Mandible{s}", coll, (s * 0.02, -0.125, -0.07), 0.01, 0.002, 0.03, MAT["ink_dark"], r, rot=(deg(100), 0, 0))
    bead_eyes(k, coll, r, x=0.04, y=-0.11, z=0.03, r=0.016)

    # monster (friendly-spooky clay, no gore)
    k = "monster"; r = mask_root(k, coll, 9)
    sph(f"MASK_{k}_Head", coll, (0, 0, 0), (0.15, 0.14, 0.16), mon, r)
    for s in (1, -1):
        cone(f"MASK_{k}_Horn{s}", coll, (s * 0.075, 0.0, 0.145), 0.025, 0.004, 0.08, MAT["ivory"], r, rot=(0, s * deg(25), 0))
    for i, p in enumerate(((0.08, -0.1, 0.07), (-0.09, -0.09, -0.02), (0.1, -0.08, -0.05), (-0.05, -0.12, 0.09))):
        sph(f"MASK_{k}_Wart{i}", coll, p, (0.014, 0.01, 0.014), mon_d, r, 16)
    sph(f"MASK_{k}_EyeWhite", coll, (0, -0.118, 0.035), (0.045, 0.03, 0.045), MAT["ivory"], r)
    sph(f"MASK_{k}_Pupil", coll, (0, -0.146, 0.035), (0.02, 0.008, 0.02), MAT["black"], r)
    sph(f"MASK_{k}_Catch", coll, (-0.008, -0.153, 0.045), (0.005, 0.002, 0.005), MAT["white"], r, 12)
    mouth(k, coll, r, z=-0.065, y=-0.122, w=0.065, h=0.024)
    for i in range(4):
        x = -0.04 + i * 0.027
        box(f"MASK_{k}_Tooth{i}", coll, (x, -0.138, -0.05 if i % 2 else -0.078), (0.014, 0.006, 0.016), MAT["ivory"], r, 0.003)
    brows(k, coll, r, MAT["ink_dark"], x=0.03, z=0.095, w=0.03, t=0.009, tilt=-22)


# ------------------------------------------------------------------ props
def build_mirror(coll):
    r = C.empty("MIRROR_Root", coll, size=0.2)
    r["mirror_plane_local_y"] = MIRROR_DEPTH
    r["hole_w"], r["hole_h"] = MIRROR_W, MIRROR_H
    w, h, bar, d = MIRROR_W, MIRROR_H, 0.075, 0.045
    for n, loc, dims in (("Top", (0, d / 2, h / 2 + bar / 2), (w + 2 * bar, d, bar)),
                         ("Bottom", (0, d / 2, -h / 2 - bar / 2), (w + 2 * bar, d, bar)),
                         ("Left", (-w / 2 - bar / 2, d / 2, 0), (bar, d, h)),
                         ("Right", (w / 2 + bar / 2, d / 2, 0), (bar, d, h))):
        o = box(f"MIRROR_Frame{n}", coll, loc, dims, MAT["frame"], r, 0.012)
    # crown ornament on top (silhouette reads as an old dressing mirror)
    o = cyl("MIRROR_Crown", coll, (0, d / 2, h / 2 + bar + 0.02), 0.12, d * 0.9, MAT["frame"], r, rot=(deg(90), 0, 0), verts=48)
    C.bevel(o, 0.008, 2)
    # deep liner hides the wall thickness between the room and the mirror plane
    ld = -MIRROR_DEPTH + 0.02
    for n, loc, dims in (("Top", (0, -ld / 2 + 0.01, h / 2), (w, ld, 0.01)), ("Bottom", (0, -ld / 2 + 0.01, -h / 2), (w, ld, 0.01)),
                         ("Left", (-w / 2, -ld / 2 + 0.01, 0), (0.01, ld, h)), ("Right", (w / 2, -ld / 2 + 0.01, 0), (0.01, ld, h))):
        box(f"MIRROR_Liner{n}", coll, loc, dims, MAT["liner"], r, 0)
    g = C.prim("plane", "MIRROR_GlassSheen", coll, size=1.0, location=(0, MIRROR_DEPTH + 0.002, 0), rotation=(deg(90), 0, 0))
    g.scale = (w, h, 1)
    C.apply_scale(g)
    C.assign(g, MAT["glass"])
    g.visible_shadow = False
    C.keep_parent(g, r)
    cut = box("MIRROR_Cutter", coll, (0, -0.05, 0), (w, 0.6, h), MAT["liner"], r, 0)
    cut.hide_render = True
    cut.display_type = "WIRE"
    return r


def build_vanity(coll):
    r = C.empty("VANITY_Root", coll, size=0.2)       # origin on the floor, back edge against the wall (+Y = room)
    top_z, wd, dp = 0.72, 0.9, 0.3
    box("VANITY_Top", coll, (0, dp / 2, top_z - 0.02), (wd, dp, 0.04), MAT["table"], r, 0.008)
    box("VANITY_Apron", coll, (0, dp - 0.01, top_z - 0.09), (wd - 0.04, 0.02, 0.1), MAT["table"], r, 0.004)
    box("VANITY_DrawerFace", coll, (0, dp + 0.001, top_z - 0.09), (0.3, 0.012, 0.07), MAT["frame"], r, 0.004)
    sph("VANITY_Knob", coll, (0, dp + 0.012, top_z - 0.09), (0.012, 0.012, 0.012), MAT["metal"], r, 16)
    for sx in (-1, 1):
        for sy in (0.03, dp - 0.03):
            cyl(f"VANITY_Leg{sx}{sy:.2f}", coll, (sx * (wd / 2 - 0.04), sy, (top_z - 0.04) / 2), 0.02, top_z - 0.04, MAT["table"], r, verts=16)
    # set dressing
    cyl("VANITY_Bottle", coll, (-0.3, 0.12, top_z + 0.06), 0.025, 0.12, MAT["teal"], r)
    cyl("VANITY_BottleCap", coll, (-0.3, 0.12, top_z + 0.13), 0.012, 0.025, MAT["ivory"], r)
    cyl("VANITY_Jar", coll, (-0.22, 0.18, top_z + 0.025), 0.035, 0.05, MAT["pink"], r)
    box("VANITY_Comb", coll, (0.25, 0.15, top_z + 0.006), (0.16, 0.035, 0.008), MAT["red"], r, 0.002)
    for i in range(10):
        box(f"VANITY_CombTooth{i}", coll, (0.18 + i * 0.015, 0.128, top_z + 0.006), (0.004, 0.02, 0.006), MAT["red"], r, 0)
    o = sph("VANITY_BrushHead", coll, (0.05, 0.2, top_z + 0.018), (0.05, 0.035, 0.016), MAT["yellow"], r)
    box("VANITY_BrushHandle", coll, (0.13, 0.22, top_z + 0.012), (0.1, 0.02, 0.012), MAT["yellow"], r, 0.004)
    C.empty("ANCHOR_VanityKeySpot", coll, loc=(0.02, 0.16, top_z + 0.004), parent=r, size=0.05)
    return r


def build_key(coll):
    r = C.empty("KEY_Root", coll, size=0.05)        # lies flat, origin at the ring centre
    torus("KEY_Ring", coll, (0, 0, 0.003), 0.016, 0.0025, MAT["metal"], r)
    blade = box("KEY_Blade", coll, (0.055, 0, 0.003), (0.06, 0.012, 0.003), MAT["metal"], r, 0.0008)
    for i in range(4):
        box(f"KEY_Notch{i}", coll, (0.04 + i * 0.012, -0.006, 0.003), (0.004, 0.004, 0.003), MAT["metal"], r, 0)
    box("KEY_Head", coll, (0.025, 0, 0.004), (0.022, 0.026, 0.007), MAT["ink_dark"], r, 0.003)
    sph("KEY_Fob", coll, (-0.035, -0.01, 0.009), (0.026, 0.016, 0.009), MAT["red"], r)
    return r


def build_calendar(coll):
    r = C.empty("CAL_Root", coll, size=0.1)          # stands on a table, page faces -Y
    for s in (1, -1):
        b = box(f"CAL_Leg{s}", coll, (0, s * 0.045, 0.1), (0.24, 0.006, 0.21), MAT["ink_dark"], r, 0.002)
        b.rotation_euler = (s * deg(-16), 0, 0)
    pg = box("CAL_Page", coll, (0, -0.075, 0.1), (0.23, 0.004, 0.2), MAT["paper"], r, 0.002)
    pg.rotation_euler = (deg(16), 0, 0)
    hdr = box("CAL_Header", coll, (0, -0.079, 0.175), (0.23, 0.004, 0.05), MAT["ink"], r, 0.002)
    hdr.rotation_euler = (deg(16), 0, 0)
    t = text3d("CAL_Year", coll, "2010", (0, -0.098, 0.095), 0.085, MAT["ink_dark"], r, rot=(deg(90 + 16), 0, 0))
    for i in range(7):
        cyl(f"CAL_Ring{i}", coll, (-0.09 + i * 0.03, -0.03, 0.205), 0.008, 0.012, MAT["metal"], r, rot=(0, deg(90), 0), verts=12)
    # flip page (animatable in the shot: rotation_euler.x around the top rings)
    piv = C.empty("CAL_FlipPivot", coll, loc=(0, -0.03, 0.205), parent=r, size=0.03)
    fp = box("CAL_FlipPage", coll, (0, -0.082, 0.1), (0.228, 0.003, 0.19), MAT["paper"], r, 0.001)
    fp.rotation_euler = (deg(16), 0, 0)
    C.keep_parent(fp, piv)
    t2 = text3d("CAL_YearOld", coll, "2009", (0, -0.086, 0.095), 0.07, MAT["ink_dark"], r, rot=(deg(90 + 16), 0, 0))
    t.visible_shadow = False; t2.visible_shadow = False      # no dark ghost of the digits on the page
    t2.location.y -= 0.008
    C.keep_parent(t2, piv)
    return r


def build_booth(coll):
    """One booth: chair facing a mirror on a stand, 25 W bulb hanging above, kitchen timer on a side stool.
    Origin on the floor at the chair; the mirror is toward -Y."""
    r = C.empty("BOOTH_Root", coll, size=0.2)
    seat_z = 0.45
    box("BOOTH_Seat", coll, (0, 0, seat_z), (0.4, 0.4, 0.04), MAT["frame"], r, 0.006)
    box("BOOTH_Back", coll, (0, 0.19, seat_z + 0.3), (0.4, 0.03, 0.5), MAT["frame"], r, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"BOOTH_Leg{sx}{sy}", coll, (sx * 0.17, sy * 0.17, seat_z / 2), (0.035, 0.035, seat_z), MAT["frame"], r, 0.004)
    # mirror on stand
    box("BOOTH_MirrorStand", coll, (0, -0.75, 0.55), (0.04, 0.04, 1.1), MAT["ink_dark"], r, 0.004)
    box("BOOTH_MirrorFoot", coll, (0, -0.75, 0.015), (0.4, 0.3, 0.03), MAT["ink_dark"], r, 0.004)
    fr = box("BOOTH_MirrorFrame", coll, (0, -0.73, 1.05), (0.42, 0.03, 0.55), MAT["frame"], r, 0.01)
    g = box("BOOTH_MirrorGlass", coll, (0, -0.713, 1.05), (0.36, 0.004, 0.49),
            C.principled("NP_BoothMirror", (0.6, 0.65, 0.72), rough=0.03, metal=1.0), r, 0)
    # bulb (25 W) hanging above and slightly behind the chair
    cyl("BOOTH_Cord", coll, (0, 0.05, 2.05), 0.004, 0.6, MAT["cord"], r, verts=8)
    cyl("BOOTH_Socket", coll, (0, 0.05, 1.72), 0.018, 0.06, MAT["ink_dark"], r)
    cyl("BOOTH_BulbBase", coll, (0, 0.05, 1.675), 0.014, 0.03, MAT["metal"], r)
    b = sph("BOOTH_Bulb", coll, (0, 0.05, 1.62), (0.032, 0.032, 0.042), MAT["bulb"], r)
    b.visible_shadow = False
    t = text3d("BOOTH_BulbLabel", coll, "25W", (0, 0.05 + 0.0182, 1.677), 0.011, MAT["ink_dark"], r,
               rot=(deg(90), 0, deg(180)), extrude=0.0005)     # +Y side: faces the SHOT_03B macro camera
    t.visible_shadow = False
    ld = bpy.data.lights.new("BOOTH_BulbLight", "POINT")
    ld.energy = 25.0
    ld.color = (1.0, 0.72, 0.42)
    ld.shadow_soft_size = 0.03
    lo = bpy.data.objects.new("BOOTH_BulbLight", ld)
    coll.objects.link(lo)
    lo.location = (0, 0.05, 1.6)
    C.keep_parent(lo, r)
    # kitchen timer on a side stool
    cyl("BOOTH_Stool", coll, (0.42, -0.2, 0.25), 0.12, 0.5, MAT["frame"], r)
    cyl("BOOTH_Timer", coll, (0.42, -0.2, 0.54), 0.05, 0.07, MAT["ivory"], r)
    piv = C.empty("BOOTH_TimerHandPivot", coll, loc=(0.42, -0.2, 0.578), parent=r, size=0.03)
    hand = box("BOOTH_TimerHand", coll, (0.42, -0.2 - 0.02, 0.578), (0.006, 0.04, 0.004), MAT["ink"], r, 0)
    C.keep_parent(hand, piv)
    for i in range(12):
        a = 2 * math.pi * i / 12
        box(f"BOOTH_TimerTick{i:02d}", coll, (0.42 + 0.042 * math.sin(a), -0.2 - 0.042 * math.cos(a), 0.576),
            (0.004, 0.01, 0.003), MAT["ink_dark"], r, 0)
    C.empty("ANCHOR_BoothHead", coll, loc=(0, -0.02, 1.0), parent=r, size=0.05)
    return r


def lineup_preview(masks_coll):
    """QA-only lineup render (not used by shots): previews/assets/masks_lineup.png."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 500, 100
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("WORLD_Lineup")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.07, 1)
    keep = set(masks_coll.all_objects)
    for o in bpy.data.objects:          # file is already saved: hiding the props here only affects this QA render
        if o not in keep:
            o.hide_render = True
    for o in masks_coll.objects:
        if o.name.endswith("_Root"):
            o.location.x = (o["lineup_x"] - 4.5) * 0.36
    cd = bpy.data.cameras.new("CAM_Lineup")
    cd.type = "ORTHO"
    cd.ortho_scale = 3.7
    cam = bpy.data.objects.new("CAM_Lineup", cd)
    sc.collection.objects.link(cam)
    cam.location = (0.25, -3, 0.25)
    cam.rotation_euler = (deg(86), 0, deg(4))
    sc.camera = cam
    for name, loc, e, col in (("Key", (2, -3, 2.5), 900, (1, 0.95, 0.9)), ("Fill", (-3, -2, 0.5), 300, (0.7, 0.8, 1)),
                              ("Rim", (0, 3, 2), 600, (0.6, 0.7, 1))):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.color, ld.size = e, col, 3
        lo = bpy.data.objects.new("LINEUP_" + name, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    out = C.PROJECT / "previews" / "assets" / "masks_lineup.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print("WROTE", out)
    for o in masks_coll.objects:
        if o.name.endswith("_Root"):
            o.location.x = 0.0
    bpy.data.objects.remove(cam)
    for o in [o for o in bpy.data.objects if o.name.startswith("LINEUP_")]:
        bpy.data.objects.remove(o)


def main():
    C.reset()
    mats()
    root = bpy.context.scene.collection
    cols = {n: C.collection(n) for n in ("PROP_mirror", "PROP_vanity", "PROP_key", "PROP_calendar", "PROP_booth", "MASKS")}
    build_mirror(cols["PROP_mirror"])
    build_vanity(cols["PROP_vanity"])
    build_key(cols["PROP_key"])
    build_calendar(cols["PROP_calendar"])
    build_booth(cols["PROP_booth"])
    build_masks(cols["MASKS"])
    for c in cols.values():
        C.stats(c)
    out = C.ASSETS / "PROP_ngaca.blend"
    C.save(out)
    if "--preview" in sys.argv:
        lineup_preview(cols["MASKS"])


if __name__ == "__main__":
    main()
