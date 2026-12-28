"""Shared clay/stylized helpers for disket-btk (copied from live-uji-nyali/scripts/lu_clay.py; from begadang-subuh/scripts/bs_clay.py) asset builders (copied from foto-bertiga/scripts/fb_clay.py) (Blender 5.2+, Eevee, 60 fps).

Adapted from kuping-ngiung/scripts/build_characters.py + build_bedroom_set.py + build_props_and_ear.py:
- make_clay_mat: AO crevice darkening + Noise/Voronoi fingerprint bump + roughness variation (+ light SSS)
- make_surface_mat: wood / fabric / plaster / tile procedural surfaces for the set
- sphere/capsule/box primitives that link straight into a collection and parent without inverse
"""
import math
import pathlib
import struct
import zlib

import bpy

ROOT = pathlib.Path(r"D:\Anim\video\tukang-ledeng")
ASSETS_DIR = ROOT / "assets"
TEX_DIR = ASSETS_DIR / "tex"
QA_DIR = ROOT / "qa"
for _d in (ASSETS_DIR, TEX_DIR, QA_DIR):
    _d.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT_CACHE.clear()
    sc = bpy.context.scene
    sc.render.fps = 60
    sc.render.fps_base = 1.0
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.engine = "BLENDER_EEVEE"


# ---------------------------------------------------------------- materials
_MAT_CACHE = {}


def make_clay_mat(name, base_color, roughness=0.66, sss_weight=0.06, bump_strength=0.035, emission=None,
                  emission_strength=0.0):
    if name in _MAT_CACHE and _MAT_CACHE[name].name in bpy.data.materials:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss_weight
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.015
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.12
    ao.inputs["Color"].default_value = (*base_color, 1.0)
    dark = tuple(max(0.0, c * 0.6) for c in base_color)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = (*dark, 1.0)
    mix_ao.inputs["B"].default_value = (*base_color, 1.0)
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 52.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 90.0
    mix_b = nt.nodes.new("ShaderNodeMix")
    mix_b.data_type = "FLOAT"
    mix_b.inputs["Factor"].default_value = 0.35
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.3, roughness - 0.08)
    map_r.inputs["To Max"].default_value = min(0.95, roughness + 0.08)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix_b.inputs["A"])
    nt.links.new(vor.outputs["Distance"], mix_b.inputs["B"])
    nt.links.new(mix_b.outputs["Result"], bump.inputs["Height"])
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _MAT_CACHE[name] = mat
    return mat


def make_glossy_mat(name, base_color, roughness=0.05):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_emit_mat(name, color, strength=4.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        set_blended(mat)
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def set_blended(mat):
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"


def make_surface_mat(name, color, roughness=0.72, mode="plaster", color2=None, scale=1.0):
    """Set surfaces: plaster | wood | fabric | tile (grout grid) | stripe (pinstripe fabric)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.25
    dark = tuple(max(0.0, c * 0.62) for c in color)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = (*dark, 1.0)
    mix_ao.inputs["B"].default_value = (*color, 1.0)
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.004
    col_out = mix_ao.outputs["Result"]

    if mode == "wood":
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.bands_direction = "Y"
        wave.inputs["Scale"].default_value = 6.0 * scale
        wave.inputs["Distortion"].default_value = 5.5
        wave.inputs["Detail"].default_value = 4.0
        mix_w = nt.nodes.new("ShaderNodeMix")
        mix_w.data_type = "RGBA"
        mix_w.inputs["B"].default_value = (*tuple(c * 0.66 for c in color), 1.0)
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(col_out, mix_w.inputs["A"])
        nt.links.new(wave.outputs["Fac"], mix_w.inputs["Factor"])
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.05
        col_out = mix_w.outputs["Result"]
    elif mode in ("fabric", "stripe"):
        wu = nt.nodes.new("ShaderNodeTexWave")
        wu.inputs["Scale"].default_value = 55.0 * scale
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.bands_direction = "Y"
        wv.inputs["Scale"].default_value = 55.0 * scale
        mf = nt.nodes.new("ShaderNodeMix")
        mf.data_type = "FLOAT"
        mf.inputs["Factor"].default_value = 0.5
        nt.links.new(tc.outputs["Object"], wu.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        nt.links.new(wu.outputs["Fac"], mf.inputs["A"])
        nt.links.new(wv.outputs["Fac"], mf.inputs["B"])
        nt.links.new(mf.outputs["Result"], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.04
        if mode == "stripe":
            # thin pinstripes along object Z (guling cover)
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            mth = nt.nodes.new("ShaderNodeMath")
            mth.operation = "PINGPONG"
            mth.inputs[1].default_value = 0.5
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = 6.0 * scale
            gt = nt.nodes.new("ShaderNodeMath")
            gt.operation = "GREATER_THAN"
            gt.inputs[1].default_value = 0.42
            ms = nt.nodes.new("ShaderNodeMix")
            ms.data_type = "RGBA"
            ms.inputs["B"].default_value = (*(color2 or (0.3, 0.45, 0.75)), 1.0)
            nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
            atan = nt.nodes.new("ShaderNodeMath")
            atan.operation = "ARCTAN2"
            nt.links.new(sep.outputs["X"], atan.inputs[0])
            nt.links.new(sep.outputs["Y"], atan.inputs[1])
            nt.links.new(atan.outputs["Value"], mul.inputs[0])
            nt.links.new(mul.outputs["Value"], mth.inputs[0])
            nt.links.new(mth.outputs["Value"], gt.inputs[0])
            nt.links.new(col_out, ms.inputs["A"])
            nt.links.new(gt.outputs["Value"], ms.inputs["Factor"])
            col_out = ms.outputs["Result"]
    elif mode == "tile":
        # ceramic floor tiles (keramik) with grout lines, using a brick texture as a square grid
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.0
        br.squash = 1.0
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.012
        br.inputs["Brick Width"].default_value = 0.40 * scale
        br.inputs["Row Height"].default_value = 0.40 * scale
        br.inputs["Color1"].default_value = (*color, 1.0)
        br.inputs["Color2"].default_value = (*tuple(c * 0.95 for c in color), 1.0)
        br.inputs["Mortar"].default_value = (*(color2 or (0.55, 0.53, 0.5)), 1.0)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        mm = nt.nodes.new("ShaderNodeMix")
        mm.data_type = "RGBA"
        mm.blend_type = "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        nt.links.new(br.outputs["Color"], mm.inputs["A"])
        nt.links.new(ao.outputs["AO"], mm.inputs["B"])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(br.outputs["Fac"], inv.inputs[1])
        nt.links.new(inv.outputs["Value"], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.12
        col_out = mm.outputs["Result"]
    else:  # plaster / painted wall
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 32.0 * scale
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.025

    nt.links.new(col_out, bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_image_mat(name, img_path, emission_strength=0.0, label="IMAGE", grayscale=False, sepia=False):
    """Material driven by an image texture node labelled `label` (builders swap node.image)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.45
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = label
    tex.label = label
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    tex.interpolation = "Cubic"
    col = tex.outputs["Color"]
    if sepia:
        mixs = nt.nodes.new("ShaderNodeMix")
        mixs.data_type = "RGBA"
        mixs.blend_type = "MULTIPLY"
        mixs.inputs["Factor"].default_value = 1.0
        mixs.inputs["B"].default_value = (1.0, 0.86, 0.64, 1.0)
        nt.links.new(col, mixs.inputs["A"])
        col = mixs.outputs["Result"]
    nt.links.new(col, bsdf.inputs["Base Color"])
    if emission_strength > 0 and "Emission Color" in bsdf.inputs:
        nt.links.new(col, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------- objects
def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_subsurf(obj, levels=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    for p in obj.data.polygons:
        p.use_smooth = True


def _finish(obj, name, mat, parent, col):
    obj.name = name
    obj.data.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    link_to(obj, col)
    return obj


def empty(name, loc, parent, col, size=0.08, kind="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    e.parent = parent
    col.objects.link(e)
    return e


def sphere(name, loc, scale, mat, parent, col, subsurf=2, rot=(0, 0, 0), segs=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = scale
    if subsurf > 0:
        add_subsurf(obj, subsurf)
    else:
        for p in obj.data.polygons:
            p.use_smooth = True
    return _finish(obj, name, mat, parent, col)


def capsule(name, loc, rot, radius, depth, mat, parent, col, subsurf=1, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = radius * 0.35
    bev.segments = 3
    add_subsurf(obj, subsurf)
    return _finish(obj, name, mat, parent, col)


def cylinder(name, loc, rot, radius, depth, mat, parent, col, bevel=0.004, verts=32, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel
        bev.segments = 2
        bev.limit_method = "ANGLE"
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
        if hasattr(obj.data, "set_sharp_from_angle"):
            obj.data.set_sharp_from_angle(angle=math.radians(40))
    return _finish(obj, name, mat, parent, col)


def cone(name, loc, rot, r1, r2, depth, mat, parent, col, verts=32, subsurf=0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    if subsurf:
        add_subsurf(obj, subsurf)
    else:
        for p in obj.data.polygons:
            p.use_smooth = True
    return _finish(obj, name, mat, parent, col)


def torus(name, loc, rot, major, minor, mat, parent, col, maj_seg=48, min_seg=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=maj_seg,
                                     minor_segments=min_seg, location=loc, rotation=rot)
    obj = bpy.context.active_object
    for p in obj.data.polygons:
        p.use_smooth = True
    return _finish(obj, name, mat, parent, col)


APPLY_BOX_SCALE = True  # set True in set builders so procedural textures/bevels use real-world size


def box(name, loc, scale, mat, col, parent=None, bevel=0.012, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = scale
    if APPLY_BOX_SCALE:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel
        bev.segments = 2
    return _finish(obj, name, mat, parent, col)


def plane(name, loc, size_xy, mat, col, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = (size_xy[0], size_xy[1], 1.0)
    return _finish(obj, name, mat, parent, col)


def text_obj(name, body, loc, rot, size, mat, col, parent=None, extrude=0.004, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = extrude * 0.25
    cu.align_x = align
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf", check_existing=True)
    except Exception:
        pass
    obj = bpy.data.objects.new(name, cu)
    obj.location = loc
    obj.rotation_euler = rot
    if mat is not None:
        cu.materials.append(mat)
    obj.parent = parent
    col.objects.link(obj)
    return obj


def shell_from_ellipsoid(name, center, radii, keep_fn, thickness, mat, parent, col, subsurf=2, segs=48, rings=32):
    """Ellipsoid shell (hair cap / hijab / cap dome): verts failing keep_fn(x, y, z) are deleted, then solidified."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co.x = center[0] + v.co.x * radii[0]
        v.co.y = center[1] + v.co.y * radii[1]
        v.co.z = center[2] + v.co.z * radii[2]
    kill = [v for v in bm.verts if not keep_fn(v.co.x, v.co.y, v.co.z)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    obj.parent = parent
    me.materials.append(mat)
    so = obj.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = thickness
    so.offset = 1.0
    so.use_even_offset = True
    if subsurf:
        add_subsurf(obj, subsurf)
    for p in me.polygons:
        p.use_smooth = True
    return obj


# ---------------------------------------------------------------- png writer (no PIL)
def write_png(path, w, h, pixel_fn):
    rows = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            row.extend(pixel_fn(x, y))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    pathlib.Path(path).write_bytes(png)


def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print(f"Saved {path}")


def lathe(name, profile, mat, parent, col, segs=48, yscale=1.0, thickness=0.0, subsurf=2, deform=None):
    """Revolve [(radius, z), ...] (top->bottom or bottom->top) around Z; optional deform(x, y, z) -> (x, y, z)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            x, y = r * math.cos(a), r * math.sin(a) * yscale
            if deform:
                x, y, z2 = deform(x, y, z)
            else:
                z2 = z
            ring.append(bm.verts.new((x, y, z2)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    obj.parent = parent
    me.materials.append(mat)
    if thickness:
        so = obj.modifiers.new("Solid", "SOLIDIFY")
        so.thickness = thickness
        so.offset = 0.0
    if subsurf:
        add_subsurf(obj, subsurf)
    for p in me.polygons:
        p.use_smooth = True
    return obj


# ---------------------------------------------------------------- tambahan disket-btk
def rbox(name, loc, size, mat, col, parent=None, bevel=0.02, rot=(0, 0, 0), segs=4):
    """Kotak bersudut bulat dengan shading halus (bodi kendaraan, casing, perabot)."""
    ob = box(name, loc, size, mat, col, parent, bevel=0, rot=rot)
    bv = ob.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.harden_normals = min(bevel, min(size) * 0.49), segs, "ANGLE", True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def mesh(name, verts, faces, mat, col, parent=None, loc=(0, 0, 0), smooth=False, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uv:
        lay = me.uv_layers.new(name="UV")
        for lp in me.loops:
            lay.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.parent = parent
    col.objects.link(ob)
    return ob


def sheet(name, w, h, mat, col, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), z=None, n=24):
    """Lembar kertas ber-UV di bidang XY; z(u, v) memberi lengkungan."""
    vs, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            vs.append(((u - .5) * w, (v - .5) * h, z(u, v) if z else 0.0))
            uv.append((u, v))
    k = n + 1
    fs = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n) for i in range(n)]
    ob = mesh(name, vs, fs, mat, col, parent, loc, True, uv)
    ob.rotation_euler = rot
    return ob


def light(name, kind, loc, target, energy, color, col, size=1.0, spot=60, preset="utama", on=True):
    from mathutils import Vector
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, color
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT":
        ld.spot_size, ld.spot_blend = math.radians(spot), 0.6
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob["preset"] = preset
    ob.hide_render = ob.hide_viewport = not on
    col.objects.link(ob)
    return ob


def world(color, strength=1.0):
    w = bpy.data.worlds.new("World_TukangLedeng")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def new_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c
