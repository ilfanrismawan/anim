#version 330
uniform vec2 res; uniform float t, keras, bass, mid, tinggi, hentak, ket, energi, akhir; uniform sampler2D spek, wave, bising;
in vec2 uv; out vec4 O;
#define PI 3.14159265
#define TAU 6.2831853
float sat(float x){return clamp(x,0.,1.);} 
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);} 
float h1(float n){return fract(sin(n*127.1)*43758.5453);} 
float S(float x){return texture(spek,vec2(clamp(x,.011,.989),.5)).r;}
float W(float x){return texture(wave,vec2(clamp(x,.002,.998),.5)).r;}
float N(vec2 p){return texture(bising,p).r;}   // fbm yang sudah dipanggang, bisa diulang
float NL(vec2 p){return textureLod(bising,p,1.5).r;}
float aa(float d){return smoothstep(.0016,-.0016,d);} 
float denyut(float k){float f=fract(k);return exp(-5.*f)*smoothstep(0.,.06,f);} 
float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*sat(dot(q,d)/dot(d,d)));}
