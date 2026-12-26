// Age and dirt, drawn once into tiles that repeat: cracks, stains, small litter and the edges of peeling paint.
import * as THREE from 'three';import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const H=`float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}vec2 h22(vec2 p){return vec2(h2(p),h2(p+71.7));}
 float n2(vec2 p,float P){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h2(mod(i,P)),h2(mod(i+vec2(1,0),P)),f.x),mix(h2(mod(i+vec2(0,1),P)),h2(mod(i+vec2(1,1),P)),f.x),f.y);}
 float fb(vec2 u,float P,int o){float s=0.,a=.5;for(int i=0;i<o;i++){s+=a*n2(u*P,P);P*=2.;a*=.52;}return s;}
 /** Distance to the nearest border between random cells: a network of cracks. */
 vec2 net(vec2 u,float P){vec2 p=u*P,i=floor(p),f=fract(p),m,r;float d=8.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=h22(mod(i+g,P)),q=g+o-f;float k=dot(q,q);if(k<d){d=k;r=q;m=g;}}float e=8.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 g=m+vec2(x,y),o=h22(mod(i+g,P)),q=g+o-f;if(dot(r-q,r-q)>1e-5)e=min(e,dot(.5*(r+q),normalize(q-r)));}return vec2(e,h2(mod(i+m,P)));}`;
export function bakeGrime(renderer,N=2048){
 const rt=new THREE.WebGLRenderTarget(N,N,{depthBuffer:false,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter,wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping,anisotropy:8});
 const q=new FullScreenQuad(new THREE.ShaderMaterial({depthTest:false,depthWrite:false,blending:THREE.NoBlending,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 v;${H}
  void main(){vec2 w=vec2(fb(v,8.,5),fb(v+.37,8.,5))-.5;
   // R: long cracks with finer crazing beside them, broken up so they start and stop
   vec2 a=net(v+w*.10,5.),b=net(v+w*.05+.13,19.);float br=smoothstep(.42,.56,fb(v+.61,4.,4)),cr=(1.-smoothstep(.004,.016+.012*w.x,a.x))*br+.75*(1.-smoothstep(.02,.06,b.x))*smoothstep(.56,.66,fb(v+.23,6.,4));
   // G: soft stains with darker rims, and round drips of oil and tea
   float st=fb(v+w*.12,5.,6),sp=0.;for(int k=0;k<3;k++){float P=k==0?7.:k==1?13.:29.;vec2 p=v*P,i=floor(p);vec2 c=h22(mod(i,P)+float(k)*17.)*.5+.25;float r=(.07+.16*h2(mod(i,P)+9.+float(k)))*step(.58,h2(mod(i,P)+31.*float(k)+3.));float d=length(fract(p)-c+w*.5);sp=max(sp,(1.-smoothstep(r*.55,r+.02,d))*step(.001,r));}
   // B: grit, and bigger scraps: leaves, paper, wrappers. The value says which.
   float li=0.;{float P=22.;vec2 p=v*P,i=floor(p);float id=h2(mod(i,P)+5.);vec2 c=h22(mod(i,P)+2.)*.6+.2,d=fract(p)-c;float t=id*40.;d=mat2(cos(t),-sin(t),sin(t),cos(t))*d;float e=id<.5?length(d*vec2(1.,2.6))-.10:max(abs(d.x)*.75,abs(d.y))-.055;if(h2(mod(i,P)+77.)>.8)li=(1.-smoothstep(-.015,.01,e))*(.45+.55*fract(id*7.));}
   {float P=190.;vec2 p=v*P,i=floor(p);float id=h2(mod(i,P)+1.);if(id>.93)li=max(li,.3*(1.-smoothstep(.12,.3,length(fract(p)-.5))));}
   // A: how likely the paint is to have come away here
   float pe=fb(v+w*.08,7.,7)*.72+fb(v+.5,31.,3)*.28;
   gl_FragColor=vec4(clamp(cr,0.,1.),clamp(st*.78+sp*.3,0.,1.),li,clamp((pe-.5)*2.2+.5,0.,1.));}`}));
 const o=renderer.getRenderTarget();renderer.setRenderTarget(rt);q.render(renderer);renderer.setRenderTarget(o);q.dispose();return rt.texture}
