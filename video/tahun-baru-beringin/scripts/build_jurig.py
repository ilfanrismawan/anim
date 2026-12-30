"""Jurig akar beringin (±3,1 m, mata kosong) -> assets/chr_jurig/CHR_JurigBeringin.blend. Root JURIG_Root, rig JURIG_Rig, depan -Y."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(31)
C = newcol("CHR_JurigBeringin"); root = empty("JURIG_Root", (0, 0, 0), C)
prop(root, "bangkit", 1, "0 = masih di dalam tanah, 1 = berdiri penuh")
prop(root, "melongo", 0, "mulut menganga bengong (popolongoan)")
prop(root, "mukbang", 0, "mulut raksasa bergigi serpihan akar")
prop(root, "mata", 0, "0 = kosong, 1 = bara kecil di dalam rongga")
prop(root, "alis", 0, "-1 = melas, 1 = marah", -1, 1)
prop(root, "kobar", 0, "kobaran api di badan 0..1")
gerak = empty("JURIG_Gerak", (0, 0, 0), C, root); drv(gerak, "location", root, "-3.55*(1-bangkit)", 2)
AK = kayu("JRG_Akar", (138, 106, 78), (70, 50, 40), .85, 7, .6); GL = kayu("JRG_AkarGelap", (74, 54, 44), (34, 25, 23), .9, 8, .6); PC = kayu("JRG_AkarPucat", (188, 158, 122), (124, 94, 68), .8, 7, .5)
KS = clay("JRG_Kosong", (3, 3, 4), .95); LM = stone("JRG_Lumut", (96, 138, 62), (54, 88, 40), .97, .9, 26); DN = clay("JRG_Daun", (74, 128, 58), .6)
# ---- rig
ar = bpy.data.armatures.new("JURIG_Rig"); rig = bpy.data.objects.new("JURIG_Rig", ar); C.objects.link(rig); rig.parent = gerak
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def tl(n, h, t, p=None):
    b = ar.edit_bones.new(n); b.head, b.tail = h, t
    if p: b.parent = ar.edit_bones[p]
tl("dasar", (0, 0, 0), (0, 0, .55)); tl("spine1", (0, 0, .55), (0, 0, 1.15), "dasar"); tl("spine2", (0, 0, 1.15), (0, 0, 1.7), "spine1"); tl("chest", (0, 0, 1.7), (0, 0, 2.25), "spine2"); tl("neck", (0, 0, 2.25), (0, 0, 2.46), "chest"); tl("head", (0, 0, 2.46), (0, 0, 3.05), "neck")
S_, E_, W_ = V((.36, .02, 2.16)), V((.60, .06, 1.50)), V((.70, -.06, .86)); JARI = [(-.052, .03, .30), (-.018, -.01, .35), (.020, -.01, .34), (.055, .03, .28)]
for s, k in (("L", 1), ("R", -1)):
    m = lambda v: V((v[0] * k, v[1], v[2]))
    tl("upperarm." + s, m(S_), m(E_), "chest"); tl("forearm." + s, m(E_), m(W_), "upperarm." + s); tl("hand." + s, m(W_), m(W_ + V((.01, -.02, -.14))), "forearm." + s)
    for i, (dy, _, L_) in enumerate(JARI):
        a = W_ + V((.01, dy - .02, -.14)); b = a + V((.012, dy * .25 - .01, -L_ * .5)); c = a + V((0, dy * .4 - .04, -L_))
        tl(f"jari{i}a.{s}", m(a), m(b), "hand." + s); tl(f"jari{i}b.{s}", m(b), m(c), f"jari{i}a.{s}")
    a = W_ + V((-.03, -.05, -.05)); tl("jempola." + s, m(a), m(a + V((-.05, -.06, -.08))), "hand." + s); tl("jempolb." + s, m(a + V((-.05, -.06, -.08))), m(a + V((-.06, -.09, -.19))), "jempola." + s)
bpy.ops.object.mode_set(mode="OBJECT")
BD = ["dasar", "spine1", "spine2", "chest"]
def pasang(A, n, m, bones, p=5):
    o = A.jadi(n, m, C, rig); bobot(o, rig, A.sumbu, bones, p); return o
# ---- badan: jubah akar terpilin
rz = [(0, .62), (.35, .44), (.8, .31), (1.25, .24), (1.7, .30), (2.02, .345), (2.24, .20), (2.42, .11)]
def rad(z):
    for (a, b), (c, d) in zip(rz, rz[1:]):
        if z <= c: return b + (d - b) * (z - a) / (c - a)
    return rz[-1][1]
inti = Akar().add([(0, 0, z, max(.05, r * .80)) for z, r in rz], 26, 20, .05); pasang(inti, "JRG_Inti", GL, BD + ["neck"], 6)
for lap, (m, n, w, dr) in enumerate(((AK, 24, .058, 0), (GL, 16, .040, .012), (PC, 11, .026, .036))):
    A = Akar()
    for i in range(n):
        a0 = i * math.tau / n + random.uniform(-.1, .1); pil = random.choice((-1, 1)) * random.uniform(.4, 1.5); top = random.uniform(2.05, 2.42); pts = [(math.cos(a0) * (1.02 + .35 * random.random()), math.sin(a0) * (1.0 + .3 * random.random()), -.02, w * .30)]
        for j in range(9):
            z = .03 + (top - .03) * j / 8; a = a0 + pil * z / 2.4; r = rad(z) + dr; pts.append((math.cos(a) * r, math.sin(a) * r * .80, z, w * (1.15 - .55 * z / 2.4)))
        A.add(pts, 34, 7, .35)
    pasang(A, f"JRG_Badan{lap}", m, BD + ["neck"], 6)
# ---- bahu + lengan + jari
for s, k in (("L", 1), ("R", -1)):
    for lap, (m, n, w, o_) in enumerate(((AK, 6, .040, .042), (PC, 3, .018, .072))):
        A = Akar()
        for i in range(n):
            a = i * math.tau / n + lap; pts = [(k * .10, 0, 2.20 + .05 * math.sin(a), w)]
            for j, (p, q) in enumerate(((S_, 1.5), (S_.lerp(E_, .5), 1.15), (E_, 1.2), (E_.lerp(W_, .5), .9), (W_, .62), (W_ + V((.005, -.01, -.10)), .8))):
                b = a + j * .8; pts.append((k * (p.x + math.cos(b) * o_ * q), p.y + math.sin(b) * o_ * q, p.z, w * (1.1 - .10 * j)))
            A.add(pts, 26, 7, .35)
        pasang(A, f"JRG_Lengan{lap}_{s}", m, ["chest", "upperarm." + s, "forearm." + s, "hand." + s], 6)
    A, J_ = Akar(), Akar()
    J_.add([(k * W_.x, W_.y, W_.z - .01, .046), (k * (W_.x + .004), W_.y - .01, W_.z - .08, .066), (k * (W_.x + .008), W_.y - .02, W_.z - .155, .048)], 9, 14, .25)
    for i in range(4):
        b, c = ar.bones[f"jari{i}a.{s}"], ar.bones[f"jari{i}b.{s}"]; h, t, e = b.head_local, b.tail_local, c.tail_local
        A.add([(*(h + V((0, 0, .05))), .022), (*h, .023), (*h.lerp(t, .55), .016), (*t, .021), (*t.lerp(e, .5), .014), (*e, .003)], 18, 8, .2)
    b, c = ar.bones["jempola." + s], ar.bones["jempolb." + s]; h, t, e = b.head_local, b.tail_local, c.tail_local; A.add([(*h, .028), (*t, .021), (*t.lerp(e, .5), .014), (*e, .003)], 12, 8, .2)
    JB = ["hand." + s] + [f"jari{i}{x}.{s}" for i in range(4) for x in "ab"] + ["jempola." + s, "jempolb." + s]
    pasang(A, f"JRG_Jari_{s}", AK, JB, 7); pasang(J_, f"JRG_Telapak_{s}", AK, ["forearm." + s, "hand." + s], 6)
# ---- kepala: bonggol kayu berongga mata, dagu bisa turun (shape key)
bpy.ops.mesh.primitive_uv_sphere_add(segments=72, ring_count=48, radius=1, location=(0, 0, 0)); o = bpy.context.object; o.name = "JRG_Kepala"; o.data.materials.append(AK); bpy.ops.object.shade_smooth(); relink(o, C)
MT = [(-.112, 2.845), (.112, 2.845)]; ZC = 2.76
def kep(p):
    x, y, z = p; w = .245 * (1 - .30 * max(0, -z) ** 1.6); q = V((x * w, y * (.235 - .03 * max(0, -z)), ZC + z * (.33 if z > 0 else .37)))
    serat = .012 * math.sin(math.atan2(x, -y) * 17 + 3 * noise.noise(q * 5)) + .020 * noise.noise(q * 7); q += V((x, y, z * .3)) * serat
    if y < 0:
        for mx, mz in MT:                                # rongga mata
            d = math.hypot((q.x - mx) / .082, (q.z - mz) / .100); q.y += .085 * math.exp(-d ** 3) - .022 * math.exp(-((d - 1.25) / .28) ** 2)
        d = math.hypot(q.x / .10, (q.z - 2.535) / .06); q.y += .035 * math.exp(-d ** 3)
        q.y -= .045 * math.exp(-((q.x / .030) ** 2 + ((q.z - 2.69) / .075) ** 2))   # hidung kayu
    return q
bs = [kep(v.co.copy()) for v in o.data.vertices]
for v, q in zip(o.data.vertices, bs): v.co = q
o.shape_key_add(name="Basis")
for nm, turun, lebar in (("melongo", .13, -.012), ("mukbang", .30, .075)):
    sk = o.shape_key_add(name=nm)
    for i, q in enumerate(bs):
        k = max(0, min(1, (2.62 - q.z) / .16)); k = k * k * (3 - 2 * k); k2 = math.exp(-((q.z - 2.52) / .14) ** 2); sk.data[i].co = (q.x * (1 + lebar / .2 * k2), q.y - .02 * k2 * (q.y < 0), q.z - turun * k)
    drv(sk, "value", root, "mukbang" if nm == "mukbang" else "melongo*(1-mukbang)")
ke_tulang(o, rig, "head"); KP = []
for i, (mx, mz) in enumerate(MT):
    s = -1 if mx < 0 else 1; KP.append(sph(f"JRG_Mata{s}", (mx, -.176, mz), (.070, .036, .090), KS, C, None, 32))
    A = Akar(); q = [(mx + math.cos(a) * .080, -.205 + .03 * abs(math.cos(a)), mz + math.sin(a) * .102, .011 + .004 * math.sin(a * 2)) for a in [j * math.tau / 14 + .3 for j in range(15)]]; A.add(q, 44, 7, .5); KP.append(A.jadi(f"JRG_LingkarMata{s}", PC, C))
    e = sph(f"JRG_Bara{s}", (mx, -.208, mz - .005), (.012, .008, .012), nyala_mat("JRG_Bara", (255, 120, 30), 3), C, None, 14); KP.append(e)
    A = Akar(); A.add([(-s * .078, 0, -.006, .010), (-s * .03, -.012, .016, .024), (s * .04, -.004, .020, .021), (s * .095, .035, .002, .006)], 16, 8, .4); al = A.jadi(f"JRG_Alis{s}", GL, C); al.location = (mx, -.232, mz + .122); KP.append(al)
for e in KP: ke_tulang(e, rig, "head")
for s in (-1, 1):
    b = C.objects[f"JRG_Bara{s}"]
    for ax, v in enumerate((.012, .008, .012)): drv(b, "scale", root, f"{v}*mata+.00001", ax)
    a = C.objects[f"JRG_Alis{s}"]; a.rotation_mode = "XYZ"; r0 = a.rotation_euler.y
# mulut: pivot empty di tulang kepala (ruang dunia), isi digerakkan driver
mu = empty("JURIG_Mulut", (0, -.205, 2.535), C); ke_tulang(mu, rig, "head"); alp = {}
o = sph("JRG_MulutGelap", (0, 0, 0), (1, 1, 1), KS, C, None, 36); o.parent = mu
drv(o, "scale", root, ".060+.012*melongo*(1-mukbang)+.085*mukbang", 0); drv(o, "scale", root, ".034+.014*melongo+.03*mukbang", 1); drv(o, "scale", root, ".012+.085*melongo*(1-mukbang)+.185*mukbang", 2)
drv(o, "location", root, "-.062*melongo*(1-mukbang)-.135*mukbang", 2); drv(o, "location", root, "-.012*melongo*(1-mukbang)-.030*mukbang", 1)
A = Akar(); A.add([(math.cos(a), -.35 * (1 - abs(math.cos(a)) ** 2), math.sin(a), .10 + .03 * math.sin(3 * a)) for a in [j * math.tau / 16 for j in range(17)]], 60, 8, .4); b = A.jadi("JRG_Bibir", PC, C); b.parent = mu
drv(b, "scale", root, ".064+.012*melongo*(1-mukbang)+.092*mukbang", 0); drv(b, "scale", root, ".09", 1); drv(b, "scale", root, ".018+.086*melongo*(1-mukbang)+.190*mukbang", 2); drv(b, "location", root, "-.062*melongo*(1-mukbang)-.135*mukbang", 2); drv(b, "location", root, "-.012-.012*melongo-.03*mukbang", 1)
A = Akar()
for i in range(22):
    a = i * math.tau / 22 + random.uniform(-.06, .06); L_ = random.uniform(.26, .50); A.add([(math.cos(a), -.32 * (1 - abs(math.cos(a)) ** 2), math.sin(a), .085), (math.cos(a) * (1 - L_ * .5), -.40, math.sin(a) * (1 - L_ * .5), .055), (math.cos(a) * (1 - L_), -.42, math.sin(a) * (1 - L_), .004)], 8, 6, .2)
g = A.jadi("JRG_Gigi", clay("JRG_Gigi", (222, 202, 160), .6), C); g.parent = mu
drv(g, "scale", root, ".0001+.150*mukbang", 0); drv(g, "scale", root, ".0001+.10*mukbang", 1); drv(g, "scale", root, ".0001+.195*mukbang", 2); drv(g, "location", root, "-.135*mukbang", 2); drv(g, "location", root, "-.045*mukbang", 1)
# ---- rambut: akar gantung dari ubun-ubun, poni terbelah
HB = ["head", "neck", "chest", "spine2"]
for lap, (m, n, w) in enumerate(((GL, 40, .022), (AK, 26, .016), (PC, 14, .010))):
    A = Akar(); ujung = []
    for i in range(n):
        a = R(-36) + R(252) * (i + random.random() * .8) / n; c, s = math.cos(a), math.sin(a); L_ = random.uniform(.9, 1.75) if s > -.35 else random.uniform(.55, 1.15); f = 1 + .06 * lap
        pts = [(c * .04, s * .04 + .02, 3.09 + .03 * random.random(), w * .8), (c * .17 * f, s * .16 * f, 3.05, w * 1.1), (c * .262 * f, s * .250 * f, 2.86, w * 1.15), (c * .285 * f, s * .28 * f, 2.55, w)]
        z = 2.55; rr = .30
        while z > 2.55 - L_ + .3: z -= .28; rr += .045 if z > 2.1 else -.012; pts.append((c * rr * 1.05 + random.uniform(-.03, .03), s * rr * .92 + random.uniform(-.03, .03), z, w * .85))
        pts.append((pts[-1][0], pts[-1][1], z - .22, .002)); A.add(pts, 30, 6, .4); ujung.append(V(pts[-1][:3]))
    pasang(A, f"JRG_Rambut{lap}", m, HB, 5)
A = Akar()                                               # mahkota ranting
for i in range(11):
    a = i * math.tau / 11 + .2; c, s = math.cos(a), math.sin(a); h = random.uniform(.16, .34); A.add([(c * .10, s * .10, 3.04, .022), (c * .17, s * .16, 3.13, .017), (c * (.22 + .1 * random.random()), s * .22, 3.10 + h, .011), (c * .26 + .05 * random.random(), s * .26, 3.16 + h * 1.25, .002)], 14, 6, .4)
pasang(A, "JRG_Mahkota", AK, ["head"], 1)
def tempel_daun(n, pts, bones):
    o = daun(n, pts, DN, C, rig, (.060, .021)); sb = []
    for p, _ in pts: sb += [V(p)] * 5
    bobot(o, rig, sb, bones)
T = [(V((math.cos(a) * q, math.sin(a) * q, random.uniform(3.02, 3.42))), (math.cos(a), math.sin(a), .8)) for a, q in ((random.uniform(0, 6.28), random.uniform(.12, .27)) for _ in range(170))]
tempel_daun("JRG_DaunKepala", T, ["head"])
T = []
for _ in range(150): s = random.choice((-1, 1)); p = V((s * random.uniform(.16, .44), random.uniform(-.17, .17), 2.27 - .12 * random.random())); T.append((p, (s * .5, p.y * 3, 1)))
tempel_daun("JRG_DaunBahu", T, ["chest", "upperarm.L", "upperarm.R"])
for i, (x, y, z, q) in enumerate(((.27, -.06, 2.245, .085), (.38, .0, 2.215, .07), (-.30, -.03, 2.24, .09), (-.17, -.14, 2.25, .055), (.12, -.235, 1.95, .05), (-.20, -.21, 1.62, .045))):
    e = sph(f"JRG_Lumut{i}", (x, y, z), (q, q * .8, q * .40), LM, C, None, 20); ke_tulang(e, rig, "chest" if z > 1.7 else "spine2")
for i, (x, y, z, q) in enumerate(((.33, -.11, 2.27, .040), (.40, -.07, 2.25, .028), (.27, -.14, 2.26, .024))):   # jamur di bahu
    e = cyl(f"JRG_JamurTangkai{i}", (x, y, z), q * .28, q * 1.6, clay("JRG_JamurPutih", (236, 224, 200), .6), C, seg=12); ke_tulang(e, rig, "chest"); e = sph(f"JRG_Jamur{i}", (x, y, z + q * .8), (q, q, q * .62), clay("JRG_JamurMerah", (206, 64, 48), .45), C, None, 20); ke_tulang(e, rig, "chest")
# ---- kobaran api: jangkar ikut tulang, api selalu tegak ke atas (COPY_LOCATION)
BI = kayu("JRG_IntiBara", (74, 54, 44), (34, 25, 23), .9, 8, .6); nt, bb = BI.node_tree, bsdf(BI); C.objects["JRG_Inti"].data.materials[0] = BI
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = .40, srgb((120, 14, 0)); rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = .64, srgb((255, 120, 0)); nt.links.new(nz.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bb.inputs["Emission Color"]); drv(bb.inputs["Emission Strength"], "default_value", root, "2.4*kobar*(1+.15*sin(frame*.23))")
TI = [(math.cos(R(a)) * .17, math.sin(R(a)) * .16 + .02, 3.02, .50 + .16 * (i % 2), "head", 0) for i, a in enumerate((-8, 28, 62, 96, 130, 164, 190))]           # ubun-ubun, wajah tetap bersih
for k in (-1, 1): S1 = "L" if k > 0 else "R"; TI += [(k * .34, -.02, 2.20, .52, "chest", 22), (k * .22, .12, 2.20, .60, "chest", 0), (k * .50, .04, 1.84, .34, "upperarm." + S1, 0), (k * E_.x, E_.y, E_.z, .38, "forearm." + S1, 0), (k * .66, .0, 1.18, .28, "forearm." + S1, 0), (k * W_.x, W_.y, W_.z - .05, .30, "hand." + S1, 0), (k * .29, -.10, 1.42, .40, "spine2", 0), (k * .33, -.14, .85, .46, "spine1", 0), (k * .24, .26, 1.62, .58, "spine2", 0)]
TI += [(.09, -.27, 1.02, .34, "spine1", 0), (-.13, -.31, .60, .40, "spine1", 0), (0, .30, 1.15, .62, "spine1", 0)] + [(math.cos(a) * .66, math.sin(a) * .60, .06, .42 + .14 * (i % 3), "dasar", 40 if i in (6, 9) else 0) for i, a in enumerate([j * math.tau / 11 for j in range(11)])]
for i, (x, y, z, h, b, w) in enumerate(TI):
    j = empty(f"JURIG_Jangkar{i}", (x, y, z), C); ke_tulang(j, rig, b); e = empty(f"JURIG_Api{i}", (0, 0, 0), C); c = e.constraints.new("COPY_LOCATION"); c.target = j
    api(f"JRG_Kobar{i}", (0, 0, -.03), h, root, C, "kobar*min(1,max(0,bangkit*1.6-.3))", h * .24, w, e, i * 1.9)
# ---- tanah terangkat + akar merayap di kaki (tidak ikut turun)
TN = stone("JRG_Tanah", (104, 74, 54), (58, 40, 32), .97, 1, 9); G = empty("JURIG_Tanah", (0, 0, 0), C, root)
for ax in range(3): drv(G, "scale", root, "max(.001,min(1,bangkit*4))", ax)
for i in range(30): a = i * math.tau / 30; q = random.uniform(.80, 1.12); e = sph(f"JRG_Gundukan{i}", (math.cos(a) * q, math.sin(a) * q, .0), (random.uniform(.10, .2), random.uniform(.10, .18), random.uniform(.05, .13)), TN, C, G, 14)
A = Akar()
for i in range(15):
    a = i * math.tau / 15 + random.uniform(-.15, .15); q = .55; pts = []; t = random.uniform(1.5, 2.3)
    for j in range(7): u = j / 6; b = a + .35 * math.sin(u * 5 + i); r = q + (t - q) * u; pts.append((math.cos(b) * r, math.sin(b) * r, .06 * (1 - u) + .035 * math.sin(u * 9 + i) + .015, .062 * (1 - u) + .006))
    A.add(pts, 26, 7, .4)
A.jadi("JRG_AkarTanah", AK, C, G)
# ---- pose
D = lambda x, y, z: V((x, y, z))
def lengan(s, atas, bawah, tangan=None, jari=None, buka=.0):
    k = 1 if s == "L" else -1; m = lambda v: V((v[0] * k, v[1], v[2]))
    arah(rig, "upperarm." + s, m(atas)); arah(rig, "forearm." + s, m(bawah)); arah(rig, "hand." + s, m(tangan or bawah))
    if jari:
        for i in range(4): x = V(jari) + V((0, 0, (i - 1.5) * buka)); arah(rig, f"jari{i}a.{s}", m(x)); arah(rig, f"jari{i}b.{s}", m(x + V((-.55, -.15, -.15))))
def aksi(n, f):
    netral(rig); f(); simpan_aksi(rig, n)
def tegak(): lengan("L", (.45, .02, -.9), (.18, -.28, -.95)); lengan("R", (.42, .05, -.9), (.10, -.22, -.95)); arah(rig, "head", (0, -.10, 1))
def popolongoan():
    arah(rig, "spine2", (0, -.16, 1)); arah(rig, "chest", (0, -.42, .9)); arah(rig, "neck", (0, -.75, .65)); arah(rig, "head", (.16, -.42, .92)); lengan("L", (.25, -.15, -.95), (.05, -.35, -.93)); lengan("R", (.25, -.10, -.95), (.05, -.30, -.93))
def menerkam():
    arah(rig, "chest", (0, -.30, .95)); arah(rig, "neck", (0, -.45, .9)); arah(rig, "head", (0, -.22, 1))
    for s in "LR": lengan(s, (.80, -.55, .30), (.10, -.72, .70), (.0, -.75, .65), (.05, -.80, .55), .12)
def pegang():
    arah(rig, "spine2", (0, -.15, 1)); arah(rig, "chest", (0, -.40, .92)); arah(rig, "neck", (0, -.6, .8)); arah(rig, "head", (0, -.32, .95))
    for s in "LR": lengan(s, (.55, -.55, -.65), (-.25, -.90, -.25), (-.25, -.95, -.10), (-.55, -.80, .0), .10)
def pergi():
    arah(rig, "chest", (.10, .08, 1)); arah(rig, "head", (-.12, 0, 1), 38); lengan("L", (.45, .02, -.9), (.18, -.2, -.95)); lengan("R", (.70, -.30, -.35), (.45, -.35, .85), (.75, -.35, .45), (.85, -.25, .1), .06)
for n, f in (("JURIG_POSE_Popolongoan", popolongoan), ("JURIG_POSE_Menerkam", menerkam), ("JURIG_POSE_Pegang", pegang), ("JURIG_POSE_Pergi", pergi), ("JURIG_POSE_Tegak", tegak)): aksi(n, f)
# alis dimiringkan lewat driver di ruang kepala
rig.animation_data.action = bpy.data.actions["JURIG_POSE_Tegak"]
for s in (-1, 1):
    a = C.objects[f"JRG_Alis{s}"]; e0 = a.rotation_euler.copy()
    p = empty(f"JURIG_AlisPutar{s}", a.location, C); p.parent, p.parent_type, p.parent_bone = rig, "BONE", "head"; p.matrix_parent_inverse = a.matrix_parent_inverse.copy(); p.location, p.rotation_euler = a.location.copy(), e0
    a.parent, a.parent_type = p, "OBJECT"; a.matrix_parent_inverse.identity(); a.location, a.rotation_euler, a.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1); drv(a, "rotation_euler", root, f"{.42 * s}*-alis", 1)
save("chr_jurig/CHR_JurigBeringin.blend")
