# ======================================================================= S01 frame 1: sandal sejengkal di atas kepala
def S01():
    t0, t1 = adegan_injak("S01")
    deyan_angkat_kaki(.37, t0)
    deyan_angkat_kaki(.31, L(1, 1))
    deyan_angkat_kaki(.255, L(2, .35))
    deyan_angkat_kaki(.275, L(2, .5))
    deyan_angkat_kaki(.235, t1)
    p = V((KEPALA[0], KEPALA[1], .20))
    light("Key", "AREA", p + V((1.4, 1.5, 1.2)), p + V((0, 0, .1)), 60, (1, .92, .8), .8)
    light("Isi", "AREA", p + V((-1.5, 1.2, .5)), p + V((0, -.3, .7)), 25, (.7, .8, 1), 1)
    cam([(t0, p + V((.72, 1.75, .02)), p + V((0, 0, .02)), (.40, .52), 35), (L(2, .2), p + V((.62, 1.45, -.02)), p + V((0, 0, .02)), (.40, .52), 35),
         (t1, p + V((.50, 1.15, -.04)), p + V((0, 0, .02)), (.42, .53), 35)], p, 5)
    simpan("S01")


