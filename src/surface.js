// Surfaces: weathered plaster and stone in world space, relief from drawn façades, and sky reflections for shiny things.
import * as THREE from 'three';
const U={uPl:{value:null},uPn:{value:null}};
export const setPlaster=(diff,normal)=>{U.uPl.value=diff;U.uPn.value=normal};
/** Adds plaster grain, stains, rain streaks and splash-back near the ground. Works on merged, plain and instanced meshes. */
export function weather(m,{k=1,bump=.5,scale=.42,streak=1,splash=1,joints=0,road=0}={}){
 const prev=m.onBeforeCompile,pk=m.customProgramCacheKey?.()??'',f=x=>x.toFixed(3);
 m.onBeforeCompile=(s,r)=>{prev?.call(m,s,r);Object.assign(s.uniforms,U);
  s.vertexShader='varying vec3 vWP,vWN;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
   {vec4 wq=vec4(transformed,1.);vec3 wn=objectNormal;
   #ifdef USE_INSTANCING
   wq=instanceMatrix*wq;wn=mat3(instanceMatrix)*wn;
   #endif
   vWP=(modelMatrix*wq).xyz;vWN=mat3(modelMatrix)*wn;}`);
  s.fragmentShader='varying vec3 vWP,vWN;uniform sampler2D uPl,uPn;vec2 wUV,wDX,wDY;vec3 wT,wB;float wFar;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   {vec3 a=abs(normalize(vWN)),dx=dFdx(vWP),dy=dFdy(vWP);
   if(a.y>.72){wUV=vWP.xz;wDX=dx.xz;wDY=dy.xz;wT=vec3(1,0,0);wB=vec3(0,0,1);}else if(a.x>a.z){wUV=vWP.zy;wDX=dx.zy;wDY=dy.zy;wT=vec3(0,0,1);wB=vec3(0,1,0);}else{wUV=vWP.xy;wDX=dx.xy;wDY=dy.xy;wT=vec3(1,0,0);wB=vec3(0,1,0);}
   vec3 mean=textureLod(uPl,vec2(.5),12.).rgb,W=vec3(.35,.4,.25);float ml=dot(mean,W),ld=log2(max(length(wDX),length(wDY))*float(textureSize(uPl,0).x)+1e-6);wFar=length(vViewPosition);
   float g=dot(textureGrad(uPl,wUV*${f(scale)},wDX*${f(scale)},wDY*${f(scale)}).rgb,W)/ml,b=dot(textureLod(uPl,wUV.yx*.053+.37,ld-4.24).rgb,W)/ml;
   float up=smoothstep(.5,.8,a.y),wall=1.-up;
   float v=mix(1.,g,${f(.8*k)})*mix(1.,b,${f(.75*k)});
   float st=dot(textureLod(uPl,vec2(wUV.x*.13,wUV.y*.03),ld-2.94).rgb,W)/ml;
   v*=1.-wall*${f(.2*streak)}*smoothstep(1.04,.72,st);
   v*=1.-wall*${f(.42*splash)}*exp(-max(vWP.y-.15,0.)*1.5)*(.55+.45*g);
   ${joints?`{vec2 q=wUV/vec2(${f(joints*1.9)},${f(joints)});q.x+=.5*mod(floor(q.y),2.);vec2 e=abs(fract(q)-.5),w=fwidth(q)*1.2+.012;float j=max(smoothstep(.5-w.x,.5,e.x),smoothstep(.5-w.y,.5,e.y)),id=fract(sin(dot(floor(q),vec2(12.9,78.2)))*43758.5);v*=(1.-.38*j*smoothstep(.6,.1,max(w.x,w.y)))*(.9+.2*id);}`:''}
   ${road?`{// a used road: smoother colour, polished wheel tracks, old repairs, sand blown in from the edges
    float e=(vWP.z-${f(road?road[0]:0)})/${f(road?road[1]:1)},ed=1.-abs(e),n=dot(textureLod(uPl,wUV*.017+.21,ld-5.9).rgb,W)/ml;
    diffuseColor.rgb=mix(diffuseColor.rgb,diffuse*textureLod(map,vMapUv,9.).rgb,.5);
    float tr=pow(.5+.5*cos(e*${f(road?road[1]/1.75*6.283:1)}),2.);v=mix(1.,b,.55)*mix(1.,n,.7)*(1.+.13*tr);
    vec2 c=vWP.xz/vec2(9.,3.4),q=abs(fract(c)-.5);float id=fract(sin(dot(floor(c),vec2(12.9,78.2)))*43758.5),k=step(.86,id)*smoothstep(.02,.0,max(q.x-(.2+.25*fract(id*37.)),q.y-.36));v*=1.-.3*k;
    float sand=clamp(smoothstep(.16,.0,ed+(b-1.)*.28)*.75+smoothstep(1.02,1.3,n*b)*.35,0.,.8);
    diffuseColor.rgb=mix(diffuseColor.rgb*1.25,vec3(.34,.235,.15),sand);v=mix(v,1.,sand*.6);}`:''}
   diffuseColor.rgb*=clamp(v,.3,1.45);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.05,.98,.9),clamp(1.-v,0.,1.));}`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   if(wFar<48.){vec3 nt=textureGrad(uPn,wUV*${f(scale)},wDX*${f(scale)},wDY*${f(scale)}).xyz*2.-1.;normal=normalize(normal+mat3(viewMatrix)*(wT*nt.x+wB*nt.y)*${f(bump)}*smoothstep(48.,30.,wFar));}`)};
 m.customProgramCacheKey=()=>pk+'|w'+[k,bump,scale,streak,splash,joints,road].join();return m;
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
 const gen=new THREE.PMREMGenerator(renderer),s=new THREE.Scene(),d=new THREE.Mesh(dome.geometry,dome.material),floor=new THREE.Mesh(new THREE.SphereGeometry(900,20,8,0,6.2832,1.62,1.52),new THREE.MeshBasicMaterial({side:THREE.BackSide})),band=new THREE.Mesh(new THREE.CylinderGeometry(850,850,190,24,1,true),new THREE.MeshBasicMaterial({side:THREE.BackSide}));d.frustumCulled=false;s.add(d,floor,band);let rt,last=-9;
 return{update(t,hemi,sun,night){if(Math.abs(t-last)<.35)return;last=t;const l=hemi.intensity*.45+sun.intensity*.28;floor.material.color.set('#a5724e').multiplyScalar(l);band.material.color.set('#b5623f').multiplyScalar(l*.8+night*.5);const n=gen.fromScene(s,.03,1,3000);for(const m of shiny){if(!m.envMap)m.needsUpdate=true;m.envMap=n.texture};rt?.dispose();rt=n}}
}
