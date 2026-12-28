"""BGM misteri + SFX rekaman CC0 (tools/post) -> bgm.mp3, sfx_track.mp3, sfx_cues.csv, sfx/*.mp3; dan subtitle .srt/.ass."""
import sys,json,re,subprocess,shutil
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path[:0]=[str(R.parent/'tools/post')]
from kit import SR,N,debam,ASS,PUTIH,KUNING,j_ass,j_srt,potong
from horor import Horor,rek,ruang
HO=R/'postproduction/capcut_handoff';T=json.loads((D/'timing.json').read_text('utf8'));B={b['id']:b for b in T['baris']};S={s['id']:s['a'] for s in json.loads((D/'shot.json').read_text())};dur=T['durasi']
q=lambda i,s=0:B[i]['seg'][s]['a']
def tulis(p,x,br='192k'):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(x.shape[0]),'-i','-','-ar','48000','-b:a',br,str(p)],input=x.T.astype('<f4').tobytes(),check=True)
# ---- BGM
m=Horor(dur);ina,buka,akhir=q('14'),q('20'),q('22',2)
m.bed(0,q('08'),.9);m.bed(q('08'),ina-1.6,1,denyut=True,mulai=2);m.riser(ina-.1,1.4,.05);m.dengung(ina-1.6,ina-.1)
m.bed(q('16'),q('18'),.8,tik=False);m.bed(q('18'),buka-.5,1,denyut=True,mulai=4);m.riser(buka,1.0,.035)
m.waltz(buka+.2,akhir-.25,.9);m.bed(akhir+1.2,dur,.9,mulai=6)
y=m.hasil();y=y/np.abs(y).max()*.7;tulis(HO/'bgm_misteri.mp3',y)
# ---- SFX: satu suara per benda/kejadian yang disebut atau terlihat
r=rek
C=[(S['S02']+.02,'mesin_gudang',lambda:r('dengung_listrik',1,1.6),.16),(q('02',2)+.05,'ceker_ayam_pensil',lambda:r('pensil',.4,1.0),.5),
(q('03')+.5,'tulisan_jadi_garis',lambda:r('pensil',1.2,1.4),.45),(S['S04']+.2,'mesin_membaca',lambda:r('dengung_listrik',2,1.7,nada_=1.5),.16),
(q('06',3)+.02,'kucing_galak',lambda:r('kucing',.0,1.1),.5),(q('06',4),'motor_lewat',lambda:r('motor',1,2.0,keluar=.5),.28),
(q('07')+.4,'kertas_dipotong',lambda:r('kertas',.3,1.0),.5),(q('08')+.05,'ban_berjalan',lambda:r('dengung_listrik',1,1.5,nada_=.8),.18),
(q('09')+.1,'jalan_sepi_angin',lambda:r('angin',2,2.0,keluar=.5),.25),
*[(S['S10A']+x,f'cap_{i+1}',lambda:r('pintu',.0,.45,nada_=1.2),.55) for i,x in enumerate((.95,1.35,1.75))],
(q('11',1)+.1,'jantung_bungkus_mi',lambda:r('jantung',0,1.6),.5),
*[(q('12',1)+i*(B['12']['seg'][1]['z']-q('12',1))/5,f'irama_{i+1}',lambda:r('saklar',0,.3,nada_=.8),.5) for i in range(5)],
(q('13'),'motor_asep',lambda:r('motor',1,3.9,masuk=.2,keluar=.6),.32),(q('13',2)+.15,'kuah_muncrat',lambda:r('tuang',.5,1.5),.6),
(q('16',3)+.1,'kertas_contekan',lambda:r('kertas',.8,.8),.45),(q('18',1)+.05,'angin_gunung',lambda:r('angin',4,2.5,keluar=.5),.4),
(q('19')+.4,'kotak_dibalik',lambda:r('kertas',.2,1.1,nada_=1.15),.4),(q('19',2)+.1,'dicatat',lambda:r('pensil',.4,1.1),.45),
(q('21')+.05,'pabrik_onderdil',lambda:r('dengung_listrik',1,2.9),.18),(q('21',1)+.85,'bayar_seblak_koin',lambda:r('koin',0,.9),.5),
(q('22',1)-.2,'dus_dibuka',lambda:r('kertas',.0,.9,nada_=.85),.5),(q('22',2)-.05,'undangan_dentum',lambda:ruang(N(debam(74,40,1.0,4))),.55),
(q('23',0)+.75,'jam_sepi',lambda:r('jam',0,1.4,keluar=.4),.35)]
tr=np.zeros((1,int((dur+.5)*SR)));(HO/'sfx').mkdir(parents=True,exist_ok=True);[x.unlink() for x in (HO/'sfx').iterdir() if x.is_file()];csv=['no,mulai_dtk,nama,gain,file']
for i,(t,n,f,gn) in enumerate(sorted(C,key=lambda z:z[0]),1):
    x=np.asarray(f());k=int(t*SR);x=x[:tr.shape[1]-k];tr[0,k:k+len(x)]+=x*gn;nm=f'sfx_{i:02d}_{n}.mp3';tulis(HO/'sfx'/nm,x[None]*.8);csv.append(f'{i},{t:.3f},{n},{gn},sfx/{nm}')
tulis(HO/'sfx_track.mp3',np.clip(tr,-1,1));(HO/'sfx_cues.csv').write_text('\n'.join(csv)+'\n','utf8')
# ---- subtitle
Y=1385;ev,kata,frasa=[],[],[]
for b in T['baris']:
    if b['id']=='09':
        a,z=b['a'],b['z']+.25;br='Al-kharuufu yantazhirul-haafilah'
        ev+=[(a,z,'Arab',rf'{{\pos(540,{Y-70})\fad(100,80)}}'+b['seg'][0]['sub']),(a,z,'Kata',rf'{{\pos(540,{Y+45})\fs50\fad(100,80)}}'+br)];kata.append((a,z,b['seg'][0]['sub']+'\n'+br));frasa.append(kata[-1]);continue
    isi=[]
    for p in b['seg']:
        ks=p['sub'].split();L=np.array([len(re.sub(r'\W','',k))+1.5 for k in ks]);e=p['a']+np.r_[0,np.cumsum(L)/L.sum()]*(p['z']-p['a']);isi.append([(float(e[i]),float(e[i+1]),k) for i,k in enumerate(ks)])
    for ps in isi:
        for gg in potong(ps):
            frasa.append((gg[0][0],gg[-1][1],' '.join(w[2] for w in gg)))
            for i,w in enumerate(gg):
                kata.append(w);ev.append((w[0],w[1],'Kata',rf'{{\pos(540,{Y})'+(r'\fscx88\fscy88\t(0,90,\fscx100\fscy100)' if i==0 else '')+'}'+' '.join((KUNING+x[2].upper()+PUTIH) if j==i else x[2].upper() for j,x in enumerate(gg))))
for L in (kata,frasa):
    for i in range(len(L)-1):
        a,z,t=L[i];nx=L[i+1][0];L[i]=(a,nx if nx-z<.35 else z,t);assert L[i][1]<=nx+1e-3
ev=[(a,next((k[1] for k in kata if abs(k[0]-a)<1e-6),z),s,t) for a,z,s,t in ev]
(HO/'subtitle_paketnyasar.ass').write_text(ASS.format(kata=84,arab=96,hook=30)+''.join(f'Dialogue: 0,{j_ass(a)},{j_ass(z)},{s},,0,0,0,,{t}\n' for a,z,s,t in ev),encoding='utf-8-sig')
for n,L in (('words',kata),('chunks',frasa)):(HO/f'subtitle_id_{n}.srt').write_text(''.join(f'{i}\n{j_srt(a)} --> {j_srt(z)}\n{t}\n\n' for i,(a,z,t) in enumerate(L,1)),encoding='utf-8')
lar=set(re.findall('[a-z]+',' '.join(k[2] for k in kata).lower()))&{'maneh','teu','aya','ka','komen','follow','like','share','tag','bari','ambeh','deui','naon'}
print(len(kata),'kata',len(frasa),'frasa',len(C),'sfx; kata terlarang:',lar or 'tidak ada')
