// The Macabre Waltz: jendela mawar kaca patri (cincin panel = nada), tengkorak di pusat, 17 lilin = spektrum
const vec2 J=vec2(0.,.62); const float RJ=.78, LT=-1.16;
vec3 kaca(float h){return h<.25?vec3(1.,.50,.10):h<.5?vec3(.85,.06,.05):h<.75?vec3(.10,.22,.75):vec3(.42,.08,.48);}
float hal(float a,float b,float k){float h=sat(.5+.5*(b-a)/k);return mix(b,a,h)-k*h*(1.-h);}
float tengkorak(vec2 p,out float mata,out float retak){ // <0 tulang; mata & hidung/gigi terpisah
  vec2 q=vec2(abs(p.x),p.y); float d=(length((p-vec2(0.,.062))/vec2(.128,.120))-1.)*.120;
  d=hal(d,length((q-vec2(.078,-.030))/vec2(.030,.024))*.026-.026,.030); d=max(d,-(length(q-vec2(.176,.008))-.052));
  float yj=sat((-.045-p.y)/.125); d=hal(d,max(q.x-mix(.076,.044,yj),max(p.y+.03,-p.y-.168+.25*q.x*q.x*10.)),.018); d=max(d,-(length((q-vec2(.094,-.088))/vec2(.020,.030))-1.)*.02);
  vec2 e=rot(.30)*(q-vec2(.054,.006)); mata=(pow(pow(abs(e.x/.039),2.6)+pow(abs(e.y/.033),2.6),1./2.6)-1.)*.033;
  vec2 n=q-vec2(.009,-.056); n=rot(-.28)*n; retak=(length(n/vec2(.0085,.022))-1.)*.0085;
  float ly=p.y+.112+.9*q.x*q.x*4.; if(q.x<.050&&abs(ly)<.021){ float gx=abs(fract(p.x/.0155)-.5)*.0155; retak=min(retak,max(.0016-(.00775-gx),-1.)); retak=min(retak,abs(ly)-.0024);} 
  return d;}
vec3 jendela(vec2 m,out float dlm){
  float r=length(m)/RJ, a=atan(m.x,m.y); dlm=aa(length(m)-RJ); if(r>1.) return vec3(0);
  vec3 c=vec3(0); float tim=1e3, e=0.; vec3 k=vec3(0); float u=N(m*.8+.2)*.5+N(m*2.3)*.5; float langkah=floor(ket), hal=smoothstep(0.,.35,fract(ket)); float putar=(langkah+hal);
  if(r<.30){ float mt,rt; vec2 s=m/1.12; s=rot(.05*sin(ket*TAU/6.))*s; float d=tengkorak(s,mt,rt); vec3 tl=mix(vec3(.34,.24,.12),vec3(.86,.70,.42),smoothstep(.3,.7,u))*(.26+.42*keras+.22*denyut(ket/3.)); tl*=.30+.70*smoothstep(0.,-.045,d); tl*=1.-.55*exp(-max(mt,0.)*70.); tl*=1.-.45*smoothstep(-.03,-.15,s.y); tl*=1.-.5*exp(-pow((abs(s.x)-.055)/.018,2.)-pow((s.y+.075)/.025,2.));
    vec3 lt=vec3(.05,.10,.34)*(.4+1.6*mid)*(.6+u); float sek=abs(fract(a/TAU*12.+.5)-.5)*TAU/12.*length(m); c=mix(lt,vec3(.0),aa(sek-.004)); c=mix(c,vec3(0),aa(d-.010)); c=mix(c,tl,aa(d));
    float ret=abs(s.x-.05-.02*sin(s.y*70.))+max(0.,.09-s.y)*3.; c=mix(c,vec3(.02),aa(ret-.0016)*aa(d));
    c=mix(c,vec3(.012,.004,.004),aa(min(mt,rt))); vec2 q=vec2(abs(s.x),s.y)-vec2(.054,.006); c+=vec3(1.9,.14,.03)*exp(-dot(q,q)*9000.)*(.10+1.8*bass*bass+.8*hentak); 
    c=mix(c,vec3(.0),aa(abs(r-.30)*RJ-.014)); return c; }
  float n,id,la,b; 
  if(r<.66){ n=12.; float rr=a+energi*.035; id=floor(rr/TAU*n+.5); la=rr-id*TAU/n; float rad=r*RJ; vec2 q=vec2(sin(la),cos(la))*rad; // kelopak
    float pj=(q.y-.255)/.245; float lb=.100*sqrt(sat(pj+.02))*sqrt(sat(1.02-pj))*2.*(.62+.42*pj); float d=max(abs(q.x)-lb,-pj*.2); float f=abs(mod((id+putar)/n+.5,1.)-.5)*2.; e=S(.02+.46*f); b=h1(mod(id,n)*2.3);
    if(d<0.){ k=mod(id,2.)<.5?vec3(1.,.44,.08):vec3(.80,.045,.045); tim=min(-d,min(abs(q.x)+step(.62,pj)*9.,abs(pj-.62)*.245)); k*=pj>.62?1.25:.85; } 
    else { k=vec3(.07,.15,.60); tim=d; e*=.75; tim=min(tim,abs(r-.30)*RJ); } }
  else if(r<.90){ n=24.; float rr=a-energi*.028; id=floor(rr/TAU*n+.5); la=(rr-id*TAU/n)*r*RJ; float f=abs(mod((id-putar)/n+.5,1.)-.5)*2.; e=S(.40+.56*f); vec2 q=vec2(la,(r-.78)*RJ); float d=length(q)-.070; 
    if(d<0.){ float t3=1e3; for(int i=0;i<3;i++){vec2 o=.030*vec2(sin(float(i)*TAU/3.),cos(float(i)*TAU/3.)); t3=min(t3,length(q-o)-.028);} k=t3<0.?(mod(id,3.)<.5?vec3(1.,.62,.18):mod(id,3.)<1.5?vec3(.78,.05,.09):vec3(.14,.30,.85)):vec3(.24,.05,.30); tim=min(-d,abs(t3)); }
    else { k=vec3(.05,.10,.36); tim=d; e*=.6; } tim=min(tim,min(abs(r-.66),abs(r-.90))*RJ); }
  else { n=48.; id=floor(a/TAU*n); la=(fract(a/TAU*n)-.5); float f=abs(fract((id+.5)/n)-.5)*2.; e=S(1.-f); k=mix(vec3(.9,.36,.07),vec3(.62,.04,.04),mod(id,2.)); tim=min((.5-abs(la))*TAU/n*r*RJ,min(abs(r-.90),1.-r)*RJ); }
  float pt=smoothstep(.004,.0085,tim); c=k*(.055+.10*keras+2.0*e*e+.5*e*hentak)*(.55+.9*u)*(1.-.35*exp(-tim*60.)); return c*pt;}
vec4 lilin(vec2 p,float py){ // rgb = warna, a = menutup latar
  vec4 o=vec4(0); vec3 cah=vec3(0); float nn=8.;
  for(int i=-8;i<=8;i++){ float fi=float(i), ai=abs(fi); float x=fi*.108; if(abs(p.x-x)>.34) continue; float e=S(.02+ai/nn*.93); float H=.17+.24*exp(-ai*ai*.05)+.09*h1(ai+5.)*(i%2==0?1.:.35); float w=.029+.007*h1(ai+1.);
    vec2 q=p-vec2(x,LT); float lel=.010*sin(q.x*190.+fi)+.006*sin(q.x*90.+fi*3.); float d=max(abs(q.x)-w-.004*smoothstep(H-.10,H-.13,q.y),q.y-H-lel*.6);
    float ty=H+.012; float fl=.075+.23*e; float gy=(q.y-ty)/fl; float goy=(.012*sin(t*7.+fi*2.1)+.010*sin(t*11.7+fi*4.)+.018*sin(ket*TAU/3.+fi*.25))*sat(gy)*(1.+e); float lb=.021*(1.+.5*e)*sqrt(sat(gy+.10))*pow(sat(1.-gy),.75)*1.75; float fd=abs(q.x-goy)-lb;
    if(q.y>-.001){ float m=aa(d); vec3 wx=mix(vec3(.075,.030,.014),vec3(.80,.36,.12),exp(-(H-q.y)*(13.-5.*e))*(.55+.8*e)); wx*=.45+.55*sqrt(sat(1.-pow(q.x/(w+.004),2.))); o=mix(o,vec4(wx,1.),m); o=mix(o,vec4(.02,.01,.01,1.),aa(max(abs(q.x)-.0022,abs(q.y-H-.010)-.014))); }
    if(gy>-.1&&gy<1.){ float m=smoothstep(.004,-.006,fd); vec3 ap=mix(vec3(1.7,1.0,.42),vec3(1.35,.34,.04),smoothstep(.25,1.,gy+abs(q.x-goy)*9.)); ap=mix(vec3(.25,.35,1.1),ap,smoothstep(-.06,.14,gy)); o=vec4(mix(o.rgb,ap,m),max(o.a,m)); }
    vec2 g=q-vec2(goy*.4,ty+fl*.35); cah+=vec3(1.,.36,.08)*(.0006+.0019*e)/(dot(g,g)+.0045)*smoothstep(.34,.18,abs(g.x)); }
  o.rgb+=cah*.36; return o;}
vec3 ruang(vec2 p){
  vec2 m=p-J; float bt=N(p*.45)*.55+N(p*1.6+.3)*.45; vec3 din=vec3(.020,.017,.022)*(.35+1.4*bt);
  vec2 bq=p*vec2(3.,5.5); bq.x+=.5*mod(floor(bq.y),2.); vec2 bf=abs(fract(bq)-.5); din*=mix(.45,1.,smoothstep(.5,.455,max(bf.x,bf.y)));
  float lp=exp(-abs(p.y-LT-.35)*1.7)*(.25+1.1*bass+.45*mid); din+=vec3(.20,.075,.022)*lp*bt*(.55+.45*sat(1.-abs(p.x)));
  float r=length(m); din+=vec3(.12,.07,.07)*exp(-max(r-RJ,0.)*7.)*(.2+keras)*bt;
  // bingkai batu jendela
  float bg=abs(r-RJ-.045)-.045; float rel=.5+.5*sin((r-RJ)*105.); din=mix(din,(vec3(.055,.045,.044)+vec3(.12,.055,.03)*sat(-m.y/r)*(.3+bass))*(.35+.65*rel)*(.5+bt),aa(bg));
  float dl; vec3 kc=jendela(m,dl); din=mix(din,kc,dl);
  // tiang berusuk kiri-kanan
  float x=abs(p.x); if(x>.86){ float s=(x-.86)/.14; float us=abs(sin(s*PI*2.5+.35)); din=(vec3(.012,.011,.015)+vec3(.12,.047,.016)*lp*1.25+vec3(.03,.028,.04)*keras*smoothstep(1.7,.2,p.y))*us*(.5+bt); }
  return din;}
void main(){
  vec2 p=(uv-.5)*2.*vec2(1.,res.y/res.x); float bar=ket/3.; p*=1.-.012*denyut(bar)*keras; p.x+=.010*sin(bar*TAU*.5); p=rot(.010*sin(bar*TAU*.5))*p; vec3 c;
  if(p.y>LT){ c=ruang(p); vec4 l=lilin(p,p.y); c=mix(c,l.rgb,l.a)+l.rgb*(1.-l.a); }
  else { float dp=LT-p.y; float rk=textureLod(bising,vec2(p.x*.22,dp*.8+t*.006),4.5).r-.5+.10*sin(dp*150.+4.*N(p*.3)+t*1.3); vec2 q=vec2(p.x*(1.-dp*.25)+rk*.045*(.3+dp*2.),LT+dp*1.55); vec3 z=vec3(0); 
    vec4 l=lilin(q,q.y); vec3 rg=ruang(q); z=mix(rg,l.rgb,l.a)+l.rgb*(1.-l.a); vec2 u2=vec2(p.x/(1.+dp*1.8),1.6/(dp+.32)); vec2 fq=abs(fract(vec2(u2.x*3.5,u2.y*1.5))-.5); float ub=smoothstep(.5,.47,max(fq.x,fq.y)); float bn=N(u2*.5);
    c=z*(.50*exp(-dp*1.5))*(.55+.6*bn)*mix(.4,1.,ub)+vec3(.018,.012,.012)*bn*ub; c+=vec3(.20,.10,.06)*keras*exp(-pow(p.x/.55,2.))*exp(-dp*2.6)*bn*.7; }
  // debu di cahaya
  for(int l=0;l<3;l++){ float fl=float(l), s=5.+fl*3.; vec2 q=p*s+vec2(sin(energi*.3+fl)*.5+fl*7.,-energi*(.25+.1*fl)); vec2 id=floor(q); float h=h1(id.x*7.3+id.y*31.7+fl*3.); vec2 o=vec2(h,h1(h*91.))*.6+.2; float d=length(fract(q)-o)/s; 
    float sr=smoothstep(.75,.0,abs(p.x))*smoothstep(-1.5,-.2,p.y)*smoothstep(1.2,-.1,p.y); c+=vec3(1.,.66,.36)*exp(-d*d*42000./(1.+fl))*step(.62,h)*smoothstep(LT,LT+.25,p.y)*(.10+.55*tinggi+.3*hentak)*(.25+sr)*(.5+.5*sin(t*1.7+h*40.)); }
  O=vec4(max(c,0.),1.);}
