# daftar view per file aset; dijalankan oleh render_qa.py
if FN == "PROP_Nisan":
    shot("01_nisan_utuh", (0, 0, .36), 1.7, 18)
    shot("02_nisan_gigit3", (0, 0, .36), 1.7, -18, gigit=3)
    shot("03_serpihan", (1.2, 0, .03), .85, 10, .45)
    shot("04_keripik", (2, -.05, .19), 1.1, 12, .2)
    shot("05_gigi", (2.69, 0, .05), .42, 0, .3)
    shot("06_ktp_manusia", (3.4, 0, .2), 1.5, 0, 0)
    shot("07_ktp_nasi", (3.4, 0, .2), 1.5, 14, .05, nasi=1)
    shot("08_nasi_kuning", (4.2, 0, .17), 1.35, 0, .3)
    shot("09_mimbar", (5.6, 0, .95), 4.4, 14, .08)
elif FN == "PROP_Akuarium":
    shot("01_depan", (0, 0, 1.2), 5.6, 0, .05, gelembung_fase=.3)
    shot("02_serong", (0, 0, 1.2), 5.6, 32, .12, lumut=1, ayun=1, gelembung_fase=.6)
    shot("03_kosong", (0, 0, 1.2), 5.6, -25, .1, air=.4, lumut=0)
elif FN == "CHR_Jule_Nisan":
    import nisan_api as N
    def P_(p, e):
        def go():
            N.pose("JULE", p)
            N.expr("JULE", e)
        return go
    BD, MK = (0, 0, .85), (0, -.1, 1.45)
    shot("01_normal", BD, 3.6, 10, .05, pre=P_("idle", "neutral"))
    shot("02_ompong_bau", (0, -.2, 1.4), 1.7, 28, .05, pre=P_("idle", "ketawa"), ompong=1, bau=1, bau_fase=.4)
    shot("03_perut_dingin", (0, 0, 1.0), 1.8, 25, .05, pre=P_("idle", "jule_pout"), dingin=1)
    shot("04_marmer", BD, 3.6, 10, .05, pre=P_("kaku", "kaget"), marmer=1)
    shot("05_marmer_penuh", BD, 3.6, 10, .05, pre=P_("kaku", "kaget"), marmer=1, marmer_baju=1)
    shot("06_ukiran", (0, -.1, 1.5), 1.05, 0, .06, pre=P_("kaku", "kaget"), marmer=1, ukiran=1)
    shot("07_ukiran_makro", (0, -.15, 1.56), .5, 0, .15, pre=P_("kaku", "kaget"), marmer=1, ukiran=1)
    shot("08_airterjun_sein", BD, 3.6, 22, .05, pre=P_("idle", "neutral"), marmer=1, air_terjun=1, sein_L=1, sein_R=1)
    shot("09_lumut", BD, 3.6, 10, .05, pre=P_("idle", "neutral"), marmer=1, lumut=1)
    shot("10_dugong", BD, 3.6, 20, .05, pre=P_("melayang", "kaget"), dugong=1, moncong=1)
    shot("11_dugong_samping", BD, 3.6, 80, .05, pre=P_("melayang", "ketawa"), dugong=1, kibas=1)
    shot("12_gigit", (0, 0, 1.2), 2.2, 25, .05, pre=P_("gigit_nisan", "neutral"))
elif FN == "CHR_Pendukung_Nisan":
    import nisan_api as N
    def P_(p, d, q, e):
        def go():
            for P, a in (("DOKTER", d), ("PETUGAS", q)):
                N.pose(P, a)
                N.expr(P, e)
        return go
    shot("01_dokter", (0, 0, .95), 3.9, 12, .05, pre=P_(0, "idle", "idle", "neutral"))
    shot("02_dokter_tolak", (0, 0, .95), 3.9, -20, .05, pre=P_(0, "tolak", "idle", "kaget"))
    shot("03_dokter_wajah", (0, -.1, 1.55), 1.3, 12, .05, pre=P_(0, "idle", "idle", "neutral"))
    shot("04_petugas", (1, 0, .92), 3.9, 12, .05, pre=P_(0, "idle", "idle", "neutral"))
    shot("05_petugas_marah", (1, -.1, 1.45), 1.5, -14, .05, pre=P_(0, "idle", "shock", "marah"))
elif FN == "SET_RumahSakit":
    shot("01_lebar", (0, .4, 1.35), 5.4, 0, .06, 30)
    shot("02_hasil", (.3, .8, 1.3), 4.2, -16, .10, 30, hasil=1, pindai=.7, alarm=1)
    shot("03_layar", (.62, 1.5, 1.78), 2.3, -8, .02, 40, hasil=1)
elif FN == "SET_Kelurahan":
    shot("01_lebar", (0, .4, 1.4), 5.4, 0, .05, 30)
    shot("02_loket", (0, .3, 1.45), 2.9, 14, .10, 30)
    shot("03_serong", (-.2, .3, 1.3), 4.4, 24, .16, 26)
