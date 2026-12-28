"""Material prosedural (tanpa file gambar) untuk semua aset proyek ini.
Pakai di akhir skrip build, sebelum finish():  from polish_lib import polish_all; polish_all()
Jenis material ditebak dari nama (lihat RULES). Material yang Base Color-nya sudah bertekstur gambar,
mata, kaca, layar, dan emisi tidak diubah warnanya."""
import bpy

SKIP = ("Catch", "Eye", "Pupil", "Iris", "Sclera", "Layar", "Glass", "Kaca", "Teh", "Uap", "Tear", "Mouth", "Mulut", "Teeth",
        "Lash", "Spanduk", "BukuPR_Halaman", "Toples", "Plastik", "Puddle", "Genangan", "KuahSeblak", "Semprot", "Mata", "Blush",
        "NavelShade", "Brow", "Hidung", "QA_", "PapanTulis", "Spidol", "Kertas", "Poster", "Bulb", "Lampu", "Jam", "Sachet")
RULES = [
    (("Kayu", "Wood", "PapanKayu", "Bangku"), "wood"),
    (("Genteng", "Roof"), "roof"),
    (("Keramik", "Lantai", "Floor", "Tile"), "tile"),
    (("Dinding", "Wall", "Gable"), "wall"),
    (("Halaman", "Concrete"), "concrete"),
    (("BanStum_Yellow", "BellRed", "HelmDamkar", "HelmShield", "ListMerah", "ListHijau", "PagarBesi"), "painted"),
    (("Metal", "Steel", "Stainless", "Tiang", "Silver", "Hub", "Dandang", "KakiBesi", "Pole", "Bolt"), "metal"),
    (("Shirt", "SchoolRed", "Sock", "Bag", "Tas", "Lanyard", "Bendera", "Net", "Payung", "Collar", "Gorden", "Kain"), "fabric"),
    (("Skin", "Kulit", "Lid"), "skin"),
    (("Daun", "Leaf", "Rumput", "Semak"), "leaf"),
    (("Batang", "Trunk", "Gabus"), "bark"),
    (("Plastik", "Plastic", "Tong"), "plastic"),
    (("Crust", "Crisp", "Kerupuk"), "crust"),
    (("Toge_Stem", "Toge_Root"), "stem"),
    (("Bean", "Hull"), "bean"),
    (("Sapi", "Totol", "Moncong"), "fur"),
    (("Cilok", "TahuInside"), "dough"),
    (("Seblak", "Chili", "BumbuKacang", "Kuah"), "sauce"),
    (("Hair",), "hair"),
]


def _new(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _coord(nt, scale=(1, 1, 1), src="Object"):
    tc = _new(nt, "ShaderNodeTexCoord")
    mp = _new(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[src], mp.inputs[0])
    return mp.outputs[0]


def _noise(nt, vec, scale, detail=6., rough=.55, dist=0.):
    n = _new(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = dist
    nt.links.new(vec, n.inputs["Vector"])
    return n


def _ramp(nt, fac, stops, interp="LINEAR"):
    r = _new(nt, "ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    e = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        el = e[i] if i < 2 else e.new(p)
        el.position = p
        el.color = c if len(c) == 4 else (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def _mix(nt, a, b, fac, blend="MIX"):
    m = _new(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for idx, s in ((6, a), (7, b), (0, fac)):
        if isinstance(s, (tuple, list, float, int)):
            m.inputs[idx].default_value = s if idx else s
        else:
            nt.links.new(s, m.inputs[idx])
    return m.outputs[2]


def _math(nt, op, a, b=None, clamp=False):
    m = _new(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, s in enumerate((a, b)):
        if s is None:
            continue
        if isinstance(s, (float, int)):
            m.inputs[i].default_value = s
        else:
            nt.links.new(s, m.inputs[i])
    return m.outputs[0]


def _maprange(nt, v, a, b, c, d):
    m = _new(nt, "ShaderNodeMapRange")
    nt.links.new(v, m.inputs[0])
    m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = a, b, c, d
    return m.outputs[0]


def sc(c, k):
    return (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), 1)


def mixc(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3)) + (1,)


def _ao(nt, dist=.25):
    ao = _new(nt, "ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = dist
    ao.samples = 8
    return ao.outputs["AO"]


def _bump(nt, b, height, strength, dist=.004):
    """Tambahkan bump baru di atas normal yang sudah ada."""
    old = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].links else None
    bp = _new(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(height, bp.inputs["Height"])
    if old:
        nt.links.new(old, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def kind_of(name):
    if any(s in name for s in SKIP):
        return None
    for keys, k in RULES:
        if any(s in name for s in keys):
            return k
    return "generic"


def enrich(m, kind, size=1.):
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        return
    I = b.inputs
    if I["Base Color"].links or I["Emission Strength"].default_value > .05 or I["Transmission Weight"].default_value > .3 or I["Alpha"].default_value < .99:
        return
    c = tuple(I["Base Color"].default_value)
    r0 = I["Roughness"].default_value
    L = nt.links.new
    S = 1 / size
    vec = _coord(nt)
    big = _noise(nt, vec, 1.6 * S, 4, .5)
    col = _ramp(nt, big.outputs[0], [(.3, sc(c, .90)), (.7, sc(c, 1.08))])
    rough = _maprange(nt, _noise(nt, vec, 9 * S, 3).outputs[0], .3, .7, max(0, r0 - .08), min(1, r0 + .08))
    height = None
    hs = .15
    if kind == "wood":
        w = _new(nt, "ShaderNodeTexWave", wave_type="RINGS", rings_direction="X")
        w.inputs["Scale"].default_value = 10 * S
        w.inputs["Distortion"].default_value = 4
        w.inputs["Detail"].default_value = 3
        w.inputs["Detail Scale"].default_value = 1.5
        L(_coord(nt, (.15, 1, 1)), w.inputs["Vector"])
        g = _ramp(nt, w.outputs["Fac"], [(0, sc(c, .80)), (.5, sc(c, 1.0)), (1, sc(c, 1.10))])
        col = _mix(nt, col, g, .6)
        height, hs = w.outputs["Fac"], .12
    elif kind == "roof":
        br = _new(nt, "ShaderNodeTexBrick", offset=.5, offset_frequency=2)
        br.inputs["Scale"].default_value = 3.2 * S
        br.inputs["Mortar Size"].default_value = .025
        br.inputs["Mortar Smooth"].default_value = .4
        br.inputs["Row Height"].default_value = .55
        br.inputs["Brick Width"].default_value = .7
        br.inputs["Color1"].default_value = sc(c, 1.05)
        br.inputs["Color2"].default_value = sc(c, .82)
        br.inputs["Mortar"].default_value = sc(c, .40)
        L(_coord(nt, (1, 1, 1)), br.inputs["Vector"])
        col = _mix(nt, br.outputs["Color"], col, .35, "MULTIPLY")
        moss = _ramp(nt, _noise(nt, vec, 3 * S, 8, .6).outputs[0], [(.55, (1, 1, 1, 1)), (.75, (.55, .55, .45, 1))])
        col = _mix(nt, col, moss, 1., "MULTIPLY")
        height, hs = _math(nt, "SUBTRACT", 1., br.outputs["Fac"]), .6
    elif kind == "tile":
        br = _new(nt, "ShaderNodeTexBrick", offset=0., offset_frequency=1)
        br.inputs["Scale"].default_value = 2. * S
        br.inputs["Mortar Size"].default_value = .012
        br.inputs["Row Height"].default_value = .5
        br.inputs["Brick Width"].default_value = .5
        br.inputs["Color1"].default_value = sc(c, 1.02)
        br.inputs["Color2"].default_value = sc(c, .94)
        br.inputs["Mortar"].default_value = sc(c, .70)
        L(_coord(nt), br.inputs["Vector"])
        col = _mix(nt, br.outputs["Color"], col, .25, "MULTIPLY")
        height, hs = _math(nt, "SUBTRACT", 1., br.outputs["Fac"]), .4
        rough = _maprange(nt, br.outputs["Fac"], 0, 1, .18, .6)
    elif kind in ("wall", "concrete"):
        sep = _new(nt, "ShaderNodeSeparateXYZ")
        tc = _new(nt, "ShaderNodeTexCoord")
        L(tc.outputs["Object"], sep.inputs[0])
        streak = _noise(nt, _coord(nt, (14 * S, 14 * S, .8 * S)), 1, 6, .6)
        dirt = _ramp(nt, streak.outputs[0], [(.55, (1, 1, 1, 1)), (.8, sc(c, .86))])
        low = _maprange(nt, sep.outputs[2], 0, .9 * size, 1, 0)
        col = _mix(nt, col, dirt, .35, "MULTIPLY")
        col = _mix(nt, col, sc(c, .62), _math(nt, "MULTIPLY", low, .7))
        fine = _noise(nt, vec, 60 * S, 8, .7)
        height, hs = fine.outputs[0], .10 if kind == "wall" else .25
        if kind == "concrete":
            vo = _new(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
            vo.inputs["Scale"].default_value = 2.5 * S
            L(_coord(nt), vo.inputs["Vector"])
            crack = _ramp(nt, vo.outputs["Distance"], [(0, sc(c, .88)), (.008, (1, 1, 1, 1))])
            col = _mix(nt, col, crack, 1., "MULTIPLY")
            patch = _ramp(nt, _noise(nt, vec, .6 * S, 3).outputs[0], [(.4, sc(c, .85)), (.65, sc(c, 1.1))])
            col = _mix(nt, col, patch, .6)
    elif kind == "painted":
        chip = _noise(nt, vec, 7 * S, 12, .7)
        mask = _ramp(nt, chip.outputs[0], [(.66, (0, 0, 0, 1)), (.68, (1, 1, 1, 1))], "LINEAR")
        mval = _new(nt, "ShaderNodeRGBToBW")
        L(mask, mval.inputs[0])
        metal = (.20, .20, .22, 1)
        col = _mix(nt, col, metal, mval.outputs[0])
        L(mval.outputs[0], I["Metallic"])
        rough = _mix(nt, (r0, r0, r0, 1), (.35, .35, .35, 1), mval.outputs[0])
        height, hs = _math(nt, "SUBTRACT", 1., mval.outputs[0]), .25
        scuff = _ramp(nt, _noise(nt, vec, 5 * S, 6).outputs[0], [(.62, (1, 1, 1, 1)), (.85, sc(c, .8))])
        col = _mix(nt, col, scuff, .45, "MULTIPLY")
    elif kind == "metal":
        br = _noise(nt, _coord(nt, (1, 1, 60)), 6 * S, 6, .6)
        col = _mix(nt, col, _ramp(nt, br.outputs[0], [(.3, sc(c, .85)), (.7, sc(c, 1.1))]), .6)
        vo = _new(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        vo.inputs["Scale"].default_value = 14 * S
        L(vec, vo.inputs["Vector"])
        scr = _ramp(nt, vo.outputs["Distance"], [(0, (.9, .9, .9, 1)), (.015, (0, 0, 0, 1))])
        sb = _new(nt, "ShaderNodeRGBToBW")
        L(scr, sb.inputs[0])
        rough = _maprange(nt, br.outputs[0], .3, .7, max(.05, r0 - .1), r0 + .12)
        rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", sb.outputs[0], .25))
        height, hs = sb.outputs[0], .08
    elif kind == "fabric":
        wx = _new(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        wz = _new(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z")
        for w in (wx, wz):
            w.inputs["Scale"].default_value = 260 * S
            L(vec, w.inputs["Vector"])
        weave = _math(nt, "MULTIPLY", wx.outputs["Fac"], wz.outputs["Fac"])
        col = _mix(nt, col, sc(c, .86), _math(nt, "MULTIPLY", weave, .5))
        height, hs = weave, .18
        if "Sheen Weight" in I:
            I["Sheen Weight"].default_value = .6
            I["Sheen Tint"].default_value = sc(c, 1.3)
        rough = _maprange(nt, weave, 0, 1, min(1, r0 + .05), max(0, r0 - .05))
    elif kind == "skin":
        mot = _noise(nt, vec, 40 * S, 6, .6)
        col = _mix(nt, col, _ramp(nt, mot.outputs[0], [(.35, mixc(c, (c[0] * 1.05, c[1] * .85, c[2] * .85), .8)), (.65, sc(c, 1.04))]), .45)
        height, hs = _noise(nt, vec, 220 * S, 4).outputs[0], .05
    elif kind == "crust":
        vo = _new(nt, "ShaderNodeTexVoronoi", feature="F1")
        vo.inputs["Scale"].default_value = 70 * S
        L(vec, vo.inputs["Vector"])
        pores = _ramp(nt, vo.outputs["Distance"], [(0, sc(c, .55)), (.35, sc(c, 1.0))])
        spot = _ramp(nt, _noise(nt, vec, 10 * S, 8, .65).outputs[0], [(.35, sc(c, 1.15)), (.5, c), (.72, sc(c, .55))])
        col = _mix(nt, spot, pores, .7, "MULTIPLY")
        height, hs = _math(nt, "ADD", vo.outputs["Distance"], _math(nt, "MULTIPLY", _noise(nt, vec, 25 * S, 8).outputs[0], .6)), .9
        rough = _maprange(nt, _noise(nt, vec, 5 * S, 4).outputs[0], .35, .65, .25, .75)
        I["Coat Weight"].default_value = .25
    elif kind == "stem":
        fib = _noise(nt, _coord(nt, (30, 30, 1.5)), 4 * S, 6, .5)
        col = _mix(nt, col, _ramp(nt, fib.outputs[0], [(.3, mixc(c, (.78, .76, .5), .45)), (.7, sc(c, 1.05))]), .9)
        height, hs = fib.outputs[0], .45
        I["Subsurface Weight"].default_value = .55
    elif kind == "bean":
        vein = _noise(nt, vec, 18 * S, 10, .7, 2)
        col = _mix(nt, col, _ramp(nt, vein.outputs[0], [(.4, sc(c, 1.05)), (.62, sc(c, .78))]), .7)
        height, hs = vein.outputs[0], .2
    elif kind == "fur":
        fu = _noise(nt, _coord(nt, (1, 1, 2.5)), 90 * S, 8, .75)
        col = _mix(nt, col, _ramp(nt, fu.outputs[0], [(.3, sc(c, .9)), (.7, sc(c, 1.04))]), .7)
        height, hs = fu.outputs[0], .35
    elif kind == "dough":
        vo = _new(nt, "ShaderNodeTexVoronoi", feature="F1")
        vo.inputs["Scale"].default_value = 40 * S
        L(vec, vo.inputs["Vector"])
        height, hs = vo.outputs["Distance"], .25
        col = _mix(nt, col, _ramp(nt, vo.outputs["Distance"], [(0, sc(c, .9)), (.4, c)]), .6, "MULTIPLY")
    elif kind == "sauce":
        bl = _noise(nt, vec, 30 * S, 8, .6, 1)
        col = _mix(nt, col, _ramp(nt, bl.outputs[0], [(.4, sc(c, .75)), (.6, sc(c, 1.15))]), .7)
        height, hs = bl.outputs[0], .3
        rough = _maprange(nt, bl.outputs[0], .4, .6, .05, .3)
    elif kind == "hair":
        st = _noise(nt, _coord(nt, (40, 40, 2)), 5 * S, 6)
        col = _mix(nt, col, _ramp(nt, st.outputs[0], [(.3, sc(c, .8)), (.7, sc(c, 1.5))]), .7)
        height, hs = st.outputs[0], .3
    elif kind == "leaf":
        vo = _new(nt, "ShaderNodeTexVoronoi", feature="F1")
        vo.inputs["Scale"].default_value = 18 * S
        L(vec, vo.inputs["Vector"])
        col = _mix(nt, col, _ramp(nt, vo.outputs["Color"], [(.2, sc(c, .7)), (.5, c), (.85, mixc(c, (.75, .8, .3), .35))]), .8)
        height, hs = vo.outputs["Distance"], .5
        I["Subsurface Weight"].default_value = .2
    elif kind == "bark":
        w = _new(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        w.inputs["Scale"].default_value = 10 * S
        w.inputs["Distortion"].default_value = 6
        w.inputs["Detail"].default_value = 6
        L(_coord(nt, (1, 1, .15)), w.inputs["Vector"])
        col = _mix(nt, col, _ramp(nt, w.outputs["Fac"], [(0, sc(c, .6)), (1, sc(c, 1.1))]), .7)
        height, hs = w.outputs["Fac"], .6
    elif kind == "plastic":
        height, hs = _noise(nt, vec, 120 * S, 3).outputs[0], .03
        rough = _maprange(nt, _noise(nt, vec, 6 * S, 3).outputs[0], .3, .7, .25, .45)
        scuff = _ramp(nt, _noise(nt, vec, 9 * S, 8, .7).outputs[0], [(.6, (1, 1, 1, 1)), (.8, sc(c, .8))])
        col = _mix(nt, col, scuff, .6, "MULTIPLY")
    else:
        height, hs = _noise(nt, vec, 80 * S, 6).outputs[0], .06
    # kotoran di sela/cekungan (AO) hanya untuk material besar/kasar
    if kind in ("wood", "roof", "tile", "wall", "concrete", "painted", "metal", "crust", "fabric", "generic", "fur", "plastic", "bark"):
        ao = _ramp(nt, _ao(nt, .3 * size), [(0, sc(c, .45)), (.85, (1, 1, 1, 1))])
        col = _mix(nt, col, ao, .55 if kind in ("wall", "concrete", "roof", "tile") else .35, "MULTIPLY")
    L(col, I["Base Color"])
    if isinstance(rough, bpy.types.NodeSocket):
        if rough.type == "RGBA":
            bw = _new(nt, "ShaderNodeRGBToBW")
            L(rough, bw.inputs[0])
            rough = bw.outputs[0]
        L(rough, I["Roughness"])
    if height is not None:
        _bump(nt, b, height, hs)


SIZES = {"wall": 2., "concrete": 3., "roof": 1., "tile": 1., "wood": .6}


def polish_all(extra=None):
    done = 0
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("polished"):
            continue
        k = (extra or {}).get(m.name) or kind_of(m.name)
        if not k:
            continue
        enrich(m, k, SIZES.get(k, .25))
        m["polished"] = k
        done += 1
    print("POLISH", done, "material")
