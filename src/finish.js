// Final picture: soft contact shadows worked out from depth at half size, then a gentle film grade.
import * as THREE from 'three';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const V='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',COMMON='varying vec2 vUv;uniform sampler2D tDepth;uniform mat4 iP;uniform vec2 px;\nvec3 at(vec2 u){float d=textureLod(tDepth,u,0.).x;vec4 p=iP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}\n';
export class FinishPass extends Pass{
 constructor(cam){super();this.cam=cam;this.ao=true;this.rt=new THREE.WebGLRenderTarget(1,1,{depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
  const u=this.u={tDepth:{value:null},iP:{value:cam.projectionMatrixInverse},px:{value:new THREE.Vector2()},P:{value:cam.projectionMatrix},tAO:{value:this.rt.texture},tDiffuse:{value:null},on:{value:1},night:{value:0},warm:{value:0}};
  this.a=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:V,fragmentShader:COMMON+`uniform mat4 P;
   void main(){vec3 p=at(vUv);float z=-p.z;if(z>170.){gl_FragColor=vec4(1.);return;}
   vec3 l=p-at(vUv-vec2(px.x,0.)),r=at(vUv+vec2(px.x,0.))-p,b=p-at(vUv-vec2(0.,px.y)),t=at(vUv+vec2(0.,px.y))-p;vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t));
   float R=mix(.75,2.2,smoothstep(12.,70.,z)),s=min(.5*P[1][1]*R/z,.16),k=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.2832,o=0.;
   for(int i=0;i<9;i++){float f=(float(i)+.6)/9.;float a=k+float(i)*2.39996;vec2 q=vec2(cos(a)*P[0][0]/P[1][1],sin(a))*s*f*sqrt(f);vec3 d=at(vUv+q)-p;float L=length(d);o+=max(0.,dot(n,d)/(L+1e-4)-.09-.0012*z)*smoothstep(1.,.25,L/(R*1.15));}
   gl_FragColor=vec4(vec3(pow(clamp(1.-o/9.*2.1,0.,1.),1.25)),1.);}`}));
  this.b=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:V,fragmentShader:COMMON+`uniform sampler2D tAO,tDiffuse;uniform float on,night,warm;
   void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;
   if(on>.5){float z=at(vUv).z,o=0.,w=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 u=vUv+vec2(x,y)*px*1.35;float q=exp(-abs(at(u).z-z)*7./(1.-z*.12))+1e-3;o+=texture2D(tAO,u).x*q;w+=q;}o/=w;o=mix(o,1.,smoothstep(60.,165.,-z));o=mix(1.,o,1.-.45*smoothstep(.9,2.4,dot(c,vec3(.3333))));c*=mix(vec3(1.),mix(vec3(.10,.045,.035),vec3(1.),o),.92);}
   float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.-.1*(1.-night));c*=mix(vec3(1.),vec3(1.05,1.,.93),warm);
   float L=max(l,1e-4),g=pow(L/.17,.06)*step(L,60.);c*=clamp(g,.6,1.22);
   vec2 v=vUv-.5;c*=1.-dot(v,v)*.42;gl_FragColor=vec4(c,1.);}`}))}
 setSize(w,h){const a=Math.max(1,w>>1),b=Math.max(1,h>>1);this.rt.setSize(a,b);this.u.px.value.set(1/a,1/b)}
 render(r,write,read){this.u.tDepth.value=read.depthTexture;this.u.tDiffuse.value=read.texture;this.u.on.value=this.ao?1:0;if(this.ao){r.setRenderTarget(this.rt);this.a.render(r)}r.setRenderTarget(this.renderToScreen?null:write);this.b.render(r)}
}
