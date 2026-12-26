// Background people: light versions of the sculpted heads and hands, in draped clothes, drawn as instances.
import * as THREE from 'three';
import {merge,at} from './util.js';
import {drape as drape_,tube as tube_} from './cloth.js';
const DIR='assets/people/';let D;
export async function loadCrowd(){
 const[m,b,face]=await Promise.all([fetch(DIR+'crowd.json').then(r=>r.json()),fetch(DIR+'crowd.bin').then(r=>r.arrayBuffer()),new THREE.TextureLoader().loadAsync(DIR+'crowd.jpg')]);face.colorSpace=THREE.SRGBColorSpace;face.anisotropy=8;D={m,face};
 for(const k of['woman','kurta','shirt','hand','womanFar','kurtaFar','shirtFar']){const{o,v,t}=m[k],g=new THREE.BufferGeometry(),p=new Int16Array(b,o,v*3),n=new Int16Array(b,o+v*6,v*3),u=new Uint16Array(b,o+v*12,v*2),i=new Uint16Array(b,o+v*16,t*3);g.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(p,x=>x/2e4),3));g.setAttribute('normal',new THREE.BufferAttribute(Float32Array.from(n,x=>x/32000),3));g.setAttribute('uv',new THREE.BufferAttribute(Float32Array.from(u,x=>x/65535),2));g.setIndex(new THREE.BufferAttribute(i,1));D[k]=g}
}
/** Part ids: 0 fixed colour, 1 upper, 2 lower (2.2 skirt), 3 head cloth (3.2 veil), 4 face, 5 hands. swing turns limbs about a pivot height. */
export function part(g,c,id=0,swing=0,pivot=0){
 g=g.index?g.toNonIndexed():g;const n=g.attributes.position.count,k=new THREE.Color(c),a=new Float32Array(n*3),o=g.attributes.color;for(let i=0;i<n;i++){a[i*3]=k.r*(o?o.getX(i):1);a[i*3+1]=k.g*(o?o.getY(i):1);a[i*3+2]=k.b*(o?o.getZ(i):1)}
 g.setAttribute('color',new THREE.BufferAttribute(a,3));if(!g.attributes.uv)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*2),2));for(const x of['skinIndex','skinWeight'])g.deleteAttribute(x);
 g.setAttribute('part',new THREE.BufferAttribute(new Float32Array(n).fill(id),1));const s=new Float32Array(n*2);for(let i=0;i<n;i++){s[i*2]=swing;s[i*2+1]=pivot}g.setAttribute('swing',new THREE.BufferAttribute(s,2));return g}
// The far version of each figure uses the same recipe with about a sixth of the triangles.
let far=false;const less=o=>far?{...o,seg:Math.max(5,Math.round((o.seg||12)*.36)),rings:Math.max(3,Math.round((o.rings||8)*.42)),pleats:Math.min(o.pleats||6,Math.round((o.seg||12)*.12)),crease:0}:o,drape=(r,o)=>drape_(r,less(o)),tube=(r,o)=>tube_(r,less(o));
const W='#fff',CH=1.455,ball=(a,b,c,x,y,z,n=8,m=6)=>at(new THREE.SphereGeometry(1,n,m).scale(a,b,c),x,y,z);
const head=k=>far?[part(D[k+'Far'].clone().translate(0,CH,0),W,4)]:[part(D[k].clone().translate(0,CH,0),W,4),...D.m[k].eyes.flatMap(([x,y,z,r])=>[part(at(new THREE.SphereGeometry(r*.98,8,6,0,Math.PI,.6,1.9),x,y+CH,z),'#d9d0c6'),part(at(new THREE.CircleGeometry(r*.47,9),x*.985,y+CH-.0003,z+r*1.0),'#1a0d08')])];
const bent=(g,len)=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const d=Math.max(0,-p.getY(i)-len);p.setZ(i,p.getZ(i)+d*.34);p.setY(i,p.getY(i)+d*.06)}g.computeVertexNormals();return g};
const arms=(k,x,half)=>[-1,1].flatMap(s=>{const L=half?.24:.49,g=bent(tube([[.05,.012,.02,-s*.045],[.018,.047,.055,-s*.014],[-.03,.05,.055],[-.15,.044,.046],[-.275,.041,.042],[-.5,.035,.034]],{L,bend:.275,seg:8,rings:half?5:9,crease:.003,seed:s+2}),.275).translate(s*x,1.32,0),z=.075;if(far)return[part(g,W,1,s*k,1.32),part(ball(.022,.07,.032,s*x,.76,z,5,4),W,5,s*k,1.32),...(half?[part(new THREE.CylinderGeometry(.034,.024,.3,5,1,true).translate(s*x,.95,.03),W,5,s*k,1.32)]:[])];const h=D.hand.clone();h.scale(s,1,1);if(s<0){const i=h.index.array.slice();for(let q=0;q<i.length;q+=3)[i[q],i[q+1]]=[i[q+1],i[q]];h.setIndex(new THREE.BufferAttribute(i,1));const n=h.attributes.normal;n.needsUpdate=true}h.rotateY(-s*1.25);h.rotateX(-.3);h.translate(s*x,.815,z);
 return[part(g,W,1,s*k,1.32),part(h,W,5,s*k,1.32),...(half?[part(bent(new THREE.CylinderGeometry(.034,.024,.3,8,3,true).translate(0,-.37,0),.275).translate(s*x,1.32,0),W,5,s*k,1.32)]:[])]});
const shoe=(s,k)=>part(ball(.043,.034,.105,s*.08,.034,.035,8,5),'#33201a',0,s*k,.84);
const legs=k=>[-1,1].flatMap(s=>[part(tube([[.04,.07,.08],[-.05,.084,.09],[-.42,.062,.066],[-.8,.054,.058]],{L:.8,bend:.4,seg:9,rings:12,crease:.006,seed:s+4}).translate(s*.078,.86,0),W,2,s*k,.84),shoe(s,k)]);
const FIG={
 woman:()=>merge([part(drape([[.02,.34,.325,0,.07],[.07,.332,.317,0,.07],[.45,.24,.22,0,.066],[.78,.15,.125,0,.03],[.93,.124,.1]],{seg:64,rings:9,pleats:13,ao:.6}),W,2.2),
  part(drape([[.9,.124,.1],[1.0,.112,.088],[1.14,.128,.1,.006],[1.25,.142,.112,.014],[1.32,.142,.09],[1.38,.118,.08],[1.41,.09,.074]],{seg:20,rings:9,pleats:7,crease:.004}),W,1),part(drape([[1.34,.11,.07],[1.4,.092,.07],[1.425,.066,.06]],{seg:14,rings:3,crease:0}),W,5),...head('woman'),
  part(drape([[.62,.245,.19,-.04,.055],[.85,.236,.172,-.04,.055],[1.1,.214,.145,-.03,.04],[1.26,.19,.13,-.022,.02],[1.37,.122,.12,.024,.012],[1.48,.099,.125,.03,.006],[1.6,.096,.124,.032],[1.65,.082,.108,.032],[1.685,.05,.07,.032],[1.7,.002,.002,.032]],{seg:44,rings:20,a0:.66,a1:5.62,pleats:13,crease:.004}),W,3.2),...arms(.22,.146,true)]),
 kurta:()=>merge([part(drape([[.53,.205,.17,0,.045],[.75,.186,.15,0,.03],[.93,.164,.128,0,.01],[1.05,.157,.12],[1.17,.162,.118],[1.26,.165,.114],[1.33,.155,.098],[1.39,.122,.084],[1.415,.1,.08],[1.445,.074,.072]],{seg:32,rings:17,pleats:9,crease:.006}),W,1),...legs(.5),...head('kurta'),
  ...[0,1,2,3].map(i=>part(at(new THREE.TorusGeometry(.094-.012*i*(i>1),.021,far?3:6,far?8:16).scale(.96,1.12,1.1),0,CH+.176+i*.024,.036,Math.PI/2+(i%2?.14:-.12),0,i%2?.09:-.08),i%2?W:'#cfcfcf',3)),part(ball(.074,.045,.09,0,CH+.235,.034,12,6),'#dddddd',3),part(drape([[1.16,.045,.01,-.1,.1],[1.45,.034,.012,-.085,.08],[1.58,.02,.012,-.06]],{seg:10,rings:6,pleats:3}),'#eeeeee',3),...arms(1,.168)]),
 shirt:()=>merge([part(drape([[.8,.158,.13,0,.012],[.95,.156,.124],[1.05,.155,.118],[1.17,.162,.116],[1.26,.165,.112],[1.33,.155,.096],[1.39,.12,.083],[1.42,.086,.076],[1.44,.074,.07]],{seg:28,rings:14,pleats:7,crease:.0065}),W,1),...[0,1,2,3,4].map(i=>part(ball(.005,.005,.003,0,1.0+i*.075,.122-(i>3?.012:0),5,4),'#efe6d6')),part(drape([[1.405,.092,.082,.002],[1.435,.086,.08,.004],[1.45,.073,.072,.004]],{seg:18,rings:3,a0:.22,a1:6.06,crease:0}),'#eeeeee',1),...legs(.55),...head('shirt'),...arms(1,.168)])};
export function figMat(){
 const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85,side:THREE.DoubleSide}),B=new THREE.Color(D.m.skin);m.uniforms_={time:{value:0}};
 m.onBeforeCompile=s=>{s.uniforms.uT=m.uniforms_.time;s.uniforms.uFace={value:D.face};s.uniforms.uSkin={value:B};
  s.vertexShader='attribute float part;attribute vec2 swing;attribute vec3 cA,cB,cC;attribute vec3 gait;uniform float uT;varying vec2 vCU;varying float vPart;varying vec4 vPat;\n'+s.vertexShader
  .replace('#include <color_vertex>','#include <color_vertex>\n vCU=uv;vPart=part;float hs=fract(gait.x*3.77);vPat=vec4(mix(cC,vec3(1.,.88,.6),.55),hs);if(part>3.5)vColor.rgb*=mix(vec3(.24,.105,.055),vec3(.43,.225,.122),fract(gait.x*7.31));else if(part>2.5)vColor.rgb*=cC;else if(part>1.5)vColor.rgb*=cB;else if(part>.5)vColor.rgb*=cA;')
  .replace('#include <begin_vertex>',`vec3 transformed=vec3(position);if(swing.x!=0.){float a=swing.x*sin(uT*gait.y+gait.x)*gait.z;float l=swing.y-position.y;
   if(gait.z<0.&&(part<1.5||part>4.5)&&part>.5){a=2.3+.25*sin(uT*2.+gait.x)*sign(swing.x);}else if(gait.z<0.)a=0.;float z=position.z;transformed.y=swing.y-l*cos(a)+z*sin(a);transformed.z=l*sin(a)+z*cos(a);}
   transformed.y+=abs(sin(uT*gait.y+gait.x))*.035*max(gait.z,0.);`);
  s.fragmentShader='uniform sampler2D uFace;uniform vec3 uSkin;varying vec2 vCU;varying float vPart;varying vec4 vPat;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   {vec3 tx=texture2D(uFace,vCU).rgb;vec2 fw=fwidth(vCU);if(vPart>3.5){if(vPart<4.5)diffuseColor.rgb*=tx/uSkin;}
   else if(vPart>.5){float veil=step(3.1,vPart),skirt=step(2.1,vPart)*step(vPart,2.5),up=step(vPart,1.5);vec2 n=veil>.5?vec2(26.,22.):skirt>.5?vec2(30.,16.):vec2(16.,14.);vec2 q=vCU*n;q.x+=.5*mod(floor(q.y),2.);q=fract(q)-.5;float r=length(q),aa=max(fw.x*n.x,fw.y*n.y),ring=smoothstep(.27+aa,.27-aa,r)-.65*smoothstep(.13+aa,.13-aa,r);
    float on=(veil+skirt)*step(.25,vPat.w)+up*step(.62,vPat.w)*step(vPat.w,.95);diffuseColor.rgb=mix(diffuseColor.rgb,vPat.rgb,clamp(ring,0.,1.)*on*.85*smoothstep(1.1,.35,aa));
    float edge=veil*max(step(vCU.y,.05),max(step(vCU.x,.022),step(.978,vCU.x)))+skirt*step(vCU.y,.085);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.78,.5,.13)*(.75+.35*step(.5,fract(vCU.x*90.))),edge*.9);}}`)};
 return m}
export const figure=(type,isFar)=>{far=isFar;const g=FIG[type]();far=false;return g};
