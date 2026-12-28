"""Dokter + petugas kelurahan (clay, rig & ekspresi sama dengan Jule) -> assets/chr_pendukung/CHR_Pendukung_Nisan.blend
Root: DOKTER_Root, PETUGAS_Root. Pose: nisan_api.pose("DOKTER", "tolak")."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa
sys.path.insert(2, r"D:\Anim\video\foto-bertiga\scripts")
import build_characters as BC  # noqa: E402
import fb_clay as FC  # noqa: E402

start()
SP = {
    "DOKTER": dict(col="CHR_dokter", skin=(.76, .53, .39), shirt=(.90, .92, .93), pants=(.20, .30, .38), hair=(.10, .09, .09),
                   shoe=(.10, .09, .09), hair_style="neat", detail="collar", scale=1.10, long_sleeves=True),
    "PETUGAS": dict(col="CHR_petugas", skin=(.72, .49, .35), shirt=(.62, .50, .30), pants=(.40, .31, .18), hair=(.05, .045, .045),
                    shoe=(.06, .05, .05), hair_style="peci", detail="collar", scale=1.06, long_sleeves=True, belly=1.14),
}
for P, sp in SP.items():
    BC.build_character(P, sp)
O = bpy.data.objects
HIT = clay("PN_Hitam", (24, 24, 28), .35)
PERAK = clay("PN_Perak", (205, 210, 218), .22, metal=.9)


def put(o, P, par, loc=None):
    o.parent = O[f"{P}_{par}"]
    o.matrix_parent_inverse.identity()
    if loc:
        o.location = loc
    o["chr"] = P
    return o


def kacamata(P, C):
    for sx in (-1, 1):
        put(tor(f"{P}_Kaca{sx}", (0, 0, 0), .042, .0055, HIT, C, (R(90), 0, 0)), P, "Head", (.068 * sx, -.212, .232))
    put(curve(f"{P}_KacaTengah", [(-.027, -.213, .236), (0, -.220, .242), (.027, -.213, .236)], .005, HIT, C), P, "Head")
    for sx in (-1, 1):
        put(curve(f"{P}_KacaGagang{sx}", [(.109 * sx, -.208, .238), (.19 * sx, -.13, .240), (.212 * sx, 0, .235)], .005, HIT, C), P, "Head")


# dokter: jas panjang, stetoskop, lampu kepala, saku
C = bpy.data.collections["CHR_dokter"]
JAS = bpy.data.materials["Clay_Shirt_DOKTER"]
put(FC.lathe("DOKTER_Jas", [(.185, .16), (.200, .05), (.215, -.10), (.235, -.27), (.240, -.30)], JAS, O["DOKTER_Pelvis"], C, 48, .80, .014, 2), "DOKTER", "Pelvis")
put(box("DOKTER_Lipatan", (0, 0, 0), (.010, .010, .42), clay("PN_Lipat", (176, 184, 192), .8), C, None, .003), "DOKTER", "Pelvis", (0, -.186, -.08)).rotation_euler.x = R(-6)
for sx in (-1, 1):
    put(box(f"DOKTER_Saku{sx}", (0, 0, 0), (.095, .016, .085), clay("PN_Saku", (214, 220, 226), .75), C, None, .008), "DOKTER", "Pelvis", (.115 * sx, -.156, -.10)).rotation_euler = (R(-6), 0, R(26 * sx))
put(curve("DOKTER_Stetoskop", [(-.085, .02, .40), (-.105, -.11, .36), (-.075, -.155, .26), (0, -.170, .17), (.075, -.155, .26), (.105, -.11, .36), (.085, .02, .40)], .010, HIT, C), "DOKTER", "Spine")
put(curve("DOKTER_StetoskopEkor", [(0, -.168, .18), (.012, -.176, .12), (.02, -.172, .07)], .009, HIT, C), "DOKTER", "Spine")
put(cyl("DOKTER_StetoskopKepala", (0, 0, 0), .030, .018, PERAK, C, (R(90), 0, 0)), "DOKTER", "Spine", (.02, -.172, .05))
put(tor("DOKTER_IkatKepala", (0, 0, 0), .205, .013, HIT, C), "DOKTER", "Head", (0, .0, .315)).scale = (.98, .92, 1)
put(cyl("DOKTER_Reflektor", (0, 0, 0), .050, .014, PERAK, C, (R(78), 0, 0)), "DOKTER", "Head", (0, -.205, .335))
put(cyl("DOKTER_ReflektorLubang", (0, 0, 0), .012, .018, HIT, C, (R(78), 0, 0)), "DOKTER", "Head", (0, -.207, .335))
kacamata("DOKTER", C)

# petugas: papan nama, pulpen, kumis
C = bpy.data.collections["CHR_petugas"]
put(box("PETUGAS_PapanNama", (0, 0, 0), (.085, .008, .026), HIT, C, None, .003), "PETUGAS", "Spine", (.088, -.150, .255)).rotation_euler.z = R(24)
put(box("PETUGAS_Lencana", (0, 0, 0), (.038, .008, .038), clay("PN_Emas", (236, 186, 70), .25, metal=.9), C, None, .01), "PETUGAS", "Spine", (-.088, -.150, .255)).rotation_euler.z = R(-24)
for sx in (-1, 1):
    m = put(sph(f"PETUGAS_Kumis{sx}", (0, 0, 0), (.034, .012, .012), HIT, C, None, 20), "PETUGAS", "Head", (.026 * sx, -.197, .158))
    m.rotation_euler.y = R(14 * sx)
O["PETUGAS_Root"].location.x = 1.0
for P in SP:
    BC.set_expression(P, "neutral")
save("chr_pendukung/CHR_Pendukung_Nisan.blend")
