"""Pustaka bersama Pasukan Gajah: pahat SDF -> mesh, skinning numpy, material, noise."""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
import openvdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache"); os.makedirs(CACHE, exist_ok=True)
V = lambda *a: np.array(a, np.float32)
def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- SDF
class SDF:
    """volume pada kisi; bentuk digabung halus (smooth min)"""
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo, np.float32), h
        n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
        ax = [lo[i] + h * np.arange(n[i], dtype=np.float32) for i in range(3)]
        s.X, s.Y, s.Z = np.meshgrid(*ax, indexing='ij'); s.d = np.full(s.X.shape, 9.0, np.float32)
    def cone(s, a, b, ra, rb, sq=1.0):
        """kapsul meruncing; sq<1 memipihkan sumbu Y"""
        a, b = V(*a), V(*b); ab = b - a; L2 = float(ab @ ab) + 1e-9
        px, py, pz = s.X - a[0], (s.Y - a[1]), s.Z - a[2]
        t = np.clip((px * ab[0] + py * ab[1] + pz * ab[2]) / L2, 0, 1)
        return np.sqrt((px - t * ab[0]) ** 2 + ((py - t * ab[1]) / sq) ** 2 + (pz - t * ab[2]) ** 2) - (ra + (rb - ra) * t)
    def ell(s, c, r):
        r = np.array(r, np.float32)
        k = np.sqrt(((s.X - c[0]) / r[0]) ** 2 + ((s.Y - c[1]) / r[1]) ** 2 + ((s.Z - c[2]) / r[2]) ** 2)
        return (k - 1) * float(r.min())
    @staticmethod
    def smin(a, b, k):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
    def add(s, d, k=0.1): s.d = s.smin(s.d, d, k)
    def sub(s, d, k=0.05): s.d = -s.smin(-s.d, d, k)
    def mesh(s):
        g = openvdb.FloatGrid(1.0); g.copyFromArray(np.clip(s.d, -4 * s.h, 4 * s.h).astype(np.float32))
        p, q = g.convertToQuads(isovalue=0.0)
        return p.astype(np.float32) * s.h + s.lo, q[:, ::-1].astype(np.int32)

def edges_of(q):
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]); e.sort(1); return np.unique(e, axis=0)
def smooth_vals(vals, e, n, it, lam=0.5):
    deg = np.zeros(n, np.float32); np.add.at(deg, e[:, 0], 1); np.add.at(deg, e[:, 1], 1); deg = np.maximum(deg, 1)
    if vals.ndim > 1: deg = deg[:, None]
    for _ in range(it):
        s = np.zeros_like(vals)
        for c in range(vals.shape[1] if vals.ndim > 1 else 1):
            col = vals[:, c] if vals.ndim > 1 else vals
            r = np.bincount(e[:, 0], col[e[:, 1]], n) + np.bincount(e[:, 1], col[e[:, 0]], n)
            if vals.ndim > 1: s[:, c] = r
            else: s[:] = r
        vals = vals + lam * (s / deg - vals)
    return vals
def normals(p, q):
    n = np.cross(p[q[:, 2]] - p[q[:, 0]], p[q[:, 3]] - p[q[:, 1]]); out = np.zeros_like(p)
    for c in range(3):
        out[:, c] = sum(np.bincount(q[:, k], n[:, c], len(p)) for k in range(4))
    return out / (np.linalg.norm(out, axis=1, keepdims=True) + 1e-9)

# ---------------------------------------------------------------- noise nilai 3D (vektor numpy)
_rng = np.random.default_rng(7); _T = _rng.random((64, 64, 64)).astype(np.float32)
def vnoise(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * _T[(i[..., 0] + dx) & 63, (i[..., 1] + dy) & 63, (i[..., 2] + dz) & 63]
    return r
def fbm(p, o=5, g=0.5, l=2.03):
    a, r, t = 1.0, 0, 0
    for k in range(o): r = r + a * vnoise(p + 17.3 * k); t += a; a *= g; p = p * l
    return r / t
def ridged(p, o=6, g=0.55, l=2.07):
    a, r, t, w = 1.0, 0, 0, 1.0
    for k in range(o):
        n = 1 - np.abs(2 * vnoise(p + 9.1 * k) - 1); n = n * n * w; r = r + a * n; w = np.clip(n * 1.6, 0, 1); t += a; a *= g; p = p * l
    return r / t

# ---------------------------------------------------------------- mesh & node
def mk(name, p, q, mat=None, col=None, smooth=True):
    me = bpy.data.meshes.new(name); p = np.asarray(p, np.float32); q = np.asarray(q, np.int32); k = q.shape[1]
    me.vertices.add(len(p)); me.vertices.foreach_set("co", p.ravel())
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth)); me.update()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); return o
def attr(o, name, v):
    a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(v, np.float32))
def inst(name, me, loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0, col=None):
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if np.isscalar(sc) else sc; return o

class NT:
    def __init__(s, tree): s.t = tree
    def n(s, typ, inp=None, **kw):
        x = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0.0, c=0.0, clamp=False):
        return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0):
        return s.n('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s, f, a, b):
        x = s.n('ShaderNodeMix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)): s.put(x.inputs[i], v)
        return x.outputs[2]
    def noise(s, vec, scale, detail=6.0, rough=0.6, dist=0.0):
        return s.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': float(scale), 'Detail': float(detail), 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def attr(s, name): return s.n('ShaderNodeAttribute', attribute_name=name).outputs['Fac']
    def val(s, name, v=0.0):
        x = s.n('ShaderNodeValue'); x.name = name; x.outputs[0].default_value = v; return x.outputs[0]
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def scale(s, vec, k): return s.n('ShaderNodeMapping', {'Vector': vec, 'Scale': k}).outputs[0]
def nt(owner):
    if owner.node_tree is None: owner.use_nodes = True
    owner.node_tree.nodes.clear(); return NT(owner.node_tree)

HAZE = {'color': (0.42, 0.27, 0.17, 1), 'near': 40.0, 'far': 900.0, 'max': 0.92}
_haze = []
def finish(N, shader):
    """kabut debu berdasarkan jarak kamera; nilainya diatur per shot lewat set_haze"""
    d = N.n('ShaderNodeCameraData').outputs['View Distance']
    mr = N.n('ShaderNodeMapRange', {'Value': d, 'From Min': HAZE['near'], 'From Max': HAZE['far'], 'To Max': HAZE['max']}, interpolation_type='SMOOTHSTEP')
    em = N.n('ShaderNodeEmission', {'Color': HAZE['color'], 'Strength': 1.0}); _haze.append((mr, em))
    N.n('ShaderNodeOutputMaterial', {'Surface': N.n('ShaderNodeMixShader', {0: mr.outputs[0], 1: shader, 2: em.outputs[0]}).outputs[0]})
def set_haze(color, near, far, mx=0.92):
    for mr, em in _haze:
        mr.inputs['From Min'].default_value = near; mr.inputs['From Max'].default_value = far; mr.inputs['To Max'].default_value = mx
        em.inputs['Color'].default_value = (*color, 1)
def simple_mat(name, c1, c2, scale=3.0, rough=0.85, bump=0.4, bd=0.02, detail=8, stretch=(1, 1, 1), metal=0.0, coord='obj'):
    m = bpy.data.materials.new(name); N = nt(m); v = N.obj() if coord == 'obj' else N.pos()
    if stretch != (1, 1, 1): v = N.scale(v, stretch)
    a = N.noise(v, scale, detail, 0.62); b = N.noise(v, scale * 7, 6, 0.7)
    col = N.mix(N.rng(a, 0.3, 0.7), (*c1, 1), (*c2, 1)); col = N.mix(N.rng(b, 0.4, 0.8, 0, 0.5), col, (*[x * 0.45 for x in c1], 1))
    h = N.m('ADD', a, N.m('MULTIPLY', b, 0.4))
    finish(N, N.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Metallic': metal, 'Normal': N.n('ShaderNodeBump', {'Height': h, 'Strength': bump, 'Distance': bd}).outputs[0]}).outputs[0])
    return m

def rotY(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32)
def aim(d0, d1):
    """matriks rotasi terpendek d0 -> d1"""
    return np.array(Vector(d0).rotation_difference(Vector(d1)).to_matrix(), np.float32)
