"""Set one-shot: SET_Kamar, SET_Gang, SET_Formulir, SET_Chat, SET_Bendera -> assets/set_oneshot/SET_OneShot.blend

Kamar dan gang memakai koordinat yang sama: tokoh mie duduk di (0, 0), jendela di (0.95, 1.5), tiang di (1.1, 4.8)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_OneShot", "PANGGUNG_Root", "set_oneshot", dict(
    ttd=(0., 0., "tanda tangan tiang tergambar"), kibas=(0., -1., "kertas melengkung"), tirai=(0., -1., "gorden tertiup"),
    lampu_jalan=(1., 0., "lampu jalan"), chat_1=(0., 0., "stiker"), chat_2=(0., 0., "Tante"), chat_3=(0., 0., "Om"), chat_4=(0., 0., "Om: yang bersih"),
    bendera=(0., 0., "umbul-umbul merah putih tumbuh"), bendera_kibar=(0., -1., "kain bendera berkibar")))
from char_lib import *
from face_lib import *

random.seed(12)
SUB = None


def ke(o, p=None):
    o.parent = p or ROOT
    return o


def bergambar(n, f, rough=.7, emit=0., **k):
    m = mat(n, (255, 255, 255), rough, **k)
    t, _ = img_node(m, f)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def kotak(n, c, h, r, m, seg=3):
    vs = [V(c) + V((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    if r:
        mod(o, "BEVEL", True, width=r, segments=seg)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def muka(n, c, h, m):
    o = mesh(n, [V(c) + V((x * h[0], 0, z * h[1])) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return o


def masuk(nama):
    """Pindahkan semua objek baru ke sub-collection."""
    c = subcollection(nama)
    for o in list(COL.objects):
        if o != ROOT:
            COL.objects.unlink(o)
            c.objects.link(o)


# ================================================================ KAMAR
DIND = mat("MAT_Kamar_Dinding", (122, 146, 170), .9, bump=.10, scale=14)
KAYU = mat("MAT_Kamar_Kayu", (150, 98, 62), .6, bump=.10, scale=18, coat=.2)
LANT = mat("MAT_Kamar_Lantai", (128, 84, 58), .5, bump=.08, scale=10, coat=.3)
KASUR = mat("MAT_Kamar_Kasur", (236, 232, 222), .9, bump=.12, scale=60)
SELIM = mat("MAT_Kamar_Selimut", (238, 150, 70), .95, bump=.16, scale=50)
plaid(SELIM, ((226, 118, 60), (244, 176, 92), (250, 214, 140)), .5)
BANTAL = mat("MAT_Kamar_Bantal", (250, 214, 140), .9, bump=.12, scale=50)
TIRAI = mat("MAT_Kamar_Tirai", (214, 96, 84), .9, sss=.2, bump=.1, scale=50)
BOHLAM = mat("MAT_Kamar_Bohlam", (255, 206, 120), .4, bump=0, emit=6)
KABEL = mat("MAT_Set_Kabel", (24, 26, 34), .6, bump=0)
PUTIH = mat("MAT_Set_Putih", (240, 238, 230), .5, bump=.03)
WX, WZ, WH, WV = .95, 1.45, .46, .56       # jendela: pusat x z, setengah lebar, setengah tinggi
Y = 1.56
g = [kotak("d", ((-2.0 + WX - WH) / 2, Y, 1.5), ((WX - WH + 2.0) / 2, .06, 1.5), 0, DIND), kotak("d", ((WX + WH + 2.3) / 2, Y, 1.5), ((2.3 - WX - WH) / 2, .06, 1.5), 0, DIND),
     kotak("d", (WX, Y, (WZ - WV) / 2), (WH, .06, (WZ - WV) / 2), 0, DIND), kotak("d", (WX, Y, (3 + WZ + WV) / 2), (WH, .06, (3 - WZ - WV) / 2), 0, DIND),
     kotak("d", (-2.0, -.9, 1.5), (.06, 2.5, 1.5), 0, DIND), kotak("d", (2.3, -.9, 1.5), (.06, 2.5, 1.5), 0, DIND)]
ke(join("KAMAR_Dinding", g))
ke(kotak("KAMAR_Lantai", (.15, -.9, -.03), (2.2, 2.5, .03), 0, LANT))
g = [kotak("k", (WX + k * (WH + .03), Y - .03, WZ), (.035, .09, WV + .06), .01, KAYU) for k in (1, -1)] + [kotak("k", (WX, Y - .03, WZ + k * (WV + .03)), (WH + .06, .09, .035), .01, KAYU) for k in (1, -1)]
for k in (1, -1):                          # daun jendela terbuka keluar
    e = [kotak("k", (0, 0, 0), (.014, WH / 2 - .02, WV - .02), .006, KAYU)]
    e[0].location = (WX + k * (WH + .08), Y + .06 + WH / 2, WZ)
    e[0].rotation_euler.z = -k * .22
    upd()
    e[0].data.transform(e[0].matrix_world)
    e[0].matrix_world = Matrix()
    g += e
ke(join("KAMAR_Jendela", g))
for s, k in SIDES:
    def kain(tirai=0., k=k):
        vs = []
        for i in range(31):
            z = i / 30
            for j in range(25):
                x = j / 24
                a = (z ** 1.5) * tirai
                vs.append(V((WX + k * (WH + .22 - x * .20 * (1 - .25 * math.sin(z * 3))), Y - .11 - .025 * math.sin(x * 22 + z * 2) - a * (.42 + .10 * math.sin(x * 9 + z * 4)), WZ + WV + .16 - z * (2 * WV + .42) + abs(a) * .16)))
        return vs
    o = ke(keyed("KAMAR_Tirai_" + s, kain, grid(30, 24), TIRAI, {"tirai": dict(tirai=1.)}))
    o.data.shape_keys.key_blocks[1].slider_min = -1
    mod(o, "SOLIDIFY", thickness=.006)
ke(tube("KAMAR_Tirai_Batang", [(WX - .85, Y - .11, WZ + WV + .17), (WX + .85, Y - .11, WZ + WV + .17)], .014, KAYU, 2, 12))
# ranjang: permukaan kasur z 0,43 (tokoh duduk di situ)
g = [kotak("r", (0, .20, .18), (.64, 1.28, .07), .02, KAYU), kotak("r", (0, 1.43, .50), (.66, .04, .42), .03, KAYU), kotak("r", (0, -1.06, .30), (.66, .035, .22), .03, KAYU)]
g += [kotak("r", (x, y, .06), (.045, .045, .06), .01, KAYU) for x in (-.56, .56) for y in (-.98, 1.36)]
ke(join("KAMAR_Ranjang", g))
ke(kotak("KAMAR_Kasur", (0, .18, .335), (.60, 1.20, .095), .05, KASUR, 5))
o = ellip("KAMAR_Bantal", (0, 0, 0), (.36, .20, .085), BANTAL, seg=40)
for v in o.data.vertices:
    v.co.x = .36 * math.copysign(abs(v.co.x / .36) ** .6, v.co.x)
    v.co.y = .20 * math.copysign(abs(v.co.y / .20) ** .6, v.co.y)
ke(o).location = (.02, 1.10, .56)
o.rotation_euler.x = math.radians(38)
vs, uv = [], []
for i in range(61):                        # selimut menutup kaki
    for j in range(61):
        x, y = -.78 + 1.56 * i / 60, -1.02 + 1.02 * j / 60
        kaki = math.exp(-(x / .25) ** 4) * sm(-.72, -.50, y) * .215
        z = .452 + kaki * (1 - .10 * sm(-.3, 0, y)) + .007 * math.sin(x * 17 + y * 9) + .006 * math.sin(y * 23)
        if abs(x) > .60:
            t = (abs(x) - .60) / .18
            z -= .30 * t
            x = math.copysign(.60 + .035 * math.sin(min(1, t * 3) * 1.57) + .012 * math.sin(y * 20), x)
        vs.append(V((x, y - (.02 * math.sin(x * 9))), ) if False else V((x, y - .02 * math.sin(x * 9), z)))
        uv.append((i / 7.5, j / 5.))
o = mesh("KAMAR_Selimut", vs, grid(60, 60), SELIM)
normals(o)
set_uv(o, uv)
mod(o, "SOLIDIFY", thickness=.022, offset=1)
ke(o)
ke(muka("KAMAR_Poster", (-.95, Y - .065, 1.72), (.33, .46), bergambar("MAT_Kamar_Poster", "poster.png", bump=0)))
# meja kecil, HP, gelas kopi, sneakers; untaian lampu
g = [kotak("m", (-1.12, 1.15, .50), (.28, .28, .022), .01, KAYU)] + [kotak("m", (-1.12 + a * .23, 1.15 + b * .23, .24), (.02, .02, .24), .005, KAYU) for a in (1, -1) for b in (1, -1)]
ke(join("KAMAR_Meja", g))
ke(lathe("KAMAR_Lampu", [(0, .0001), (0, .07), (.02, .07), (.03, .015), (.20, .015), (.20, .10), (.36, .06), (.36, .0001)], (0, 0, 1), (-1.16, 1.2, .522), BOHLAM, 32))
P = [V((-1.9 + 3.9 * t, Y - .08, 2.62 - .20 * abs(math.sin(t * math.pi * 4)))) for t in [i / 80 for i in range(81)]]
ke(tube("KAMAR_Lampu_Kabel", P, .004, KABEL, 160, 6))
ke(join("KAMAR_Lampu_Untaian", [ellip("b", P[i] - V((0, 0, .03)), (.019, .019, .026), BOHLAM, seg=12) for i in range(2, 80, 4)]))
masuk("SET_Kamar")

# ================================================================ GANG
ASPAL = mat("MAT_Gang_Aspal", (62, 66, 80), .55, bump=.25, scale=26, coat=.25)
TEMBOK = mat("MAT_Gang_Tembok", (120, 132, 120), .9, bump=.22, scale=9)
TEMBOK2 = mat("MAT_Gang_Tembok2", (150, 108, 92), .9, bump=.22, scale=9)
GENT = mat("MAT_Gang_Genteng", (128, 62, 50), .8, bump=.15, scale=12)
BETON = mat("MAT_Gang_Tiang", (158, 160, 166), .85, bump=.22, scale=22)
BESI = mat("MAT_Gang_Besi", (54, 60, 74), .45, metal=.6, bump=.04)
NYALA = mat("MAT_Gang_JendelaNyala", (255, 196, 104), .5, bump=0, emit=2.6)
LAMPU = mat("MAT_Gang_Lampu", (255, 214, 140), .4, bump=0, emit=9)
DAUN = mat("MAT_Gang_Daun", (70, 130, 84), .6, bump=.08)
POT = mat("MAT_Gang_Pot", (196, 100, 70), .8, bump=.1)
ke(kotak("GANG_Aspal", (1.6, 6.6, -.04), (4.6, 5.1, .04), 0, ASPAL))
g = [kotak("t", (-.72, 6.6, 1.15), (.08, 5.0, 1.15), .02, TEMBOK), kotak("t", (4.15, 6.6, 1.35), (.08, 5.0, 1.35), .02, TEMBOK2), kotak("t", (1.7, 11.6, 1.5), (2.6, .08, 1.5), .02, TEMBOK)]
ke(join("GANG_Tembok", g))
g, h = [], []
for x, y, w, t, ar in ((-2.0, 4.2, 1.1, 2.9, 1), (-2.0, 8.2, 1.1, 2.5, 1), (5.5, 5.0, 1.2, 3.2, -1), (5.5, 9.2, 1.2, 2.7, -1), (.4, 13.0, 1.3, 2.9, 0), (3.2, 13.0, 1.2, 3.3, 0)):
    g.append(kotak("r", (x, y, t / 2), (w, 1.5 if ar else 1.2, t / 2), .02, TEMBOK2 if t > 2.8 else TEMBOK))
    vs = [V((x + a * (w + .2), y + b * 1.75, t)) for a in (-1, 1) for b in (-1, 1)] + [V((x, y - 1.75, t + .8)), V((x, y + 1.75, t + .8))]
    e = mesh("r", vs, [(0, 1, 5, 4), (2, 4, 5, 3), (0, 4, 2), (1, 3, 5), (0, 2, 3, 1)], GENT)
    normals(e)
    for p in e.data.polygons:
        p.use_smooth = False
    g.append(e)
    for q in (-.6, .6):
        h.append(kotak("j", (x + ar * (w + .01), y + q, t - .55) if ar else (x + q * .8, y - 1.21, t - .6), (.012, .24, .26) if ar else (.24, .012, .26), 0, NYALA))
ke(join("GANG_Rumah", g))
pakai = [o for i, o in enumerate(h) if i % 4 != 3]
for o in [o for i, o in enumerate(h) if i % 4 == 3]:
    bpy.data.objects.remove(o)
ke(join("GANG_Rumah_Jendela", pakai))
TX, TY = 1.1, 4.8
ke(lathe("GANG_Tiang", [(0, .0001), (0, .095), (5.2, .070), (5.2, .0001)], (0, 0, 1), (TX, TY, 0), BETON, 40))
g = [kotak("p", (TX, TY, 4.6), (.75, .035, .035), .008, BESI), kotak("p", (TX, TY, 4.2), (.55, .03, .03), .008, BESI)]
g += [lathe("p", [(0, .0001), (0, .025), (.04, .04), (.08, .025), (.12, .035), (.14, .0001)], (0, 0, 1), (TX + x, TY, 4.63), BESI, 20) for x in (-.65, -.3, .3, .65)]
g.append(tube("p", [(TX, TY, 3.55), (TX + .35, TY + .15, 3.75), (TX + .75, TY + .42, 3.72)], .022, BESI, 24, 12))
g.append(lathe("p", [(0, .0001), (0, .05), (.05, .16), (.09, .17)], (0, 0, -1), (TX + .80, TY + .45, 3.74), BESI, 32))
ke(join("GANG_Tiang_Besi", g))
ke(ellip("GANG_Lampu", (TX + .80, TY + .45, 3.655), (.085, .085, .06), LAMPU, seg=24))
g = []
for x in (-.65, -.3, .3, .65):
    for y2, dz in ((15.5, .5), (-6., .3)):
        g.append(tube("k", [(TX + x, TY + (y2 - TY) * t, 4.75 - 1.1 * math.sin(math.pi * t) * .6 + dz * t) for t in [i / 10 for i in range(11)]], .008, KABEL, 40, 6))
ke(join("GANG_Kabel", g))
g = []
for x, y, s in ((-.42, 3.4, 1.), (3.78, 4.6, 1.25), (3.72, 7.6, 1.), (-.40, 8.2, 1.3)):
    g.append(lathe("q", [(0, .0001), (0, .12 * s), (.24 * s, .17 * s), (.27 * s, .18 * s), (.27 * s, .0001)], (0, 0, 1), (x, y, 0), POT, 28))
    for i in range(9):
        b, r = i * 2.4, (.12 + .10 * random.random()) * s
        g.append(tube("q", [(x, y, .25 * s), (x + r * .5 * math.cos(b), y + r * .5 * math.sin(b), .52 * s), (x + r * 1.5 * math.cos(b), y + r * 1.5 * math.sin(b), (.55 + .25 * random.random()) * s)], lambda t: .045 * s * math.sin(math.pi * min(1, .08 + t * .92)) + .002, DAUN, 14, 8, th=lambda t: .006))
ke(join("GANG_Pot", g))
masuk("SET_Gang")

# ================================================================ FORMULIR (titik asal di tengah kertas, menghadap -Y)
FM = bergambar("MAT_Formulir", "formulir.png", .8, bump=.03, scale=80)
TTD = mat("MAT_Formulir_TTD", (40, 90, 230), .4, bump=0, emit=1.2)
KR = ke(empty("SET_Formulir_Root"))
FW, FH = .135, .189


def kertas(kibas=0., tempel=0.):
    vs = []
    for i in range(25):
        for j in range(17):
            z, x = i / 12 - 1, j / 8 - 1
            vs.append(V((x * FW, .10 * (x * FW / .13) ** 2 * 0 + (.5 * (x * FW) ** 2 / .085) + kibas * (.045 * math.sin(z * 2.6 + 1) + .02 * math.sin(x * 3 + z * 2)), z * FH)))
    return vs


o = keyed("SET_Formulir", kertas, grid(24, 16), FM, {"kibas": dict(kibas=1.)})
o.data.shape_keys.key_blocks[1].slider_min = -1
set_uv(o, [(j / 16, i / 24) for i in range(25) for j in range(17)])
ke(o, KR)
c = bpy.data.curves.new("SET_Formulir_TTD", "CURVE")
c.dimensions = "3D"
c.bevel_depth = .0028
c.bevel_resolution = 3
sp = c.splines.new("POLY")
P = [(-.072, -.085), (-.050, -.052), (-.040, -.100), (-.020, -.046), (-.012, -.098), (.004, -.060), (.030, -.060), (.008, -.092), (.036, -.092), (.012, -.130), (.060, -.074), (.074, -.086)]
P = [cr([V((a, 0, b)) for a, b in P], t / 90) if False else V((0, 0, 0)) for t in range(0)] or [V((a, 0, b)) for a, b in P]
sp.points.add(len(P) - 1)
for p, q in zip(sp.points, P):
    p.co = (q.x, .5 * q.x ** 2 / .085 - .003, q.z, 1)
c.materials.append(TTD)
o = bpy.data.objects.new("SET_Formulir_TTD", c)
COL.objects.link(o)
ke(o, KR)
drive(c, "bevel_factor_end", "ttd")
masuk("SET_Formulir_Kertas")

# ================================================================ HP GRUP KELUARGA (berdiri di (0,0), menghadap -Y)
CASE = mat("MAT_HP_Case", (40, 44, 58), .35, bump=.02, coat=.6)
HIJAU = mat("MAT_Chat_HijauS", (218, 247, 200), .45, bump=.02, coat=.3)
PUT = mat("MAT_Chat_PutihS", (252, 252, 252), .45, bump=.02, coat=.3)
ke(kotak("CHATHP_Badan", (0, .05, 1.14), (.425, .045, .925), .044, CASE, 6))
ke(muka("CHATHP_Layar", (0, .004, 1.14), (.395, .853), bergambar("MAT_HP_Layar", "layar.png", .5, .25, bump=0)))
ke(join("CHATHP_Kaki", [kotak("k", (0, .12, .11), (.30, .16, .11), .03, KAYU), kotak("k", (0, -.01, .235), (.30, .025, .035), .015, KAYU)]))
W2, H2 = .200, .1156
for i, (x, z, f, bg, k) in enumerate(((.13, 1.585, "stiker.png", None, 1), (.13, 1.235, "chat_tahu.png", HIJAU, 1), (-.13, .945, "chat_tiba.png", PUT, -1), (-.13, .655, "chat_om.png", PUT, -1))):
    E = ke(empty(f"CHATHP_Pesan_{i + 1}"))
    E.location = (x, -.030, z)
    for q in range(3):
        ramp(E, "scale", f"chat_{i + 1}", [(0, .001), (.7, 1.10), (1, 1)], q)
    m = bergambar(f"MAT_Pesan_{i + 1}", f, .45, 0., bump=0, coat=.3)
    if not bg:
        ke(kotak("CHATHP_Stiker", (0, 0, 0), (.160, .022, .160), .02, PUT), E)
        ke(muka("CHATHP_Stiker_Gambar", (0, -.0226, 0), (.150, .150), m), E)
        continue
    g = [kotak("c", (0, 0, 0), (W2 + .012, .026, H2 + .012), .0245, bg, 6)]
    vs = [V((k * a, y, b)) for y in (-.018, .018) for a, b in ((W2 - .07, -H2), (W2 + .055, -H2 - .060), (W2 - .005, -H2 + .05))]
    e = mesh("c", vs, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], bg)
    normals(e)
    g.append(e)
    ke(join(f"CHATHP_Balon_{i + 1}", g), E)
    ke(muka(f"CHATHP_Teks_{i + 1}", (0, -.0268, 0), (W2 * .97, H2 * .95), m), E)
masuk("SET_Chat")

# ================================================================ umbul-umbul merah putih (koordinat pelataran masjid)
MERAH = mat("MAT_Bendera_Merah", (214, 36, 44), .8, bump=.08)
PB = mat("MAT_Bendera_Putih", (248, 246, 240), .8, bump=.08)
BAMBU = mat("MAT_Bendera_Bambu", (206, 176, 96), .6, bump=.06)
for i, (x, y) in enumerate(((-1.28, -1.15), (1.28, -1.15), (-1.55, .4), (1.55, .4))):
    E = ke(empty(f"BENDERA_{i + 1}"))
    E.location = (x, y, 0)
    for q in range(3):
        ramp(E, "scale", "bendera", [(.12 * i, .001), (.12 * i + .4, 1.08), (.12 * i + .55, 1)], q)
    ke(tube(f"BENDERA_{i + 1}_Tiang", [(0, 0, 0), (0, 0, 2.7)], .022, BAMBU, 2, 14), E)

    def kain(bendera_kibar=0., i=i, x=x):
        return [V(((1 if x < 0 else -1) * (.02 + .50 * a / 24), .085 * (a / 24) ** .8 * math.sin(a / 24 * 6 + i + bendera_kibar * 2.4) + .03 * bendera_kibar * a / 24, 2.62 - .40 * b / 12 - .03 * (a / 24) ** 2)) for a in range(25) for b in range(13)]
    o = keyed(f"BENDERA_{i + 1}_Kain", kain, grid(24, 12), [MERAH, PB], {"bendera_kibar": dict(bendera_kibar=1.)}, fm=[0 if b < 6 else 1 for a in range(24) for b in range(12)])
    o.data.shape_keys.key_blocks[1].slider_min = -1
    mod(o, "SOLIDIFY", thickness=.005)
    ke(o, E)
masuk("SET_Bendera")
finish("SET_OneShot.blend")
