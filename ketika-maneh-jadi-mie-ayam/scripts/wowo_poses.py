# Dieksekusi oleh build_pak_wowo.py. Pose terakhir = pose default yang tersimpan di file.
def genggam():
    """Pasang centong di genggaman tangan kanan mengikuti orientasi tangan sekarang."""
    upd()
    pb = RIG.pose.bones["hand.R"]
    R0 = (pb.matrix.to_3x3() @ RIG.data.bones["hand.R"].matrix_local.to_3x3().inverted())
    c = pb.matrix @ RIG.data.bones["hand.R"].matrix_local.inverted() @ V((-.318, -.030, .505))
    jempol = (R0 @ V((0, -1, 0))).normalized()              # gagang keluar di sisi jempol
    telapak = (R0 @ V((1, 0, 0))).normalized()
    z, y = jempol, -(telapak - jempol * telapak.dot(jempol)).normalized()
    M = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    M.translation = c
    PROOT.matrix_world = M
    upd()


def kepal(s, a=62, b=78):
    curl(s, a, b)


# tegak: dipakai saat berubah jadi masjid
for s, k in SIDES:
    aim("upperarm." + s, (.16 * k, .02, -1))
    aim("forearm." + s, (.02 * k, -.04, -1))
    aim("hand." + s, (0, 0, -1))
kepal("R")
genggam()
store("POSE_Tegak")


def lengan_masuk():
    """Hitung key jadi_masjid lengan & tangan di ruang pose tegak, supaya tepat menyusut ke dalam bangunan."""
    upd()
    M = {b.name: RIG.pose.bones[b.name].matrix @ b.matrix_local.inverted() for b in RIG.data.bones}
    for o in [o for o in bpy.data.objects if o.name.startswith(("WOWO_Lengan_", "WOWO_Tangan_"))]:
        key = o.data.shape_keys.key_blocks[SPK].data
        nm = [g.name for g in o.vertex_groups]
        for v in o.data.vertices:
            W = sum(g.weight for g in v.groups)
            m = Matrix(((0,) * 4,) * 4)
            for g in v.groups:
                m = m + M[nm[g.group]] * (g.weight / W)
            key[v.index].co = m.inverted() @ kempis(m @ v.co)

    for o in PCOL.objects:                 # centong ikut tersedot ke dalam
        if o is not PROOT:
            for p in o.data.shape_keys.key_blocks[SPK].data:
                p.co = o.matrix_world.inverted() @ V((0, 0, .56))


lengan_masuk()
clear()

# marah: badan condong, dua tangan mengepal ke bawah
rot("spine", x=6)
rot("chest", x=4)
for s, k in SIDES:
    aim("upperarm." + s, (.60 * k, .25, -.75))
    aim("forearm." + s, (.12 * k, -.55, -.82))
    aim("hand." + s, (-.05 * k, -.55, -.80), (.9 * k, .3, -.2))
    kepal(s)
rot("head", x=8)
store("POSE_Marah")
clear()

# galak (default): tangan kiri berkacak pinggang, kanan mengacungkan centong
rot("pelvis", y=-3)
rot("spine", y=3, x=-3)
aim("upperarm.L", (.80, .25, -.60))
aim("forearm.L", (-.55, -.55, -.60))
aim("hand.L", (-.75, -.25, -.45), (.45, -.60, .40))
kepal("L", 40, 50)
aim("upperarm.R", (-.75, -.40, -.50))
aim("forearm.R", (-.10, -.55, .82))
aim("hand.R", (.05, -.35, .93), (-.95, .10, .10))
kepal("R")
rot("head", x=3, z=-6, y=-3)
store("POSE_Galak")
