# Dieksekusi oleh build_pns_streamer.py. Pose terakhir = pose default yang tersimpan di file.
def duduk():
    for s, k in SIDES:
        aim("thigh." + s, (.26 * k, -1, -.02))
        aim("shin." + s, (.02 * k, -.06, -1))
        aim("foot." + s, (.10 * k, -.92, -.38))


def arah_tangan(s):
    """Rotasi tangan dari posisi istirahat ke pose sekarang."""
    upd()
    return RIG.pose.bones["hand." + s].matrix.to_3x3() @ RIG.data.bones["hand." + s].matrix_local.to_3x3().inverted()


# berdiri lesu: pegawai biasa sebelum live
rot("spine", x=5)
rot("head", x=8)
for s, k in SIDES:
    aim("upperarm." + s, (.22 * k, .02, -1))
    aim("forearm." + s, (.06 * k, -.16, -1))
    aim("hand." + s, (0, -.10, -1))
    curl(s, 14, 18)
store("POSE_Berdiri_Lesu")
clear()

# duduk mengetik, membungkuk lesu
duduk()
rot("spine", x=9)
rot("head", x=10, z=4)
for s, k in SIDES:
    aim("upperarm." + s, (.30 * k, -.62, -.72))
    aim("forearm." + s, (-.28 * k, -.95, -.10))
    aim("hand." + s, (-.05 * k, -.98, -.18), (.15 * k, .10, 1))
    curl(s, 24, 26)
store("POSE_Duduk_Kerja")
clear()

# menyapa penonton: tangan kiri melambai
duduk()
rot("chest", y=4)
aim("upperarm.L", (.80, -.35, -.10))
aim("forearm.L", (.22, -.25, .95))
aim("hand.L", (.18, -.10, .98), (0, 1, .1))
curl("L", 4, 6, 1)
aim("upperarm.R", (-.42, -.45, -.78))
aim("forearm.R", (.34, -.92, .02))
aim("hand.R", (.20, -.95, -.10), (-.10, .10, 1))
curl("R", 20, 24)
rot("head", z=-4, y=6)
store("POSE_Duduk_Sapa")
clear()

# streaming (default): finger heart di samping pipi, tangan kiri menempel di pipi
duduk()
rot("spine", y=-3)
rot("chest", y=-3)
aim("upperarm.R", (-.72, -.52, -.40))
aim("forearm.R", (.02, -.42, .92))
aim("hand.R", (.10, -.12, .98), (-.55, .80, .05))
curl("R", 74, 88)
for x, a in (("a", -50), ("b", -38)):       # telunjuk dibuka lagi sedikit, jempol menyilang
    spin(f"f1{x}.R", Matrix.Rotation(math.radians(a), 3, arah_tangan("R") @ V((0, -1, 0))))
aim("tha.R", arah_tangan("R") @ V((.45, -.25, -.85)))
aim("thb.R", arah_tangan("R") @ V((.40, .30, -.85)))
upd()
FHE.matrix_world = Matrix.Translation(RIG.pose.bones["f1b.R"].tail + V((.004, -.012, .050)))
aim("upperarm.L", (.62, -.62, -.50))
aim("forearm.L", (-.60, -.16, .78))
aim("hand.L", (-.30, .10, .95), (.85, -.48, .20))
curl("L", 10, 14)
rot("head", z=5, y=-7, x=-2)
store("POSE_Streaming")
