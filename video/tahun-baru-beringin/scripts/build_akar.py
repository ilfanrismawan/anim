"""Akar pencengkeram kaki + akar merayap -> assets/props/PROP_AkarCengkeram.blend. Pergelangan kaki korban di (0,0,.12)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(8)
AK = kayu("AKR_Akar", (138, 106, 78), (70, 50, 40), .85, 9, .6); PC = kayu("AKR_Pucat", (188, 158, 122), (124, 94, 68), .8, 9, .5); TN = stone("AKR_Tanah", (104, 74, 54), (58, 40, 32), .97, 1, 12)
C = newcol("PROP_AkarCengkeram"); r = empty("AKAR_Root", (0, 0, 0), C); prop(r, "muncul", 1, "tangan akar keluar dari tanah"); prop(r, "cengkeram", 1, "0 = jari terbuka, 1 = menggenggam pergelangan")
g = empty("AKAR_Gerak", (0, 0, 0), C, r); drv(g, "location", r, "-.42*(1-muncul)", 2)
def tangan(k):
    """k: 0 terbuka, 1 menggenggam."""
    random.seed(4); A = Akar(); P = V((0, .135, .10))
    for i in range(6): a = i * math.tau / 6; A.add([(math.cos(a) * .075, .34 + math.sin(a) * .06, -.10, .026), (math.cos(a + .6) * .045, .28 + math.sin(a + .6) * .03, .05, .022), (math.cos(a + 1.2) * .034, .20, .115 + math.sin(a + 1.2) * .026, .018), (P.x + math.cos(a + 1.6) * .024, P.y - .01, P.z + math.sin(a + 1.6) * .022, .015)], 18, 7, .35, i)
    for i in range(5):
        s = 1 if i < 3 else -1; z = (.165, .125, .085, .150, .105)[i]; R0 = .070 + .004 * i; gen, buka = [], []
        for j in range(7):
            t = j / 6; a = R(90) - s * R(205) * t; gen.append(V((math.cos(a) * R0, math.sin(a) * R0 + .0, z + .012 * math.sin(t * 5 + i)))); d = V((s * (.35 + .25 * (i % 3)), -.55, .75 - .22 * i)).normalized(); buka.append(P + V((s * .02, -.01, z - .12)) + d * .26 * t + V((0, -.05 * t * t, .02 * math.sin(t * 6))))
        w = (.017, .018, .016, .015, .017, .011, .003); A.add([(*buka[j].lerp(gen[j], k), w[j]) for j in range(7)], 24, 8, .25, 20 + i)
    return A
A0, A1 = tangan(0), tangan(1); o = A0.jadi("AKR_Tangan", AK, C, g); o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="cengkeram")
for i, v in enumerate(A1.v): sk.data[i].co = v
drv(sk, "value", r, "cengkeram")
for i in range(14): a = i * math.tau / 14; q = random.uniform(.10, .16); sph(f"AKR_Tanah{i}", (math.cos(a) * q, .34 + math.sin(a) * q, 0), (random.uniform(.03, .06), random.uniform(.03, .055), random.uniform(.02, .045)), TN, C, r, 12)
C = newcol("PROP_AkarMerayap"); r = empty("RAYAP_Root", (2, 0, 0), C); prop(r, "merayap", 1, "0..1 akar menjalar dari +Y ke -Y"); random.seed(15)
for i in range(7):
    x0 = (i - 3) * .11; pts = []; ph = random.random() * 6; L_ = random.uniform(1.9, 2.6)
    for j in range(9): t = j / 8; pts.append((2 + x0 * (1 + 1.4 * t) + .13 * math.sin(t * 7 + ph) * t, 1.5 - L_ * t, .03 + .045 * max(0, math.sin(t * 11 + ph))))
    c = curve(f"RAYAP_Akar{i}", pts, .034 if i % 3 else .024, (AK, AK, PC)[i % 3], C, r)
    for j, p in enumerate(c.data.splines[0].points): p.radius = 1.1 - .95 * j / 8
    drv(c.data, "bevel_factor_end", r, f"max(.0,min(1,merayap*{1 + .09 * (i % 4):.2f}))")
save("props/PROP_AkarCengkeram.blend")
