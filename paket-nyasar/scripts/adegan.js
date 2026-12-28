// Semua shot. Waktu diambil dari timing.json, jadi ganti VO = timing ikut terkunci ulang.
let SHOT=[],TM,QP,QA,B={};
const q0=(id,s=0)=>B[id].seg[s].a;            // awal potongan VO
const NODA=[16.5,16.8,3.9];                     // baris, kolom, jari-jari (modul)
const tertutup=(r,q)=>Math.hypot(r+.5-NODA[0],q+.5-NODA[1])<NODA[2]*1.15;
const KOTA=(cx,by,t,f)=>{for(let i=0;i<9;i++){const h=160+hash(i+cx)*260;rc(cx+i*140,by-h,128,h+40,f)}};
const maneh=o=>orang({rambut:'maneh',baju:K.kuning,baju2:K.kun2,...o});
const asep=o=>orang({rambut:'asep',baju:K.biru,baju2:K.bir2,celana:'#4a4f5c',...o});
const mantan=o=>orang({rambut:'panjang',baju:'#e79ab5',baju2:'#c9728f',celana:'#7a4d6d',...o});
const kedip=t=>{const k=t%2.7;return k<.13?Math.sin(k/.13*PI):0};
function kartu(x,y,w,h){rr(x+12,y+16,w,h,26,'rgba(0,0,0,.25)');rr(x,y,w,h,26,K.krem)}
function kodeDus(o,f,M=QP){paket({w:560,h:540,...o},()=>{qr(M,-168,-150,336,f);if(o.lagi)o.lagi()})}

const D={};
// 01 — konflik frame 1: paket Maneh sudah di tangan mantan, di depan rumah mantan
D.S01=(t,d)=>{kamera(1+.05*io(t/d),mix(545,530,io(t/d)),mix(880,850,io(t/d)),()=>{
  bg('#5b3f7d','#f08a5d');ci(200,430,90,'#ffd27a');KOTA(-60,1000,t,'#4a3268');
  rc(400,470,800,760,'#f1d3b0');po([[340,480],[620,230],[1240,230],[1240,480]],K.mer2);rc(400,470,800,18,'#d9b48c');
  rr(560,600,330,640,16,'#5a3524');rr(584,624,282,616,8,'#2b1a16');
  rr(440,496,560,92,14,K.krem);tx('RUMAH MANTAN',720,544,56,K.ink);hati(725,390,1.5,K.krem,K.mer2);
  rc(-100,1230,1300,800,'#4a7a4e');rc(-100,1230,1300,20,'#5f9862');
  const an=goyang(t,1.2,8);mantan({x:725,y:770+an*.5,s:.98,r:goyang(t,.8,.02),mata:'senang',mulut:'tawa',kaki:true,depan:true,ki:[[-180,220],[-110,260]],ka:[[180,220],[110,260]]});
  g(725,1040+an,.62,goyang(t,1.2,.03),()=>paket({x:0,y:0,w:480,h:400},()=>{rr(-200,-120,400,240,14,K.putih);tx('UNTUK:',0,-62,58,K.ink);tx('MANEH',0,32,92,K.merah)}));
  // Maneh mengintip dari balik pagar
  const m=out(ph(t,0,.35));maneh({x:250,y:mix(905,865,m),s:1.12,kaki:false,mata:'lebar',lihat:[1,-.2],mulut:'teriak',buka:.6+.4*Math.abs(Math.sin(t*14)),alis:.9,ki:[[-200,230],[-230,60+goyang(t,5,14)]],ka:[[200,170],[250+goyang(t,5,10),40]]});
  for(let i=0;i<5;i++)rr(-60+i*112,1130,94,900,[40,40,0,0],i%2?'#e9e2d0':'#fbf5e6');rc(-80,1230,590,34,'#d5ccb6');
})};
// 02 — mesin gudang tidak bisa baca tulisan ceker ayam
D.S02=(t,d)=>{const a=q0('02',1)-SHOT_a('S02'),b=q0('02',2)-SHOT_a('S02');kamera(1+.05*t/d,540,900+10*t,()=>{gudang(t);ban(1130,Math.min(t,.55)*2);
  const px=mix(140,540,out(ph(t,0,.55)));laser(540,560,px-210,px+210,900,.18+.14*Math.abs(Math.sin(t*9)));
  paket({x:px,y:920,w:520,h:420},()=>{rr(-210,-120,420,240,12,K.putih);for(let r=0;r<3;r++){const p=[];for(let i=0;i<34;i++)p.push([-180+i*(r==2?7:10.8),-68+r*66+(hash(i+r*40)-.5)*52]);gr(p,7,K.ink)}
    if(t>b)for(let i=0;i<5;i++)if(t>b+i*.16)ceker(-170+i*85,60-(i%2)*70,.95,.5,K.mer2)});
  mesin({x:540,y:440,t,s:1.1,mata:t<a?'biasa':'pusing',lihat:[goyang(t,1.5),1],r:t>a?goyang(t,1.8,.12):0});
  if(t>a)for(let i=0;i<3;i++){const s=pop(t,a+i*.14);g(230+i*310,250-(i%2)*50+goyang(t,1,10,i),s,(i-1)*.22,()=>tx('?',0,0,150,K.kuning))}
  if(t>b){const p=ph(t,b,.95);ayam(mix(-120,700,p),618,1,t)}
})};
// 03 — tulisan berubah jadi garis
D.S03=(t,d)=>{const a=q0('03',1)-SHOT_a('S03');bg('#f6bf3c','#ee9a2c');for(let i=0;i<14;i++){c.globalAlpha=.13;rc(-200+i*130+((t*30)%130),0,60,1920,K.putih);c.globalAlpha=1}
  kamera(1+.05*io(t/d),540,820,()=>{kartu(110,360,860,820);tx('ALAMAT',540,440,60,K.ink);
  const n=LEBAR.length,p0=ph(t,.55,1.25);let kk=0;for(let j=0;j<n;j++){const[x,w,h]=LEBAR[j];if(!h)continue;const p=io(cl(p0*1.7-x*.7));const X=180+x*720,P=[];for(let i=0;i<8;i++){const u=i/7,r=Math.floor(hash(j)*3);const sx=180+x*620+u*70,sy=580+r*170+(hash(j*8+i)-.5)*110;P.push([mix(sx,X+w*360,p),mix(sy,520+u*560,p)])}
    let lw=mix(10,w*720,p),wr=K.ink,off=0;if(t>a){const bt=(t-a)/.62,z=Math.floor(bt);const cocok=(z===2&&w>.027)||(z===3&&w<.012);if(cocok){wr=K.merah;off=-22*Math.sin(cl(bt-z)*PI)}if(z===0){wr=K.merah;off=-14*Math.sin(cl(bt-z)*PI)}}
    c.lineCap=p>.98?'butt':'round';c.beginPath();P.forEach((q,i)=>i?c.lineTo(q[0],q[1]+off):c.moveTo(q[0],q[1]+off));c.lineWidth=lw;c.strokeStyle=wr;c.lineJoin='round';c.stroke();kk++}
  if(t>a&&(t-a)/.62>=1&&(t-a)/.62<2){for(const[x,w,h]of LEBAR)if(!h)rc(180+x*720,520,w*720,560,'#bfe6ff')}
  const px=180+740*io(ph(t,.55,1.25));if(t>.5&&t<1.95)g(px,830+goyang(t,6,60),1,.5,()=>{rr(-18,-230,36,210,8,K.biru);po([[-18,-20],[18,-20],[0,26]],K.du3)});
})};
// 04 — mesin membaca gelap-terang
D.S04=(t,d)=>{const a=q0('04',1)-SHOT_a('S04');gudang(t);ban(1130,t*.3);const p=ph(t,.2,1.9),x=cl(p),X=300+x*480;
  paket({x:540,y:925,w:640,h:400},()=>{rr(-270,-130,540,260,12,K.putih);barcode(-240,-100,480,200)});
  if(p<1){laser(540,560,X-8,X+8,1030,.75);rc(X-4,790,8,250,'#ff2d1a')}
  mesin({x:540,y:470,s:.95,t,mata:t>a?'senang':'lebar',lihat:[x*2-1,1]});
  // sinyal
  rr(120,170,840,150,24,K.ink);const P=[];for(let i=0;i<=400;i++){const u=i/400;if(u>x)break;const h=LEBAR.find(z=>u>=z[0]&&u<z[0]+z[1]);P.push([160+u*760,h&&h[2]?285:205])}if(P.length>1)gr(P,8,'#6df0a0');
  centang(820,1010,pop(t,a+.25),K.hijau)};
// 05 — cuma ke samping, cuma 20 huruf
D.S05=(t,d)=>{const a=q0('05',1)-SHOT_a('S05');bg('#24407c','#16264f');kamera(1+.04*t/d,540,860,()=>{
  kartu(150,300,780,440);barcode(200,350,680,340);const X=200+((t*.75)%1)*680;rc(X-5,330,10,380,'#ff2d1a');
  const p=out(ph(t,.5,.5));panah(300,790,mix(300,800,p),790,26,K.mint);
  const s=pop(t,1.1);if(s>0){g(540,520,s,0,()=>{});silang(990,560,s*.62);panah(990,510,990,430,18,K.abu);panah(990,610,990,690,18,K.abu)}
  if(t>a-.15){const L='SEBELAH WARUNG SEBLA';for(let i=0;i<20;i++){const k=pop(t,a-.1+i*.05,.2);const x=126+(i%10)*92,y=900+(i>9?116:0);g(x,y,k||.001,0,()=>{rr(-40,-48,80,96,14,i===19&&t>a+1.1?K.merah:K.krem);tx(L[i],0,4,56,i===19&&t>a+1.1?K.putih:K.ink)})}
    if(t>a+.95){const v=t-a-.95;g(1010+v*30,1010-240*v+900*v*v,1,v*3,()=>{rr(-40,-48,80,96,14,K.kuning);tx('K',0,4,56,K.ink)})}}
})};
// 06A — alamat Maneh yang ribet
D.S06A=(t,d)=>{const o=SHOT_a('S06A'),a=q0('06',1)-o,b=q0('06',2)-o,e=q0('06',3)-o;kamera(1.0+.07*t/d,540+30*t/d,900,()=>{bg('#ffcf7d','#f7935c');ci(860,330,110,'#fff0b8');KOTA(-80,960,t,'#e07d4f');rc(-100,1150,1300,900,'#7d5a4a');po([[330,1150],[760,1150],[1240,1950],[-200,1950]],'#a07a63');
  // rumah
  const s0=pop(t,0,.35);g(560,960,s0,0,()=>{rc(-150,-190,300,390,K.krem);po([[-190,-180],[0,-330],[190,-180]],K.bir2);rr(-46,30,92,170,10,'#7a4a2e');rr(-110,-120,80,80,8,'#9bd0f0');rr(36,-120,80,80,8,'#9bd0f0')});
  const s1=pop(t,a);if(s1)g(230,1180,s1,0,()=>{rc(-190,-330,18,330,'#6b4433');rc(172,-330,18,330,'#6b4433');for(let i=0;i<8;i++)po([[-220+i*55,-420],[-165+i*55,-420],[-165+i*55,-330],[-192+i*55,-300],[-220+i*55,-330]],i%2?K.krem:K.merah);rr(-200,-150,400,160,12,'#c98a52');rr(-160,-296,320,84,12,K.ink);tx('SEBLAK',0,-252,60,K.kuning);mangkok(0,-178,.45,null)});
  const s2=pop(t,b);if(s2)g(830,1180,1,0,()=>{for(let i=0;i<6;i++){const k=pop(t,b+i*.05);rr(-190+i*66,-230*k,54,240*k+4,[26,26,0,0],K.hijau)}rc(-200,-150,400,24,K.hij2);rc(-200,-50,400,24,K.hij2)});
  const s3=pop(t,e);if(s3)g(870,850,s3,goyang(t,7,.03),()=>kucing(0,0,1.15,t));
  if(t>e+.25)for(let i=0;i<3;i++)gr([[700-i*26,760+i*26],[660-i*26,740+i*40]],10,K.merah);
  maneh({x:470,y:1120+goyang(t,1,5),s:.52,mata:t>e?'lebar':'titik',lihat:[t>b?1:-1,0],mulut:t>e?'o':'senyum',ki:[[-180,200],[-170,60]],ka:[[170,220],[120,330]]});
})};
// 06B — barcode sepanjang spanduk caleg
D.S06B=(t,d)=>{const p=io(ph(t,0,d*.95));kamera(1,540+p*1900,900,()=>{const q=c.createLinearGradient(0,0,0,H);q.addColorStop(0,'#8fd3f4');q.addColorStop(1,'#e8f6df');rc(-600,-400,4400,3000,q);for(let i=0;i<30;i++){const h=200+hash(i)*300;rc(-300+i*150,1050-h,138,h+60,i%2?'#b7cfc9':'#a4c0bd')}rc(-600,1080,4400,1200,'#6c7a80');for(let i=0;i<22;i++)rc(-500+i*200,1230,110,16,K.krem);
  for(const x of[60,1100,2100,3000])rc(x,380,30,760,'#5c4636');const lb=2880,ay=i=>14*Math.sin(t*3+i);c.beginPath();c.moveTo(75,430);for(let i=0;i<=30;i++)c.lineTo(75+i*lb/30,430+ay(i*.5));for(let i=30;i>=0;i--)c.lineTo(75+i*lb/30,860+ay(i*.5));c.closePath();c.fillStyle=K.putih;c.fill();
  let x=130;for(let i=0;x<2360;i++){const w=8+hash(i*3)*34,k=(x-75)/lb*15;if(i%2===0)rc(x,480+ay(k),w,330,K.ink);x+=w}
  g(2660,650+ay(14),1,0,()=>{ci(0,0,190,K.merah);c.save();c.beginPath();c.arc(0,0,176,0,TAU);c.clip();rc(-200,-200,400,400,'#ffd86b');maneh({x:0,y:-20,s:.85,mulut:'tawa',mata:'senang',ka:[[190,190],[150,60]]});c.restore()});
  // motor lewat di bawah spanduk
  const mx=p*1900+300+goyang(t,.7,40);g(mx,1150,1,0,()=>{ci(-90,60,48,K.ink);ci(100,60,48,K.ink);rr(-120,-30,230,70,30,K.hijau);orang({x:-10,y:-170,s:.52,rambut:'helm',whelm:K.hijau,baju:K.hijau,baju2:K.hij2,kaki:false,mata:'lebar',lihat:[0,-1.6],mulut:'o',ka:[[130,230],[190,260]]})});
})};
// 07A — garis dipotong jadi kotak
D.S07A=(t,d)=>{const a=q0('07',1)-SHOT_a('S07A');bg('#3fae8f','#1f7a6e');kamera(1.02+.04*t/d,540,820,()=>{const n=13,u=60,x0=150,y0=400;kartu(110,360,860,860);
  for(let r=0;r<n;r++)for(let q=0;q<n;q++){const kol=hash(q+40)>.45,v=hash(r*n+q+7)>.5;const pt=ph(t,.45+r*.05,.25),fl=ph(t,a-.35+(r+q)*.035,.28);const val=fl>.5?v:kol;const s=mix(1,.88,pt)*Math.abs(Math.cos(fl*PI))||.001;if(val)rc(x0+(q+.5)*u-u*s/2,y0+(r+.5)*u-u*(pt>0?mix(1,.88,pt):1)/2-.5,u*s,u*(pt>0?mix(1,.88,pt):1)+1,K.ink)}
  const yp=mix(380,1200,ph(t,.4,.85));if(t>.35&&t<1.35)g(960,yp,1,PI,()=>{const o=.35+.3*Math.sin(t*26);for(const s of[-1,1])g(0,0,1,s*o,()=>{rr(0,-11,170,22,11,'#dfe6ee');ci(-50,0,38,K.merah);ci(-50,0,18,'#1f7a6e')})});
  const p=out(ph(t,a,.5)),p2=out(ph(t,a+1.0,.5));if(p>0)panah(170,300,mix(170,920,p),300,28,K.kuning);if(p2>0)panah(60,400,60,mix(400,1190,p2),28,K.kuning);
})};
// 07B — rak sandal masjid
D.S07B=(t,d)=>{bg('#cfe9df','#8cc6b0');kamera(1+.06*t/d,540,850,()=>{ci(540,250,210,'#3f9c7a');rc(320,250,440,60,'#3f9c7a');rc(532,-10,16,70,K.kuning);rr(110,340,860,880,24,'#8a5a38');const w=['#e8503a','#4d86d8','#f6bf3c','#3fae6a','#7b68c4','#171923'];
  for(let r=0;r<5;r++)for(let q=0;q<4;q++){const x=140+q*203,y=370+r*168;rr(x,y,190,152,10,'#5d3a22');const i=r*4+q;if(hash(i+5)<.24)continue;const k=pop(t,.05+i*.035,.25);g(x+95,y+92,k||.001,0,()=>{for(const s of[-1,1])g(s*36,0,1,s*.1,()=>{rr(-26,-56,52,108,26,w[Math.floor(hash(i)*6)]);gr([[-16,-8],[0,-32],[16,-8]],8,K.krem)})})}
})};
// 07C — alamat muat
D.S07C=(t,d)=>{bg('#3fae8f','#1f7a6e');kamera(1.06-.04*io(t/d),540,820,()=>{kartu(130,400,820,820);const s=(r,q)=>{if(finder(r,q)||(r<8&&(q<8||q>20))||(r>20&&q<8))return{v:hash(r*31+q)>.5,s:pop(t,.0+(r+q)*.012,.2)};return{s:pop(t,(r+q)*.012,.2)}};qr(QP,190,460,700,s,null);
  ['SEBELAH SEBLAK','PAGAR HIJAU','AWAS KUCING'].forEach((w,i)=>{const p=masuk(ph(t,i*.16,.5));if(p<1)g(mix([260,800,540][i],540,p),mix([250,330,1000][i],800,p),mix(1,.05,p),(i-1)*.12,()=>{rr(-250,-46,500,92,20,K.kuning);tx(w,0,3,50,K.ink)})});
  centang(890,1160,pop(t,.75)*1.1)})};
// 08 — paket kebalik
D.S08=(t,d)=>{const a=q0('08',1)-SHOT_a('S08');kamera(1+.10*io(ph(t,a,1.2)),540,mix(900,720,io(ph(t,a,1.2))),()=>{gudang(t);const p=out(ph(t,0,1.2));ban(1130,p*1.8);
  const x=mix(-320,540,p);laser(540,560,x-190,x+190,980,.25);kodeDus({x,y:900,r:PI,w:520,h:460},(r,q)=>finder(r,q)||(r<8&&(q<8||q>20))||(r>20&&q<8)?{v:hash(r*31+q)>.5}:0);
  const k=ph(t,.9,1.0);mesin({x:540,y:440,s:1.1,t,r:t>a?goyang(t,1.3,.25):io(k)*.9*Math.sin(k*PI),mata:t>a?'pusing':'lebar',lihat:[0,1],bicara:t>a+1.1});
  if(t>a)for(let i=0;i<5;i++){const w=t*4+i*TAU/5;ci(540+Math.cos(w)*290,265+Math.sin(w)*46,15,K.kuning)}
})};
// 09 — domba menunggu bus (arti kalimat Arab)
D.S09=(t,d)=>{kamera(1+.09*t/d,520,900,()=>{bg('#a8def0','#f7ecc8');for(let i=0;i<3;i++){g(150+i*420+t*14,330+(i%2)*110,1,0,()=>{ci(0,0,70,K.putih,46);ci(60,10,54,K.putih,38);ci(-60,12,48,K.putih,34)})}rc(-100,1130,1300,900,'#8d99a3');rc(-100,1130,1300,22,'#c9d2d8');rc(-100,960,1300,170,'#8ccf8c');
  rc(800,430,22,720,'#4b5a6d');rr(700,370,222,190,22,K.biru);rr(738,410,146,86,16,K.putih);rc(752,424,118,34,K.biru);ci(772,506,14,K.putih);ci(850,506,14,K.putih);rr(730,580,162,72,12,K.putih);tx('BUS',811,618,48,K.ink);
  const n=goyang(t,.9,6);g(420,880+n,1.15,0,()=>{for(const x of[-90,-40,50,100])rr(x-14,90,28,130,12,K.ink);for(let i=0;i<11;i++){const w=i/11*TAU;ci(Math.cos(w)*130,20+Math.sin(w)*84,58,K.krem)}ci(0,20,130,K.krem,90);g(150,-70,1,goyang(t,.6,.05),()=>{ci(0,0,58,K.ink,74);ci(-54,-10,34,K.ink,14);ci(54,-10,34,K.ink,14);ci(0,-62,50,K.krem,34);for(const s of[-1,1]){ci(s*22,-4,17,K.putih);const lx=t<1.15?8:0;ci(s*22+lx,-2,8,K.ink)}gr([[-12,38],[12,38]],7,K.krem)});rr(-60,20,110,100,16,K.merah);gr([[-40,22],[-5,-30],[30,22]],9,K.mer2)});
})};
// 10A — cap tiga pojok
D.S10A=(t,d)=>{const o=SHOT_a('S10A'),e=q0('10',1)-o;bg('#e8503a','#a83224');const tt=[.95,1.35,1.75];let gy=0;tt.forEach(w=>{if(t>w&&t<w+.2)gy=(1-(t-w)/.2)*16});
 kamera(1.0+.03*t/d,540+Math.sin(t*90)*gy,820+Math.cos(t*70)*gy,()=>{const x0=200,y0=420,sz=680,u=sz/N;kartu(x0-60,y0-60,sz+120,sz+120);qr(QP,x0,y0,sz,(r,q)=>{const f=finder(r,q),area=(r<8&&q<8)?0:(r<8&&q>20)?1:(r>20&&q<8)?2:-1;if(area>=0){if(t>tt[area])return f?0:{v:0};return{v:hash(r*31+q)>.5}}return 0},null);
  const pj=[[0,0],[0,22],[22,0]];pj.forEach(([r,q],i)=>{const p=ph(t,tt[i]-.28,.28),b=ph(t,tt[i]+.08,.3);if(p>0&&b<1){const cx=x0+(q+3.5)*u,cy=y0+(r+3.5)*u-mix(260,0,masuk(p))-b*420;rr(cx-92,cy-70,184,140,16,'#6b4433');rr(cx-34,cy-250,68,190,30,'#8a5a38');rr(cx-92,cy+44,184,40,10,K.ink)}});
  if(t>e){const k=pop(t,e),cx=x0+25.5*u,cy=y0+25.5*u;g(cx,cy,k*(1+goyang(t,2.2,.06)),0,()=>{c.setLineDash([22,16]);rr(-88,-88,176,176,14);c.lineWidth=12;c.strokeStyle=K.merah;c.stroke();c.setLineDash([]);tx('?',0,6,130,K.merah)})}
 })};
// 10B — pojok kosong = penunjuk arah
D.S10B=(t,d)=>{const e=q0('10',3)-SHOT_a('S10B');bg('#24407c','#16264f');const p=back(ph(t,e-.1,.6)),r=mix(PI,0,p);
  c.globalAlpha=.12;for(let i=0;i<12;i++)g(540,790,1,i*TAU/12+t*.15,()=>po([[0,0],[-150,-1500],[150,-1500]],K.putih));c.globalAlpha=1;
  g(540,790,1,r,()=>{rr(-400,-400,800,800,40,K.putih);qr(QP,-330,-330,660,(a,b)=>finder(a,b)?{w:K.merah}:0,null);const u=660/N,k=pop(t,.15);g(11.0*u,11.0*u,k*(1+goyang(t,2,.07))||.001,0,()=>{ci(0,0,112,K.kuning);panah(-44,-44,54,54,30,K.ink)})});
  centang(880,1150,pop(t,e+.45))};
// 11 — salah fokus ke bungkus mi
D.S11=(t,d)=>{const a=q0('11',1)-SHOT_a('S11');kamera(1+.12*io(ph(t,a,.7)),mix(540,470,io(ph(t,a,.7))),mix(880,820,io(ph(t,a,.7))),()=>{gudang(t);ban(1130,0);
  paket({x:540,y:880,w:800,h:560},()=>{const T=(i,x,y,f)=>g(x,y,pop(t,.1+i*.14)||.001,0,f);
   T(0,-255,-120,()=>{rr(-110,-120,220,240,14,'#ffd23f');rr(-110,-120,220,60,[14,14,0,0],K.merah);tx('MI INSTAN',0,-88,34,K.putih);for(let i=0;i<5;i++){const y=-30+i*24;c.beginPath();for(let k=0;k<=20;k++)c.lineTo(-80+k*8,y+Math.sin(k*1.1+i)*9);c.lineWidth=9;c.strokeStyle='#d9861c';c.stroke()}});
   T(1,255,-130,()=>{rr(-90,-90,180,180,12,K.krem);gr([[-50,50],[-50,-40],[-70,-20]],14,K.ink);gr([[-50,-40],[-30,-20]],14,K.ink);gr([[30,50],[30,-40],[10,-20]],14,K.ink);gr([[30,-40],[50,-20]],14,K.ink)});
   T(2,250,130,()=>{rr(-90,-90,180,180,12,K.mint);rr(-50,-50,100,100,8,K.hij2);rr(-24,-24,48,48,4,K.mint)});
   T(3,-255,150,()=>{rr(-95,-70,190,140,12,K.ink);tx('PECAH',0,-22,42,K.putih);tx('BELAH',0,28,42,K.putih)});
   g(0,20,.62,0,()=>qr(QP,-168,-168,336))});
  const p=io(ph(t,a-.15,.35));laser(540,500,mix(420,190,p),mix(660,380,p),mix(980,840,p),.3);
  mesin({x:540,y:400,s:1.05,t,mata:t>a+.1?'cinta':'lebar',lihat:[mix(goyang(t,1.1),-1,p),1],r:p*.12});
  if(t>a+.1)for(let i=0;i<4;i++){const v=((t-a)*.8+i*.25)%1;c.globalAlpha=1-v;hati(400-i*70+goyang(t,1,18,i),620-v*330,.55,'#ff6a8d');c.globalAlpha=1}
})};
// 12A — irama 1:1:3:1:1
const IR=[[1,1],[1,0],[3,1],[1,0],[1,1]];
D.S12A=(t,d)=>{const e=q0('12',1)-SHOT_a('S12A'),akh=B['12'].seg[1].z-SHOT_a('S12A');bg('#2b2250','#171334');const u=92,x0=540-3.5*u,y0=330;kamera(1+.03*t/d,540,830,()=>{rr(x0-50,y0-50,7*u+100,7*u+100,36,K.krem);rc(x0,y0,7*u,7*u,K.ink);rc(x0+u,y0+u,5*u,5*u,K.krem);rc(x0+2*u,y0+2*u,3*u,3*u,K.ink);
  const cy=y0+3.5*u,st=(akh-e)/5,k=t<e?-1:Math.min(4,Math.floor((t-e)/st));let x=x0;IR.forEach(([w,h],i)=>{if(i<=k){const b=cl((t-e-i*st)/.18);const wr=h?K.merah:K.mint;c.globalAlpha=.92;rc(x,cy-u*.5,w*u,u,wr);c.globalAlpha=1;g(x+w*u/2,1120-back(b)*10,back(b)||.001,0,()=>{rr(-w*u/2+5,-62,w*u-10,124,16,wr);tx(String(w),0,6,86,h?K.putih:K.ink)})}x+=w*u});
  if(t<e){const X=x0+ph(t,.1,e-.2)*7*u;rc(X-5,y0-40,10,7*u+80,'#ff2d1a')}else if(k>=0)rc(x0-50,cy-4,7*u+100,8,'#ff2d1a');
})};
// 12B — dibandingkan dengan barang cetakan; mesin mengunci
D.S12B=(t,d)=>{const e=q0('12',3)-SHOT_a('S12B');gudang(t);if(t<e){bg('#f7e2b8','#e6b877');const L=[['KORAN',300,520,-.08],['BROSUR',760,600,.07],['KARDUS',420,1000,.05]];L.forEach(([w,x,y,r],i)=>{const a=i*.62;g(x,y,pop(t,a,.3)||.001,r,()=>{rr(-200,-190,400,380,16,i===2?K.dus:K.putih);tx(w,0,-130,60,i==1?K.merah:K.ink);for(let j=0;j<5;j++){const y=-70+j*46;let x=-160,k=0;while(x<150){const z=14+hash(i*50+j*9+k)*46;rc(x,y,Math.min(z,160-x),22,i==1?K.biru:'#59606f');x+=z+12;k++}}const X=-190+((t-a)*1.6%1)*380;rc(X-4,-180,8,360,'#ff2d1a')});silang(x+165,y+150,pop(t,a+.42,.25))})}
  else{ban(1130,0);laser(540,520,370,710,1060,.35);kodeDus({x:540,y:905,w:600,h:470,s:1});const p=back(ph(t,e+.1,.35));for(const[r,q]of[[0,0],[0,22],[22,0]]){const u=336/N,x=540-168+(q+3.5)*u,y=905-150+(r+3.5)*u,s=mix(130,62,p);for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])gr([[x+a*s,y+b*(s-30)],[x+a*s,y+b*s],[x+a*(s-30),y+b*s]],12,K.hijau)}mesin({x:540,y:430,s:1.1,t,mata:t>e+.3?'senang':'lebar',lihat:[0,1]})}};
// 13A — Asep nganter sambil nyeblak
function jalan(t,v){bg('#8fd3f4','#fbe9b7');for(let i=-1;i<9;i++){const x=i*210-(t*v*.25)%210,h=240+hash(i+Math.floor(t*v*.25/210)+20)*240;rc(x,1000-h,190,h+60,'#b7cfc9')}for(let i=-1;i<4;i++){const x=i*420-(t*v*.6)%420;rc(x+90,820,26,260,'#7a5236');ci(x+103,780,110,K.hijau,120);ci(x+150,840,70,K.hij2)}rc(-100,1060,1300,900,'#5f6b75');for(let i=-1;i<7;i++)rc(i*240-(t*v)%240,1240,130,18,K.krem)}
function motorAsep(t,o={}){const b=Math.abs(goyang(t,4,9));g(o.x??545,(o.y??930)-b,o.s??1,0,()=>{for(const x of[-230,250])g(x,220+b,1,t*16,()=>{ci(0,0,86,K.ink);ci(0,0,48,K.abu);gr([[-44,0],[44,0]],10,K.ink);gr([[0,-44],[0,44]],10,K.ink)});rr(-300,40,430,130,60,K.merah);po([[90,150],[150,-110],[210,-110],[290,190],[240,200],[180,60],[130,170]],K.merah);gr([[150,-110],[110,-150]],20,K.ink);
  kodeDus({x:-250,y:-120,s:.62,lagi:o.lagi});
  asep({x:10,y:-330,s:.86,kaki:false,mata:o.mata??'senang',mulut:o.mulut??'tawa',lihat:[.6,.4],buka:o.buka,ka:[[190,160],[150,90]],ki:[[-60,300],[130,220]],depan:true});lk([10,20],[120,20],[90,170],70,'#4a4f5c');rr(60,150,110,46,22,K.krem);
  if(o.mangkok!==false)mangkok(150,-240,.72,t)})}
D.S13A=(t,d)=>{const a=q0('13',1)-SHOT_a('S13A');jalan(t,620);kamera(1+.18*io(ph(t,a,.8)),540,mix(900,790,io(ph(t,a,.8))),()=>motorAsep(t,{mata:t>a+.4?'datar':'senang'}))};
// 13B — kuah muncrat (gerak lambat)
D.S13B=(t,d)=>{bg('#ffcf7d','#f08a4d');const p=ph(t,.1,d-.2),z=1+.06*t/d;kamera(z,540,830,()=>{rr(170,470,740,740,36,K.putih);qr(QP,230,530,620,null,null);g(mix(860,900,p),mix(330,280,p),1.3,-.9-.3*p,()=>mangkok(0,0,1,t));
  const u=620/N,tx0=230+NODA[1]*u,ty=530+NODA[0]*u;for(let i=0;i<9;i++){const q=cl(p*1.25-i*.03);const s=i?.2+.3*hash(i):1;const x=mix(760,tx0+(hash(i+3)-.5)*(i?460:0),q),y=mix(330,ty+(hash(i+9)-.5)*(i?380:0),q*q)-Math.sin(q*PI)*70;if(q<1)ci(x,y,46*s,K.merah,58*s)}
  noda(tx0,ty,NODA[2]*u,back(ph(t,d-.34,.2)))})};
// 14 — INNAMAA
D.S14=(t,d)=>{bg('#e8503a','#a83224');for(let i=0;i<18;i++)g(540,760,1,i*TAU/18+t*.5,()=>po([[0,0],[-90,-1700],[90,-1700]],i%2?'#f6bf3c':'#e8503a'));const s=pop(t,0,.22),j=Math.sin(t*70)*6;kamera(1+.18*out(t/d),540+j,800,()=>{asep({x:540,y:690,s:2.15*s||.01,kaki:false,badan:true,mata:'lebar',mulut:'teriak',buka:.8+.3*Math.abs(Math.sin(t*16)),alis:1.2,depan:true,ki:[[-170,150],[-130,20]],ka:[[170,150],[130,20]]});g(900,350+goyang(t,3,20),1,t*6,()=>{ci(0,0,34,'#dfe6ee',46);rr(-9,30,18,170,9,'#dfe6ee')});for(let i=0;i<7;i++){const v=t*1.1;ci(540+Math.cos(i*.9)*(180+v*430),380+Math.sin(i*.9)*(120+v*330),20+hash(i)*22,'#ff9a6b')}})};
// 15 — ternyata masih kebaca (QR bernoda ini benar-benar bisa dipindai)
D.S15=(t,d)=>{bg('#1f5a66','#133a45');kamera(1.03,540,840,()=>{const sz=560,u=sz/N,x0=260,y0=600;rr(x0-90,y0-90,sz+180,sz+180,20,K.dus);qr(QP,x0,y0,sz,null);noda(x0+NODA[1]*u,y0+NODA[0]*u,NODA[2]*u,1);const Y=y0+((t*2.2)%1)*sz;if(t<.5)rc(x0-60,Y-5,sz+120,10,'#ff2d1a');mesin({x:540,y:330,s:.95,t,mata:t>.42?'senang':'lebar',lihat:[0,1]});centang(905,1150,pop(t,.45)*1.2)})};
// 16A — data cadangan
D.S16A=(t,d)=>{const a=q0('16',1)-SHOT_a('S16A');bg('#2b2250','#171334');kamera(1.0+.03*t/d,540,800,()=>{const n=9,u=78,x0=189,y0=420;rr(x0-46,y0-46,n*u+92,n*u+92,34,K.krem);const as=[];for(let r=0;r<n;r++)for(let q=0;q<n;q++){const i=r*n+q;if(r<4)as.push([r,q])}
  for(const[r,q]of as)rr(x0+q*u+5,y0+r*u+5,u-10,u-10,10,hash(r*9+q)>.45?K.ink:'#d8cfb6');
  as.forEach(([r,q],i)=>{const p=io(ph(t,a+.25+i*.035,.55));if(p<=0)return;const r2=8-Math.floor(((i*7)%36)/9),q2=((i*7)%36)%9;const x=mix(x0+q*u,x0+q2*u,p),y=mix(y0+r*u,y0+r2*u,p)-Math.sin(p*PI)*70;rr(x+5,y+5,u-10,u-10,10,hash(r*9+q)>.45?K.hij2:K.mint)});
  if(t<a){const s=pop(t,.05);g(540,770,s||.001,goyang(t,1.5,.06),()=>{ci(0,0,190,K.kuning);tx('?',0,14,270,K.ink)})}
  if(t>a+.3){const s=pop(t,a+.3);g(860,360,s,.1,()=>{rr(-170,-52,340,104,22,K.hijau);tx('CADANGAN',0,4,50,K.putih)})}
})};
// 16B — contekan dititip ke teman sebangku
D.S16B=(t,d)=>{const a=q0('16',3)-SHOT_a('S16B');kamera(1+.06*t/d,540,870,()=>{bg('#dff0e6','#b9d9c8');rr(120,250,840,360,18,'#2a6b52');rr(120,250,840,360,18);c.lineWidth=18;c.strokeStyle='#8a5a38';c.stroke();tx('ULANGAN',540,400,100,'#e8f5ee');gr([[250,490],[830,490]],7,'#8fc4ac');
  asep({x:310,y:765,s:.95,kaki:false,baju:K.putih,baju2:'#dfe3ea',mata:'titik',lihat:[1,.4],mulut:'tawa',depan:false,ka:[[210,200],[mix(130,330,io(ph(t,a,.5))),mix(260,190,io(ph(t,a,.5)))]]});
  maneh({x:770,y:765,s:.95,kaki:false,baju:K.putih,baju2:'#dfe3ea',mata:t>a?'lebar':'titik',lihat:[-1,.4],mulut:t>a+.4?'senyum':'datar',ki:[[-180,230],[-90,280]]});
  rr(60,1080,960,60,14,'#a86f42');rc(100,1140,40,500,'#7d4f2c');rc(940,1140,40,500,'#7d4f2c');
  const L=(x,y,r)=>g(x,y,1,r,()=>{rr(-80,-100,160,200,8,'#ffe48a');['1. B','2. D','3. A'].forEach((w,i)=>tx(w,0,-56+i*54,42,K.biru))});L(300,1030,-.08);const p=io(ph(t,a,.75));if(p>0)L(mix(320,760,p),1030-Math.sin(p*PI)*130,mix(-.08,.08,p));
})};
// 17 — sisanya menebak
D.S17=(t,d)=>{const a=q0('17',1)-SHOT_a('S17');bg('#3fae8f','#1f7a6e');kamera(1.02+.04*t/d,540,820,()=>{const sz=700,u=sz/N,x0=190,y0=440;rr(x0-60,y0-60,sz+120,sz+120,36,K.putih);qr(QP,x0,y0,sz,(r,q,v)=>{if(!tertutup(r,q))return 0;const j=Math.hypot(r+.5-NODA[0],q+.5-NODA[1])/NODA[2];const m=t>a+.2+(1.2-j)*.7;return m?{w:t<d-.35?K.hijau:K.ink,s:pop(t,a+.2+(1.2-j)*.7,.25)}:{v:0}},null);
  const cx=x0+NODA[1]*u,cy=y0+NODA[0]*u;const s=1-ph(t,.1,.35);if(s>0)noda(cx,cy-(1-s)*30,NODA[2]*u,s);
  if(t<a+1.3){c.setLineDash([18,14]);c.beginPath();c.arc(cx,cy,NODA[2]*u*1.25,t,t+TAU);c.lineWidth=9;c.strokeStyle=K.merah;c.stroke();c.setLineDash([])}
  if(t>a)for(let i=0;i<10;i++){const w=i*TAU/10+.3,p=ph(t,a+i*.05,.45);if(p>0&&p<1){const R=mix(330,NODA[2]*u*1.1,io(p));rr(cx+Math.cos(w)*R-14,cy+Math.sin(w)*R-14,28,28,6,K.hijau)}}
})};
// 18A — bolong putih
const papan=(r,q)=>{const e=Math.hypot(r-5.5,q-5.5);return e<3.9?0:hash(r*12+q+3)>.45?1:0};
D.S18A=(t,d)=>{bg('#24407c','#16264f');const s=pop(t,.0,.4);kamera(1.0+.12*io(t/d),540,820,()=>{const u=62,x0=540-6*u,y0=820-6*u;rr(x0-50,y0-50,12*u+100,12*u+100,36,K.putih);for(let r=0;r<12;r++)for(let q=0;q<12;q++)if(hash(r*12+q+3)>.45){const pp=papan(r,q),k=pp?1:1-ph(t,.7+hash(r+q*5)*.6,.3);if(k>0)rc(x0+(q+.5-k/2)*u,y0+(r+.5-k/2)*u,u*k+.6,u*k+.6,K.ink)}
  if(t>1.5)g(540,820,pop(t,1.5),goyang(t,1.4,.08),()=>tx('?',0,10,250,K.merah))})};
// 18B — mesin nyari sinyal di gunung
D.S18B=(t,d)=>{const a=q0('18',2)-SHOT_a('S18B');kamera(mix(1.12,1,io(t/d)),540,850,()=>{bg('#dfe9f5','#ffffff');for(let i=0;i<4;i++)po([[-200+i*330,1250],[60+i*330,800-hash(i)*160],[330+i*330,1250]],'#cbd8e8');po([[60,1330],[500,700],[620,700],[1040,1330]],'#aab9cc');po([[500,700],[620,700],[690,805],[600,780],[540,830],[425,808]],K.putih);rc(-100,1300,1300,700,'#eef3f9');
  g(545,560,.62,goyang(t,.9,.06),()=>{gr([[-90,130],[-100,235]],30,'#6d7a8c');gr([[90,130],[100,235]],30,'#6d7a8c');mesin({x:0,y:0,t,lengan:false,mata:t>a?'lebar':'pusing',lihat:[.8,-1]});lk([200,20],[330,-40],[300+goyang(t,1.3,26),-210],30,'#6d7a8c')});
  g(735+goyang(t,1.3,16),385,.42,goyang(t,1.3,.12),()=>hp(0,0,1,0,()=>{for(let i=0;i<4;i++)rr(-70+i*38,40-i*34,26,40+i*34,6,'#b9c3d1');silang(50,-90,.75)}));
  for(let i=0;i<14;i++)ci((hash(i)*1200+t*90)%1200-60,(hash(i+30)*1100+t*140)%1200,7,'#b7c6da');
})};
// 19A — dibalik selang-seling
D.S19A=(t,d)=>{const a=q0('19',1)-SHOT_a('S19A');bg('#f6bf3c','#ee9a2c');kamera(1.06-.04*io(t/d),540,800,()=>{const u=62,x0=540-6*u,y0=800-6*u;rr(x0-50,y0-50,12*u+100,12*u+100,36,K.putih);for(let r=0;r<12;r++)for(let q=0;q<12;q++){const p=ph(t,.45+(r+q)*.05,.3),sel=(r+q)%2===0,v=papan(r,q),nv=sel?1-v:v;const val=p>.5?nv:v,k=sel?Math.abs(Math.cos(p*PI)):1;if(val&&k>.01)rc(x0+(q+.5-k/2)*u,y0+r*u,u*k+.6,u+.6,p>0&&p<1&&sel?K.merah:K.ink)}
  if(t>a-.1){const p=back(ph(t,a-.1,.4));g(870,mix(-200,1130,p),1,.08,()=>{ci(0,64,86,K.mer2,26);po([[-54,62],[-30,-50],[30,-50],[54,62]],K.merah);ci(0,-74,50,K.merah);ci(-16,-90,13,'#ff9a6b')});g(215,mix(-200,1120,p),1,-.08,()=>{ci(0,64,86,'#0c0d14',26);po([[-54,62],[-40,-40],[40,-40],[54,62]],K.ink);for(let i=-1;i<2;i++)rc(i*36-14,-92,28,56,K.ink)})}
})};
// 19B — pola dicatat di pinggir (modul format asli)
D.S19B=(t,d)=>{const a=q0('19',3)-SHOT_a('S19B');bg('#24407c','#16264f');kamera(1+.04*t/d,540,820,()=>{const sz=720,u=sz/N,x0=180,y0=440;rr(x0-60,y0-60,sz+120,sz+120,36,K.putih);const p=ph(t,.1,1.0);let i=0;qr(QP,x0,y0,sz,(r,q,v)=>{if(format(r,q)){const m=p>(r+q)/46;return m?{v:1,w:v?K.merah:'#ffc9bf'}:0}return{w:'#8a90a3'}},null);
  if(p>0&&p<1){const x=x0+8.5*u,L=mix(0,1,p);g(x+L*sz*.62,y0+8.5*u+goyang(t,8,8),1,.5,()=>{rr(-18,-230,36,210,8,K.kuning);po([[-18,-20],[18,-20],[0,26]],K.du3)})}
  if(t>a){const k=((t-a)*.9)%1;mesin({x:830,y:330,s:.62*pop(t,a),t,lengan:false,mata:t>a+.5?'senang':'lebar',lihat:[-1,1]})}
})};
// 20 — nama dibuka
D.S20=(t,d)=>{const a=q0('20',1)-SHOT_a('S20');bg('#f6bf3c','#e8503a');for(let i=0;i<16;i++)g(540,720,1,i*TAU/16+t*.25,()=>po([[0,0],[-105,-1700],[105,-1700]],i%2?'rgba(255,255,255,.16)':'rgba(255,255,255,0)'));
  for(let i=0;i<34;i++){const v=t-a-.4;if(v<0)break;const w=hash(i)*TAU,V=500+hash(i+50)*900;g(540+Math.cos(w)*V*v,700+Math.sin(w)*V*v-300*v+900*v*v,1,v*8+i,()=>rc(-14,-14,28,28,[K.ink,K.putih,K.mint,K.biru][i%4]))}
  const s=mix(.55,1,back(ph(t,a+.35,.4)));g(540,620,s,(1-ph(t,0,.5))*.3,()=>{rr(-350,-350,700,700,40,K.putih);qr(QP,-290,-290,580,null,null)});
  maneh({x:250,y:1090,s:.95,mata:'senang',mulut:'tawa',ka:[[200,120],[190,-20]],ki:[[-170,130],[-150,-20+goyang(t,3,14)]],depan:true})};
// 21A — pabrik mobil Jepang 1994
D.S21A=(t,d)=>{kamera(1+.05*t/d,540,880,()=>{bg('#e9eef3','#c5d0da');rr(90,240,300,330,18,K.putih);rr(90,240,300,90,[18,18,0,0],K.merah);tx('JEPANG',240,287,54,K.putih);tx('1994',240,450,98,K.ink);
  g(800,480,.78,0,()=>{rr(-270,-20,540,130,40,K.biru);po([[-170,-20],[-100,-140],[110,-140],[190,-20]],K.biru);po([[-140,-20],[-86,-116],[-6,-116],[-6,-20]],'#dff2ff');po([[14,-20],[14,-116],[98,-116],[150,-20]],'#dff2ff');for(const x of[-160,160]){ci(x,112,62,K.ink);ci(x,112,30,K.abu)}});
  ban(1090,t,300);for(let i=-1;i<4;i++){const x=i*390+(t*300)%390-60;const j=((i-Math.floor(t*300/390))%3+3)%3;g(x,985,1,0,()=>{if(j===0){ci(0,0,104,K.ink);ci(0,0,56,K.abu);ci(0,0,20,K.ink)}else if(j===1){for(let k=0;k<8;k++)g(0,0,1,k*PI/4,()=>rr(-22,-112,44,50,6,'#6d7a8c'));ci(0,0,86,'#6d7a8c')}else{rr(-110,-60,220,160,18,K.merah);for(let k=0;k<4;k++)rc(-90+k*50,-90,30,40,K.mer2)}g(0,0,.34,0,()=>qr(QP,-140,-140,280))})}
  const x=540;laser(x,790,x-90,x+90,1080,.3);mesin({x,y:720,s:.5,t,mata:'senang'});
})};
// 21B — bayar seblak
D.S21B=(t,d)=>{bg('#ffcf7d','#f08a4d');kamera(1+.06*t/d,540,850,()=>{for(let i=0;i<9;i++)po([[-60+i*140,150],[80+i*140,150],[80+i*140,290],[10+i*140,340],[-60+i*140,290]],i%2?K.krem:K.merah);rr(80,1080,920,260,20,'#c98a52');rr(80,1080,920,34,12,'#e0a46a');mangkok(250,1000,1.2,t);
  g(690,760,1,.03,()=>{rr(-220,-290,440,600,28,K.putih);rr(-220,-290,440,110,[28,28,0,0],K.merah);tx('SEBLAK',0,-232,72,K.putih);qr(QA,-160,-130,320,null,null);tx('SCAN BAYAR',0,250,46,K.ink)});
  const p=out(ph(t,0,.4));g(mix(-200,330,p),mix(900,680,p)+goyang(t,1,6),.95,-.12,()=>{hp(0,0,1,0,()=>{if(t<.8){qr(QA,-75,-90,150,null,null);for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])gr([[a*95,-15+b*70],[a*95,-15+b*95],[a*70,-15+b*95]],10,K.hijau)}else{centang(0,-30,pop(t,.8));tx('LUNAS',0,120,54,K.hijau)}})});
})};
// 22A — paket pulang
D.S22A=(t,d)=>{const a=q0('22',1)-SHOT_a('S22A');kamera(1+.09*io(ph(t,a,.8)),540,mix(880,840,io(ph(t,a,.8))),()=>{bg('#4a3f86','#2b2250');rr(120,260,300,330,16,'#8fd3f4');rc(262,260,16,330,K.krem);rc(120,417,300,16,K.krem);rr(660,300,280,200,14,K.kuning);tx('1 : 0',800,404,80,K.ink);rc(-100,1220,1300,800,'#6f5aa8');
  const bk=back(ph(t,a-.2,.45));maneh({x:540,y:690+goyang(t,1,4),s:1.05,kaki:false,mata:t>a+.4?'lebar':'senang',lihat:[0,1],mulut:t>a+.4?'o':'tawa',ki:[[-210,220],[-200,350]],ka:[[210,220],[200,350]],depan:false});
  g(540,1120,1,0,()=>{po([[-300,-170],[300,-170],[340,-120],[-340,-120]],K.du2);if(bk>.05){const y=mix(0,-150,back(ph(t,a+.25,.4)));g(20,-120+y,1,-.08,()=>{rr(-110,-90,220,220,12,'#fbe3ea');hati(0,10,1.1,K.merah)})}
   rc(-300,-130,600,270,K.dus);for(const s of[-1,1])g(s*300,-130,1,s*mix(0,2.4,cl(bk,0,1.1)),()=>po([[0,0],[-s*300,0],[-s*300,-16],[0,-16]],K.du3));rr(-90,-60,180,130,8,K.putih);tx('BALIK',0,6,46,K.merah)});
})};
// 22B — undangan nikah + QR amplop
D.S22B=(t,d)=>{const a=q0('22',3)-SHOT_a('S22B');bg('#f7b9c9','#e58aa4');for(let i=0;i<9;i++)hati((i*151+60)%1080,((i*263+t*-60)%1300+1300)%1300+150,.6+hash(i)*.5,'rgba(255,255,255,.4)');
  const p=out(ph(t,0,.35));kamera(1+.14*io(ph(t,a,.8)),540,mix(780,950,io(ph(t,a,.8))),()=>g(540,mix(1300,770,p),1,mix(.3,-.02,p),()=>{rr(-350,-510,700,1010,30,K.krem);rr(-322,-482,644,954,20);c.lineWidth=8;c.strokeStyle='#d9a441';c.stroke();tx('UNDANGAN NIKAH',0,-410,58,'#a8324f');tx('MANTAN',0,-310,88,K.ink);hati(0,-222,.85,K.merah);tx('YANG BARU',0,-140,70,K.ink);
   const s=back(ph(t,a-.1,.35)),h=1-ph(t,a-.3,.2);if(h>0)g(0,150,h,0,()=>{tx('TURUT MENGUNDANG:',0,0,44,'#a8324f');tx('PARA MANTAN',0,90,64,K.ink)});if(s>0)g(0,170,s,0,()=>{qr(QA,-170,-190,340,null);tx('AMPLOP DIGITAL',0,238,46,'#a8324f')})}))};
// 23 — penutup datar
D.S23=(t,d)=>{kamera(1+.10*io(t/d),540,mix(880,830,io(t/d)),()=>{bg('#5b3f7d','#f08a5d');ci(850,330,90,'#ffd27a');KOTA(-60,1130,t,'#4a3268');rc(-100,1120,1300,900,'#4a7a4e');
  maneh({x:540,y:680+goyang(t,.6,4),s:1.45,mata:'datar',mulut:'datar',kedip:kedip(t),alis:0,depan:true,ki:[[-190,240],[-90,300]],ka:[[190,240],[90,300]]});
  g(540,1130,1,goyang(t,.6,.015),()=>{rr(-170,-120,340,240,16,'#fbe3ea');hati(0,6,1.7,K.merah)});
})};

const SHOT_a=id=>SHOT.find(s=>s.id===id).a;
function susun(tm){TM=tm;B={};tm.baris.forEach(b=>B[b.id]=b);const p=.10,m=(id,a)=>[id,a];
 const L=[m('S01',0),m('S02',q0('02')-p),m('S03',q0('03')-p),m('S04',q0('04')-.06),m('S05',q0('05')-p),m('S06A',q0('06')-p),m('S06B',q0('06',4)-p),m('S07A',q0('07')-p),m('S07B',q0('07',2)-p),m('S07C',q0('07',3)-p),m('S08',q0('08')-p),m('S09',q0('09')-p),m('S10A',q0('10')-p),m('S10B',q0('10',2)-p),m('S11',q0('11')-p),m('S12A',q0('12')-p),m('S12B',q0('12',2)-p),m('S13A',q0('13')-p),m('S13B',q0('13',2)-p),m('S14',q0('14')-.05),m('S15',q0('15')-.06),m('S16A',q0('16')-p),m('S16B',q0('16',2)-p),m('S17',q0('17')-p),m('S18A',q0('18')-p),m('S18B',q0('18',1)-p),m('S19A',q0('19')-p),m('S19B',q0('19',2)-p),m('S20',q0('20')-p),m('S21A',q0('21')-p),m('S21B',q0('21',1)-p),m('S22A',q0('22')-p),m('S22B',q0('22',2)-p),m('S23',q0('23')-p)];
 const bul=x=>Math.round(x*60)/60;SHOT=L.map(([id,a],i)=>({id,a:bul(a),z:bul(i+1<L.length?L[i+1][1]:tm.durasi)}));return SHOT}
async function siapkan(){const j=u=>fetch(u).then(r=>r.json());const q=await j('qr.json');QP=q.paket;QA=q.amplop;susun(await j('timing.json'))}
function gambarS(s,t){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.setLineDash([]);c.clearRect(0,0,W,H);D[s.id](t,s.z-s.a)}
function gambarT(T){const s=SHOT.find(q=>T<q.z)||SHOT[SHOT.length-1];gambarS(s,T-s.a)}
