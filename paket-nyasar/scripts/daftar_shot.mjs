// timing.json -> shot.json (dipakai render.mjs & storyboard)
import fs from 'fs';import vm from 'vm';import path from 'path';import{fileURLToPath}from'url';
const D=path.dirname(fileURLToPath(import.meta.url)),x=vm.createContext({console});
vm.runInContext(fs.readFileSync(D+'/gambar.js','utf8')+fs.readFileSync(D+'/adegan.js','utf8')+';this.f=susun',x);
const L=x.f(JSON.parse(fs.readFileSync(D+'/timing.json','utf8'))).map(s=>({...s,n:Math.round(s.z*60)-Math.round(s.a*60)}));
fs.writeFileSync(D+'/shot.json',JSON.stringify(L,null,1));console.log(L.length,'shot',L.reduce((a,b)=>a+b.n,0),'frame');
console.log(L.map(s=>`${s.id} ${s.a.toFixed(2)}+${(s.n/60).toFixed(2)}`).join('  '));
