// Surfaces: weathered plaster and stone in world space, relief from drawn façades, and sky reflections for shiny things.
import * as THREE from 'three';
export const U={uPl:{value:null},uPn:{value:null},uGr:{value:null},uWet:{value:0}};
export const setPlaster=(diff,normal,grime)=>{U.uPl.value=diff;U.uPn.value=normal;U.uGr.value=grime};export const wet=k=>{U.uWet.value=k};
/** Adds plaster grain, stains, rain streaks, peeling paint, cracks, dust and litter. Works on merged, plain and instanced meshes.
 *  peel: how much paint has gone. road:[middle, half width] makes it asphalt. slab: paving. */
export function weather(m,{k=1,bump=.5,scale=.42,streak=1,splash=1,joints=0,road=0,peel=.55,slab=0,ground=0}={}){
 const prev=m.onBeforeCompile,pk=m.customProgramCacheKey?.()??'',f=x=>x.toFixed(3);
 m.onBeforeCompile=(s,r)=>{prev?.call(m,s,r);Object.assign(s.uniforms,U);
  s.vertexShader='varying vec3 vWP,vWN;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
   {vec4 wq=vec4(transformed,1.);vec3 wn=objectNormal;
   #ifdef USE_INSTANCING
   wq=instanceMatrix*wq;wn=mat3(instanceMatrix)*wn;
   #endif
   vWP=(modelMatrix*wq).xyz;vWN=mat3(modelMatrix)*wn;}`);
  s.fragmentShader='varying vec3 vWP,vWN;uniform sampler2D uPl,uPn,uGr;uniform float uWet;vec2 wUV,wDX,wDY;vec3 wT,wB;float wFar,wRg=0.,wCk=0.;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   {vec3 a=abs(normalize(vWN)),dx=dFdx(vWP),dy=dFdy(vWP);
   if(a.y>.72){wUV=vWP.xz;wDX=dx.xz;wDY=dy.xz;wT=vec3(1,0,0);wB=vec3(0,0,1);}else if(a.x>a.z){wUV=vWP.zy;wDX=dx.zy;wDY=dy.zy;wT=vec3(0,0,1);wB=vec3(0,1,0);}else{wUV=vWP.xy;wDX=dx.xy;wDY=dy.xy;wT=vec3(1,0,0);wB=vec3(0,1,0);}
   vec3 mean=textureLod(uPl,vec2(.5),12.).rgb,W=vec3(.35,.4,.25);float fw=max(length(wDX),length(wDY)),ml=dot(mean,W),ld=log2(fw*float(textureSize(uPl,0).x)+1e-6),lg=log2(fw*float(textureSize(uGr,0).x)+1e-6);wFar=length(vViewPosition);
   float g=dot(textureGrad(uPl,wUV*${f(scale)},wDX*${f(scale)},wDY*${f(scale)}).rgb,W)/ml,b=dot(textureLod(uPl,wUV.yx*.053+.37,ld-4.24).rgb,W)/ml;
   float up=smoothstep(.5,.8,a.y),wall=1.-up;
   ${road||slab||ground?`
   // ---- ground: large uneven tone, cracks, stains, grit and scraps
   vec2 G=wUV;vec4 g1=textureLod(uGr,G*.083,lg-3.59),g2=textureLod(uGr,G.yx*.031+.4,lg-5.);vec4 g3=textureGrad(uGr,G*.29+.17,wDX*.29,wDY*.29);float close=smoothstep(60.,12.,wFar);
   ${road?`{float e=(vWP.z-${f(road[0]||0)})/${f(road[1]||1)},ed=1.-abs(e);vec3 tx=diffuseColor.rgb/max(diffuse,vec3(1e-3)),tm=textureLod(map,vMapUv,9.).rgb;float gr=dot(tx,W)/max(dot(tm,W),1e-3);
     vec3 as=vec3(.124,.124,.128)*mix(1.,gr,.62)*(.84+.32*g2.g)*(.9+.2*b);
     float tr=pow(.5+.5*cos(e*${f((road[1]||1)/1.75*6.283)}),2.);as*=1.-.16*tr*smoothstep(1.,.8,abs(e));
     // squares where the road was dug up and filled in again, each a little different
     vec2 c=vWP.xz/vec2(11.,4.2),q=abs(fract(c)-.5);float id=fract(sin(dot(floor(c),vec2(12.9,78.2)))*43758.5),kp=step(.8,id)*smoothstep(.012,.0,max(q.x-(.16+.28*fract(id*37.)),q.y-(.22+.2*fract(id*91.))));float rim=step(.8,id)*smoothstep(.03,.0,abs(max(q.x-(.16+.28*fract(id*37.)),q.y-(.22+.2*fract(id*91.)))));as=mix(as,as*(id>.9?.62:1.28),kp);as*=1.-.5*rim*close;
     float ck=g1.r*(1.-kp)+.6*g3.r*smoothstep(.5,.62,g2.g);as=mix(as,as*.34,ck*close*.85);wCk=ck*close;
     float oil=smoothstep(.62,.86,g1.g)*(.35+.65*pow(.5+.5*cos(e*${f((road[1]||1)/3.5*6.283)}+3.14),2.));as*=1.-.42*oil;wRg-=.32*oil;
     float sand=clamp(smoothstep(.13,.0,ed+(g1.a-.5)*.12)*.85+smoothstep(.62,.8,g2.a)*.28,0.,.8);as=mix(as,vec3(.30,.245,.185)*(.8+.3*gr),sand);
     as=mix(as,mix(vec3(.42,.38,.31),vec3(.25,.19,.1),step(.6,g3.b)),step(.33,g3.b)*smoothstep(.3,.0,ed)*close);
     diffuseColor.rgb=as;}`
   :`{float L=dot(diffuseColor.rgb,W);vec3 c=diffuseColor.rgb*mix(1.,g,.42)*(.72+.52*g2.g);
     ${slab?`// stone slabs: each its own shade, dirt packed in the joints
     vec2 q=wUV/vec2(.92,.62);q.x+=.5*mod(floor(q.y),2.);vec2 id=floor(q),e=abs(fract(q)-.5),w=(abs(wDX)+abs(wDY))/vec2(.92,.62)*1.1+.012;float r1=fract(sin(dot(id,vec2(12.9,78.2)))*43758.5),j=max(smoothstep(.5-w.x,.5-w.x*.4,e.x),smoothstep(.5-w.y,.5-w.y*.4,e.y)),jf=smoothstep(.75,.12,max(w.x,w.y));
     c*=mix(1.,.8+.4*r1,jf);c=mix(c,c*mix(vec3(1.),vec3(1.08,.97,.9),fract(r1*13.)),jf);c*=1.-.55*j*jf;wCk=max(wCk,j*jf*.8);float brk=step(.9,fract(r1*57.))*jf;c=mix(c,c*.66,brk*(.4+.6*g3.a));`:''}
     float ck=max(g1.r,g3.r*.7*smoothstep(.5,.62,g2.g))*close;c*=1.-.55*ck;wCk=max(wCk,ck);
     c*=1.-.40*smoothstep(.55,.85,g1.g);                                   // damp and tea
     float pan=smoothstep(.985,.999,1.-abs(g3.g-.86))*step(.6,g1.g);c=mix(c,vec3(.23,.07,.045),pan*.35*close);
     c=mix(c,vec3(.40,.335,.26)*(.75+.4*g),smoothstep(.5,.75,g2.a)*.34);       // blown dust
     c=mix(c,mix(vec3(.55,.5,.42),mix(vec3(.30,.22,.1),vec3(.2,.27,.3),step(.85,g3.b)),step(.6,g3.b)),step(.33,g3.b)*step(.52,g2.g)*close*.9);
     diffuseColor.rgb=c;}`}
   float v=1.;`:`
   float v=mix(1.,g,${f(.8*k)})*mix(1.,b,${f(.75*k)});
   vec4 g1=textureLod(uGr,wUV*.071+.13,lg-3.8);g1.a=mix(g1.a,textureLod(uGr,wUV.yx*.19+.4,lg-2.4).a,.62);float hi=max(vWP.y,0.);
   // black rain streaks under every ledge, long and uneven
   float st=dot(textureLod(uPl,vec2(wUV.x*.13,wUV.y*.03),ld-2.94).rgb,W)/ml,dr=textureLod(uGr,vec2(wUV.x*.21,wUV.y*.017+.3),lg-2.25).a;
   v*=1.-wall*${f(.2*streak)}*smoothstep(1.04,.72,st);v*=1.-wall*${f(.36*streak)}*smoothstep(.57,.82,dr)*(.5+.5*g1.g);
   v*=1.-wall*${f(.42*splash)}*exp(-hi*1.5)*(.55+.45*g);
   ${joints?`{vec2 q=wUV/vec2(${f(joints*1.9)},${f(joints)});q.x+=.5*mod(floor(q.y),2.);vec2 e=abs(fract(q)-.5),w=(abs(wDX)+abs(wDY))/vec2(${f(joints*1.9)},${f(joints)})*1.2+.012;float j=max(smoothstep(.5-w.x,.5,e.x),smoothstep(.5-w.y,.5,e.y)),id=fract(sin(dot(floor(q),vec2(12.9,78.2)))*43758.5);v*=(1.-.38*j*smoothstep(.6,.1,max(w.x,w.y)))*(.9+.2*id);}`:''}
   // paint fades unevenly in the sun, and comes away where damp gets behind it
   vec3 c0=diffuseColor.rgb;float lum=dot(c0,W);c0=mix(c0,mix(vec3(lum),c0,.72)*1.12,smoothstep(.35,.7,g1.a)*.55);
   float th=${f(.80+.12*(1-peel))}-.15*exp(-hi*.6)*wall-.04*up,pf=max(fw*1.2,.018),pl=smoothstep(th,th+pf,g1.a+.10*(g-1.))*${f(Math.min(1,peel*1.7))}*smoothstep(0.,.03,c0.r-c0.g)*step(c0.b,c0.g+.004)*smoothstep(.05,.12,lum)*smoothstep(.075,.125,c0.b/max(c0.r,.001));
   vec3 under=mix(vec3(.50,.44,.37),vec3(.36,.27,.215),smoothstep(.0,.16,g1.a-th))*(.75+.35*g);c0=mix(c0,under,pl*.85);c0*=1.-.3*${f(peel)}*smoothstep(.035,.0,abs(g1.a-th-.008))*smoothstep(40.,8.,wFar);wCk=pl;
   c0*=1.-.6*g1.r*wall*smoothstep(36.,8.,wFar)*${f(peel)};
   // painted lines and kerbs lie on the road and wear with it
   if(vWP.y>.045&&vWP.y<.075&&a.y>.9){vec4 q=textureGrad(uGr,wUV*.31,wDX*.31,wDY*.31);float wr=smoothstep(.45,.62,q.a+.22*(q.g-.5)+.3*q.r);c0=mix(c0*.86,vec3(.15,.15,.153),wr*.82);}
   // dust settles on everything flat
   c0=mix(c0,vec3(.40,.335,.265)*(.7+.35*g),up*.30*(.4+.6*g1.g)*step(.08,vWP.y));diffuseColor.rgb=c0;`}
   diffuseColor.rgb*=clamp(v,.24,1.4);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.03,.985,.93),clamp(1.-v,0.,1.));
   diffuseColor.rgb*=1.-.38*uWet*(.35+.65*up);wRg-=.55*uWet*up*smoothstep(.45,.6,g1.g);}`)
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n roughnessFactor=clamp(roughnessFactor+wRg,.08,1.);')
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   if(wFar<48.){vec3 nt=textureGrad(uPn,wUV*${f(scale)},wDX*${f(scale)},wDY*${f(scale)}).xyz*2.-1.;float ex=dFdx(wCk),ey=dFdy(wCk);vec2 q=clamp(vec2(ex,ey)*-1.4,-.35,.35)*smoothstep(9.,3.,wFar);normal=normalize(normal+(mat3(viewMatrix)*(wT*nt.x+wB*nt.y)*${f(bump)}+vec3(q,0.))*smoothstep(48.,30.,wFar));}`)};
 m.customProgramCacheKey=()=>pk+'|w'+[k,bump,scale,streak,splash,joints,road,peel,slab,ground].join();return m;
}
/** Vertex-coloured building material. */
export const wall=weather(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.86}));
/** Pale paint stands proud and dark openings sink in, so a drawn façade catches the light. */
export function relief(tex,{size=0,depth=2.2}={}){
 const c=tex.image,w=size||c.width,h=Math.round(w*c.height/c.width),v=document.createElement('canvas');v.width=w;v.height=h;const g=v.getContext('2d',{willReadFrequently:true});g.filter='blur(1px)';g.drawImage(c,0,0,w,h);
 const s=g.getImageData(0,0,w,h),d=s.data,H=new Float32Array(w*h);for(let i=0;i<H.length;i++){const l=(d[i*4]*.3+d[i*4+1]*.5+d[i*4+2]*.2)/255;H[i]=l>.72?1:l>.35?.55:l*.9}
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const L=H[y*w+(x+w-1)%w],R=H[y*w+(x+1)%w],T=H[((y+h-1)%h)*w+x],B=H[((y+1)%h)*w+x],i=(y*w+x)*4;let a=(L-R)*depth,b=(B-T)*depth,q=1/Math.hypot(a,b,1);d[i]=128+127*a*q;d[i+1]=128+127*b*q;d[i+2]=128+127*q;d[i+3]=255}
 g.filter='none';g.putImageData(s,0,0);const t=new THREE.CanvasTexture(v);t.wrapS=tex.wrapS;t.wrapT=tex.wrapT;t.repeat.copy(tex.repeat);t.anisotropy=4;t.onUpdate=()=>{v.width=v.height=1;t.onUpdate=null};return t;
}
// ---- reflections of the current sky
export const shiny=[];export const reflects=(m,i=1)=>{m.envMapIntensity=i;shiny.push(m);return m};
export const silver=reflects(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.24,metalness:.9}),.8);
export const brass=reflects(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.3,metalness:.85}),1),coach=reflects(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.34,metalness:.05}),.9);
brass.userData.also=m=>reflects(m,1.1);
export function makeReflections(renderer,dome){
 const gen=new THREE.PMREMGenerator(renderer),s=new THREE.Scene(),d=new THREE.Mesh(dome.geometry,dome.material),B=o=>new THREE.MeshBasicMaterial({fog:false,...o}),floor=new THREE.Mesh(new THREE.PlaneGeometry(900,900).rotateX(-Math.PI/2),B());floor.position.y=-1;d.frustumCulled=false;s.add(d,floor);
 // two rows of houses, awnings and dark shops, with trees in front: what paint and glass in this city mostly see
 const c=document.createElement('canvas');c.width=2048;c.height=256;const g=c.getContext('2d');let q=7;const r=()=>(q=q*16807%2147483647)/2147483647;g.fillStyle='#8f8f8f';g.clearRect(0,0,2048,256);for(let x=0;x<2048;){const w=90+r()*150,h=150+r()*95,k=['#b8745c','#c08068','#ad6a54','#c9947c','#d5c4ac'][r()*5|0];g.fillStyle=k;g.fillRect(x,256-h,w+1,h);g.fillStyle='#e6d8c4';g.fillRect(x,256-h,w,5);for(let y=256-h+18;y<175;y+=42)for(let u=x+12;u<x+w-14;u+=26){g.fillStyle='#e0cfb8';g.fillRect(u-2,y-2,15,25);g.fillStyle='#33302f';g.fillRect(u,y,11,21)}g.fillStyle='#241d1a';g.fillRect(x+4,196,w-8,60);g.fillStyle=['#a8483c','#c2a05a','#5c7a68','#cfc4b0'][r()*4|0];g.fillRect(x,184,w,16);x+=w}
 for(let i=0;i<14;i++){const x=r()*2048;for(let k=0;k<26;k++){g.fillStyle=['#2f4426','#3d5430','#263a20'][k%3];g.beginPath();g.arc(x+(r()-.5)*70,150+(r()-.5)*70,12+r()*14,0,7);g.fill()}}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=THREE.RepeatWrapping;t.repeat.set(3,1);const row=[-1,1].map(k=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(330,14),B({map:t,transparent:true,side:THREE.DoubleSide}));m.position.set(0,6,k*17);s.add(m);return m});
 let rt,last=-9;const S=new THREE.Color();
 return{update(T,hemi,sun,night,dir){if(Math.abs(T-last)<.35)return;last=T;S.copy(sun.color).multiplyScalar(sun.intensity*.30);const sky=new THREE.Color().copy(hemi.color).multiplyScalar(hemi.intensity*.32);floor.material.color.set('#5f5e5e').multiply(sky.clone().add(S.clone().multiplyScalar(1.1)));row.forEach((m,i)=>{const face=Math.max(0,(i?-1:1)*(dir?.z||0));m.material.color.copy(sky).add(S.clone().multiplyScalar(.15+1.6*face)).add(new THREE.Color('#ffb060').multiplyScalar(night*.35))});
  const n=gen.fromScene(s,.012,.5,3000);for(const m of shiny){if(!m.envMap)m.needsUpdate=true;m.envMap=n.texture}rt?.dispose();rt=n}}
}
