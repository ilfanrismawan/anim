"""Bagian ruangan bersama untuk SET rumah sakit & kelurahan."""
from lib_nisan import *  # noqa


def ruang(P, root, C, W, D, H, atas, bawah, lantai, nat, list_):
    """Ruang terbuka di -Y (kamera) dan tanpa langit-langit depan. Dinding dua warna + lis + lantai ubin."""
    m = bpy.data.materials.new(f"{P}_Ubin")
    m.use_nodes = True
    nt, b = m.node_tree, bsdf(m)
    tc, br = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0
    for k, v in (("Scale", 1), ("Brick Width", .45), ("Row Height", .45), ("Mortar Size", .008)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = srgb(lantai[0]), srgb(lantai[1]), srgb(nat)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .32
    x0 = root.location.x
    vs = [(x0 - W / 2, -D / 2, 0), (x0 + W / 2, -D / 2, 0), (x0 + W / 2, D / 2, 0), (x0 - W / 2, D / 2, 0)]
    mesh(f"{P}_Lantai", vs, [(0, 1, 2, 3)], m, C, root, smooth=False)
    A, B, LS = stone(f"{P}_DindingAtas", atas, tuple(int(c * .95) for c in atas), .9, .12, 3), stone(f"{P}_DindingBawah", bawah, tuple(int(c * .93) for c in bawah), .6, .1, 3), clay(f"{P}_Lis", list_, .5)
    for n, loc, sx, sy in (("Belakang", (x0, D / 2 + .05), W + .2, .1), ("Kiri", (x0 - W / 2 - .05, 0), .1, D), ("Kanan", (x0 + W / 2 + .05, 0), .1, D)):
        box(f"{P}_{n}Atas", (*loc, 1.1 + (H - 1.1) / 2), (sx, sy, H - 1.1), A, C, root, 0)
        box(f"{P}_{n}Bawah", (*loc, .55), (sx, sy, 1.1), B, C, root, 0)
        box(f"{P}_{n}Lis", (*loc, 1.1), (sx + .03, sy + .03, .06), LS, C, root, .01)
        box(f"{P}_{n}Plint", (*loc, .06), (sx + .04, sy + .04, .12), LS, C, root, .01)
    for i in (-1, 1):
        box(f"{P}_Pilar{i}", (x0 + i * (W / 2 - .06), D / 2 - .06, H / 2), (.16, .16, H), A, C, root, .015)


def jendela(P, root, C, x, y, z, w, h, langit):
    K = clay(f"{P}_Kusen", (240, 238, 230), .5)
    plane(f"{P}_JendelaLangit", (x, y - .005, z), w, h, clay(f"{P}_Langit", langit, .5, emit=.9), C, root)
    for sx in (-1, 0, 1):
        box(f"{P}_KusenV{sx}", (x + sx * w / 2, y - .03, z), (.05, .06, h + .05), K, C, root, .008)
    for sz in (-1, 0, 1):
        box(f"{P}_KusenH{sz}", (x, y - .03, z + sz * h / 2), (w + .05, .06, .05), K, C, root, .008)
    box(f"{P}_Ambang", (x, y - .07, z - h / 2 - .04), (w + .2, .16, .04), K, C, root, .01)


def kain(P, n, root, C, x, y0, y1, ztop, zbot, m, waves=9, amp=.035, along="y"):
    vs, fs, nx, nz = [], [], waves * 8, 6
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            o = amp * math.sin(u * waves * math.tau) * (.7 + .3 * v)
            q = y0 + (y1 - y0) * u
            z = ztop + (zbot - ztop) * v
            vs.append((x + o, q, z) if along == "y" else (q, x + o, z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh(f"{P}_{n}", vs, fs, m, C, root)


def lampu_tl(P, root, C, x, y, z, e, key, col=(1, .97, .9)):
    box(f"{P}_TLRumah{x:.1f}{y:.1f}", (x, y, z), (1.2, .16, .05), clay(f"{P}_TLPutih", (235, 235, 235), .5), C, root, .01)
    T = clay(f"{P}_TLNyala", (255, 250, 235), .4, emit=1)
    if not T.node_tree.animation_data:
        drv(bsdf(T).inputs["Emission Strength"], "default_value", root, f"3*{key}")
    cyl(f"{P}_TL{x:.1f}{y:.1f}", (x, y, z - .045), .02, 1.1, T, C, (0, R(90), 0), root)
    L = lamp(f"{P}_Lampu{x:.1f}{y:.1f}", "AREA", (x, y, z - .10), (x, y, 0), e, col, 1.2, C, root)
    drv(L.data, "energy", root, f"{e}*{key}")


def pot(P, root, C, x, y, s=1.):
    cyl(f"{P}_Pot", (x, y, .17 * s), .15 * s, .34 * s, clay(f"{P}_PotMat", (196, 98, 62), .7), C, par=root)
    tor(f"{P}_PotBibir", (x, y, .34 * s), .15 * s, .02 * s, clay(f"{P}_PotMat", (196, 98, 62), .7), C, par=root)
    D_ = clay(f"{P}_DaunPot", (58, 132, 62), .5)
    for i in range(11):
        a, t = i * 2.4, R(18 + (i % 4) * 15)
        o = sph(f"{P}_DaunPot{i}", (x + math.cos(a) * math.sin(t) * .32 * s, y + math.sin(a) * math.sin(t) * .32 * s, (.36 + .32 * math.cos(t)) * s), (.055 * s, .014 * s, .33 * s), D_, C, root, 16)
        o.rotation_euler = (V((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))).to_track_quat("Z", "Y").to_euler()
