"""Bel sekolah yang bisa dimakan -> assets/props/PROP_BelSekolah.blend
PROP_BelSekolah (BEL_Root: gigit 0..3, getar) | PROP_BautBel | PROP_BelSerpihan (sebar 0..1) | PROP_BelDudukan. Muka bel ke -Y, pusat di root."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa

start()
random.seed(3)
MERAH = clayb("Bel_Merah", (206, 30, 26), .34, .12, 40, coat=.5)
ISI = stone("Bel_IsiKerupuk", (250, 214, 150), (214, 150, 78), .9, .9, 30)
BESI = clayb("Bel_Besi", (186, 190, 198), .3, .1, 60, metal=.9)
ABU = clayb("Bel_Dudukan", (92, 98, 110), .6)
PROF = [(0, 0), (.180, 0), (.190, .008), (.190, .024), (.178, .034), (.166, .046), (.150, .070), (.122, .096), (.085, .113), (.045, .121), (0, .122)]


def baut(col, root, y, s=1.):
    """Kepala heksagon + ulir, sumbu Y, kepala menghadap -Y."""
    q = (R(90), 0, 0)
    P = [cyl("Baut_Ring", (root.location.x, y, root.location.z), .034 * s, .006 * s, BESI, col, q, None, 40),
         cyl("Baut_Kepala", (root.location.x, y - .013 * s, root.location.z), .026 * s, .022 * s, BESI, col, q, None, 6),
         cyl("Baut_Batang", (root.location.x, y + .032 * s, root.location.z), .0115 * s, .062 * s, BESI, col, q, None, 24)]
    P += [tor(f"Baut_Ulir{i}", (root.location.x, y + (.012 + .0085 * i) * s, root.location.z), .0115 * s, .0028 * s, BESI, col, q) for i in range(6)]
    b = P[1].modifiers.new("Bevel", "BEVEL")
    b.width, b.segments = .003 * s, 3
    for o in P:
        relink(o, col, root)
    return P


C = newcol("PROP_BelSekolah")
root = empty("BEL_Root", (0, 0, 0), C)
prop(root, "gigit", 0, "0 utuh, 1 kiri digigit, 2 kiri+kanan+atas, 3 tinggal bagian tengah dan baut", 0, 3)
prop(root, "getar", 0, "bel bergetar saat berdering")
badan = empty("BEL_Badan", (0, 0, 0), C, root)
drv(badan, "rotation_euler", root, "0.09*getar*sin(frame*1.9)", 1)
drv(badan, "location", root, "0.006*getar*sin(frame*2.7)", 0)
SISI = [(-.185, .015, .082), (.185, .0, .082), (.02, .185, .078)]
TAHAP = [[], SISI[:1], SISI, [(.198 * math.cos(math.tau * k / 9 + .3), .198 * math.sin(math.tau * k / 9 + .3), .112 + .014 * (k % 2)) for k in range(9)]]
for st, gg in enumerate(TAHAP):
    o = putar(f"Bel_Tahap{st}", PROF, MERAH, C, seg=96)
    o.data.transform(Matrix.Rotation(R(90), 4, "X"))               # sumbu Z -> -Y
    o.data.materials.append(ISI)
    for x, z, r in gg:
        n = 9 if st < 3 else 5
        arah = math.atan2(-z, -x)                                  # deret gigi menghadap pusat bel
        cuts = [(x, z, r * .93)] + [(x + r * .84 * math.cos(arah + R(26) * (k - n // 2)), z + r * .84 * math.sin(arah + R(26) * (k - n // 2)), r * .235) for k in range(n)]
        for cx, cz, cr in cuts:
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=cr, depth=.5, location=(cx, 0, cz), rotation=(R(90), 0, 0))
            c = bpy.context.object
            c.data.materials.append(ISI)
            bm = o.modifiers.new("b", "BOOLEAN")
            bm.object, bm.operation, bm.solver, bm.material_mode = c, "DIFFERENCE", "EXACT", "TRANSFER"
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="b")
            bpy.data.objects.remove(c)
    if gg:
        # buang serpihan lepas: sisakan pulau yang memuat pusat bel
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        s0 = min(bm.verts, key=lambda v: v.co.x ** 2 + v.co.z ** 2)
        lihat, antre = {s0}, [s0]
        while antre:
            for e in antre.pop().link_edges:
                for v in e.verts:
                    if v not in lihat:
                        lihat.add(v); antre.append(v)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in lihat], context="VERTS")
        bm.to_mesh(o.data); bm.free()
    o.data.set_sharp_from_angle(angle=R(38))
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap = .0035, 2, "ANGLE", R(45), True
    relink(o, C, badan)
    show_if(o, root, f"round(gigit) == {st}")
for o in baut(C, root, -.124, 1.15):
    relink(o, C, badan)
g = tor("Bel_Garis", (0, -.045, 0), .1715, .0035, clayb("Bel_Emas", (240, 190, 70), .35, metal=.5), C, (R(90), 0, 0))
relink(g, C, badan)
show_if(g, root, "gigit < 0.5")
for o in (cyl("Bel_PalubatangA", (0, -.02, -.205), .006, .06, BESI, C), sph("Bel_PaluKepala", (0, -.03, -.186), (.02, .02, .02), BESI, C)):
    relink(o, C, badan)
    show_if(o, root, "gigit < 1.5")

C = newcol("PROP_BautBel")
root = empty("BAUT_Root", (.6, 0, 0), C)
baut(C, root, 0, 1.15)

C = newcol("PROP_BelSerpihan")
root = empty("SERPIHAN_Root", (1.1, 0, 0), C)
prop(root, "sebar", 0, "0 menggumpal, 1 terlempar lalu jatuh 0,5 m")
for i in range(16):
    a, s = i * 2.4, random.uniform(.010, .026)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co *= random.uniform(.72, 1.15)
    o.name, o.scale = f"Bel_Serpih{i}", (s * 1.3, s * .6, s)
    o.data.materials.append(MERAH if i % 3 else ISI)
    bpy.ops.object.shade_smooth_by_angle(angle=R(30))
    relink(o, C)
    o.parent = root
    k = random.uniform(.18, .38)
    drv(o, "location", root, f"{.02 * math.cos(a):.4f}+{k * math.cos(a):.4f}*sebar", 0)
    drv(o, "location", root, f"{-.02 - .02 * (i % 3):.3f}-{random.uniform(.05, .25):.3f}*sebar", 1)
    drv(o, "location", root, f"{.02 * math.sin(a):.4f}+{.25 + k * abs(math.sin(a)):.4f}*sebar-0.85*sebar*sebar", 2)
    for ax in range(3):
        drv(o, "rotation_euler", root, f"{random.uniform(-6, 6):.2f}*sebar+{a + ax:.2f}", ax)

C = newcol("PROP_BelDudukan")
root = empty("DUDUKAN_Root", (1.7, 0, 0), C)
box("Dudukan_Pelat", (1.7, .02, 0), (.20, .025, .26), ABU, C, root, .012)
box("Dudukan_Kotak", (1.7, -.015, -.02), (.11, .055, .13), ABU, C, root, .015)
cyl("Dudukan_Lubang", (1.7, -.044, -.02), .014, .004, clay("Bel_Gelap", (20, 20, 24), .9), C, (R(90), 0, 0), root)
for x in (-.075, .075):
    for z in (-.105, .105):
        sph("Dudukan_Sekrup", (1.7 + x, .006, z), (.010, .006, .010), BESI, C, root, 16)
save("props/PROP_BelSekolah.blend")
