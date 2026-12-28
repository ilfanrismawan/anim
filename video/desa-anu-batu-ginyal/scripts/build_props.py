"""PROP_DesaAnu.blend: batu ginyal bermuka, nasi koneng, papan nama kades, layar USG, HP, mangkok, belatung clay.
Setiap prop = satu collection dengan akar empty bernama sama (origin di alas / titik pegang)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from da_lib import *  # noqa: E402,F403

C.clear_scene()
C.APPLY_BOX_SCALE = True
HITAM, PUTIH = C.make_glossy_mat("PR_MataHitam", (.012, .01, .012), .08), C.make_glossy_mat("PR_MataPutih", (.93, .92, .9), .2)


def akar(n):
    c = newcol(n)
    return c, C.empty(n, (0, 0, 0), None, c, .1)


# ---------------------------------------------------------------- batu ginyal (tinggi ±0.5 m, muka ke -Y)
def ginyal(tok, tint, seed):
    c, r = akar(f"PROP_Ginyal_{tok}")
    o = ginyal_mesh(f"{tok}_GinyalBadan", .26, batu(f"PR_Batu_{tok}", tint), c, r, seed)
    bpy.context.view_layer.update()

    def surf(x, z):
        ok, loc, *_ = o.ray_cast(V((x, -2, z)), V((0, 1, 0)))
        return loc.y if ok else -.12
    x0 = -.055
    for sg in (-1, 1):
        ex, ez = x0 + sg * .056, .285
        y = surf(ex, ez)
        C.sphere(f"{tok}_GinyalPutih{sg}", (ex, y + .008, ez), (.036, .024, .042), PUTIH, r, c, 1)
        C.sphere(f"{tok}_GinyalPupil{sg}", (ex, y - .013, ez), (.017, .008, .02), HITAM, r, c, 1)
        C.sphere(f"{tok}_GinyalKilau{sg}", (ex + .006, y - .021, ez + .008), (.0045, .003, .005), emit("PR_Kilau", (1, 1, 1), 3), r, c, 0, segs=8, rings=6)
        b = C.capsule(f"{tok}_GinyalAlis{sg}", (ex, surf(ex, ez + .06) - .006, ez + .062), (0, R(90 + sg * 16), 0), .008, .055, HITAM, r, c, 1, 10)
        b["alis"] = sg
    C.sphere(f"{tok}_GinyalMulut", (x0, surf(x0, .205) + .004, .205), (.022, .012, .016), HITAM, r, c, 1)
    return c, r, surf


c, r, s = ginyal("Maneh", (.42, .39, .36), 3)
RAMBUT = clay("PR_RambutHitam", (.035, .03, .035), .5)
for k in range(5):
    C.sphere(f"Maneh_GinyalRambut{k}", (-.09 + k * .035, -.02, .475 + .012 * math.sin(k * 2)), (.045, .075, .04), RAMBUT, r, c, 1, segs=12, rings=8)
c, r, s = ginyal("Asep", (.36, .42, .50), 11)
for k in range(7):
    C.cone(f"Asep_GinyalJabrik{k}", (-.10 + k * .028, -.01, .485 + .008 * (3 - abs(k - 3))), (R(-8), R(-24 + k * 8), 0), .026, .002, .10, RAMBUT, r, c, 10)
c, r, s = ginyal("Jule", (.52, .45, .58), 23)
PIRANG = clay("PR_RambutPirang", (.72, .34, .10), .5)
for k in range(9):
    a = -1.25 + k * .31
    C.sphere(f"Jule_GinyalRambut{k}", (-.02 + .13 * math.sin(a), .02, .40 + .085 * math.cos(a)), (.042, .085, .055), PIRANG, r, c, 1, segs=12, rings=8)
for sg in (-1, 1):
    C.capsule(f"Jule_GinyalTerurai{sg}", (.0 + sg * .165, .01, .30), (0, R(sg * 6), 0), .036, .25, PIRANG, r, c, 1, 12)
c, r, s = ginyal("Abel", (.58, .46, .26), 37)
for k in range(16):
    a = k * 2.4
    q = .10 * math.sqrt(k / 16)
    C.sphere(f"Abel_GinyalIkal{k}", (-.02 + q * math.cos(a) * 1.15, q * math.sin(a) * .8, .485 - q * .35), (.03, .03, .026), RAMBUT, r, c, 1, segs=10, rings=7)
# "yang satu bisa dipake ngecas": port + LED + pendar pink
yp = s(-.03, .11)
C.box("Abel_GinyalPort", (-.03, yp + .004, .11), (.062, .02, .026), HITAM, c, r, bevel=.005)
for k in range(4):
    x = -.075 + k * .03
    C.sphere(f"Abel_GinyalLED{k}", (x, s(x, .15) - .002, .15), (.0075,) * 3, emit("PR_LEDPink", (1, .2, .5), 14), r, c, 0, segs=10, rings=8)

# ---------------------------------------------------------------- nasi koneng: bungkus terbuka + versi tertutup karet dua
KERTAS = clay("PR_KertasNasi", (.50, .31, .15), .8, 0)
DAUNP = clay("PR_DaunPisang", (.10, .30, .06), .45, 0)


def nasi_mat(nt, b):
    v = tex(nt, "ShaderNodeTexVoronoi", 75)
    nt.links.new(ramp(nt, v.outputs[0], [(.0, (1, .72, .10)), (.6, (.78, .42, .02))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .5
    b.inputs["Subsurface Weight"].default_value = .1
    bump(nt, b, v.outputs[0], .9, .008)


NASI = pmat("PR_NasiKuning", nasi_mat)
c, r = akar("PROP_NasiKoneng")
n = 48
vs, fs = [(0, 0, .004)], []
for ring, rad in enumerate((.10, .16, .20)):
    for k in range(n):
        a = k / n * math.tau
        sq = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .7
        vs.append((rad * sq * math.cos(a), rad * sq * math.sin(a), .004 + (.0, .008, .035)[ring] + .008 * ring * math.sin(a * 7)))
for k in range(n):
    fs.append((0, 1 + k, 1 + (k + 1) % n))
    for ring in range(2):
        a, b = 1 + ring * n + k, 1 + ring * n + (k + 1) % n
        fs.append((a, a + n, b + n, b))
o = mesh("NK_Kertas", vs, fs, KERTAS, c, r, True)
o.modifiers.new("S", "SOLIDIFY").thickness = .003
o2 = mesh("NK_Daun", [(x * .88, y * .88, z + .006) for x, y, z in vs], fs, DAUNP, c, r, True)
gn = C.sphere("NK_Nasi", (0, 0, .02), (.125, .125, .085), NASI, r, c, 3)
for v in gn.data.vertices:
    v.co *= 1 + .10 * noise.noise(v.co * 3)
    v.co.z = max(v.co.z, -.1)
TELUR, KUNINGT = clay("PR_Telur", (.92, .88, .80), .4, .1), clay("PR_KuningTelur", (.95, .50, .06), .5)
C.sphere("NK_Telur", (.07, -.075, .085), (.042, .032, .032), TELUR, r, c, 2, rot=(R(35), 0, R(30)))
C.sphere("NK_Kuning", (.076, -.098, .095), (.024, .014, .020), KUNINGT, r, c, 1)
RNG = random.Random(2)
for k in range(16):
    a, q = RNG.uniform(0, 6.28), RNG.uniform(.02, .085)
    C.capsule(f"NK_Orek{k}", (q * math.cos(a) - .02, q * math.sin(a) + .03, .098 - q * .25), (RNG.uniform(1, 2), RNG.uniform(0, 3), a), .005, .034, clay("PR_Orek", (.30, .11, .03), .4), r, c, 1, 8)
for k in range(3):
    C.cylinder(f"NK_Timun{k}", (-.085, -.05 + k * .035, .06), (R(20), R(-42), 0), .03, .006, clay("PR_Timun", (.45, .72, .28), .35), r, c, .002, 24)
C.capsule("NK_Cabe", (.02, .02, .108), (R(80), 0, R(50)), .008, .07, clay("PR_Cabe", (.75, .03, .02), .25), r, c, 1, 10)
c, r = akar("PROP_NasiBungkus")
b = C.sphere("NB_Bungkus", (0, 0, .055), (.115, .085, .06), KERTAS, r, c, 2)
for v in b.data.vertices:
    v.co.z += .28 * max(0, v.co.y) ** 3
    v.co *= 1 + .06 * noise.noise(v.co * 4)
for k, rz in enumerate((8, 98)):
    C.torus(f"NB_Karet{k}", (0, 0, .056), (R(90), 0, R(rz)), .5, .022, clay(f"PR_Karet{k}", [(.85, .08, .06), (.10, .35, .85)][k], .4), r, c).scale = ((.24, .125, .24), (.18, .125, .24))[k]
c, r = akar("PROP_NasiSuap")   # sekepal nasi + butiran, dipakai saat jatuh dari punggung
g = C.sphere("NS_Kepal", (0, 0, 0), (.045, .04, .035), NASI, r, c, 2)
for k in range(12):
    C.capsule(f"NS_Butir{k}", tuple(RNG.uniform(-.055, .055) for _ in range(3)), tuple(RNG.uniform(0, 3) for _ in range(3)), .0045, .017, NASI, r, c, 1, 8)

# ---------------------------------------------------------------- papan nama "KEPALA DESA ANU" (kalung), pivot di tali atas
c, r = akar("PROP_PapanKades")
C.box("PK_Papan", (0, 0, -.20), (.34, .022, .17), clay("PR_PapanKayu", (.26, .13, .06), .6), c, r, bevel=.01)
C.box("PK_Muka", (0, -.0125, -.20), (.31, .004, .14), clay("PR_PapanHijau", (.03, .20, .12), .5), c, r, bevel=.004)
KUN = clay("PR_HurufKades", (1, .78, .22), .4, 0, .01, (1, .7, .15), .8)
C.text_obj("PK_Teks1", "KEPALA DESA", (0, -.0165, -.172), (R(90), 0, 0), .044, KUN, c, r, .0015)
C.text_obj("PK_Teks2", "ANU", (0, -.0165, -.228), (R(90), 0, 0), .058, KUN, c, r, .0015)
for sg in (-1, 1):
    C.cylinder(f"PK_Tali{sg}", (sg * .068, 0, -.057), (0, R(sg * -50), 0), .004, .175, clay("PR_Tali", (.65, .5, .28), .8), r, c, 0, 8)

# ---------------------------------------------------------------- monitor USG (layar gelap; batu ginyal ditaruh di depan layar saat shot)
c, r = akar("PROP_USG")
ABU = clay("PR_PlastikKrem", (.70, .70, .66), .45, 0)
C.box("USG_Badan", (0, .08, .62), (1.16, .16, .92), ABU, c, r, bevel=.05)
C.box("USG_Bingkai", (0, -.005, .66), (1.04, .03, .74), clay("PR_BingkaiUSG", (.05, .055, .065), .4), c, r, bevel=.02)


def usg(nt, b):
    w = tex(nt, "ShaderNodeTexWave", 5, wave_type="RINGS", rings_direction="SPHERICAL", Distortion=5)
    n = tex(nt, "ShaderNodeTexNoise", 60, Detail=8)
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"
    nt.links.new(w.outputs[1], a.inputs[0]); nt.links.new(n.outputs[0], a.inputs[1])
    col = ramp(nt, a.outputs[0], [(.05, (.003, .01, .014)), (.75, (.10, .20, .23))])
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    nt.links.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6
    b.inputs["Roughness"].default_value = .25


C.box("USG_Layar", (0, -.022, .66), (.98, .012, .68), pmat("PR_LayarUSG", usg), c, r, bevel=.004)
HIJ = emit("PR_TeksUSG", (.4, 1, .75), 2.2)
C.text_obj("USG_Teks1", "PASIEN: DEYAN BONTENG", (-.46, -.031, .955), (R(90), 0, 0), .040, HIJ, c, r, .0005, "LEFT")
C.text_obj("USG_Teks2", "BATU GINJAL: 3", (-.46, -.031, .905), (R(90), 0, 0), .040, HIJ, c, r, .0005, "LEFT")
C.box("USG_Leher", (0, .12, .10), (.16, .1, .3), ABU, c, r, bevel=.02)
C.box("USG_Kaki", (0, .1, .015), (.6, .4, .035), ABU, c, r, bevel=.015)

# ---------------------------------------------------------------- HP: layar -Y; kontrol 'layar' 0 mati, 1 lowbat, 2 penuh, dan senter terpisah di shot
c, r = akar("PROP_HP")
C.box("HP_Badan", (0, 0, 0), (.078, .010, .162), clay("PR_HPBadan", (.04, .04, .05), .35, 0), c, r, bevel=.006)
C.box("HP_Kamera", (.018, .0065, .055), (.032, .004, .036), clay("PR_HPKamera", (.09, .09, .1), .3, 0), c, r, bevel=.003)
C.sphere("HP_LED", (.026, .0088, .068), (.004, .002, .004), emit("PR_LEDSenter", (1, .95, .85), 60), r, c, 0, segs=10, rings=8)
for nm, colr, isi in (("Lowbat", (1, .05, .03), .08), ("Penuh", (.12, 1, .35), .92)):
    g = C.empty(f"HP_{nm}", (0, -.0056, 0), r, c, .02)
    C.plane(f"HP_{nm}_Latar", (0, 0, 0), (.070, .152), emit(f"PR_L_{nm}", tuple(.02 + .05 * q for q in colr), 1.2), c, g, rot=(R(90), 0, 0))
    m = emit(f"PR_I_{nm}", colr, 5)
    for (x, z, w, h) in ((0, .031, .044, .003), (0, .009, .044, .003), (-.0205, .02, .003, .024), (.0205, .02, .003, .024), (.0245, .02, .004, .009)):
        C.plane(f"HP_{nm}_G{x}{z}", (x, -.0004, z), (w, h), m, c, g, rot=(R(90), 0, 0))
    C.plane(f"HP_{nm}_Isi", (-.018 + .018 * isi, -.0004, .02), (.036 * isi, .015), m, c, g, rot=(R(90), 0, 0))
    C.text_obj(f"HP_{nm}_Teks", "1%" if nm == "Lowbat" else "100%", (0, -.0004, -.018), (R(90), 0, 0), .024, m, c, g, 0)

# ---------------------------------------------------------------- mangkok berkuah + sendok
c, r = akar("PROP_Mangkok")
C.lathe("MK_Mangkok", [(.03, 0), (.045, .004), (.09, .035), (.125, .085), (.132, .098)], clay("PR_Keramik", (.86, .84, .78), .25, 0), r, c, thickness=.006)
C.cylinder("MK_Kuah", (0, 0, .078), (0, 0, 0), .116, .004, C.make_glossy_mat("PR_Kuah", (.62, .28, .05), .06), r, c, 0, 48)
C.torus("MK_Garis", (0, 0, .092), (0, 0, 0), .131, .003, clay("PR_GarisBiru", (.05, .15, .5), .3), r, c)
for k in range(9):
    a = k * 2.4
    C.cylinder(f"MK_Daun{k}", (.095 * math.cos(a), .085 * math.sin(a), .082), (.2, .1, a), .008, .003, DAUNP, r, c, 0, 12)

# ---------------------------------------------------------------- belatung clay (bulat, krem, tidak menjijikkan)
c, r = akar("PROP_Belatung")
KREM = clay("PR_Belatung", (.86, .78, .60), .45, .15)
for k in range(5):
    t = k / 4
    C.sphere(f"BL_Ruas{k}", (.0, -.020 + .040 * t, .006 + .010 * math.sin(t * 3.1)), (.0085 - .003 * abs(t - .4),) * 3, KREM, r, c, 1, segs=12, rings=8)
for sg in (-1, 1):
    C.sphere(f"BL_Mata{sg}", (sg * .003, -.0275, .009), (.0016,) * 3, HITAM, r, c, 0, segs=8, rings=6)
save(ASET / "PROP_DesaAnu.blend")
