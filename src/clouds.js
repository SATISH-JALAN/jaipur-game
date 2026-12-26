// Fair-weather clouds, marched through properly and kept as a picture of the upper half of the sky.
// The picture is redrawn a strip at a time as the sun moves, so it never costs a whole frame.
import * as THREE from 'three';import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+vec3(.71,.113,.419));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
/** Height above the horizon is stretched so that low, far clouds get most of the picture. */
export const CLOUD_LOOKUP=`uniform sampler2D cMap;uniform float cTurn;vec4 clouds(vec3 n){float e=clamp(n.y,0.,1.);return textureLod(cMap,vec2(atan(n.z,n.x)/6.2831853+.5+cTurn,sqrt(e)),0.);}`;
export function makeClouds(renderer,big){
 const W=big?3072:1536,H=big?1024:512,mk=()=>new THREE.WebGLRenderTarget(W,H,{depthBuffer:false,type:THREE.HalfFloatType,wrapS:THREE.RepeatWrapping,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});let a=mk(),b=mk();
 const u={sun:{value:new THREE.Vector3(0,1,0)},cover:{value:.5},seed:{value:0},strip:{value:new THREE.Vector2(0,1)}},cMap={value:a.texture},cTurn={value:0};
 const q=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:'varying vec2 v;uniform vec2 strip;void main(){v=vec2(mix(strip.x,strip.y,uv.x),uv.y);gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 v;uniform vec3 sun;uniform float cover,seed;${NOISE}
  const float LO=1.3,HI=2.25,R=900.;
  float shape(vec3 p,bool fine){float h=(length(p+vec3(0.,R,0.))-R-LO)/(HI-LO);if(h<0.||h>1.)return 0.;vec3 q=p*1.15+vec3(seed,0.,seed*.7);
   float big=n3(vec3(q.x,0.,q.z)*.27+5.)*.42+n3(vec3(q.x,.3,q.z)*.86+3.1)*.42+n3(vec3(q.x,.7,q.z)*1.9+8.)*.16;float tall=smoothstep(cover,cover+.24,big);              // where clouds stand, and how high they grow
   float prof=smoothstep(0.,.07,h)*(1.-smoothstep(.18+.75*tall*tall,.34+.8*tall*tall,h));if(tall*prof<.02)return 0.;
   float d=n3(q*1.7+7.)*.44+n3(q*3.7)*.27+n3(q*7.9)*.16;if(fine)d+=n3(q*17.)*.13+n3(q*35.)*.085;else d+=.107;
   return clamp((d*(.35+.65*prof)*(.5+.7*tall)-mix(.52,.3,tall)-(1.-prof)*.2)*3.6,0.,1.);}
  void main(){float e=v.y*v.y,a=(v.x-.5)*6.2831853;e=max(e,.012);float c=sqrt(1.-e*e);vec3 d=vec3(cos(a)*c,e,sin(a)*c);
   float bq=R*d.y,t0=-bq+sqrt(bq*bq+2.*R*LO+LO*LO),t1=-bq+sqrt(bq*bq+2.*R*HI+HI*HI);const int N=${big?84:44};float span=min(t1-t0,9.),dt=span/float(N),T=1.,L=0.,A=0.,t=t0+dt*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
   float mu=dot(d,sun),ph=mix(1.+.55*mu*mu,2.6*pow(max(mu,0.),10.)+.9,.45);vec3 s=normalize(vec3(sun.x,max(sun.y,.08),sun.z));
   for(int i=0;i<N;i++){vec3 p=d*t;float k=shape(p,true);if(k>.004){float o=0.,st=.09;vec3 w=p;for(int j=0;j<${big?6:4};j++){w+=s*st;o+=shape(w,j<2)*st;st*=1.7;}
     float h=clamp((length(p+vec3(0.,R,0.))-R-LO)/(HI-LO),0.,1.),be=exp(-o*7.5),li=mix(be,exp(-o*1.7)*.42,.38)*(1.-.45*exp(-k*9.))*ph,g=1.-exp(-k*dt*17.);L+=T*g*li;A+=T*g*(.42+.58*h);T*=1.-g;if(T<.02)break;}t+=dt;}
   float al=1.-T;gl_FragColor=vec4(L,A,0.,al);}`}));
 let at=null,job=-1,parts=big?12:24;const S=new THREE.Vector3(),want={c:.5};
 const strip=(rt,i,n)=>{u.strip.value.set(i/n,(i+1)/n);rt.viewport.set(Math.floor(W*i/n),0,Math.ceil(W/n),H);rt.scissor.copy(rt.viewport);rt.scissorTest=true;const o=renderer.getRenderTarget(),ac=renderer.autoClear;renderer.autoClear=false;renderer.setRenderTarget(rt);q.render(renderer);renderer.setRenderTarget(o);renderer.autoClear=ac};
 return{get rt(){return a},cMap,cTurn,/** all:true draws the whole picture now */update(sun,rain,T,all){cTurn.value=T*.00016;const c=.535-.27*rain;
   if(job<0&&(!at||at.angleTo(sun)>.06||Math.abs(c-want.c)>.04)){S.copy(sun);want.c=c;job=0;if(!at)all=true;at=(at||new THREE.Vector3()).copy(sun)}
   if(job<0)return;u.sun.value.copy(S).applyAxisAngle(new THREE.Vector3(0,1,0),-cTurn.value*6.2831853);u.cover.value=want.c;do{strip(b,job,parts);job++}while(all&&job<parts);if(job>=parts){job=-1;const t=a;a=b;b=t;cMap.value=a.texture}}}
}
