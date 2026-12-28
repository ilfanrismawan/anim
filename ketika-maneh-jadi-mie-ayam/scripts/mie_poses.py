# Dieksekusi oleh build_mie_ayam.py. Pose terakhir = pose default yang tersimpan di file.
store("POSE_Netral")
clear()


def legs_sit():
    for s, k in SIDES:
        aim("thigh." + s, (.12 * k, -1, .06))
        aim("shin." + s, (.04 * k, -1, -.10))
        aim("foot." + s, (.05 * k, -.35, .95))


# duduk berselonjor di kasur: satu tangan bertumpu, satu dilihat sendiri (turunkan MIE_Root ~0.40 m supaya pas di kasur)
legs_sit()
rot("spine", x=-8)
aim("upperarm.R", (-.55, .35, -.75))
aim("forearm.R", (-.10, .10, -1))
aim("hand.R", (-.2, -.6, -.5), (-.3, -.3, .9))
aim("upperarm.L", (.55, -.45, -.70))
aim("forearm.L", (-.20, -.80, .55))
aim("hand.L", (-.15, -.35, .92), (.25, .95, .1))
curl("L", 8, 12, 1)
rot("head", x=10, z=8)
store("POSE_Duduk_LihatTangan")
clear()

# panik: dua tangan di pipi mangkok
rot("chest", x=-3)
for s, k in SIDES:
    aim("upperarm." + s, (.62 * k, -.78, -.12))
    aim("forearm." + s, (-.10 * k, -.10, .98))
    aim("hand." + s, (-.22 * k, .12, .95), (.80 * k, -.60, .15))
    curl(s, 10, 14)
store("POSE_Panik")
clear()

# bingung (default): satu tangan garuk rambut mi, satu tangan terbuka
rot("pelvis", y=-3)
rot("spine", y=4)
aim("upperarm.R", (-.92, -.30, .12))
aim("forearm.R", (-.12, -.15, .98))
aim("hand.R", (.45, .05, .90), (-.90, -.20, .40))
curl("R", 22, 30)
aim("upperarm.L", (.62, -.05, -.78))
aim("forearm.L", (.42, -.86, .18))
aim("hand.L", (.55, -.80, .10), (.10, .15, -1))
curl("L", 10, 14, 1)
rot("head", x=2, y=5, z=-5)
store("POSE_Bingung")
