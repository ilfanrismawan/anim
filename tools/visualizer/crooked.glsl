// The Crooked Waltz: mawar hitam di depan bulan, mahkota duri = spektrum, paranada miring = gelombang
const vec2 B=vec2(0.,.42);
vec3 langit(vec2 p,out float awan){
  vec2 q=p*.17+vec2(t*.0035,0.); vec2 w=vec2(N(q+.3),N(q*1.3+vec2(.7,t*.002)))-.5;
  float a=N(q+w*.22+vec2(t*.004,0.)), b=N(q*2.1-w*.3+vec2(t*.009,.4)); awan=smoothstep(.28,.78,a*.7+b*.36);
  float d=length(p-B), cah=exp(-d*1.35)*(.55+.75*keras);
  vec3 c=mix(vec3(.006,.011,.013),vec3(.030,.046,.044),awan); c+=mix(vec3(.10,.14,.115),vec3(.50,.56,.42),awan)*cah*(.10+.42*awan);
  return c;}
float lancip(vec2 p,float w,float y0){ // lengkung gotik: <0 di dalam bukaan
  if(p.y<y0) return abs(p.x)-w; float R=w*1.9; vec2 q=vec2(abs(p.x)+R-w,p.y-y0); return length(q)-R;}
vec4 mawar(vec2 p){ // rgb, alfa
  vec4 o=vec4(0); float r=length(p); if(r>.62) return o; float a0=atan(p.y,p.x);
  for(int i=0;i<11;i++){ float k=float(i)/10., e=S(.04+k*.8); float s=mix(.40,.045,pow(k,.8))*(1.+.17*e+.05*bass);
    float n=i<4?5.:(i<8?4.:3.); float a=a0+float(i)*2.4+energi*.10*mix(1.,-1.6,k)+k*.5*sin(ket*TAU/3.);
    float c=abs(cos(a*n*.5)); float R=s*(.74+.26*pow(c,.55))+.010*sin(a*3.+float(i)); 
    float d=r-R, m=aa(d); if(m<=0.) {o.rgb*=1.-.0*d; continue;}
    float dalam=sat(-d/(s*.55)); float urat=.55+.9*NL(vec2(a0/PI*2.+k,r*.9+k));
    vec3 col=mix(vec3(.075,.006,.012),vec3(.006,.001,.003),pow(dalam,.55))*urat;
    float tepi=exp(-abs(d+.006)*mix(120.,190.,k)); float sisi=.35+.65*sat(dot(normalize(p+1e-4),normalize(vec2(-.5,.85)))*.5+.5);
    col+=tepi*sisi*mix(vec3(.30,.13,.12),vec3(.95,.07,.05),sat(e*1.2))*(.22+1.0*e*e);
    col*=mix(.35,1.,smoothstep(0.,.05,abs(cos(a*n*.5))));
    o=vec4(mix(o.rgb*1.,col,m),max(o.a,m)); 
    float ring=smoothstep(.05,.0,d)*(1.-m); o.rgb*=1.-.45*ring; }
  return o;}
void main(){
  vec2 P=(uv-.5)*2.*vec2(1.,res.y/res.x); float bar=ket/3.; float ay=sin(bar*TAU*.5), miring=.050*ay+.022*denyut(ket/3.);
  P*=1.-.018*denyut(bar)*keras; vec2 p=rot(miring)*P; p.x+=.018*ay; vec2 m=p-B; float r=length(m), a=atan(m.x,m.y);
  float aw; vec3 c=langit(p,aw);
  // bulan
  float Rb=.60; float bd=aa(r-Rb); vec2 mq=rot(.4)*m; float kawah=N(mq*.33+.2)*.65+N(mq*.9+.6)*.35;
  vec3 bul=mix(vec3(.30,.33,.27),vec3(.86,.83,.64),smoothstep(.25,.72,kawah))*(.26+.24*keras+.10*denyut(bar)); bul*=1.-.45*pow(r/Rb,5.);
  float tirai=smoothstep(.45,1.,aw)*.55; c=mix(c,mix(bul,c*1.25,tirai),bd);
  c+=vec3(.60,.62,.42)*exp(-max(r-Rb,0.)*7.)*(1.-bd)*(.10+.22*keras);
  // mahkota duri: cermin kiri-kanan, bengkok makin ke ujung
  float n=84., bk=r-Rb-.03; if(bk>-.05&&bk<.75){ float bel=.55*bk*(1.+.6*sin(ket*TAU/6.)); float an=a+bel+.35*bk*sin(a*5.+energi*.6);
    float id=floor(an/TAU*n+.5), la=(an-id*TAU/n)*r; float f=abs(mod(id/n+.5,1.)-.5)*2.; float e=S(pow(1.-f,1.15)); float acak=.72+.5*h1(mod(id,n)+3.);
    float H=.022+.40*e*acak; float y=bk/H; float w=.0135*(1.-sat(y))*(1.+.5*e); float d=max(abs(la)-w,max(-bk,bk-H));
    vec3 dc=mix(vec3(.34,.012,.012),vec3(1.25,.20,.07),sat(y*.9)*e+.25*hentak); c=mix(c,dc*(.30+1.0*e),aa(d)); 
    c+=vec3(.9,.10,.05)*e*e*exp(-abs(la)*70.)*smoothstep(H*1.35,0.,bk)*step(0.,bk)*.22; }
  float cin=abs(r-Rb-.022)-.0035; c=mix(c,vec3(.70,.14,.09)*(.5+bass*1.5),aa(cin));
  // tangkai mawar yang bengkok + duri + daun
  { float y=p.y-B.y; if(y<0.){ float kx=.10*sin(y*2.6+.4)*smoothstep(0.,-.5,y)+.03*sin(y*6.+energi*.5)*smoothstep(0.,-.8,y)+.02*ay*y; float x=p.x-kx; float w=.017+.006*sin(y*9.);
      float gy=fract(-y*4.6), gi=floor(-y*4.6); float sg=h1(gi)>.5?1.:-1.; float du=max(abs(gy-.5+.18*x*sg/.05)*.217-.020*(1.-sat(x*sg/.075)),abs(x-sg*.037)-.038);
      float d=min(abs(x)-w,du); float L=sat(.5-x/w*.5); c=mix(c,mix(vec3(.006,.012,.008),vec3(.10,.15,.09),pow(L,2.)*aa(abs(x)-w)*.9),aa(d));
      for(int i=0;i<3;i++){ float fi=float(i), s2=i%2==0?1.:-1.; vec2 o=vec2(.10*sin((-.72-fi*.34)*2.6+.4),-.72-fi*.34); vec2 q=rot(s2*(1.05+.10*sin(ket*TAU/3.+fi)))*(vec2(p.x,y)-o); 
        float lx=q.y/.30; float ld=abs(q.x)-.075*sqrt(max(lx,0.))*(1.-lx)*2.*(1.+.08*abs(sin(lx*34.))); if(lx<0.||lx>1.) ld=.1; float ur=exp(-abs(q.x)*260.)+.5*exp(-abs(fract(lx*7.+abs(q.x)*16.)-.5)*22.);
        c=mix(c,vec3(.016,.030,.020)+vec3(.05,.085,.05)*(ur*.6+.5*step(0.,q.x)),aa(ld)); } } }
  vec4 mw=mawar(m); c=mix(c,mw.rgb,mw.a);
  // paranada miring: 5 senar, tiap senar bergetar oleh gelombang asli
  { vec2 q=rot(-.13)*(p-vec2(0.,-.98)); float jepit=smoothstep(1.15,.2,abs(q.x)); 
    for(int i=0;i<5;i++){ float fi=float(i)-2.; float am=.030+.055*S(.12+.17*float(i)); float y=fi*.070+.05*sin(q.x*2.2+energi*.55+fi*.12)+am*W(.5+q.x*(.30+.03*fi))*jepit*(.4+keras);
      float d=abs(q.y-y); float px=2./res.x; float g=smoothstep(px*2.2,px*.6,d*.75); c=mix(c,vec3(.80,.62,.36)*(.28+.8*S(.12+.17*float(i))),g*.9); c+=vec3(.8,.42,.18)*exp(-d*75.)*.17*(.3+S(.12+.17*float(i))); } }
  // kelopak jatuh
  for(int i=0;i<22;i++){ float fi=float(i), z=.5+.9*h1(fi+9.); float u=fract(h1(fi*1.7)+energi*.045*z); vec2 o=vec2((h1(fi*3.1)-.5)*2.3+.18*sin(u*11.+fi),1.95-3.9*u); vec2 q=p*1.-o; if(dot(q,q)>.012) continue;
    q=rot(u*16.*(h1(fi)-.5)+fi)*q; q.y/=.30+.65*abs(sin(u*21.+fi*2.)); float d=length(q-vec2(0.,.35*abs(q.x)))-.026*z; vec3 k=mix(vec3(.05,.003,.006),vec3(.40,.02,.025),sat(.5+q.y*18.)); c=mix(c,k*(.7+.9*hentak),aa(d)*.95); }
  // kabut + lengkung reruntuhan (paralaks: miring lebih sedikit)
  float kb=N(p*vec2(.16,.30)+vec2(t*.012,.1))*N(p*vec2(.3,.4)-vec2(t*.008,.3)); c+=vec3(.07,.095,.085)*kb*smoothstep(-.7,-1.8,p.y)*(.7+.8*keras);
  vec2 g=rot(miring*.35-.018)*P; float tk=N(g*.55)*.5+N(g*1.7+.3)*.5; float d=lancip(g-vec2(0.,0.),.90+.03*(tk-.5),.55)+.05*(N(g*.9+.1)-.5);
  float bt=aa(-d); vec3 bat=vec3(.020,.025,.024)*(.4+1.3*tk); float rim=exp(-max(d,0.)*26.); bat+=vec3(.24,.29,.21)*rim*tk*(.35+.7*keras)*smoothstep(-1.9,.6,g.y);
  float blok=min(abs(fract(g.y*3.2)-.5),1.); bat*=mix(.45,1.,smoothstep(.0,.035,abs(blok-.5+.0)));
  c=mix(c,bat,bt); O=vec4(max(c,0.),1.);}
