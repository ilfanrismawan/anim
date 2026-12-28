// Alat gambar 2D: warna, bentuk, tokoh, mesin, paket, QR. Semua fungsi murni dari waktu.
let c;
const W=1080,H=1920,PI=Math.PI,TAU=PI*2;
const K={ink:'#171923',krem:'#fff3d6',kuning:'#f6bf3c',kun2:'#d99a1c',merah:'#e8503a',mer2:'#b93423',hijau:'#3fae6a',hij2:'#2a7f4c',mint:'#8fe0b4',biru:'#4d86d8',bir2:'#335fa6',dus:'#d59a5b',du2:'#b57a3e',du3:'#e8b678',kulit:'#f4c9a0',kul2:'#dda577',putih:'#ffffff',abu:'#8b95a7',malam:'#1d2447'};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p,ph=(t,a,d)=>cl((t-a)/d);
const io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2,out=p=>1-Math.pow(1-p,3),masuk=p=>p*p*p;
const back=p=>p<=0?0:p>=1?1:1+2.4*Math.pow(p-1,3)+1.4*Math.pow(p-1,2);
const pop=(t,a,d=.32)=>back(ph(t,a,d));
const hash=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const goyang=(t,f=1,a=1,s=0)=>Math.sin((t*f+s)*TAU)*a;
function g(x,y,s,r,f,sy){c.save();c.translate(x,y);if(r)c.rotate(r);if(s!==1||sy)c.scale(s,sy??s);f();c.restore()}
function bg(a,b){const q=c.createLinearGradient(0,0,0,H);q.addColorStop(0,a);q.addColorStop(1,b);c.fillStyle=q;c.fillRect(-900,-900,W+1800,H+1800)}
function rr(x,y,w,h,r,f){c.beginPath();c.roundRect(x,y,w,h,r);if(f){c.fillStyle=f;c.fill()}}
function rc(x,y,w,h,f){c.fillStyle=f;c.fillRect(x,y,w,h)}
function ci(x,y,r,f,ry){c.beginPath();c.ellipse(x,y,Math.max(0,r),Math.max(0,ry??r),0,0,TAU);c.fillStyle=f;c.fill()}
function gr(p,w,f,tutup){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));if(tutup)c.closePath();c.lineWidth=w;c.strokeStyle=f;c.lineCap='round';c.lineJoin='round';c.stroke()}
function po(p,f){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fillStyle=f;c.fill()}
function lk(a,b,d,w,f){c.beginPath();c.moveTo(...a);c.quadraticCurveTo(b[0],b[1],d[0],d[1]);c.lineWidth=w;c.strokeStyle=f;c.lineCap='round';c.stroke()}
function tx(s,x,y,z,f,al='center',font='Arial Black'){c.font=`${z}px "${font}"`;c.textAlign=al;c.textBaseline='middle';c.fillStyle=f;c.fillText(s,x,y)}
function kamera(z,x,y,f,r=0){c.save();c.translate(W/2,H/2);c.rotate(r);c.scale(z,z);c.translate(-x,-y);f();c.restore()}
function centang(x,y,s,f=K.hijau){if(s<=0)return;g(x,y,s,0,()=>{ci(0,0,80,f);gr([[-36,2],[-10,30],[40,-28]],20,K.putih)})}
function silang(x,y,s,f=K.merah){if(s<=0)return;g(x,y,s,0,()=>{ci(0,0,70,f);gr([[-26,-26],[26,26]],20,K.putih);gr([[26,-26],[-26,26]],20,K.putih)})}
function panah(x1,y1,x2,y2,w,f){const a=Math.atan2(y2-y1,x2-x1),k=w*1.9;if(Math.hypot(x2-x1,y2-y1)<4)return;gr([[x1,y1],[x2-Math.cos(a)*k*.8,y2-Math.sin(a)*k*.8]],w,f);g(x2,y2,1,a,()=>po([[0,0],[-k*1.25,-k*.85],[-k*1.25,k*.85]],f))}
function hati(x,y,s,f,retak){g(x,y,s,0,()=>{c.beginPath();c.moveTo(0,34);c.bezierCurveTo(-70,-14,-36,-62,0,-26);c.bezierCurveTo(36,-62,70,-14,0,34);c.fillStyle=f;c.fill();if(retak)gr([[2,-28],[-10,-10],[8,4],[-4,32]],7,retak)})}

// ---- tokoh. Kepala di (0,0) r=100; badan 90..370; kaki sampai 600. tangan: [siku],[telapak]
function orang(o){g(o.x,o.y,o.s??1,o.r??0,()=>{
  const bj=o.baju??K.kuning,bj2=o.baju2??K.kun2,kl=o.kulit??K.kulit;
  if(o.rambut==='panjang'){rr(-122,-90,244,330,100,o.wr??'#6b3a2a')}
  if(o.kaki!==false){rc(-78,350,66,220,o.celana??'#3f5f96');rc(12,350,66,220,o.celana??'#3f5f96');rr(-96,555,90,46,22,K.krem);rr(6,555,90,46,22,K.krem)}
  const tg=(q,sis)=>{if(!q)return;lk([sis*96,150],q[0],q[1],58,q[2]??bj2);ci(q[1][0],q[1][1],34,kl)};
  if(!o.depan)(tg(o.ki,-1),tg(o.ka,1));
  rc(-26,70,52,50,K.kul2);rr(-118,104,236,280,[80,80,34,34],bj);if(o.badan)rc(-118,300,236,900,bj);else rr(-118,320,236,64,[0,0,34,34],bj2);
  if(o.rambut==='maneh'){rr(-64,96,128,44,22,bj2);gr([[-24,140],[-24,196]],7,K.krem);gr([[24,140],[24,196]],7,K.krem)}
  ci(-100,8,20,K.kul2);ci(100,8,20,K.kul2);ci(0,0,100,kl);
  // rambut
  const h=o.wr??K.ink;
  if(o.rambut==='maneh'){c.beginPath();c.arc(0,-8,106,PI*1.02,PI*1.98);c.quadraticCurveTo(60,-66,10,-58);c.quadraticCurveTo(-60,-54,-106,-6);c.fillStyle=h;c.fill();g(10,-104,1,-.12,()=>rr(-62,-26,124,50,25,h));
    c.beginPath();c.arc(0,-6,122,PI*1.04,PI*1.96);c.lineWidth=16;c.strokeStyle='#5a4b8c';c.stroke();rr(-138,-34,38,84,18,'#7b68c4');rr(100,-34,38,84,18,'#7b68c4')}
  else if(o.rambut==='asep'){c.beginPath();c.arc(0,-4,104,PI*1.15,PI*1.85);c.closePath();c.fillStyle=h;c.fill();for(let i=-3;i<=3;i++)po([[i*28-24,-74],[i*32+4,-148+Math.abs(i)*16],[i*28+24,-74]],h)}
  else if(o.rambut==='panjang'){c.beginPath();c.arc(0,-6,110,PI,TAU);c.quadraticCurveTo(70,-60,-10,-66);c.quadraticCurveTo(-80,-50,-110,-6);c.fillStyle=o.wr??'#6b3a2a';c.fill()}
  else if(o.rambut==='helm'){c.beginPath();c.arc(0,-10,116,PI,TAU);c.closePath();c.fillStyle=o.whelm??K.merah;c.fill();rr(-124,-22,248,24,12,K.ink)}
  wajah(o);
  if(o.depan)(tg(o.ki,-1),tg(o.ka,1));
})}
function wajah(o){const lx=(o.lihat?.[0]??0)*12,ly=(o.lihat?.[1]??0)*10,m=o.mata??'titik',kd=o.kedip??0;
  for(const s of[-1,1]){const x=s*38+lx,y=6+ly;
    if(m==='lebar'){ci(x,y,27,K.putih);ci(x+lx*.5,y+ly*.5,11,K.ink)}
    else if(m==='datar'){ci(x,y,17,K.ink);rc(x-24,y-24,48,21,o.kulit??K.kulit);gr([[x-20,y-3],[x+20,y-3]],7,K.ink)}
    else if(m==='senang'){c.beginPath();c.arc(x,y+8,18,PI*1.1,PI*1.9);c.lineWidth=9;c.strokeStyle=K.ink;c.lineCap='round';c.stroke()}
    else{ci(x,y,14,K.ink,Math.max(2,17*(1-kd)));if(kd<.4)ci(x+5,y-6,4.5,K.putih)}
    const al=o.alis??0;gr([[x-18,y-37-al*s*9],[x+18,y-37+al*s*9]],9,K.ink)}
  if(o.pipi!==false)for(const s of[-1,1]){c.globalAlpha=.35;ci(s*66+lx*.6,38+ly,16,K.merah,11);c.globalAlpha=1}
  const mx=lx,my=52+ly,b=o.buka??1;
  switch(o.mulut??'senyum'){
    case'senyum':c.beginPath();c.arc(mx,my-14,24,.25*PI,.75*PI);c.lineWidth=8;c.strokeStyle=K.ink;c.lineCap='round';c.stroke();break;
    case'sedih':c.beginPath();c.arc(mx,my+20,22,1.25*PI,1.75*PI);c.lineWidth=8;c.strokeStyle=K.ink;c.lineCap='round';c.stroke();break;
    case'datar':gr([[mx-20,my],[mx+20,my]],8,K.ink);break;
    case'o':ci(mx,my+4,15*b,K.ink,20*b);break;
    case'teriak':rr(mx-38,my-18,76,30+34*b,30,K.ink);rr(mx-22,my+22*b,44,14,7,K.merah);break;
    case'tawa':c.beginPath();c.arc(mx,my-10,32,0,PI);c.closePath();c.fillStyle=K.ink;c.fill();break}
}
// ---- Mesin gudang: kepala pemindai bermata satu di lengan gantung
function mesin(o){g(o.x,o.y,o.s??1,0,()=>{
  if(o.lengan!==false){rc(-26,-900,52,800,'#39506b');for(let i=0;i<8;i++)rc(-26,-860+i*96,52,14,'#50708f')}
  g(0,0,1,o.r??0,()=>{
    rr(-200,-120,400,250,56,'#d8e0ea');rr(-200,70,400,60,[0,0,56,56],'#aebaca');rr(-224,-50,30,100,12,K.merah);rr(194,-50,30,100,12,K.merah);
    rr(-150,-92,300,150,46,K.ink);
    const lx=(o.lihat?.[0]??0)*56,ly=(o.lihat?.[1]??0)*18,y=-17,m=o.mata??'biasa',w=o.warna??'#ff6a4d';
    if(m==='pusing'){c.beginPath();for(let i=0;i<60;i++){const a=i*.32+o.t*9,q=i*.95;c.lineTo(Math.cos(a)*q,y+Math.sin(a)*q)}c.lineWidth=9;c.strokeStyle=w;c.stroke()}
    else if(m==='senang'){c.beginPath();c.arc(0,y+22,44,PI*1.1,PI*1.9);c.lineWidth=16;c.strokeStyle='#6df0a0';c.lineCap='round';c.stroke()}
    else if(m==='cinta')hati(0,y+4,1.05+goyang(o.t,2,.1),'#ff6a8d');
    else{ci(lx,y+ly,m==='lebar'?56:46,w);ci(lx*1.15,y+ly,m==='lebar'?20:24,K.ink);ci(lx*1.15+12,y+ly-14,9,K.putih)}
    if(o.bicara){const b=Math.abs(Math.sin(o.t*17))*.8+.2;rr(-60,88-14*b,120,28*b+4,8,K.ink)}else rr(-60,94,120,9,4,'#6d7a8c');
  })})}
function laser(x,y,x1,x2,y2,al=.35){c.globalAlpha=al;const q=c.createLinearGradient(0,y,0,y2);q.addColorStop(0,'#ff6a4d');q.addColorStop(1,'#ff2d1a');po([[x-20,y],[x+20,y],[x2,y2],[x1,y2]],q);c.globalAlpha=1}
// ---- Paket dus; label digambar di kotak 0..1
function paket(o,label){g(o.x,o.y,o.s??1,o.r??0,()=>{const w=o.w??480,h=o.h??440;
  po([[-w/2,-h/2],[-w/2+60,-h/2-64],[w/2+60,-h/2-64],[w/2,-h/2]],K.du3);po([[w/2,-h/2],[w/2+60,-h/2-64],[w/2+60,h/2-64],[w/2,h/2]],K.du2);
  rc(-w/2,-h/2,w,h,K.dus);po([[-46,-h/2],[14,-h/2-64],[74,-h/2-64],[34,-h/2]],'#f0d9ae');rc(-46,-h/2,80,58,'#f0d9ae');
  if(label)label()})}
function ban(y,t,v=260,tinggi=120){rc(-400,y,W+800,tinggi,'#28323f');rc(-400,y,W+800,20,'#4b5a6d');const k=(t*v)%130;for(let i=-4;i<14;i++)g(i*130+k,y+70,1,0,()=>{ci(0,0,34,'#4b5a6d');ci(0,0,14,'#28323f')});rc(-400,y+tinggi,W+800,800,'#1a222c')}
function gudang(t){bg('#1f5a66','#133a45');for(let i=0;i<3;i++){const x=i*430-110;rc(x,300,330,820,'#184a55');for(let j=0;j<4;j++){rc(x,440+j*190,330,16,'#0f343d');for(let k=0;k<3;k++){const z=70+hash(i*9+j*3+k)*30;rc(x+18+k*104,440+j*190-z,84,z,['#3a6f73','#2f6268','#457a78'][(i+j+k)%3])}}}
  for(let i=0;i<2;i++){const x=250+i*560;c.globalAlpha=.10;po([[x-50,150],[x+50,150],[x+270,1130],[x-270,1130]],'#fff2b0');c.globalAlpha=1;rr(x-80,120,160,34,17,'#ffe9a3')}}
// ---- QR
const N=29;
const finder=(r,q)=>{for(const[a,b]of[[0,0],[0,22],[22,0]])if(r>=a&&r<a+7&&q>=b&&q<b+7)return 1+(a?2:0)+(b?1:0);return 0};
const format=(r,q)=>(r===8&&(q<6||q===7||q===8||q>=21))||(q===8&&(r<6||r===7||r>=22));
function qr(M,x,y,sz,f,bgc=K.putih){const u=sz/N;if(bgc){rr(x-u*3.2,y-u*3.2,sz+u*6.4,sz+u*6.4,u*1.2,bgc)}
  for(let r=0;r<N;r++)for(let q=0;q<N;q++){let v=M[r][q],w=K.ink,s=1;if(f){const z=f(r,q,v);if(z===null)continue;if(z){v=z.v??v;w=z.w??w;s=z.s??1}}if(!v||s<=0)continue;const e=s===1?.6:0;c.fillStyle=w;c.fillRect(x+(q+.5-s/2)*u,y+(r+.5-s/2)*u,u*s+e,u*s+e)}}
function noda(x,y,r,s,f=K.merah){if(s<=0)return;g(x,y,s,0,()=>{c.beginPath();for(let i=0;i<=40;i++){const a=i/40*TAU,k=r*(1+.16*Math.sin(a*5+1)+.08*Math.sin(a*9));c.lineTo(Math.cos(a)*k,Math.sin(a)*k)}c.fillStyle=f;c.fill();for(let i=0;i<5;i++){const a=i*1.3+.4;ci(Math.cos(a)*r*1.32,Math.sin(a)*r*1.32,r*(.07+.05*hash(i)),f)}c.globalAlpha=.4;ci(-r*.3,-r*.35,r*.24,'#ff9a6b',r*.13);c.globalAlpha=1})}
const LEBAR=(()=>{const a=[];let x=0,i=0;while(x<1){const w=[1,1,2,3,1,2,1,4][Math.floor(hash(i+3)*8)]/95;a.push([x,Math.min(w,1-x),i%2===0]);x+=w;i++}return a})();
function barcode(x,y,w,h,f=K.ink){for(const[a,b,k]of LEBAR)if(k)rc(x+a*w,y,b*w,h,f)}
function ceker(x,y,s,r,f){g(x,y,s,r,()=>{gr([[0,20],[0,-30]],9,f);gr([[0,-4],[-24,-26]],9,f);gr([[0,-4],[24,-26]],9,f)})}
function ayam(x,y,s,t){const j=Math.abs(Math.sin(t*9))*12;g(x,y-j,s,0,()=>{gr([[-14,50],[-18+goyang(t,3,8),92]],9,'#e79a2b');gr([[16,50],[18-goyang(t,3,8),92]],9,'#e79a2b');ci(0,8,64,K.krem,52);po([[-50,0],[-104,-46],[-80,18]],K.krem);ci(50,-48,34,K.krem);ci(36,-86,13,K.merah);ci(54,-90,14,K.merah);ci(60,-52,6,K.ink);po([[80,-54],[112,-42],[80,-34]],'#e79a2b');ci(74,-22,10,K.merah,15)})}
function kucing(x,y,s,t){g(x,y,s,0,()=>{const w='#e98a3a';lk([80,60],[150,40],[130,-40+goyang(t,1.6,16)],26,w);ci(0,50,92,w,70);ci(-30,-30,64,w);po([[-84,-52],[-78,-116],[-42,-84]],w);po([[-18,-86],[18,-116],[24,-50]],w);gr([[-70,-46],[-44,-34]],9,K.ink);gr([[10,-46],[-16,-34]],9,K.ink);ci(-54,-24,9,K.ink);ci(-6,-24,9,K.ink);rr(-50,-8,40,24,12,K.ink);po([[-46,-8],[-40,4],[-34,-8]],K.putih);po([[-26,-8],[-20,4],[-14,-8]],K.putih);gr([[-20,110],[-20,130]],28,w);gr([[30,110],[30,130]],28,w)})}
function mangkok(x,y,s,t){g(x,y,s,0,()=>{ci(0,-10,120,K.merah,30);for(let i=0;i<4;i++)ci(-66+i*44,-14+goyang(t??0,2,3,i*.3),20,['#ffd9a0','#f3a13c','#fff3d6','#ffd9a0'][i],12);c.beginPath();c.moveTo(-122,-10);c.quadraticCurveTo(-90,110,0,110);c.quadraticCurveTo(90,110,122,-10);c.closePath();c.fillStyle=K.krem;c.fill();gr([[-108,30],[108,30]],12,K.biru);if(t!==null)for(let i=0;i<3;i++){c.globalAlpha=.45;const y0=-60-((t*60+i*40)%110);lk([-50+i*50,y0+30],[-30+i*50+goyang(t,1,14,i),y0],[-50+i*50,y0-34],10,K.putih);c.globalAlpha=1}})}
function hp(x,y,s,r,isi){g(x,y,s,r,()=>{rr(-130,-250,260,500,40,K.ink);rr(-114,-232,228,464,28,'#eaf2ff');if(isi)isi()})}
