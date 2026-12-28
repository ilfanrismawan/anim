# Dieksekusi oleh build_sundel_baddie.py. Pose terakhir = pose default yang tersimpan di file.
store("POSE_Netral")
clear()
rot("pelvis", y=3)
rot("spine", y=-4)
rot("chest", y=-2)
# kiri: helm dijepit di pinggang
aim("upperarm.L", (.62, .20, -.78))
aim("forearm.L", (.40, -.86, -.30))
aim("hand.L", (-.10, -.80, -.60), (1, -.2, .2))
curl("L", 28, 30)
place_helm((.215, -.135, .80), (0, 8, 28))
# kanan: tangan terangkat memamerkan kuku
aim("upperarm.R", (-.60, .10, -.80))
aim("forearm.R", (.10, -.62, .78))
aim("hand.R", (.35, -.25, .90), (-.35, -.93, 0))
curl("R", 10, 16, 1.5)
rot("head", x=5, y=-3, z=7)
store("POSE_Baddie")
