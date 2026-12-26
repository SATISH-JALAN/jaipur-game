// Final picture: soft contact shadows worked out from depth at half size, then a gentle film grade.
import * as THREE from 'three';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const V='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',COMMON='varying vec2 vUv;uniform sampler2D tDepth;uniform mat4 iP;uniform vec2 px;\nvec3 at(vec2 u){float d=textureLod(tDepth,u,0.).x;vec4 p=iP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}\n';
export class FinishPass extends Pass{
 constructor(cam){super();this.cam=cam;this.ao=true;this.rt=new THREE.WebGLRenderTarget(1,1,{depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
  const u=this.u={tDepth:{value:null},iP:{value:cam.projectionMatrixInverse},px:{value:new THREE.Vector2()},P:{value:cam.projectionMatrix},tAO:{value:this.rt.texture},tDiffuse:{value:null},on:{value:1},night:{value:0},warm:{value:0},sv:{value:new THREE.Vector3(0,1,0)},hor:{value:new THREE.Color()},glow:{value:new THREE.Color()},haze:{value:.0016},ray:{value:0},su:{value:new THREE.Vector2()},last:{value:0},toneMappingExposure:{value:1}};
  this.a=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:V,fragmentShader:COMMON+`uniform mat4 P;uniform vec2 su;uniform float ray,on;
   // light shafts: how much open sky lies between here and the sun
   float shaft(float k){if(ray<.01)return 0.;vec2 d=su-vUv;float l=length(d*vec2(1.6,1.));d*=min(1.,.62/max(l,1e-3))/13.;vec2 u=vUv+d*k;float s=0.,w=1.;for(int i=0;i<13;i++){s+=w*step(.99985,textureLod(tDepth,u,0.).x);w*=.93;u+=d;}return s/8.7*smoothstep(1.15,.1,l)*ray;}
   void main(){vec3 p=at(vUv);float z=-p.z;float sh=shaft(fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))));if(z>150.||on<.5){gl_FragColor=vec4(1.,sh,1.,1.);return;}
   vec3 l=p-at(vUv-vec2(px.x,0.)),r=at(vUv+vec2(px.x,0.))-p,b=p-at(vUv-vec2(0.,px.y)),t=at(vUv+vec2(0.,px.y))-p;vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t));
   float R=mix(.75,2.2,smoothstep(12.,70.,z)),s=min(.5*P[1][1]*R/z,.16),k=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.2832,o=0.;
   for(int i=0;i<5;i++){float f=(float(i)+.6)/5.;float a=k+float(i)*2.39996;vec2 q=vec2(cos(a)*P[0][0]/P[1][1],sin(a))*s*f*sqrt(f);vec3 d=at(vUv+q)-p;float L=length(d);o+=max(0.,dot(n,d)/(L+1e-4)-.09-.0012*z)*smoothstep(1.,.25,L/(R*1.15));}
   gl_FragColor=vec4(pow(clamp(1.-o/5.*2.1,0.,1.),1.25),sh,1.,1.);}`}));
  this.b=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:V,fragmentShader:COMMON+`uniform sampler2D tAO,tDiffuse;
${THREE.ShaderChunk.tonemapping_pars_fragment}
   uniform float on,night,warm,haze,ray,last;uniform vec3 sv,hor,glow;
   void main(){vec3 c=texture2D(tDiffuse,vUv).rgb,V3=at(vUv);float sh=0.;if(ray>.01)sh=(texture2D(tAO,vUv+px*vec2(.9,.4)).y+texture2D(tAO,vUv+px*vec2(-.4,.9)).y+texture2D(tAO,vUv+px*vec2(-.9,-.4)).y+texture2D(tAO,vUv+px*vec2(.4,-.9)).y)*.25;
   if(on>.5){float z=V3.z,o=0.,w=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 u=vUv+vec2(x,y)*px*1.35;float q=exp(-abs(at(u).z-z)*7./(1.-z*.12))+1e-3;o+=texture2D(tAO,u).x*q;w+=q;}o/=w;o=mix(o,1.,smoothstep(60.,165.,-z));o=mix(1.,o,1.-.45*smoothstep(.9,2.4,dot(c,vec3(.3333))));c*=mix(vec3(1.),mix(vec3(.10,.045,.035),vec3(1.),o),.92);}
   // air: far streets fade towards the horizon, and glow when you look into the sun
   {float d=length(V3),s=max(dot(V3/d,sv),0.),day=1.-night;if(d<1500.){float h=1.-exp(-max(d-16.,0.)*haze);c=mix(c,mix(hor*.92,hor*.55+glow*.6,pow(s,4.)*.75),h*day*.52);}c+=glow*sh*(.1+.34*s*s)*day;}
   float l=dot(c,vec3(.2126,.7152,.0722));
   // very strong reds and oranges are held back a little, shadows lean cool, light leans warm
   {float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),st=(mx-mn)/max(mx,1e-4);c=mix(c,vec3(l),(.02+.15*smoothstep(.55,.95,st))*(1.-night));float t=smoothstep(.02,.5,l);c*=mix(mix(vec3(.93,.99,1.1),vec3(1.),night),vec3(1.035,1.005,.955),t);l=dot(c,vec3(.2126,.7152,.0722));}c*=mix(vec3(1.),vec3(1.05,1.,.93),warm);
   float L=max(l,1e-4),g=pow(L/.17,.06)*step(L,60.);c*=clamp(g,.6,1.22);
   vec2 v=vUv-.5;c*=1.-dot(v,v)*.3;if(last>.5){c=ACESFilmicToneMapping(max(c,0.));c=mix(pow(c,vec3(.41666))*1.055-.055,c*12.92,vec3(lessThanEqual(c,vec3(.0031308))));}gl_FragColor=vec4(c,1.);}`}))}
 setSize(w,h){const a=Math.max(1,w>>1),b=Math.max(1,h>>1);this.rt.setSize(a,b);this.u.px.value.set(1/a,1/b)}
 /** Where the sun is, and what colour the air has. */
 air(sun,hor,glow,fog,thick=1){const u=this.u,s=u.sv.value.copy(sun),P=this.cam.projectionMatrix.elements;u.hor.value.copy(hor);u.glow.value.copy(glow);u.haze.value=(.0011+fog*.55)*thick;let k=0;if(s.z<-.05){const x=-s.x/s.z*P[0]*.5+.5,y=-s.y/s.z*P[5]*.5+.5;u.su.value.set(x,y);k=Math.max(0,1-Math.max(0,Math.max(Math.abs(x-.5),Math.abs(y-.5))-.5)/.35)*Math.min(1,(-s.z-.05)*4)}u.ray.value=k*(1-u.night.value)}
 render(r,write,read){this.u.tDepth.value=read.depthTexture;this.u.tDiffuse.value=read.texture;this.u.on.value=this.ao?1:0;if(this.ao||this.u.ray.value>.01){r.setRenderTarget(this.rt);this.a.render(r)}r.setRenderTarget(this.renderToScreen?null:write);this.b.render(r)}
}

/** Last step: smooths the stair-steps along edges, then brings back fine detail. Costs a fraction of drawing every edge several times. */
export class CrispPass extends Pass{
 constructor(){super();this.u={t:{value:null},px:{value:new THREE.Vector2()},k:{value:.55},fast:{value:0}};this.q=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:this.u,depthTest:false,depthWrite:false,toneMapped:false,vertexShader:V,fragmentShader:`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float k,fast;const vec3 L=vec3(.299,.587,.114);
  #define S(x,y) texture2D(t,vUv+vec2(x,y)*px).rgb
  void main(){if(fast>.02){vec2 v=vUv-vec2(.5,.46);float l=smoothstep(.16,.75,length(v*vec2(1.3,1.)));if(l>.01){vec3 q=vec3(0.);float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));for(int i=0;i<9;i++)q+=texture2D(t,vUv-v*l*fast*.13*(float(i)+j)/9.).rgb;gl_FragColor=vec4(q/9.,1.);return;}}vec3 c=S(0.,0.),n=S(0.,1.),s=S(0.,-1.),e=S(1.,0.),w=S(-1.,0.);float m=dot(c,L),ln=dot(n,L),ls=dot(s,L),le=dot(e,L),lw=dot(w,L),lo=min(m,min(min(ln,ls),min(le,lw))),hi=max(m,max(max(ln,ls),max(le,lw))),r=hi-lo;
  if(r>max(.04,hi*.11)){float a=dot(S(-1.,1.),L),b=dot(S(1.,1.),L),d=dot(S(-1.,-1.),L),f=dot(S(1.,-1.),L);
   bool hz=abs(a+d-2.*lw)+2.*abs(ln+ls-2.*m)+abs(b+f-2.*le)>=abs(a+b-2.*ln)+2.*abs(lw+le-2.*m)+abs(d+f-2.*ls);
   float p=hz?ln:le,q=hz?ls:lw,gp=abs(p-m),gq=abs(q-m);vec2 st=hz?vec2(0.,px.y):vec2(px.x,0.),al=hz?vec2(px.x,0.):vec2(0.,px.y);float side=p;if(gp<gq){st=-st;side=q;}
   float mid=.5*(side+m),g=max(gp,gq)*.25;vec2 h=vUv+st*.5;float da=8.,db=8.,ea=0.,eb=0.;
   for(int i=0;i<5;i++){float o=i<2?float(i)+1.:float(i)*2.-1.;float v=dot(texture2D(t,h-al*o).rgb,L)-mid;if(abs(v)>=g){da=o;ea=v;break;}}
   for(int i=0;i<5;i++){float o=i<2?float(i)+1.:float(i)*2.-1.;float v=dot(texture2D(t,h+al*o).rgb,L)-mid;if(abs(v)>=g){db=o;eb=v;break;}}
   float near=min(da,db),en=da<db?ea:eb,o=(en<0.)==(m-mid<0.)?0.:.5-near/(da+db);
   float av=(2.*(ln+ls+le+lw)+a+b+d+f)/12.,sb=smoothstep(0.,1.,clamp(abs(av-m)/r,0.,1.));o=max(o,sb*sb*.6);gl_FragColor=vec4(texture2D(t,vUv+st*o).rgb,1.);return;}
  vec3 mn=min(c,min(min(n,s),min(e,w))),mx=max(c,max(max(n,s),max(e,w)));vec3 a=sqrt(clamp(min(mn,1.-mx)/max(mx,1e-3),0.,1.))*-mix(.07,.19,k);gl_FragColor=vec4(clamp((c+(n+s+e+w)*a)/(1.+4.*a),0.,1.),1.);}`}))}
 setSize(w,h){this.u.px.value.set(1/w,1/h)}
 render(r,write,read){this.u.t.value=read.texture;r.setRenderTarget(this.renderToScreen?null:write);this.q.render(r)}
}
