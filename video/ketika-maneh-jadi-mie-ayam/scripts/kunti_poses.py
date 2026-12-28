# Dieksekusi oleh build_kunti_baddie.py. Pose terakhir = pose default yang tersimpan di file.
store("POSE_Netral")

# melayang ala kunti: kedua tangan terjulur lemas, pergelangan terkulai, kepala miring
clear()
rot("spine", x=4)
for s, k in (("L", 1), ("R", -1)):
    aim("upperarm." + s, (k * .30, -.70, -.65))
    aim("forearm." + s, (k * .12, -.96, -.18))
    aim("hand." + s, (k * .05, -.45, -.89), (0, 0, 1))
    curl(s, 18, 26, 1)
rot("neck", y=-6)
rot("head", x=8, y=-14)
store("POSE_Melayang")

# baddie: tangan kiri di pinggang, tangan kanan di dagu memamerkan kuku
clear()
rot("pelvis", y=-3)
rot("spine", y=4)
rot("chest", y=2)
aim("upperarm.L", (.74, .18, -.65))
aim("forearm.L", (-.80, -.25, -.55))
aim("hand.L", (-.55, -.15, -.82), (.3, .9, 0))
curl("L", 12, 18)
aim("upperarm.R", (-.42, -.12, -.90))
aim("forearm.R", (.30, -.55, .78))
aim("hand.R", (.40, -.30, .86), (-.35, -.93, 0))
curl("R", 14, 22, 1.5)
rot("head", x=4, y=8, z=-8)
store("POSE_Baddie")
