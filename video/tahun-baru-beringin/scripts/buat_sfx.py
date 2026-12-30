"""SFX tahun-baru-beringin tanpa BGM (musik dipilih pemilik di Editor Video): python scripts/buat_sfx.py
Rekaman CC0 dari tools/post/sfx_cc0; waktu = detik VO, mengikuti gerak di shots.py. Hening total di INNAMAA dan saat suara Abel hilang."""
import sys
from pathlib import Path
A=Path(__file__).resolve().parents[1]; sys.path[:0]=[r"D:\Anim\tools\post"]
import numpy as np
from horor import rek,ruang
from kit import SR,N,Proyek,debam,desir,pita,noise,rangkai,retak
from sfx_saja import alas,buat,gigit_batu,kunyah_batu
P=Proyek(A,"voice over.mp3",126.771,"tahunbaru")
SENYAP=[(61.90,63.95),(91.45,92.70)]
def langkah(k=0,b=.5): return rek("pukul",.73,.17,.002,.08,b+.05*(k%2),45,1500)
def berat(k=0): return ruang(rangkai(.6,(0,rek("pukul",.73,.4,.002,.2,.34+.03*(k%2),30,900),1),(0,debam(62,34,.4,8),.8)),.8,.25)
def jalan(a,b,hz,db,kata): return [(float(t),kata,"langkah_lari",langkah(i),db) for i,t in enumerate(np.arange(a,b,1/hz))]
def akar(d=.9,k=.6): return rangkai(d,(0,rek("kertas",13.6,min(d,.6),.04,.2,k*.7,80,2600),1),(d*.35,rek("keripik",2.15,d*.6,.05,.2,k*.6,60,2400),.7))
def kayu(d=1.1,k=.45): return ruang(rek("pintu",1.2,d,.05,.3,k,60,2600),.9,.3)
def korek(): return rangkai(.9,(0,rek("sikat",9.55,.16,.004,.05,1.5,900,9000),.9),(.10,desir(.5,500,3500,.2),.8),(.2,rek("keripik",7.95,.6,.05,.4,.7,300,5000),.3))
def api(d=1.6,k=.6): return rangkai(d,(0,pita(noise(d),80,700)*np.hanning(int(d*SR))**.5,.7),(.05,rek("keripik",1.0,d-.1,.1,.4,k,200,5000),.45))
def tetes(d=1.2): return pita(noise(d),3500,11000)*np.random.default_rng(3).random(int(d*SR))**6*np.minimum(1,np.arange(int(d*SR))[::-1]/SR/.3)
def ledak(k=0,jauh=False):
    x=rangkai(2.4,(0,debam(95,34,.7,6),1),(.0,rek("petir",2.2+k*.9,1.5,.004,1.,.9,50,2600),.8),(.28,rek("keripik",(1.48,7.95,.8,2.15)[k%4],1.4,.02,.9,1.25,900,9000),.30)); return ruang(pita(x,45,1100 if jauh else 9000),1.4,.45)
C=[(.02,"(frame 1)","korek_menyala",korek(),-13),(3.45,"malam tahun baru","angin_daun",rek("angin",6,2.1,.4,.7,1,120,3000),-19),
 (12.3,"petaka","akar_merayap",akar(1.),-15),(13.6,"petaka","akar_merayap",akar(1.1,.5),-15),(19.46,"cekés","korek_digesek",korek(),-6),(20.4,"udah","kembang_api_tetes",tetes(1.1),-17),(21.6,"tuh","kembang_api_tetes",tetes(2.3),-20),
 *[(t,"langkah kaki","langkah_berat",berat(i),-10+i) for i,t in enumerate((28.24,28.68,29.95,30.4))],(30.75,"kembang api","akar_merayap",akar(1.6,.55),-13),
 *jalan(32.75,35.0,5.4,-15,"lari"),(35.08,"berhenti","berhenti_mendadak",rek("sikat",9.55,.35,.01,.2,.6,90,2600),-12),*[(t,"megang punuk","jantung",rek("jantung",.3,.9,.02,.2,1,30,400),-12) for t in (36.45,37.6)],
 (44.3,"nama aing","bisikan_angin",rek("angin",20,1.1,.3,.4,1.6,500,6000),-17),*jalan(45.35,47.4,5.4,-14,"lari"),*jalan(47.45,50.1,5.,-18,"mendekat"),*[(t,"mendekat","langkah_berat",berat(i),-14+1.6*i) for i,t in enumerate((47.7,48.25,48.75,49.2,49.6,49.95))],
 (50.86,"pingsan","badan_jatuh",rangkai(.6,(0,rek("pukul",.73,.4,.002,.2,.42,40,1800),1),(.02,rek("jaket",1.4,.5,.02,.2,.8),.4)),-7),(55.6,"jagung","jagung_muncul",rek("kertas",8.28,.3,.01,.1,1.2),-13),*[(56.0+.33*i,"jagung","jagung_geleng",rek("kertas",11.4,.2,.02,.08,1.3),-19) for i in range(4)],
 (60.08,"aya yang megang","bangkit",rek("jaket",1.4,.4,.01,.2,1.1),-11),(67.3,"kaki","akar_mencengkeram",akar(.7,.7),-9),(68.45,"mengecil","api_meredup",api(1.1,.5),-10),
 (69.95,"bangkit","tanah_retak",ruang(rangkai(1.3,(0,retak(1.1,30,1400),.7),(0,debam(70,30,.8,5),.9)),1.,.3),-9),(71.6,"sosok tinggi","kayu_berderit",kayu(1.3),-12),(73.1,"mata kosong","kayu_berderit",kayu(1.,.36),-12),
 *[(74.5+.42*i,"modarin","injak_api",langkah(i,.6),-13) for i in range(5)],(76.72,"modarin!","api_membesar",api(1.0,.8),-7),(78.2,"popolongoan","kayu_berderit",kayu(1.2,.4),-12),(83.9,"menyala","api_menyala",api(.9,.9),-9),(85.15,"semongko","semangka_muncul",rek("gelembung",1.45,.26,.004,.12,.9,120,9000),-10),
 (93.0,"ngemukbang","api_berkobar",api(2.4,.6),-9),(94.6,"ngemukbang","rahang_kayu",kayu(.8,.5),-10),(96.1,"balikin","langkah_maju",langkah(0,.5),-12),*[(97.7+.45*i,"00:00","detik_jam",rek("jam",.1+.0*i,.12,.002,.06),-13) for i in range(2)],
 *[(99.80+d,"meledak","kembang_api",ledak(i),-5-i) for i,d in enumerate((0,.22,.5,.8))],*[(t,"kembang api","kembang_api_jauh",ledak(i,True),-18) for i,t in enumerate((102.2,103.0,104.9,107.7))],
 (108.0,"tentara","api_meredup",api(1.1,.4),-12),(108.25,"tentara","kayu_berderit",kayu(.9,.5),-13),*[(114.6+.5*i,"pergi","langkah_berat",berat(i),-13-i) for i in range(3)],(118.05,"selesai","obor_menyala",api(1.4,.7),-13),
 *[(t,"kembali normal","kembang_api_jauh",ledak(i,True),-19) for i,t in enumerate((118.6,119.7,120.8))],(122.0,"menikmati","gigit_batu",gigit_batu(),-10),(122.6,"menikmati","kunyah_batu",kunyah_batu(4),-15),(124.3,"menikmati","gigit_batu",gigit_batu(.9),-13),(125.96,"batu","gigit_batu",gigit_batu(1.),-6),
 *alas("jangkrik",0,27,-27,"latar"),*alas("jangkrik",109.5,114,-24,"latar"),*alas("jangkrik",117.9,126.7,-25,"latar"),*alas("api_unggun",121.95,126.7,-26,"latar",sumber="keripik",hi=3500,lo=150)]
buat(P,[c for c in C],SENYAP)
import json  # noqa: E402
(P.ho/"sfx/stem.json").write_text(json.dumps({"senyap":SENYAP,"bgm_db":-15}),encoding="utf-8")   # musik ikut hening di Editor Video
