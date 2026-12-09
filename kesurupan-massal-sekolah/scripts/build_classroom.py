"""SET_classroom_smp: ruang kelas SMP Indonesia, siang hari (Blender 5.2, Eevee).
Run: blender -b -P scripts/build_classroom.py
Layout (meter): lantai x -3.75..3.75, y -4.5..4.5, plafon z=3.2. Papan tulis di dinding DEPAN (y=+4.5),
dinding KIRI (x=-3.75) = 3 jendela nako ke luar (sumber matahari), dinding KANAN (x=+3.75) = pintu (depan) + 2 jendela ke koridor.
Bangku: 4 kolom x 5 baris bangku ganda (40 kursi), instance dari assets/PROP_classroom_props.blend (sumber tidak diubah).
Anchor duduk: SEAT_r{1..5}_c{1..4}_{L|R} (r1 = paling depan, c1 = dekat jendela). Siswa pencetus default: SEAT_r3_c2_R.
Collection SET_Roof (plafon + atap + lampu) bisa disembunyikan per-shot (S05 cutaway).
Kontrol CTRL_Class: daylight 0..1, dim 0..1 (S07-S15 suasana redup), neon_flicker 0..1, curtain_wind 0..1, fan_speed.
"""
import math
import random
import sys
import pathlib

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402
import ks_mats as M  # noqa: E402

A = C.ASSETS
deg = math.radians
rng = random.Random(7)
W2, D2, H = 3.75, 4.5, 3.2      # half width, half depth, height
T = 0.15                         # wall thickness


def box(name, coll, loc, dims, mat, parent=None, bev=0.0):
    o = C.prim("cube", name, coll, size=1, location=loc)
    o.scale = dims
    C.apply_scale(o)
    C.assign(o, mat)
    if bev:
        C.bevel(o, bev, 2)
    if parent:
        C.keep_parent(o, parent)
    return o


def load_coll(blend, name):
    src = bpy.data.collections.get(name)
    if src is None:
        with bpy.data.libraries.load(str(A / blend), link=False) as (df, dt):
            dt.collections = [name]
        src = bpy.data.collections[name]
    return src


def inst(coll_name, name, coll, loc, rot_z=0.0, parent=None, blend="PROP_classroom_props.blend"):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"; e.instance_collection = load_coll(blend, coll_name)
    e.location = loc; e.rotation_euler = (0, 0, rot_z)
    coll.objects.link(e)
    if parent:
        C.keep_parent(e, parent)
    return e


def tiles(name, c1, c2, size=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size; br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (0.5, 0.48, 0.45, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25          # keramik mengkilap -> pantulan jendela
    b.inputs["Coat Weight"].default_value = 0.3
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.2
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c1, 1)
    return m


def cloth_panel(name, coll, loc, w, h, mat, parent, rot_z=0.0):
    """Gorden: grid plane menggantung dari atas (origin di rel), lipatan sinus + Wave modifier untuk angin."""
    bm = bmesh.new()
    nx, nz = 14, 10
    vs = [[bm.verts.new(((i / nx - 0.5) * w, 0.03 * math.sin(i * 2.2), -j / nz * h)) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rot_z)
    C.set_smooth(o); C.assign(o, mat)
    vg = o.vertex_groups.new(name="free")
    for v in me.vertices:
        vg.add([v.index], min(1.0, -v.co.z / h), "REPLACE")    # rel atas diam, ujung bawah bebas
    wv = o.modifiers.new("Wind", "WAVE"); wv.use_normal = True; wv.use_x = False; wv.use_y = False
    wv.vertex_group = "free"; wv.height = 0.0; wv.width = 0.6; wv.speed = 0.04; wv.narrowness = 1.2
    sol = o.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.004
    if parent:
        C.keep_parent(o, parent)
    return o, wv


def wall_with_openings(name, coll, axis, pos, length, openings, mat, parent):
    """Dinding sepanjang `axis` ('x' atau 'y') di koordinat tetap `pos`; openings = [(center, width, z0, z1)]."""
    segs = []
    edges = [-length / 2]
    for c, w, z0, z1 in sorted(openings):
        edges += [c - w / 2, c + w / 2]
    edges.append(length / 2)
    # pier penuh di antara bukaan
    for i in range(0, len(edges), 2):
        a, b = edges[i], edges[i + 1]
        if b - a > 1e-3:
            segs.append((a, b, 0, H))
    for c, w, z0, z1 in openings:
        if z0 > 0:
            segs.append((c - w / 2, c + w / 2, 0, z0))
        segs.append((c - w / 2, c + w / 2, z1, H))
    out = []
    for k, (a, b, z0, z1) in enumerate(segs):
        mid, ln = (a + b) / 2, b - a
        if axis == "y":
            o = box(f"{name}.{k:02d}", coll, (pos, mid, (z0 + z1) / 2), (T, ln, z1 - z0), mat, parent)
        else:
            o = box(f"{name}.{k:02d}", coll, (mid, pos, (z0 + z1) / 2), (ln, T, z1 - z0), mat, parent)
        out.append(o)
    return out


def nako_window(name, coll, axis, pos, center, w, z0, z1, mats, parent):
    """Kusen kayu + kaca nako (bilah miring) + teralis."""
    fr = 0.05
    if axis == "y":
        L = lambda u, z, du, dz, dn=T + 0.02: box(name + "_Frame", coll, (pos, u, z), (dn, du, dz), mats["frame"], parent)
    else:
        L = lambda u, z, du, dz, dn=T + 0.02: box(name + "_Frame", coll, (u, pos, z), (du, dn, dz), mats["frame"], parent)
    L(center, z0 + fr / 2, w, fr); L(center, z1 - fr / 2, w, fr)
    L(center - w / 2 + fr / 2, (z0 + z1) / 2, fr, z1 - z0); L(center + w / 2 - fr / 2, (z0 + z1) / 2, fr, z1 - z0)
    L(center, (z0 + z1) / 2, fr * 0.8, z1 - z0)                        # tiang tengah
    n = 8
    for side in (-1, 1):
        for i in range(n):
            z = z0 + fr + (i + 0.5) * (z1 - z0 - 2 * fr) / n
            u = center + side * w / 4
            if axis == "y":
                g = box(f"{name}_Nako.{side}.{i}", coll, (pos, u, z), (0.004, w / 2 - fr * 1.5, (z1 - z0) / n * 0.95), mats["glass"], parent)
                g.rotation_euler.y = deg(18)
            else:
                g = box(f"{name}_Nako.{side}.{i}", coll, (u, pos, z), (w / 2 - fr * 1.5, 0.004, (z1 - z0) / n * 0.95), mats["glass"], parent)
                g.rotation_euler.x = deg(18)


def main():
    sc = C.reset()
    top = C.collection("SET_classroom_smp")
    cs = C.collection("SET_Structure", top)
    cr = C.collection("SET_Roof", top)
    cf = C.collection("SET_Furniture", top)
    cd = C.collection("SET_Decor", top)
    cl = C.collection("SET_Lights", top)
    ca = C.collection("SET_Anchors", top)
    R = C.empty("SET_Classroom_Root", ca, kind="ARROWS", size=1.0)
    R["note"] = "Kelas SMP fiktif; tidak meniru sekolah nyata. Depan kelas = +Y."

    mats = {
        "wall": M.painted_wall("MAT_Wall", (0.88, 0.84, 0.72), (0.36, 0.55, 0.45), split_z=1.0),
        "ceiling": C.principled("MAT_Ceiling", (0.92, 0.92, 0.9), 0.9),
        "floor": tiles("MAT_Floor_Keramik", (0.78, 0.76, 0.72), (0.74, 0.72, 0.68)),
        "frame": M.wood_grain("MAT_Kusen", (0.32, 0.18, 0.08), 0.6),
        "glass": C.principled("MAT_Nako", (0.85, 0.9, 0.95), 0.03, transmission=0.9, alpha=0.35),
        "board": C.principled("MAT_Whiteboard", (0.93, 0.94, 0.95), 0.12, coat=0.6),
        "alu": C.principled("MAT_Alu", (0.7, 0.72, 0.75), 0.35, 0.9),
        "curtain": C.principled("MAT_Gorden", (0.55, 0.72, 0.85), 0.9),
        "cork": M.wood_grain("MAT_Gabus", (0.62, 0.45, 0.28), 0.95, 30.0),
        "door": M.wood_grain("MAT_Pintu", (0.38, 0.22, 0.1), 0.55),
        "neon": C.principled("MAT_Neon", (1, 1, 1), 0.3, emit=(0.92, 0.97, 1.0), emit_strength=6.0),
        "housing": C.principled("MAT_Lamp_Housing", (0.9, 0.9, 0.9), 0.5, 0.2),
        "fan": C.principled("MAT_Fan", (0.85, 0.85, 0.82), 0.5),
        "roof": C.principled("MAT_Atap", (0.45, 0.2, 0.12), 0.8),
        "outside": C.principled("MAT_Outside", (0.6, 0.75, 0.55), 1.0, emit=(0.75, 0.88, 0.7), emit_strength=1.6),
        "corridor": C.principled("MAT_Corridor", (0.85, 0.85, 0.8), 1.0, emit=(0.9, 0.9, 0.85), emit_strength=0.9),
        "clock": C.principled("MAT_Clock_Face", (0.95, 0.95, 0.95), 0.4),
        "dark": C.principled("MAT_Dark", (0.05, 0.05, 0.06), 0.5),
        "red": C.principled("MAT_Flag_Red", (0.75, 0.05, 0.05), 0.8),
        "white": C.principled("MAT_Flag_White", (0.95, 0.95, 0.95), 0.8),
        "paper_c": [C.principled(f"MAT_Pin_{i}", col, 0.9) for i, col in enumerate([(0.95, 0.85, 0.3), (0.5, 0.8, 0.95), (0.95, 0.6, 0.6), (0.7, 0.9, 0.6)])],
    }

    # ---------------- struktur
    box("SET_Floor", cs, (0, 0, -0.05), (2 * W2 + 2 * T, 2 * D2 + 2 * T, 0.1), mats["floor"], R)
    win_l = [(-2.6, 1.6, 0.9, 2.5), (0.0, 1.6, 0.9, 2.5), (2.6, 1.6, 0.9, 2.5)]
    wall_with_openings("SET_WallL", cs, "y", -W2 - T / 2, 2 * D2, win_l, mats["wall"], R)
    win_r = [(3.55, 0.95, 0.0, 2.15), (0.6, 1.4, 1.2, 2.5), (-2.4, 1.4, 1.2, 2.5)]   # pintu + 2 jendela koridor
    wall_with_openings("SET_WallR", cs, "y", W2 + T / 2, 2 * D2, win_r, mats["wall"], R)
    box("SET_WallFront", cs, (0, D2 + T / 2, H / 2), (2 * W2 + 2 * T, T, H), mats["wall"], R)
    box("SET_WallBack", cs, (0, -D2 - T / 2, H / 2), (2 * W2 + 2 * T, T, H), mats["wall"], R)
    for c, w, z0, z1 in win_l:
        nako_window(f"SET_WinL{c:+.0f}", cs, "y", -W2 - T / 2, c, w, z0, z1, mats, R)
    for c, w, z0, z1 in win_r[1:]:
        nako_window(f"SET_WinR{c:+.0f}", cs, "y", W2 + T / 2, c, w, z0, z1, mats, R)
    # pintu terbuka ke koridor (engsel di sisi depan)
    door = box("SET_Door", cs, (W2 + 0.45, 3.55 + 0.47, 1.06), (0.9, 0.04, 2.1), mats["door"], R, 0.005)
    door.rotation_euler.z = deg(80)
    # latar luar: kebun terang di kiri, koridor di kanan (emissive, membuat silau jendela)
    o = C.prim("plane", "SET_Outside_L", cs, size=1, location=(-W2 - 3.0, 0, 2.0), rotation=(deg(90), 0, deg(90)))
    o.scale = (14, 7, 1); C.assign(o, mats["outside"]); C.keep_parent(o, R)
    o = C.prim("plane", "SET_Corridor_R", cs, size=1, location=(W2 + 2.2, 0, 1.6), rotation=(deg(90), 0, deg(-90)))
    o.scale = (14, 4, 1); C.assign(o, mats["corridor"]); C.keep_parent(o, R)
    box("SET_Corridor_Floor", cs, (W2 + 1.1, 0, -0.06), (2.2, 2 * D2, 0.1), mats["floor"], R)

    # ---------------- plafon + atap (cutaway S05)
    box("SET_Ceiling", cr, (0, 0, H + 0.03), (2 * W2 + 2 * T, 2 * D2 + 2 * T, 0.06), mats["ceiling"], R)
    bm = bmesh.new()
    hw, hd, rh = W2 + 0.6, D2 + 0.6, 1.4
    v = [bm.verts.new(p) for p in [(-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0), (0, -hd, rh), (0, hd, rh)]]
    for f in [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4)]:
        bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new("SET_Roof"); bm.to_mesh(me); bm.free()
    roof = bpy.data.objects.new("SET_Roof", me); cr.objects.link(roof); roof.location = (0, 0, H + 0.06)
    C.assign(roof, mats["roof"]); C.keep_parent(roof, R)
    roof.modifiers.new("Solid", "SOLIDIFY").thickness = 0.06

    # ---------------- papan tulis & dinding depan
    box("SET_Whiteboard", cd, (0.3, D2 - 0.02, 1.55), (3.2, 0.02, 1.2), mats["board"], R)
    box("SET_Whiteboard_Frame", cd, (0.3, D2 - 0.012, 1.55), (3.28, 0.012, 1.28), mats["alu"], R)
    box("SET_Whiteboard_Tray", cd, (0.3, D2 - 0.06, 0.93), (3.2, 0.08, 0.02), mats["alu"], R)
    # coretan spidol abstrak (garis, bukan teks)
    for i in range(5):
        ln = rng.uniform(0.6, 1.6)
        box(f"SET_Board_Stroke.{i}", cd, (-0.9 + ln / 2 + rng.uniform(0, 0.3), D2 - 0.032, 2.0 - i * 0.16), (ln, 0.002, 0.012), mats["dark"], R)
    for k, x in enumerate((-0.55, 1.15)):           # 2 bingkai di atas papan: isi abstrak, tanpa wajah/teks
        box(f"SET_Frame_Pic.{k}", cd, (x, D2 - 0.02, 2.62), (0.42, 0.02, 0.52), mats["frame"], R)
        box(f"SET_Frame_Pic_In.{k}", cd, (x, D2 - 0.032, 2.62), (0.34, 0.004, 0.44), mats["paper_c"][k + 1], R)
    # bendera merah putih kecil di tiang pojok depan kiri
    box("SET_FlagPole", cd, (-3.3, D2 - 0.4, 1.0), (0.025, 0.025, 2.0), mats["alu"], R)
    box("SET_Flag_Red", cd, (-3.3 + 0.3, D2 - 0.4, 1.86), (0.56, 0.006, 0.18), mats["red"], R)
    box("SET_Flag_White", cd, (-3.3 + 0.3, D2 - 0.4, 1.68), (0.56, 0.006, 0.18), mats["white"], R)
    clk = C.prim("cyl", "SET_Clock", cd, vertices=32, radius=0.16, depth=0.03, location=(2.6, D2 - 0.03, 2.55), rotation=(deg(90), 0, 0))
    C.assign(clk, mats["clock"]); C.keep_parent(clk, R)
    for k, (ang, ln) in enumerate(((deg(-60), 0.09), (deg(40), 0.13))):
        hnd = box(f"SET_Clock_Hand.{k}", cd, (2.6, D2 - 0.05, 2.55), (0.008, 0.004, ln), mats["dark"], R)
        hnd.data.transform(__import__("mathutils").Matrix.Translation((0, 0, ln / 2)))
        hnd.location = (2.6, D2 - 0.05, 2.55); hnd.rotation_euler.y = ang
    # meja & kursi guru
    box("SET_TeacherDesk_Top", cf, (-2.1, 3.55, 0.76), (1.3, 0.65, 0.04), mats["frame"], R, 0.006)
    box("SET_TeacherDesk_Body", cf, (-2.1, 3.75, 0.38), (1.26, 0.2, 0.74), mats["frame"], R)
    inst("PROP_chair", "SET_TeacherChair", cf, (-2.1, 3.95, 0), deg(180), R)
    inst("PROP_book_closed", "SET_TeacherBook", cf, (-2.4, 3.5, 0.78), deg(8), R)

    # ---------------- papan pengumuman & lemari belakang
    box("SET_Corkboard", cd, (-1.2, -D2 + 0.02, 1.6), (2.0, 0.03, 1.0), mats["cork"], R)
    for i in range(7):
        box(f"SET_Pin_Paper.{i}", cd, (-2.0 + i * 0.27 + rng.uniform(-0.04, 0.04), -D2 + 0.04, 1.6 + rng.uniform(-0.3, 0.3)),
            (0.18, 0.004, 0.24), mats["paper_c"][i % 4], R)
    box("SET_Cabinet", cf, (2.3, -D2 + 0.25, 0.9), (1.6, 0.45, 1.8), mats["frame"], R, 0.01)

    # ---------------- bangku siswa (instance) + anchor duduk
    cols = [-2.55, -0.85, 0.85, 2.55]
    rows = [2.2, 1.0, -0.2, -1.4, -2.6]
    seats = C.collection("SET_SeatAnchors", ca)
    for ri, y in enumerate(rows, 1):
        for ci, x in enumerate(cols, 1):
            inst("PROP_desk_double", f"SET_Desk_r{ri}_c{ci}", cf, (x, y, 0), 0.0, R)
            for side, dx in (("L", -0.3), ("R", 0.3)):
                jitter = rng.uniform(-0.03, 0.03)
                inst("PROP_chair", f"SET_Chair_r{ri}_c{ci}_{side}", cf, (x + dx + jitter, y - 0.48, 0), deg(rng.uniform(-4, 4)), R)
                a = C.empty(f"SEAT_r{ri}_c{ci}_{side}", seats, loc=(x + dx, y - 0.46, 0.445), parent=R, size=0.12)
                a["desk_top"] = (x + dx, y - 0.05, 0.725)
                if rng.random() < 0.7:
                    inst("PROP_book_open" if rng.random() < 0.6 else "PROP_book_closed", f"SET_Book_r{ri}_c{ci}_{side}", cf,
                         (x + dx, y - 0.05, 0.725), deg(rng.uniform(-10, 10)), R)
                if rng.random() < 0.5:
                    inst("PROP_bag", f"SET_Bag_r{ri}_c{ci}_{side}", cf, (x + dx + jitter, y - 0.72, 0.0), deg(180 + rng.uniform(-15, 15)), R)
    R["index_seat"] = "SEAT_r3_c2_R"

    # ---------------- gorden (angin) & kipas
    ctrl = C.empty("CTRL_Class", ca, loc=(0, 0, H - 0.3), parent=R, kind="SPHERE", size=0.3)
    C.prop(ctrl, "daylight", 1.0, "Kekuatan matahari lewat jendela kiri", 0.0, 1.5)
    C.prop(ctrl, "dim", 0.0, "0 = kelas siang normal; 1 = redup & dingin (S07-S15 penjelasan)", 0.0, 1.0)
    C.prop(ctrl, "neon_flicker", 0.0, "0 = neon stabil; 1 = berkedip pelan (suasana, bukan jumpscare)", 0.0, 1.0)
    C.prop(ctrl, "curtain_wind", 0.3, "Tinggi gelombang gorden (0 = diam)", 0.0, 1.0)
    C.prop(ctrl, "fan_speed", 1.0, "Putaran kipas angin (putaran/detik); 0 untuk S04 waktu beku", 0.0, 3.0)
    for c, w, z0, z1 in win_l:
        for side in (-1, 1):
            o, wv = cloth_panel(f"SET_Curtain_L{c:+.0f}.{side}", cd, (-W2 + 0.1, c + side * (w / 2 + 0.05), z1 + 0.15), 0.55, 1.75, mats["curtain"], R, deg(90))
            C.drive(wv, "height", None, ctrl, "curtain_wind", "var * 0.06")
        box(f"SET_CurtainRail_L{c:+.0f}", cd, (-W2 + 0.1, c, z1 + 0.16), (0.02, w + 1.4, 0.02), mats["alu"], R)
    for k, y in enumerate((1.6, -1.6)):
        hub = C.prim("cyl", f"SET_Fan_Hub.{k}", cd, vertices=16, radius=0.08, depth=0.12, location=(0, y, H - 0.45))
        C.assign(hub, mats["fan"]); C.keep_parent(hub, R)
        rod = box(f"SET_Fan_Rod.{k}", cd, (0, y, H - 0.2), (0.02, 0.02, 0.4), mats["fan"], R)
        rot = C.empty(f"SET_Fan_Rotor.{k}", cd, loc=(0, y, H - 0.5), parent=R, size=0.2)
        for b in range(3):
            bl = box(f"SET_Fan_Blade.{k}.{b}", cd, (0.38, 0, 0), (0.6, 0.11, 0.008), mats["fan"])
            bl.parent = rot; bl.location = (0.38 * math.cos(b * 2.094), 0.38 * math.sin(b * 2.094), 0); bl.rotation_euler = (deg(6), 0, b * 2.094)
        fc = rot.driver_add("rotation_euler", 2); d = fc.driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "s"; v.targets[0].id = ctrl; v.targets[0].data_path = '["fan_speed"]'
        d.expression = f"frame / 30 * s * 6.2832 + {k}"

    # ---------------- lampu
    neon_lights = []
    for i, (x, y) in enumerate([(-1.7, 1.8), (1.7, 1.8), (-1.7, -1.8), (1.7, -1.8)]):
        box(f"SET_Lamp_Housing.{i}", cr, (x, y, H - 0.04), (0.18, 1.25, 0.05), mats["housing"], R)
        tube = C.prim("cyl", f"SET_Neon.{i}", cr, vertices=12, radius=0.018, depth=1.2, location=(x, y, H - 0.08), rotation=(deg(90), 0, 0))
        C.assign(tube, mats["neon"]); C.keep_parent(tube, R)
        ld = bpy.data.lights.new(f"LGT_Neon.{i}", "AREA"); ld.shape = "RECTANGLE"; ld.size = 0.15; ld.size_y = 1.2
        ld.color = (0.9, 0.96, 1.0); ld.energy = 60
        lo = bpy.data.objects.new(f"LGT_Neon.{i}", ld); cl.objects.link(lo); lo.location = (x, y, H - 0.12); C.keep_parent(lo, R)
        neon_lights.append(lo)
        fc = ld.driver_add("energy"); d = fc.driver
        d.type = "SCRIPTED"
        for nm, pp in (("dm", "dim"), ("fl", "neon_flicker")):
            v = d.variables.new(); v.name = nm; v.targets[0].id = ctrl; v.targets[0].data_path = f'["{pp}"]'
        d.expression = f"60 * (1 - 0.75*dm) * (1 - fl * (0.85 if (int(frame/3) * {7 + i * 3}) % 23 < 2 else 0.0))"
    sun_d = bpy.data.lights.new("LGT_Sun", "SUN"); sun_d.color = (1.0, 0.88, 0.7); sun_d.angle = deg(2)
    sun = bpy.data.objects.new("LGT_Sun", sun_d); cl.objects.link(sun)
    # arah sinar: dari luar kiri (x-) masuk ke kelas, sedikit ke arah depan, turun ~35 derajat -> petak cahaya jendela di lantai/bangku
    sun.rotation_euler = Vector((0.78, 0.25, -0.57)).normalized().to_track_quat("-Z", "Y").to_euler(); C.keep_parent(sun, R)
    fc = sun_d.driver_add("energy"); d = fc.driver; d.type = "SCRIPTED"
    for nm, pp in (("dl", "daylight"), ("dm", "dim")):
        v = d.variables.new(); v.name = nm; v.targets[0].id = ctrl; v.targets[0].data_path = f'["{pp}"]'
    d.expression = "9.0 * dl * (1 - 0.7*dm)"
    fill = bpy.data.lights.new("LGT_WindowFill", "AREA"); fill.shape = "RECTANGLE"; fill.size = 8.0; fill.size_y = 1.6
    fill.color = (0.85, 0.92, 1.0); fill.energy = 110
    fo = bpy.data.objects.new("LGT_WindowFill", fill); cl.objects.link(fo)
    fo.location = (-W2 + 0.2, 0, 1.7); fo.rotation_euler = (0, deg(-90), 0); C.keep_parent(fo, R)
    C.drive(fill, "energy", None, ctrl, "dim", "110 * (1 - 0.7*var)")

    w = bpy.data.worlds.new("WRL_ClassDay"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.62, 0.7, 0.78, 1)
    fc = bg.inputs[1].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "dm"; v.targets[0].id = ctrl; v.targets[0].data_path = '["dim"]'
    d.expression = "0.35 * (1 - 0.7*dm)"
    for m in (mats["outside"], mats["corridor"]):
        b = m.node_tree.nodes["Principled BSDF"]
        base = b.inputs["Emission Strength"].default_value
        fc = b.inputs["Emission Strength"].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "dm"; v.targets[0].id = ctrl; v.targets[0].data_path = '["dim"]'
        d.expression = f"{base} * (1 - 0.65*dm)"

    # latar luar & kaca nako tidak boleh menghalangi matahari
    for o in top.all_objects:
        if o.name.startswith(("SET_Outside", "SET_Corridor_R")) or "_Nako." in o.name:
            o.visible_shadow = False
    C.stats(top)
    C.save(A / "SET_classroom_smp.blend")


main()
