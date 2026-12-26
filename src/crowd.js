// Background people. One mesh per kind of dress; faces, poses, fabrics and belongings differ from person to person on the graphics card.
import {weld} from './lod.js';import * as THREE from 'three';
import {merge,at} from './util.js';
import {drape as drape_,tube as tube_,pagri,weave,PATTERNS} from './cloth.js';
const DIR='assets/people/',TAU=Math.PI*2;let D;
export async function loadCrowd(){
 const[m,b,sj,sb,face]=await Promise.all([fetch(DIR+'crowd.json').then(r=>r.json()),fetch(DIR+'crowd.bin').then(r=>r.arrayBuffer()),fetch(DIR+'street.json').then(r=>r.json()),fetch(DIR+'street.bin').then(r=>r.arrayBuffer()),new THREE.TextureLoader().loadAsync(DIR+'crowd.jpg')]);face.colorSpace=THREE.SRGBColorSpace;face.anisotropy=8;D={m,face,sj,sb};
 // every head uses the same triangles, so a small table of positions and normals is enough to swap faces
 const H=m.head,V=H.v,eye=eyeGeo(),E=eye.n,W=V+E*2,F=H.faces.length,T=new Float32Array(W*F*2*4);D.V=V;D.eye=eye;D.uv=new Uint16Array(b,H.uv,V*2);
 H.faces.forEach((f,k)=>{const p=new Int16Array(b,f.p,V*3),n=new Int16Array(b,f.n,V*3),h=new Uint8Array(b,f.h,V),P=k*2*W*4,N=P+W*4;for(let i=0;i<V;i++){for(let c=0;c<3;c++){T[P+i*4+c]=p[i*3+c]/2e4;T[N+i*4+c]=n[i*3+c]/32000}T[P+i*4+3]=h[i]/255}
  f.eyes.forEach(([x,y,z,r],e)=>{for(let i=0;i<E;i++){const o=(V+e*E+i)*4;for(let c=0;c<3;c++){const d=eye.p[i*3+c];T[P+o+c]=[x,y,z][c]+d*r*.985;T[N+o+c]=d}}})});
 D.table=new THREE.DataTexture(T,W,F*2,THREE.RGBAFormat,THREE.FloatType);D.table.needsUpdate=true;D.avg=new Float32Array(W*3);for(let k=0;k<F;k++)for(let i=0;i<W;i++)for(let c=0;c<3;c++)D.avg[i*3+c]+=T[(k*2*W+i)*4+c]/F;
 D.near=new Uint16Array(b,H.near[0],H.near[1]*3);D.far=new Uint16Array(b,H.far[0],H.far[1]*3);D.hair=H.faces.map(f=>new THREE.Color(f.hair));D.hairy=i=>{let q=0;for(let k=0;k<F;k++)q=Math.max(q,T[(k*2*W+i)*4+3]);return q};
 const h=m.hand,g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(new Int16Array(b,h.p,h.v*3),x=>x/2e4),3));g.setAttribute('normal',new THREE.BufferAttribute(Float32Array.from(new Int16Array(b,h.n,h.v*3),x=>x/32000),3));g.setIndex(new THREE.BufferAttribute(new Uint16Array(b,h.i,h.t*3),1));D.hand=g}
const eyeGeo=()=>{const g=new THREE.SphereGeometry(1,12,8,0,TAU,0,1.45).rotateX(Math.PI/2);return{n:g.attributes.position.count,p:g.attributes.position.array,ix:g.index.array}};
/** Part ids: 0 fixed colour, 1 upper cloth, 2 lower (2.2 skirt), 3 head cloth (3.2 veil), 4 face, 5 skin, 6 eye, 7 scalp hair, 7.5 plait or bun, 8 metal.
 *  swing: signed stride of a limb (left is positive x). opt: belongings only some people have. */
export function part(g,c,id=0,swing=0,pivot=0,opt=0){
 if(!g.attributes.normal)g.computeVertexNormals();g=g.index?g.toNonIndexed():g;const n=g.attributes.position.count,k=new THREE.Color(c),a=new Float32Array(n*3),o=g.attributes.color,v=g.attributes.vid,r=new Float32Array(n*4);for(let i=0;i<n;i++){a[i*3]=k.r*(o?o.getX(i):1);a[i*3+1]=k.g*(o?o.getY(i):1);a[i*3+2]=k.b*(o?o.getZ(i):1);r[i*4]=id;r[i*4+1]=swing;r[i*4+2]=pivot;r[i*4+3]=v?v.getX(i):opt}
 const q=new THREE.BufferGeometry();q.setAttribute('position',g.attributes.position);q.setAttribute('normal',g.attributes.normal);q.setAttribute('uv',g.attributes.uv||new THREE.BufferAttribute(new Float32Array(n*2),2));q.setAttribute('color',new THREE.BufferAttribute(a,3));q.setAttribute('rig',new THREE.BufferAttribute(r,4));return q}
let far=false;const less=o=>far?{...o,seg:Math.max(5,Math.round((o.seg||12)*.3)),rings:Math.max(3,Math.round((o.rings||8)*.34)),pleats:Math.min(o.pleats||6,Math.round((o.seg||12)*.1)),crease:0}:o,drape=(r,o)=>drape_(r,less(o)),tube=(r,o)=>tube_(r,less(o));
const W='#fff',GOLD='#e0a63a',CH=1.455,ball=(a,b,c,x,y,z,n=10,m=7)=>at(new THREE.SphereGeometry(1,far?5:n,far?4:m).scale(a,b,c),x,y,z),ring=(R,r,x,y,z,rx=0,ry=0,n=16,k=5)=>at(new THREE.TorusGeometry(R,r,far?3:k,far?7:n),x,y,z,rx,ry),box=(a,b,c,x,y,z)=>at(new THREE.BoxGeometry(a,b,c),x,y,z);
const near=f=>far?[]:f();
/** Head, eyes and layered hair, all looked up by vertex number. */
function head(woman,hat){const V=D.V,E=D.eye.n,mk=(ix,o=0)=>{const n=ix.length,p=new Float32Array(n*3),u=new Float32Array(n*2),v=new Float32Array(n),g=new THREE.BufferGeometry();for(let i=0;i<n;i++){const k=ix[i]+o;v[i]=k;for(let c=0;c<3;c++)p[i*3+c]=D.avg[k*3+c]+(c===1?CH:0);if(k<V){u[i*2]=D.uv[k*2]/65535;u[i*2+1]=D.uv[k*2+1]/65535}else{const q=(k-V)%E;u[i*2]=D.eye.p[q*3];u[i*2+1]=D.eye.p[q*3+1]}}
  g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('uv',new THREE.BufferAttribute(u,2));g.setAttribute('vid',new THREE.BufferAttribute(v,1));g.computeVertexNormals();return g};
 const all=far?D.far:D.near,ix=[];for(let i=0;i<all.length;i+=3)if([0,1,2].every(j=>{const v=all[i+j]*3,z=D.avg[v+2];return D.avg[v+1]+CH>1.432+.062*Math.min(1,Math.max(0,(.045-z)/.05))}))ix.push(all[i],all[i+1],all[i+2]);const l=[part(mk(ix),W,4),part(drape([[1.35,.082,.068,.012],[1.385,.068,.058,.018],[1.415,.058,.0525,.022],[1.445,.0555,.051,.0245],[1.475,.0545,.05,.0235],[1.505,.0545,.05,.0245],[1.535,.05,.045,.03]],{seg:22,rings:10,crease:0,ao:0}),W,5)];if(!far)for(const e of[0,1])l.push(part(mk(D.eye.ix,V+e*E),W,6));
 if(!hat){const k=[];for(let i=0;i<ix.length;i+=3)if(D.hairy(ix[i])+D.hairy(ix[i+1])+D.hairy(ix[i+2])>.25)k.push(ix[i],ix[i+1],ix[i+2]);const n=far?1:woman?2:4;for(let j=1;j<=n;j++)l.push(part(mk(k),W,7,(woman?-1:1)*(far?.6:j/n)))}return l}
// ---- arms and legs hang straight; the shader bends them at shoulder, elbow, hip and knee
const SH=1.32;
function arms(k,x,sleeve,w){return[-1,1].flatMap(s=>{const L=sleeve,q=w?.92:1,R=[[.05,.012,.02,-s*.047],[.044,.03,.042,-s*.035],[.018,.048,.055,-s*.014],[-.03,.051*q,.056*q],[-.15,.045*q,.047*q],[-.275,.041*q,.043*q],[-.4,.04*q,.04*q],[-.5,.037*q,.036*q]].filter(r=>r[0]>-L);R.push([-L,L<.3?.046*q:.037*q,L<.3?.049*q:.035*q]);
  const o=[part(tube(R,{L,bend:.275,seg:14,rings:L<.3?10:24,crease:L<.3?.003:.0055,seed:s+3}).translate(s*x,SH,0),W,1,s*k,1+x)];
  if(L<.45)o.push(part(at(new THREE.CylinderGeometry(.036*q,.0245,.505-L+.04,far?5:10,far?2:7,true),s*x,SH-(.505+L-.04)/2,.0),W,5,s*k,1+x));
  if(far)return[...o,part(ball(.02,.06,.03,s*x,.755,.005),W,5,s*k,1+x)];
  const h=D.hand.clone();h.scale(s,1,1);if(s<0){const i=h.index.array.slice();for(let q=0;q<i.length;q+=3)[i[q],i[q+1]]=[i[q+1],i[q]];h.setIndex(new THREE.BufferAttribute(i,1))}h.rotateY(-s*1.25).translate(s*x,.818,.004);o.push(part(h,W,5,s*k,1+x));
  if(w)for(let i=0;i<5;i++)o.push(part(ring(.0305,.0034,s*x,.848+i*.0085,.002,Math.PI/2,0,12,4),i%2?GOLD:W,i%2?8:3,s*k,1+x));
  else{o.push(part(ring(.0375,.0042,s*x,.828,0,Math.PI/2,0,14,4),'#e6e2da',1,s*k,1+x));if(s>0)o.push(part(ring(.031,.006,s*x,.842,.002,Math.PI/2,0,14,4),'#8d8f94',8,s*k,1+x),part(at(new THREE.CylinderGeometry(.015,.015,.008,12),s*x+.034,.842,.002,0,0,Math.PI/2),'#2a2c30',0,s*k,1+x))}
  if(s<0)o.push(part(box(.074,.15,.009,s*x-.004,.74,.032),'#15171b',0,s*k,1+x,1),part(box(.066,.138,.002,s*x-.004,.74,.0365),'#9fc4dd',0,s*k,1+x,1));
  return o})}
const HIP=.86,sandal=(s,k)=>[part(drape([[.004,.036,.1,.032],[.016,.042,.108,.034],[.04,.041,.098,.028],[.064,.034,.06,.002],[.085,.032,.045,-.016]],{seg:14,rings:6,crease:0,ao:0}).translate(s*.08,0,0),'#3a241a',0,s*k,HIP)],foot=(s,k)=>[part(ball(.035,.026,.1,s*.08,.034,.045),W,5,s*k,HIP),part(box(.08,.014,.225,s*.08,.012,.035),'#4a2c1a',0,s*k,HIP),part(at(new THREE.TorusGeometry(.035,.006,far?3:5,far?5:12,Math.PI),s*.08,.03,.065),'#8a3a22',0,s*k,HIP)];
const legs=(k,w,bare,wide=1)=>[-1,1].flatMap(s=>[part(tube([[.05,wide>1?.05:.064,.066],[-.05,wide>1?.064:.077*w,.082*w],[-.42,.063*w*wide,.068*w*wide],[-.72,.055*w,.06*w],[-.8,.05*w,.056*w]],{L:.8,bend:.42,seg:14,rings:26,crease:.0068,seed:s+4}).translate(s*.08,HIP,0),W,2,s*k,HIP),...(bare?foot(s,k):sandal(s,k))]);
/** Cloth lying on a body: follows the rings of the body itself, between two edges that change around the waist. */
const TA=[[-.03,.122,.096,.002],[.06,.112,.088,.004],[.16,.122,.094,.008],[.24,.138,.112,.016],[.3,.142,.112,.016],[.36,.144,.096,.006],[.405,.134,.086,.002],[.436,.116,.081],[.452,.1,.077,.002]].map(([y,...r])=>[y+.95,...r]),
 MA=[[-.42,.2,.167],[-.2,.184,.149],[-.1,.174,.138],[0,.162,.126],[.1,.157,.12],[.22,.162,.118],[.31,.165,.114],[.37,.157,.099],[.41,.142,.091],[.442,.122,.084],[.466,.1,.08],[.485,.078,.075]].map(([y,...r])=>[y+.95,...r]);
function lay(R,lo,hi,{off=.012,fold=.004,n=5,seg=48,rings=16,a0=0,a1=TAU,seed=1,swag=0}={}){if(far)seg=Math.round(seg*.3),rings=4;const P=[],U=[],C=[],I=[];for(let j=0;j<=rings;j++)for(let i=0;i<=seg;i++){const a=a0+(a1-a0)*i/seg,t=j/rings,y=lo(a)+(hi(a)-lo(a))*t;let q=0;while(q<R.length-2&&y>R[q+1][0])q++;const A=R[q],B=R[q+1],f=Math.min(1.1,Math.max(-.6,(y-A[0])/(B[0]-A[0]))),g=k=>(A[k]||0)+((B[k]||0)-(A[k]||0))*f,w=swag?Math.sin(t*7+Math.cos(a)*3.4+Math.cos(a*2+.6)*1.3)*.6+Math.sin(t*3-Math.cos(a)*7+a*2)*.4:Math.sin(t*n*TAU+a*2.2+seed)*.7+Math.sin(t*n*2.3*TAU-a*3+seed)*.3,e=off+fold*w;P.push(Math.sin(a)*(g(1)+e),y,Math.cos(a)*(g(2)+e)+g(3));U.push(i/seg,t);const s=.8+.2*w;C.push(s,s,s)}
 for(let j=0;j<rings;j++)for(let i=0;i<seg;i++){const p=j*(seg+1)+i;I.push(p,p+1,p+seg+2,p,p+seg+2,p+seg+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();return g}
const mix=(a,b,t)=>a+(b-a)*Math.min(1,Math.max(0,t)),up=y=>()=>y;
const bodice=()=>[part(drape(TA.filter(r=>r[0]>1),{seg:32,rings:16,pleats:7,crease:.0036,seed:3}),W,1),part(drape([[.9,.128,.102,.002],[.97,.113,.09,.003],[1.03,.1,.077,.004]],{seg:20,rings:4,crease:0,ao:0}),W,5),part(drape([[1.28,.13,.09,.004],[1.335,.128,.084,.002],[1.37,.112,.079],[1.395,.08,.068],[1.415,.058,.056],[1.43,.04,.04]],{seg:22,rings:8,crease:0,ao:0}),W,5)];
const jewels=()=>near(()=>[part(ring(1,.045,0,0,0,Math.PI/2,0,30,5).scale(.083,.09,.076).translate(0,1.405,.014),GOLD,8),part(ball(.012,.015,.006,0,1.36,.101,8,6),GOLD,8),...[-1,1].map(s=>part(ball(.0075,.014,.0075,s*.083,1.54,.01,7,6),GOLD,8,0,2))]);
const bun=()=>[part(ball(.044,.042,.034,0,1.565,-.098,14,10),W,7.5,0,0,3),...near(()=>[...Array(14)].map((_,i)=>part(ball(.0085,.0075,.0085,Math.cos(i/14*TAU)*.042,1.565+Math.sin(i/14*TAU)*.04,-.09,6,4),i%4?'#fbf6ea':'#f3d9a0',0,0,0,3)))],
 plait=()=>[...Array(far?4:11)].map((_,i,a)=>{const t=i/(a.length-1);return part(ball(.021-.008*t,far?.07:.031,.017-.005*t,(i%2?.006:-.006),1.52-t*.46,-.083-.06*Math.sin(Math.min(1,t*1.6)*1.57)+.02*t,8,6),W,7.5,0,0,4)}).concat(near(()=>[part(ball(.017,.012,.014,0,1.035,-.125,8,6),W,3,0,0,4)]));
/** Clothes, arms and feet draped in Blender (see tools/blender/crowd12.py). */
function street(type){const e=D.sj[type+(far?'_far':'_near')],n=e.n,b=D.sb,P=new Int16Array(b,e.at,n*3),U=new Int16Array(b,e.at+n*6,n*2),N=new Int8Array(b,e.at+n*10,n*3),C=new Uint8Array(b,e.at+n*13,n),R=new Uint16Array(b,e.rig,n),g=new THREE.BufferGeometry(),r=new Float32Array(n*4),c=new Float32Array(n*3);
 for(let i=0;i<n;i++){const t=e.tab[R[i]],k=C[i]/255;r[i*4]=t[0];r[i*4+1]=t[1];r[i*4+2]=t[2]?t[2]+10:0;r[i*4+3]=t[3];if(t[0]===0){c[i*3]=.045*k;c[i*3+1]=.022*k;c[i*3+2]=.014*k}else c[i*3]=c[i*3+1]=c[i*3+2]=k}
 const A=(k,a,z)=>g.setAttribute(k,new THREE.BufferAttribute(a,z));A('position',Float32Array.from(P,x=>x/17000),3);A('normal',Float32Array.from(N,x=>x/127),3);A('uv',Float32Array.from(U,x=>x/8000),2);A('color',c,3);A('rig',r,4);return g}
const wrists=(k,x,w)=>far?[]:w?[-1,1].flatMap(s=>[0,1,2,3,4].map(i=>part(ring(.0295,.0032,s*x,.848+i*.0085,.0,Math.PI/2,0,12,4),i%2?GOLD:W,i%2?8:3,s*k,1+x))):[part(ring(.031,.006,x,.846,.0,Math.PI/2,0,14,4),'#8d8f94',8,k,1+x),part(at(new THREE.CylinderGeometry(.015,.015,.008,12),x+.034,.846,.0,0,0,Math.PI/2),'#2a2c30',0,k,1+x),part(box(.074,.15,.009,-x-.004,.74,.032),'#15171b',0,-k,1+x,1),part(box(.066,.138,.002,-x-.004,.74,.0365),'#9fc4dd',0,-k,1+x,1)];
const FIG={
 woman:()=>merge([street('woman'),...jewels(),...head(true),...wrists(.3,.146,true)]),
 saree:()=>merge([street('saree'),...jewels(),...head(true),...bun(),...plait(),...wrists(.45,.146,true)]),
 kameez:()=>merge([street('kameez'),...jewels().filter((_,i)=>i>1),...head(true),...plait(),...bun(),...wrists(.85,.15,true)]),
 kurta:()=>merge([street('kurta'),...head(false,true),(()=>{const g=far?new THREE.SphereGeometry(1,9,5,0,TAU,0,1.75).scale(.112,.1,.13).translate(0,.04,0):thin(pagri('#ffffff','#e9e9e9','plain'),2,2);return part(g.rotateY(Math.PI).scale(1.085,1.1,1.075).rotateX(-.14).translate(0,CH+.142,.012),W,3)})(),part(drape([[1.2,.045,.011,-.145,.13],[1.4,.038,.011,-.12,.1],[1.56,.022,.012,-.09,.05]],{seg:20,rings:10,pleats:4,crease:.002}).translate(.014,0,0),W,3),...wrists(.8,.168)]),
 shirt:()=>merge([street('shirt'),...[-1,1].map(s=>part(lay(MA,up(1.12),up(1.41),{off:.03,fold:0,seg:4,rings:10,a0:s*.62-.09,a1:s*.62+.09}),'#22252b',0,0,0,7)),part(at(new THREE.SphereGeometry(1,far?6:14,far?5:10).scale(.145,.21,.085),0,1.17,-.2),'#2f3b52',3,0,0,7),...near(()=>[part(at(new THREE.SphereGeometry(1,12,8).scale(.11,.1,.05),0,1.09,-.265),'#26304a',3,0,0,7)]),
  ...head(false),...near(()=>[...[-1,1].flatMap(s=>[part(at(new THREE.TorusGeometry(.0225,.0017,5,20).scale(1.1,.85,1),s*.033,CH+.114,.1415,0,s*.14),'#1c1815',8,0,0,8),part(at(new THREE.CylinderGeometry(.0014,.0014,.1,4),s*.069,CH+.118,.088,Math.PI/2,s*-.14),'#1c1815',8,0,0,8)]),part(at(new THREE.TorusGeometry(.0095,.0015,4,8,Math.PI),0,CH+.116,.145),'#1c1815',8,0,0,8)]),...wrists(.8,.168)])};
/** Every nth row and column of a turban: keeps the wound shape with far fewer triangles. */
function thin(g,a,b){const s=97,r=43,p=g.attributes.position,c=g.attributes.color,P=[],C=[],I=[],A=[],B=[];for(let i=0;i<s;i+=a)A.push(i);for(let j=0;j<r;j+=b)B.push(j);for(const j of B)for(const i of A){const q=j*s+i;P.push(p.getX(q),p.getY(q),p.getZ(q));C.push(c.getX(q),c.getY(q),c.getZ(q))}const w=A.length;for(let j=0;j<B.length-1;j++)for(let i=0;i<w-1;i++){const q=j*w+i;I.push(q,q+1,q+w+1,q,q+w+1,q+w)}const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(P,3));o.setAttribute('color',new THREE.Float32BufferAttribute(C,3));o.setIndex(I);o.computeVertexNormals();return o}
// ---- poses: right [shoulder forward, elbow, turn in, out], then left
export const POSE={easy:0,clasp:1,behind:2,photo:3,talk:4,hip:5,call:6,fold:7,kite:8,point:9,text:10};
const PT=[[.04,.3,.25,.09],[.06,.24,.2,.08], [.34,1.12,.95,.05],[.34,1.12,.95,.05], [-.62,.5,1.35,.12],[-.62,.5,1.35,.12], [1.0,1.15,.42,.02],[1.0,1.15,.42,.02], [.3,1.45,.15,.12],[.1,.5,.3,.08], [.05,.3,.2,.08],[-.4,1.35,1.0,.62], [.62,2.2,-.12,.3],[.05,.3,.2,.08], [.42,1.62,1.2,.1],[.34,1.5,1.2,.1], [2.15,.75,-.05,.06],[1.45,1.1,.05,.08], [1.5,.12,.0,.1],[.05,.3,.2,.08], [.42,1.62,.62,.05],[.05,.35,.25,.08]].map(a=>new THREE.Vector4(...a));
/** Joint turns for up to six falling people, filled in by the game. */
export const RAG=Array.from({length:54},()=>new THREE.Vector4(0,0,0,1));
const RIG=`attribute vec4 rig,cA,cB,cC,gait;uniform float uT;uniform vec4 uPose[22],uRag[54];uniform vec3 uHair[8];uniform highp sampler2D uTab;varying vec2 vCU;varying vec4 vPat;varying vec3 vHP;varying vec3 vPt,vBd;
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1.,0.,0.,0.,c,-s,0.,s,c);}mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0.,-s,0.,1.,0.,s,0.,c);}mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0.,-s,c,0.,0.,0.,1.);}
float bell(float x,float w){x/=w;return exp(-x*x);}
vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
// a falling body: the physics gives nine turns (head, arms, legs), each measured from the chest
void limb(inout vec3 p,inout vec3 n,vec4 a,vec4 b,vec3 o,float len,float w){vec3 v=p-o,e=vec3(0.,-len,0.);p=o+mix(qr(a,v),qr(a,e)+qr(b,v-e),w);n=normalize(mix(qr(a,n),qr(b,n),w));}
void act(inout vec3 p,inout vec3 n){vec4 rig=rig;float pw=rig.z>10.?(floor(rig.z/10.)-1.)/100.:1.;rig.z=mod(rig.z,10.);vec3 p0=p,n0=n;float id=rig.x,sw=rig.y,pk=gait.w,face=mod(pk,8.),pose=mod(floor(pk/8.),16.),opt=floor(pk/128.),ph=uT*gait.y+gait.x,go=max(gait.z,0.),kid=step(length(instanceMatrix[1].xyz),.83);
 bool hd=(id>3.5&&id<4.5)||(id>5.5&&id<7.2);
 if(hd){ivec2 q=ivec2(int(rig.w+.5),int(face+.5)*2);vec4 h=texelFetch(uTab,q,0);p=h.xyz;n=texelFetch(uTab,q+ivec2(0,1),0).xyz;vHP=p;vPt.z=h.w;if(id>6.5){float w=step(sw,0.),l=abs(sw),part=exp(-pow(p.x/.006,2.))*step(0.,p.z);p+=n*(w>.5?mix(-.001,.0125*smoothstep(.2,.7,h.w)*(1.-.6*part),l):mix(-.001,.0145*smoothstep(.15,.75,h.w)*(.75+.5*smoothstep(.12,.22,p.y)),l));}p.y+=${CH};}
 else if(rig.w>.5&&mod(floor(opt/exp2(rig.w-1.)),2.)<.5){p=vec3(0.,.4,0.);n=vec3(0.,1.,0.);return;}
 float neck=(id>2.9&&id<3.3)||hd||(id>7.2&&id<7.8)||(id>7.9&&p.y>1.5)?smoothstep(1.36,1.5,p.y):0.;
 if(gait.z<-9.5){int R=int(-gait.z-9.5)*9;float s=sign(sw);
  if(neck>0.&&sw==0.||hd){float k=hd||id>7.2&&id<7.8?max(neck,step(6.5,id)*.6):neck;if(kid>.5)p=mix(p,vec3(0.,1.42,.0)+(p-vec3(0.,1.42,.0))*1.24,k);vec4 q=normalize(mix(vec4(0.,0.,0.,1.),uRag[R],k));vec3 c=vec3(0.,1.47,-.005);p=c+qr(q,p-c);n=qr(q,n);}
  if(sw!=0.&&!hd){if(rig.z>1.){int A=R+(s>0.?1:3);vec3 o=vec3(s*(rig.z-1.),1.32,0.);limb(p,n,uRag[A],uRag[A+1],o,.275,smoothstep(-.225,-.325,p.y-o.y));}else{int A=R+(s>0.?5:7);vec3 o=vec3(s*.08,rig.z,0.);limb(p,n,uRag[A],uRag[A+1],o,.42,smoothstep(-.35,-.49,p.y-o.y));}p=mix(p0,p,pw);n=normalize(mix(n0,n,pw));}
  else if(!hd&&p.y<.95){float side=smoothstep(-.13,.13,p.x),k=smoothstep(.95,.7,p.y);vec3 a=p,b=p,na=n,nb=n;float w=smoothstep(.56,.4,p.y);limb(a,na,uRag[R+5],uRag[R+6],vec3(.08,.9,0.),.42,w);limb(b,nb,uRag[R+7],uRag[R+8],vec3(-.08,.9,0.),.42,w);p=mix(p,mix(b,a,side),k);n=normalize(mix(n,mix(nb,na,side),k));}
  return;}
 if(neck>0.&&sw==0.||hd){float k=hd||id>7.2&&id<7.8?max(neck,step(6.5,id)*.6):neck;if(kid>.5)p=mix(p,vec3(0.,1.42,.0)+(p-vec3(0.,1.42,.0))*1.24,k);
  vec3 c=vec3(0.,1.47,-.005);float idle=1.-go*.75;mat3 m=ry(k*idle*(.42*sin(uT*.23+gait.x*3.)*smoothstep(.1,.6,abs(sin(uT*.11+gait.x)))+(pose==4.?.12*sin(uT*.9+gait.x):0.)))*rx(-k*((pose==10.?.42:0.)+(pose==8.?-.38:0.)+(pose==3.?-.12:0.)+.035*sin(uT*.6+gait.x)));p=c+m*(p-c);n=m*n;}
 if(sw!=0.&&!hd){float s=sign(sw);if(rig.z>1.){vec4 a=uPose[int(pose+.5)*2+(s>0.?1:0)];float busy=step(.5,pose);
   float live=pose==4.?sin(uT*1.7+gait.x*2.+s):0.;a.x-=sw*sin(ph)*go*(1.-.85*busy)+live*.12*step(s,0.);a.y+=go*.22*(1.-busy)*(1.-sin(ph)*s)+live*.22*step(s,0.)+(pose==8.?.3*sin(uT*2.3+gait.x)*s:0.);a.x+=pose==8.?.14*sin(uT*2.3+gait.x)*s:0.;
   vec3 o=vec3(s*(rig.z-1.),1.32,0.);vec3 v=p-o;float w=smoothstep(-.225,-.325,v.y);mat3 E=ry(-s*a.z*w)*rx(a.y*w);vec3 el=vec3(0.,-.275,0.);v=el+E*(v-el);mat3 M=rz(s*a.w)*rx(a.x);p=o+M*v;n=M*E*n;}
  else{// one stride, from heel strike to heel strike: the knee gives as weight comes on, straightens, then folds to swing through; the ankle pushes off
   float f1=fract(ph/6.28319-.25+(s<0.?.5:0.)),run=step(1.2,go),gg=min(go,1.);float st=abs(sw)*(cos(f1*6.28319)*(1.+.45*run)+.2+.12*run)*gg,fl=(.05+.2*bell(f1-.13,.075)*(1.+run)+(.94+.62*run)*bell(f1-.73+.05*run,.115))*gg,an=(.24*bell(f1-1.,.09)+.24*bell(f1,.06)-.5*bell(f1-.6,.085))*gg;
   vec3 o=vec3(s*.08,rig.z,0.),v=p-o;float w=smoothstep(-.35,-.49,v.y),f=smoothstep(-.735,-.79,v.y);mat3 A=rx(an*f);vec3 ak=vec3(0.,-.78,0.);v=ak+A*(v-ak);mat3 K=rx(-fl*w);vec3 kn=vec3(0.,-.42,0.);v=kn+K*(v-kn);mat3 M=rx(st);p=o+M*v;n=M*K*A*n;}
  p=mix(p0,p,pw);n=normalize(mix(n0,n,pw));}
 if(id>2.1&&id<2.25||id>3.1&&id<3.3){float h=clamp(1.-p.y,0.,1.);p.x+=sin(ph+p.y*2.5)*.03*h*go;p.z+=cos(ph*2.+p.y*3.)*.022*h*go;}
 // a long shirt is carried by both thighs, and stands clear of whichever is forward
 if((id>.5&&id<1.5||id>2.9&&id<3.1)&&sw==0.&&p.y<.9){float side=smoothstep(-.12,.12,p.x),k=smoothstep(.9,.62,p.y),an=0.;for(int i=0;i<2;i++){float s=i==0?1.:-1.,f1=fract(ph/6.28319-.25+(s<0.?.5:0.));an+=(s>0.?side:1.-side)*.4*(cos(f1*6.28319)*(1.+.45*step(1.2,go))+.2)*min(go,1.);}
  vec3 o=vec3(0.,.88,0.);p=o+rx(an*k)*(p-o);p.z+=sign(p.z+.001)*k*.05*min(go,1.)*(.4+abs(an));}
 if(!(sw!=0.&&rig.z<1.&&!hd)&&!(p.y<.12)){float h=smoothstep(.1,1.1,p.y);p.x+=h*(.014*sin(uT*.41+gait.x*5.)*(1.-go)+.012*sin(ph)*go);p.y+=.004*sin(uT*1.3+gait.x*2.)*smoothstep(1.,1.25,p.y);}
 // shoulders turn against the hips, and the body rides over whichever leg is down
 if(go>0.){bool leg=sw!=0.&&rig.z<1.&&!hd;float h=leg?0.:smoothstep(.98,1.34,p.y)*(hd?.25:1.),g=min(go,1.),a=(.13*h-.07*(1.-smoothstep(.95,1.15,p.y)))*sin(ph)*g;mat3 Y=ry(a);p=Y*p;n=Y*n;float l=(.03+.1*step(1.2,go))*g*smoothstep(.85,1.,p.y);p.z+=(p.y-.9)*l;p.x-=cos(ph)*.017*g*(leg?.35:1.);p.y+=(cos(ph*2.)*.014-.006)*g*(1.+step(1.2,go));}
 p.y+=0.;}
`;
// cloth patterns, one per layer, drawn white on black
const SW=['plain','buti','bandhani','leheriya','stripe','brocade','check','jaal'];
function swatches(){const N=512,d=new Uint8Array(N*N*SW.length),c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d',{willReadFrequently:true});let s=9;const r=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
 SW.forEach((k,l)=>{g.setTransform(.5,0,0,.5,0,0);g.globalAlpha=1;g.fillStyle='#000';g.fillRect(0,0,1024,1024);if(k==='check'){for(let i=0;i<20;i++)for(const v of[0,1]){g.fillStyle='#fff';g.globalAlpha=.5;v?g.fillRect(0,i*51.2,1024,14):g.fillRect(i*51.2,0,14,1024);g.globalAlpha=.3;v?g.fillRect(0,i*51.2+24,1024,5):g.fillRect(i*51.2+24,0,5,1024)}}
  else if(k==='jaal'){g.strokeStyle='#fff';g.fillStyle='#fff';for(let j=-1;j<10;j++)for(let i=-1;i<11;i++){const x=(i+(j%2)/2)*102.4,y=j*113.8;g.lineWidth=4;g.beginPath();g.moveTo(x,y-56);g.bezierCurveTo(x+66,y-26,x+66,y+26,x,y+56);g.bezierCurveTo(x-66,y+26,x-66,y-26,x,y-56);g.stroke();for(let q=0;q<6;q++){g.beginPath();g.ellipse(x+Math.cos(q*1.047)*17,y+Math.sin(q*1.047)*17,11,6,q*1.047,0,7);g.fill()}}}
  else PATTERNS[k](g,1024,1024,'#ffffff','#000000',r);const p=g.getImageData(0,0,N,N).data;for(let i=0;i<N*N;i++)d[l*N*N+i]=p[i*4]});
 const t=new THREE.DataArrayTexture(d,N,N,SW.length);t.format=THREE.RedFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=8;t.needsUpdate=true;return t}
export function figMat(){
 const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.88,side:THREE.DoubleSide}),B=new THREE.Color(D.m.skin),time={value:0},U={uT:time,uPose:{value:PT},uRag:{value:RAG},uHair:{value:D.hair},uTab:{value:D.table}},F={uFace:{value:D.face},uSkin:{value:B},uSw:{value:swatches()},uWv:{value:weave()}};m.uniforms_={time};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,F);
  s.vertexShader=RIG+s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=normal,PP=position;vHP=vec3(0.);vBd=position;vPt=vec3(rig.x,rig.y,0.);act(PP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=PP;')
  .replace('#include <color_vertex>',`#include <color_vertex>
  {float id=rig.x,face=mod(gait.w,8.);vCU=uv;vPat=vec4(1.,.86,.55,0.);vec3 sk=mix(vec3(.225,.1,.052),vec3(.5,.275,.155),fract(gait.x*7.31));if(id>7.7){}else if(id>6.5)vColor.rgb*=uHair[int(face+.5)];else if(id>5.5){}else if(id>3.5)vColor.rgb*=sk;
   else if(id>2.5){vColor.rgb*=cC.rgb;vPat=vec4(cA.rgb,cC.w);}else if(id>1.5){vColor.rgb*=cB.rgb;vPat=vec4(cC.rgb,cB.w);}else if(id>.5){vColor.rgb*=cA.rgb;vPat=vec4(cB.rgb,cA.w);}
   float br=dot(vPat.rgb,vec3(.33)),me=id>2.5&&id<3.5?dot(cC.rgb,vec3(.33)):id>1.5&&id<2.5?dot(cB.rgb,vec3(.33)):dot(cA.rgb,vec3(.33));if(abs(br-me)<.16)vPat.rgb=me>.3?vPat.rgb*.25:mix(vPat.rgb,vec3(1.,.86,.55),.8);}`);
  s.fragmentShader=`uniform sampler2D uFace,uWv;uniform highp sampler2DArray uSw;uniform vec3 uSkin;varying vec2 vCU;varying vec4 vPat;varying vec3 vHP;varying vec3 vPt,vBd;float rgh,stn,wrk;
  float hh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1.,0.)),f.x),mix(hh(i+vec2(0.,1.)),hh(i+vec2(1.,1.)),f.x),f.y);}
  // folds: long ones that hang from shoulder and hip, short ones bunched at elbow, waist and knee
  float folds(vec3 b,float limb){float a=atan(b.x,b.z+.001),v=vn(vec2(a*3.1+b.y*2.2,b.y*3.2)+vPat.xy*9.),h=vn(vec2(a*1.6,b.y*21.+sin(a*2.+b.y*6.)*1.4)+vPat.yz*7.);float c=limb>.5?exp(-pow((b.y-(b.y>.8?1.04:.44))/.09,2.)):exp(-pow((b.y-1.0)/.11,2.))+.5*exp(-pow((b.y-1.3)/.07,2.));return v*.6+abs(h-.5)*2.*c*.75;}
  float hn(float x){float i=floor(x),f=fract(x);return mix(hh(vec2(i,1.)),hh(vec2(i+1.,1.)),f*f*(3.-2.*f));}
  `+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   {float id=vPt.x;rgh=.88;stn=0.;wrk=0.;
   if(id>7.7){rgh=.32;}
   else if(id>6.5){vec3 q=id>7.2?vec3(vCU.x*.4,vCU.y*.2,0.):vHP-vec3(0.,.12,.02);float a=id>7.2?vCU.x*6.28+vCU.y*5.:atan(q.x,q.y+.02),l=id>7.2?vCU.y:q.z;stn=hn(a*46.+hn(l*30.)*1.5)*.55+hn(a*115.+l*25.)*.45;
    if(id<7.2){float men=step(0.,vPt.y),L=abs(vPt.y);if(vPt.z+(stn-.5)*.5<.36+.12*L)discard;if(men>.5&&L>.3){float f=fwidth(a*130.);float c=hh(floor(vec2(a*130.+l*50.,l*90.)));if(c*step(f,1.2)+.5*step(1.2,f)<(L-.25)*.85)discard;}diffuseColor.rgb*=mix(1.,.45+.62*L,men);}
    diffuseColor.rgb*=.5+1.25*stn;rgh=.5;}
   else if(id>5.5){float r=length(vCU);vec3 ir=mix(vec3(.10,.045,.02),vec3(.025,.011,.006),smoothstep(.3,.47,r));vec3 e=mix(vec3(.72,.66,.6)*(1.-.35*smoothstep(.5,1.,r)),ir,smoothstep(.5,.45,r));e=mix(e,vec3(.004),smoothstep(.21,.17,r));e+=vec3(.75)*smoothstep(.1,.05,length(vCU-vec2(-.14,.17)));diffuseColor.rgb=e;rgh=.18;}
   else if(id>3.5){rgh=.58;if(id<4.5){float f=vPat.w;}}
   else if(id>.5){vec2 u=vCU;float limb=step(.01,abs(vPt.y)),fw=max(fwidth(u.x),fwidth(u.y));u*=limb>.5?vec2(.34,.5):vec2(1.);float k=texture(uSw,vec3(u,vPat.w)).r;float veil=step(3.1,id),skirt=step(2.1,id)*step(id,2.35);diffuseColor.rgb=mix(diffuseColor.rgb,vPat.rgb*(.55+.45*vColor.g/max(.05,max(vColor.r,max(vColor.g,vColor.b)))),k*.85*step(.5,vPat.w));
    if(veil+skirt>.5){float d=min(vCU.y,veil>.5?min(vCU.x,1.-vCU.x)*2.2:9.),along=(d==vCU.y?vCU.x*44.:vCU.y*26.),f=fwidth(along);vec3 au=vec3(.72,.44,.1);float band=smoothstep(.088,.084,d),teeth=step(d,.084+.03*(1.-abs(fract(along)*2.-1.))*smoothstep(.6,.2,f)),z=step(.5,fract(d*60.));vec2 c=vec2(fract(along)-.5,(d-.045)*22.);float fl=smoothstep(.36,.3,length(c))-smoothstep(.16,.12,length(c));vec3 bc=mix(vPat.rgb*.6,au,.25);bc=mix(bc,au*1.35,clamp(fl*smoothstep(.7,.25,f)+step(d,.012)+step(abs(d-.078),.006),0.,1.));diffuseColor.rgb=mix(diffuseColor.rgb,bc*(.75+.25*hh(floor(vec2(along*9.,d*300.)))),max(band,teeth));rgh=mix(rgh,.5,band);}
    diffuseColor.rgb*=.93+.14*texture2D(uWv,vCU*vec2(2.3,3.1)).x;if(id<2.6){wrk=folds(vBd,limb);diffuseColor.rgb*=.72+.42*wrk;}
    // cloth that has been washed and worn: a little faded, dusty at the hem
    float lm=dot(diffuseColor.rgb,vec3(.3,.55,.15));diffuseColor.rgb=mix(vec3(lm),diffuseColor.rgb,.80);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.33,.28,.22),smoothstep(.75,.05,vBd.y)*.22);}
   }`)
  .replace('#include <map_fragment>','')
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=rgh;')
  .replace('#include <metalnessmap_fragment>','float metalnessFactor=0.;')
  .replace('#include <normal_fragment_maps>',`{float id=vPt.x;if(id>.5&&id<3.5){vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec2 a=dFdx(vCU),b=dFdy(vCU);vec3 r1=cross(dy,normal),r2=cross(normal,dx),T=r1*a.x+r2*b.x,Bt=r1*a.y+r2*b.y;float dm=max(dot(T,T),dot(Bt,Bt)),sc=dm==0.?0.:inversesqrt(dm);float limb=step(.01,abs(vPt.y));vec2 u=vCU*(limb>.5?vec2(.5,1.):vec2(1.));
    vec2 w=(texture2D(uWv,u*vec2(1.7,1.3)).xy-.5)*1.1+(texture2D(uWv,u*7.).xy-.5)*.55;w*=faceDirection;normal=normalize(normal+(T*w.x+Bt*w.y)*sc*.62);if(id<2.6){float fr=smoothstep(14.,4.,length(vViewPosition));vec2 dH=vec2(dFdx(wrk),dFdy(wrk))*.021*fr;float dt=dot(dx,r1)*faceDirection;vec3 gr=sign(dt)*(dH.x*r1+dH.y*r2);normal=normalize(abs(dt)*normal-gr);}}
    else if(id>3.5&&id<5.5){float f=smoothstep(3.,.8,length(vViewPosition));vec2 q=vHP.xy*900.;normal=normalize(normal+.05*f*vec3(hh(floor(q))-.5,hh(floor(q)+7.)-.5,0.));}}`)
  .replace('#include <opaque_fragment>','{float id=vPt.x,rim=1.-saturate(dot(normal,normalize(vViewPosition)));if(id>3.5&&id<5.5)outgoingLight+=totalDiffuse*vec3(1.,.72,.6)*rim*rim*.18;else if(id>.5&&id<3.5)outgoingLight+=totalDiffuse*rim*rim*rim*.22;}\n#include <opaque_fragment>');
  // each face owns one tile of the sheet
  s.vertexShader=s.vertexShader.replace('varying vec2 vCU;','varying vec2 vCU;varying vec2 vFU;').replace('vCU=uv;','vCU=uv;vFU=vec2((clamp(uv.x,.004,.996)+mod(face,4.))*.25,(clamp(uv.y,.002,.998)+1.-floor(face/4.))*.5);');s.fragmentShader='varying vec2 vFU;\n'+s.fragmentShader.replace('float f=vPat.w;','diffuseColor.rgb*=texture2D(uFace,vFU).rgb/uSkin;')};
 m.customProgramCacheKey=()=>'crowd6';
 const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=RIG+s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position,NN=vec3(0.,1.,0.);act(transformed,NN);')};d.customProgramCacheKey=()=>'crowdDepth5';m.userData.depth=d;return m}
const made={};
/** Each outfit is built once; every district gets its own light copy that shares the same vertices. */
export const figure=(type,isFar)=>{const k=type+isFar;if(!made[k]){far=isFar;made[k]=weld(FIG[type]());far=false}const g=new THREE.BufferGeometry(),b=made[k];for(const n in b.attributes)g.setAttribute(n,b.attributes[n]);if(b.index)g.setIndex(b.index);return g};
export const TYPES=Object.keys(FIG);
