// node render.mjs still 1.2,3.4   -> ../qa/still/*.png  |  node render.mjs final [S01,S02|semua] [pekerja]
import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';import{spawn}from'child_process';import{fileURLToPath}from'url';
const D=path.dirname(fileURLToPath(import.meta.url)),R=path.join(D,'..'),[,,mode,arg='semua',np='3']=process.argv;
try{os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL)}catch{} // PC tetap lancar saat render
const CH=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'].find(fs.existsSync);
fs.mkdirSync(R+'/qa/still',{recursive:true});fs.mkdirSync(R+'/renders/final',{recursive:true});
const enc={},kerja=[];let sisa=0,gagal=false;
const isi=q=>new Promise(r=>{const a=[];q.on('data',d=>a.push(d));q.on('end',()=>r(Buffer.concat(a)))});
const tulis=e=>{while(e.buf.has(e.next)){e.ff.stdin.write(e.buf.get(e.next));e.buf.delete(e.next++)}};
const srv=http.createServer(async(q,s)=>{const u=new URL(q.url,'http://x'),id=u.searchParams.get('id');
 if(q.method==='GET'){const f=path.join(D,path.basename(u.pathname));if(!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript':f.endsWith('json')?'application/json':'text/html'});return s.end(fs.readFileSync(f))}
 const b=await isi(q);
 if(u.pathname==='/still')fs.writeFileSync(`${R}/qa/still/${(+u.searchParams.get('t')).toFixed(2).padStart(6,'0')}.png`,b);
 if(u.pathname==='/mulai'){const o=`${R}/renders/final/${id}.mp4`;const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','60','-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-r','60',o],{stdio:['pipe','inherit','inherit']});enc[id]={ff,buf:new Map(),next:0,n:+u.searchParams.get('n'),t:Date.now()}}
 if(u.pathname==='/f'){const e=enc[id];e.buf.set(+u.searchParams.get('i'),b);tulis(e)}
 if(u.pathname==='/tutup'){const e=enc[id];const kode=await new Promise(r=>{e.ff.on('close',r);e.ff.stdin.end()});if(kode||e.next!==e.n)gagal=true;console.log(id,e.next+'/'+e.n,'frame',((Date.now()-e.t)/1000).toFixed(1)+'s',kode?'GAGAL':'')}
 if(u.pathname==='/galat'){console.log('GALAT',b.toString());gagal=true;s.end();return beres()}
 s.end();if(u.pathname==='/selesai'&&--sisa===0)beres()});
function beres(){kerja.forEach(p=>p.kill());srv.close();setTimeout(()=>{prof.forEach(d=>{try{fs.rmSync(d,{recursive:true,force:true})}catch{}});process.exit(gagal?1:0)},800)}const prof=[];
srv.listen(0,'127.0.0.1',()=>{const pt=srv.address().port;let q=[];
 if(mode==='still')q=['still='+arg];else{const L=JSON.parse(fs.readFileSync(D+'/shot.json')).filter(x=>arg==='semua'||arg.split(',').includes(x.id)).sort((a,b)=>b.n-a.n);const w=Array.from({length:Math.min(+np,L.length)},()=>({n:0,id:[]}));for(const x of L){w.sort((a,b)=>a.n-b.n);w[0].n+=x.n;w[0].id.push(x.id)}q=w.map(x=>'shots='+x.id.join(','))}
 sisa=q.length;q.forEach((x,i)=>{const pr=fs.mkdtempSync(path.join(os.tmpdir(),'pn-'));prof.push(pr);kerja.push(spawn(CH,['--headless=new','--no-first-run','--disable-background-timer-throttling','--disable-renderer-backgrounding','--user-data-dir='+pr,`http://127.0.0.1:${pt}/render.html?${x}`],{stdio:'ignore'}))})});
