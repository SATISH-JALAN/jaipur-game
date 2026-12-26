// Cloth: Rajasthani textile patterns drawn to canvas, folds and creases in the geometry, and one shared weave.
import * as THREE from 'three';
import {canvasTex} from './util.js';
const TAU=Math.PI*2,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const shade=(c,k)=>'#'+new THREE.Color(c).multiplyScalar(k).getHexString();
const seeded=s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
const hash=t=>[...t].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,7);

/** Surface relief shared by every garment: a thread grid with slubs, over soft crumples. Tiles. */
let weaveMap;
function weave(){
 if(weaveMap)return weaveMap;
 const N=512,r=seeded(11),h=new Float32Array(N*N),waves=[...Array(16)].map(()=>[Math.round((r()-.5)*9),Math.round((r()-.5)*9),r()*TAU]),slub=[...Array(N)].map(()=>.6+.8*r());
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  let c=0;for(const[a,b,p]of waves)c+=Math.sin(TAU*(a*x+b*y)/N+p);
  const u=x*TAU/8,v=y*TAU/8,over=((x>>3)+(y>>3))%2;
  h[y*N+x]=.62*c+.42*(over?Math.abs(Math.sin(u/2))*slub[x]:Math.abs(Math.sin(v/2))*slub[y]);
 }
 const cv=document.createElement('canvas');cv.width=cv.height=N;const g=cv.getContext('2d'),d=g.createImageData(N,N),H=(x,y)=>h[((y+N)%N)*N+(x+N)%N];
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=(y*N+x)*4;d.data[i]=128+clamp((H(x-1,y)-H(x+1,y))*85,-120,120);d.data[i+1]=128+clamp((H(x,y+1)-H(x,y-1))*85,-120,120);d.data[i+2]=235;d.data[i+3]=255}
 g.putImageData(d,0,0);weaveMap=new THREE.CanvasTexture(cv);weaveMap.wrapS=weaveMap.wrapT=THREE.RepeatWrapping;weaveMap.anisotropy=8;return weaveMap;
}

const PATTERNS={
 plain(){},
 /** Sanganeri block print: a five-petal flower with stem and two leaves, slightly misregistered like real blocks. */
 buti(g,W,H,m,base,r){const nx=16,ny=11,leaf=shade(m,.62);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=(i+(j%2)/2+.25)*W/nx+(r()-.5)*2,y=(j+.5)*H*.85/ny+(r()-.5)*2;g.globalAlpha=.78+.22*r();g.fillStyle=leaf;g.fillRect(x-1,y+5,2,15);for(const s of[-1,1]){g.beginPath();g.ellipse(x+s*6,y+15,7,2.8,s*-.7,0,TAU);g.fill()}g.fillStyle=m;for(let k=0;k<5;k++){const a=k*TAU/5-1.57;g.beginPath();g.ellipse(x+Math.cos(a)*6.5,y+Math.sin(a)*6.5,5.4,3.6,a,0,TAU);g.fill()}g.fillStyle=base;g.beginPath();g.arc(x,y,2.3,0,TAU);g.fill()}g.globalAlpha=1},
 /** Bandhani tie-dye: rings of tiny resist dots with a dark centre. */
 bandhani(g,W,H,m,base,r){const dot=(x,y,q=3.1)=>{g.fillStyle=m;g.globalAlpha=.7+.3*r();g.beginPath();g.ellipse(x,y,q*(.8+.4*r()),q,r(),0,TAU);g.fill();g.globalAlpha=.8;g.fillStyle=shade(base,.7);g.fillRect(x-.8,y-.8,1.6,1.6)};const n=8,mh=5;for(let j=0;j<mh;j++)for(let i=0;i<n;i++){const x=(i+(j%2)/2+.25)*W/n,y=(j+.5)*H*.85/mh;for(const[q,c]of[[12,6],[25,13],[39,20]])for(let k=0;k<c;k++)dot(x+Math.cos(k*TAU/c)*q,y+Math.sin(k*TAU/c)*q);dot(x,y,4)}for(let i=0;i<90;i++)for(const q of[0,1,2,3,4,5])dot((i+.5)*W/90,q*H*.85/5+4,2.3);g.globalAlpha=1},
 /** Leheriya: diagonal waves of resist dye. */
 leheriya(g,W,H,m,base,r){const n=22;for(let i=-n;i<n*2;i++)for(const[o,w,a]of[[0,13,.95],[17,4,.7],[25,3,.55]]){g.strokeStyle=m;g.globalAlpha=a*(.85+.15*r());g.lineWidth=w;g.beginPath();for(let y=0;y<=H;y+=16){const x=i*W/n+o+y*1.0+Math.sin(y*TAU/H*4)*12;y?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}g.globalAlpha=1},
 stripe(g,W,H,m,base,r){for(let i=0;i<64;i++){g.fillStyle=m;g.globalAlpha=i%4?.25:.75;g.fillRect(i*W/64,0,i%4?2:4,H)}g.globalAlpha=1},
 /** Brocade: gold paisley and lattice for the waistcoats. */
 brocade(g,W,H,m,base,r){g.strokeStyle=m;g.fillStyle=m;g.lineWidth=2;const n=14,q=W/n;for(let j=0;j<Math.ceil(H/q)*2;j++)for(let i=0;i<=n;i++){const x=(i+(j%2)/2)*q,y=j*q/2;g.globalAlpha=.5;g.beginPath();g.moveTo(x,y-q/2);g.lineTo(x+q/2,y);g.lineTo(x,y+q/2);g.lineTo(x-q/2,y);g.closePath();g.stroke();g.globalAlpha=.9;g.beginPath();g.moveTo(x,y-14);g.bezierCurveTo(x+16,y-6,x+13,y+13,x,y+13);g.bezierCurveTo(x-13,y+13,x-10,y-3,x,y-14);g.fill();g.fillStyle=base;g.beginPath();g.arc(x,y+4,4,0,TAU);g.fill();g.fillStyle=m}g.globalAlpha=1}};

/** A bolt of cloth, v=0 at the hem. {c ground, m motif, b border, p pattern}. */
export function fabric({c,m,b,p}){
 const r=seeded(hash(c+(m||'')+(p||'')));
 const px=m||b?704:256,t=canvasTex(px,px,g=>{
  const W=1024,H=1024;g.scale(px/W,px/H);
  g.fillStyle=c;g.fillRect(0,0,W,H);
  for(let i=0;i<70;i++){const x=r()*W,y=r()*H,q=60+r()*190,k=r()>.5,e=g.createRadialGradient(x,y,0,x,y,q);e.addColorStop(0,k?'rgba(255,240,215,.07)':'rgba(40,15,5,.075)');e.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=e;g.fillRect(x-q,y-q,q*2,q*2)}
  PATTERNS[p||(m?'buti':'plain')](g,W,H,m||shade(c,.6),c,r);
  if(b){ // woven border: band, temple teeth, flower chain, zari lines
   const y=H*.865;g.fillStyle=b;g.fillRect(0,y,W,H-y);g.fillStyle=shade(b,.55);g.fillRect(0,y+8,W,3);g.fillRect(0,H-26,W,3);
   g.fillStyle='#e2b64e';for(let i=0;i<64;i++){const x=(i+.5)*W/64;g.beginPath();g.moveTo(x-7,y);g.lineTo(x,y-17);g.lineTo(x+7,y);g.fill()}
   for(let i=0;i<32;i++){const x=(i+.5)*W/32,yy=y+54;g.fillStyle='#f0cf78';for(let k=0;k<8;k++){g.beginPath();g.ellipse(x+Math.cos(k*TAU/8)*9,yy+Math.sin(k*TAU/8)*9,5.5,2.8,k*TAU/8,0,TAU);g.fill()}g.fillStyle=c;g.beginPath();g.arc(x,yy,4,0,TAU);g.fill();g.fillStyle='#e2b64e';g.beginPath();g.arc(x+16,yy,2.6,0,TAU);g.arc(x+16,yy-11,1.8,0,TAU);g.arc(x+16,yy+11,1.8,0,TAU);g.fill()}
   for(const[yy,h]of[[y-1,5],[y+17,3],[H-38,4],[H-18,18]]){const e=g.createLinearGradient(0,yy,0,yy+h);e.addColorStop(0,'#fbe6a4');e.addColorStop(.5,'#cf9a34');e.addColorStop(1,'#8f641c');g.fillStyle=e;g.fillRect(0,yy,W,h)}
   g.strokeStyle='rgba(90,55,10,.55)';g.lineWidth=1;for(let x=0;x<W;x+=5){g.beginPath();g.moveTo(x,H-18);g.lineTo(x+4,H);g.stroke()}}
  const d=g.createLinearGradient(0,H*.72,0,H);d.addColorStop(0,'rgba(95,62,36,0)');d.addColorStop(1,'rgba(95,62,36,.17)');g.fillStyle=d;g.fillRect(0,H*.72,W,H);
 },{repeat:true});
 // the drawing is only needed until it reaches the graphics card
 const cv=t.image;t.onUpdate=()=>{cv.width=cv.height=1;t.onUpdate=null};return t;
}

const fuzz=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','{float rim=1.-saturate(dot(normal,normalize(vViewPosition)));outgoingLight+=totalDiffuse*rim*rim*rim*.75;}\n#include <opaque_fragment>')};
export function cloth(o,{wrap=6,rough=.88,rep}={}){
 const n=weave().clone();n.repeat.set(wrap,wrap);n.needsUpdate=true;
 const map=fabric(o);if(rep)map.repeat.set(...rep);const m=new THREE.MeshStandardMaterial({map,normalMap:n,normalScale:new THREE.Vector2(.42,.42),vertexColors:true,side:THREE.DoubleSide,roughness:o.p==='brocade'?.55:rough});m.onBeforeCompile=fuzz;return m;
}
/** Vertex-coloured version for turbans and small pieces. */
export const plainCloth=()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9});m.onBeforeCompile=fuzz;return m};

const cat=(a,b,c,d,t)=>b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));
/** Draped surface through rings [y, rx, rz, cz, fold]. Folds wander and fork as they fall; valleys are darker. */
export function drape(R,{seg=64,rings=26,a0=0,a1=TAU,pleats=14,seed=1,crease=.004,ao=.5,warp}={}){
 const P=[],U=[],C=[],I=[],W=seg+1,n=R.length-1,g=(j,k)=>R[clamp(j,0,n)][k]||0,y0=R[0][0],yn=R[n][0],closed=Math.abs(a1-a0-TAU)<1e-6;
 const p1=pleats,p2=Math.max(1,Math.round(pleats*.58)),p3=Math.round(pleats*1.7),q=[3,5,8].map((f,i)=>[f,7+i*9+seed%3,seed*(i+1.7)]);
 for(let j=0;j<=rings;j++){
  const f=j/rings*n,i0=Math.min(n-1,Math.floor(f)),t=f-i0,v=k=>cat(g(i0-1,k),g(i0,k),g(i0+1,k),g(i0+2,k),t),y=v(0),rx=Math.max(0,v(1)),rz=Math.max(0,v(2)),cz=v(3),fo=Math.max(0,v(4));
  for(let i=0;i<=seg;i++){
   const a=a0+(a1-a0)*i/seg,d=y*4;let s=.58*Math.sin(a*p1+.5*Math.sin(d+seed))+.3*Math.sin(a*p2+seed*2.1+.8*Math.sin(d*.7+1))+.2*Math.sin(a*p3+seed+d*.4);
   s=s>0?Math.pow(s,.8):s*1.12;let c=0;for(const[aa,b,ph]of q)c+=Math.sin(a*aa+y*b+ph+Math.sin(a*2+y*6));c=(1-Math.abs(c)/1.6);
   const k=1+fo*s,cr=crease*c;let x=Math.sin(a)*(rx*k+cr),z=Math.cos(a)*(rz*k+cr)+cz,yy=y;if(warp)[x,yy,z]=warp(x,y,z,a);
   P.push(x,yy,z);U.push((a-a0)/(a1-a0)*1,(y-y0)/(yn-y0||1));
   const o=1-ao*Math.min(1,fo*16)*clamp(.5-s*.62)-Math.min(.16,crease*22)*clamp(.5-c);C.push(o,o*.985,o*.965)}}
 for(let j=0;j<rings;j++)for(let i=0;i<seg;i++){const p=j*W+i;I.push(p,p+1,p+W+1,p,p+W+1,p+W)}
 const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(P,3));o.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));o.setAttribute('color',new THREE.Float32BufferAttribute(C,3));o.setIndex(I);o.computeVertexNormals();
 if(closed){const m=o.attributes.normal,a=new THREE.Vector3(),b=new THREE.Vector3();for(let j=0;j<=rings;j++){a.fromBufferAttribute(m,j*W);b.fromBufferAttribute(m,j*W+seg);a.add(b).normalize();m.setXYZ(j*W,a.x,a.y,a.z);m.setXYZ(j*W+seg,a.x,a.y,a.z)}}
 return o;
}
/** Tube down -y for sleeves and trouser legs, creased around the joint at `bend` and gathered at the cuff.
 *  Weights: bone 0 above the shoulder or hip, 1 the upper limb, 2 below the joint. */
export function tube(R,{L,bend,top=.05,seg=26,rings=44,seed=1,crease=.006,cuff=.5,repeat=1}){
 const P=[],U=[],C=[],SI=[],SW=[],I=[],W=seg+1,n=R.length-1;
 for(let j=0;j<=rings;j++){const y=top-(top+L)*j/rings;let i0=0;while(i0<n-1&&y<R[i0+1][0])i0++;const A=R[i0],B=R[i0+1],t=ss(0,1,(y-A[0])/(B[0]-A[0])),rx=A[1]+(B[1]-A[1])*t,rz=A[2]+(B[2]-A[2])*t,cx=(A[3]||0)+((B[3]||0)-(A[3]||0))*t;
  const near=Math.exp(-(((y+bend)/.085)**2)),low=ss(-L+.13,-L+.02,y),amp=crease*(.3+1.15*near+cuff*low)*ss(.06,-.04,y);
  for(let i=0;i<=seg;i++){const a=i/seg*TAU,w=Math.sin(y*(135+25*low)+2.4*Math.sin(a+seed)+1.1*Math.sin(a*2-seed)+seed)*.6+Math.sin(y*64+2.2*Math.cos(a*2+seed*2)+a)*.4+.25*Math.sin(a*5+y*22+seed),k=amp*w;
   P.push(Math.sin(a)*(rx+k)+cx,y,Math.cos(a)*(rz+k));U.push(i/seg*repeat,(y+L)/(top+L));const o=1-.34*clamp(-w)*Math.min(1,amp/.004)-.10*near;C.push(o,o*.985,o*.965);
   const f=ss(-bend+.045,-bend-.045,y),s=ss(-.07,.06,y);SI.push(0,1,2,0);SW.push(s*.75,(1-s*.75)*(1-f),(1-s*.75)*f,0)}}
 for(let j=0;j<rings;j++)for(let i=0;i<seg;i++){const p=j*W+i;I.push(p,p+W,p+W+1,p,p+W+1,p+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(SI,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(SW,4));g.setIndex(I);g.computeVertexNormals();
 const m=g.attributes.normal,a=new THREE.Vector3(),b=new THREE.Vector3();for(let j=0;j<=rings;j++){a.fromBufferAttribute(m,j*W);b.fromBufferAttribute(m,j*W+seg);a.add(b).normalize();m.setXYZ(j*W,a.x,a.y,a.z);m.setXYZ(j*W+seg,a.x,a.y,a.z)}
 return g;
}
/** Rajasthani pagri: a long cloth wound in crossing diagonal rolls. Sized to sit on a head centred at the origin. */
export function pagri(c,m,style='plain'){
 const seg=96,rings=42,P=[],C=[],I=[],W=seg+1,A=new THREE.Color(c),B=new THREE.Color(m||shade(c,.72)),k=new THREE.Color();
 for(let j=0;j<=rings;j++){const v=j/rings;for(let i=0;i<=seg;i++){const a=i/seg*TAU,f=Math.cos(a);
  const r1=v*5.2+.62*Math.sin(a+.5),r2=v*5.2-.72*Math.sin(a-.2)+.5,h=x=>Math.pow(Math.abs(Math.sin(Math.PI*x)),.55),h1=h(r1),h2=h(r2)-.13-.25*ss(.2,-.6,f),top=h1>h2,roll=Math.max(h1,h2),x=top?r1:r2;
  const strand=Math.sin(x*TAU*3+a*2)*.5+Math.sin(x*TAU*5.3-a*3+1)*.35,prof=Math.pow(Math.sin(Math.PI*clamp(.17+v*.83)),.52);
  const r=(.093*prof+.021*roll*ss(1,.82,v)+.0016*strand)*(v>.995?.02:1),y=-.012+.108*Math.pow(v,.85)+.016*f*(1-v)+.004*roll;
  P.push(Math.sin(a)*r*.97,y,Math.cos(a)*r*1.12-.004);
  const w=style==='leheriya'?ss(.1,.3,Math.sin(a*17+v*26)):style==='bandhani'?ss(.72,.86,Math.sin(a*44)*Math.sin(x*TAU*3.2)):0;k.copy(A).lerp(B,w).multiplyScalar((.42+.62*Math.pow(roll,.8))*(1+.09*strand));C.push(k.r,k.g,k.b)}}
 for(let j=0;j<rings;j++)for(let i=0;i<seg;i++){const p=j*W+i;I.push(p,p+1,p+W+1,p,p+W+1,p+W)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();return g;
}
