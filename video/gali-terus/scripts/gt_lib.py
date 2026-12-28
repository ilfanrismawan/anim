"""Pustaka bersama aset gali-terus. Memakai ulang helper batu-nisan (clay, driver) dan rig clay foto-bertiga."""
import sys
from pathlib import Path
sys.path.insert(0, r"D:\Anim\video\jule-nyemil-batu-nisan\scripts")
import lib_nisan
from lib_nisan import *  # noqa
from set_lib import ruang, jendela, kain, lampu_tl, pot  # noqa
from mathutils import Vector as V  # noqa

ROOT = Path(r"D:\Anim\video\gali-terus")
lib_nisan.ROOT, lib_nisan.TEX = ROOT, ROOT / "assets" / "textures"


def aset(nama, P, **kontrol):
    """Collection + root + kontrol {nama: (default, keterangan)}."""
    C = newcol(nama)
    r = empty(f"{P}_Root", (0, 0, 0), C)
    for k, (d, ket) in kontrol.items():
        prop(r, k, d, ket)
    return C, r


def sub(P, C, loc=(0, 0, 0), par=None):
    e = empty(P, loc, C, par)
    bpy.context.view_layer.update()
    return e


def gerak(e, root, path, idx, expr):
    drv(e, path, root, expr, idx)


def label_lengkung(n, r, h, z, sudut, lebar, m, C, par):
    """Label menempel di silinder; sudut = arah tengah label (derajat, -90 = depan)."""
    vs, uv, k = [], [], 16
    for j in (0, 1):
        for i in range(k + 1):
            a = R(sudut + (i / k - .5) * lebar)
            vs.append((r * math.cos(a), r * math.sin(a), z + (j - .5) * h))
            uv.append((i / k, j))
    return mesh(n, vs, [(i, i + 1, i + k + 2, i + k + 1) for i in range(k)], m, C, par, uvs=uv, local=True)
