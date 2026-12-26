// Hawa Mahal, street (east) front. Bay rhythm and storey profile read from the 2026 reference photo.
import * as THREE from 'three';
import {wall,weather,relief} from './surface.js';
import {tint,box,merge,mesh,canvasTex,arch,dome,finial,chhatri,cyl} from './util.js';
export const OR='#be6e50', ORD='#a0593f', WH='#f4e4d2';
const GLASS=['#8f1a24','#1a3f8c','#c98a1a','#17613c','#b3421c'];
function lattice(g,x,y,w,h,s,glass){let r=0;for(let b=y-s;b<y+h+s;b+=s*.86,r++)for(let a=x-s+(r%2?s/2:0);a<x+w+s;a+=s){g.beginPath();for(let k=0;k<6;k++){const t=Math.PI/6+k*Math.PI/3;g.lineTo(a+Math.cos(t)*s*(glass?.5:.43),b+Math.sin(t)*s*(glass?.5:.43))}g.closePath();
 g.fillStyle=glass?GLASS[(r*3+Math.round(a/s)*2+(r%3))%5]:'#4a2115';g.fill()}}
function flower(g,x,y,r){g.fillStyle=WH;for(let k=0;k<6;k++){g.beginPath();g.ellipse(x+Math.cos(k*1.047)*r*.6,y+Math.sin(k*1.047)*r*.6,r*.42,r*.2,k*1.047,0,7);g.fill()}g.beginPath();g.arc(x,y,r*.2,0,7);g.fill()}
function panel(g,x,w,H,{glass=false,ground=false}){g.save();g.beginPath();g.rect(x,0,w,H);g.clip();g.fillStyle=OR;g.fillRect(x,0,w,H);
 const c=x+w/2,L=Math.max(4,w*.022);g.strokeStyle=WH;g.lineWidth=L;g.strokeRect(x+L*1.6,L*1.6,w-L*3.2,H-L*3.2);
 const aw=w*.68,top=H*.13,spr=H*.27,bot=ground?H*.9:H*.76;
 arch(g,c,top-L*3,spr,bot+L*2,aw+L*6);g.lineWidth=L*.7;g.stroke();
 arch(g,c,top,spr,bot,aw);g.fillStyle=ground?ORD:'#efd9c1';g.fill();g.lineWidth=L;g.stroke();
 g.save();arch(g,c,top,spr,bot,aw);g.clip();
 if(!ground)lattice(g,c-aw/2,top,aw,bot-top,glass?(w>300?46:36):(w>300?34:27),glass);
 else{g.strokeStyle=WH;g.lineWidth=L*.7;const q=aw*.42;g.strokeRect(c-q/2,H*.42,q,H*.2);g.fillStyle='#4a2115';g.fillRect(c-q*.3,H*.45,q*.6,H*.14);for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.beginPath();g.moveTo(c+a*q/2,H*.52+b*H*.1);g.lineTo(c+a*aw/2,H*.52+b*H*.2);g.stroke()}}
 g.restore();
 const sw=aw*.34,sh=H*.15,sy=bot-sh*1.08;arch(g,c,sy,sy+sh*.35,sy+sh,sw,3);g.fillStyle='#14614c';g.fill();g.strokeStyle=WH;g.lineWidth=L*.8;g.stroke();g.beginPath();g.moveTo(c,sy+4);g.lineTo(c,sy+sh);g.lineWidth=2;g.strokeStyle='#0a3a2d';g.stroke();
 if(!ground){g.strokeStyle=WH;g.lineWidth=L*.6;g.strokeRect(c-aw/2,H*.8,aw,H*.13);flower(g,c,H*.865,H*.045);if(w>300){flower(g,c-aw*.3,H*.865,H*.032);flower(g,c+aw*.3,H*.865,H*.032)}}
 flower(g,x+w*.15,H*.085,w*.05);flower(g,x+w*.85,H*.085,w*.05);g.restore()}
const COL={L:[0,512],LG:[512,512],N:[1024,256],NG:[1280,256],GL:[1536,320],GN:[1856,192]};
const cell=(g,x,w,H)=>{const c=x+w/2,aw=w*.68;g.save();arch(g,c,H*.13,H*.27,H*.76,aw);g.clip();lattice(g,c-aw/2,H*.13,aw,H*.63,w>300?46:36,true);g.fillStyle='#000';g.fillRect(c-aw*.17,H*.76-H*.162,aw*.34,H*.16);g.restore()};
const glow=()=>canvasTex(2048,1024,(g,W,H)=>{g.fillStyle='#000';g.fillRect(0,0,W,H);cell(g,512,512,H);cell(g,1280,256,H)});
const atlas=()=>canvasTex(2048,1024,(g,W,H)=>{panel(g,0,512,H,{});panel(g,512,512,H,{glass:true});panel(g,1024,256,H,{});panel(g,1280,256,H,{glass:true});panel(g,1536,320,H,{ground:true});panel(g,1856,192,H,{ground:true})});
const plan=(w,d,f)=>[[-w/2,0],[-w/2*f,d],[w/2*f,d],[w/2,0]];
function prism(p,y0,y1,s0,s1,c){const v=[],q=(a,b,cc)=>v.push(...a,...b,...cc),A=p.map(([x,z])=>[x*s0,y0,z*s0]),B=p.map(([x,z])=>[x*s1,y1,z*s1]);
 for(let i=0;i<p.length-1;i++){q(A[i],A[i+1],B[i+1]);q(A[i],B[i+1],B[i])}
 for(let i=1;i<p.length-1;i++){q(B[0],B[i],B[i+1]);q(A[0],A[i+1],A[i])}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.computeVertexNormals();return tint(g,c)}
function faces(p,y0,y1,cols){const v=[],u=[];for(let i=0;i<3;i++){const[a,b]=[p[i],p[i+1]],[o,w]=COL[cols[i]],u0=(o+2)/2048,u1=(o+w-2)/2048;
 v.push(a[0],y0,a[1],b[0],y0,b[1],b[0],y1,b[1],a[0],y0,a[1],b[0],y1,b[1],a[0],y1,a[1]);u.push(u0,0,u1,0,u1,1,u0,0,u1,1,u0,1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.computeVertexNormals();return g}
const WL=2.3,WN=1.16,H=3.05,B0=.72,B1=2.3;
function bay(kind){const big=kind[0]==='L'||kind==='GL',gr=kind[0]==='G',gl=kind.endsWith('G')&&!gr,w=(big?WL:WN)*.97,d=gr?.75:big?.85:1.0,p=plan(w,d,big?.72:.5),y0=gr?.35:B0;
 const skin=faces(p,y0,B1,gr?['GN',big?'GL':'GN','GN']:[gl?'NG':'N',big?(gl?'LG':'L'):(gl?'NG':'N'),gl?'NG':'N']),t=[];
 if(gr)t.push(prism(p,0,.24,1.1,1.1,WH),prism(p,.24,y0,1.04,1.04,ORD));
 else t.push(prism(p,.0,.22,.3,.62,ORD),prism(p,.22,.28,.72,.72,WH),prism(p,.28,.5,.7,.96,OR),prism(p,.5,.57,1.06,1.06,WH),prism(p,.57,y0,1.02,1.02,OR));
 t.push(prism(p,B1,B1+.07,1.05,1.14,WH),prism(p,B1+.07,B1+.13,1.17,1.17,WH),prism(p,B1+.13,B1+.2,1.02,1.0,ORD));
 const y=B1+.18;
 if(big){t.push(dome(w*.36,.78,OR,0,y,d*.42,18,.75),dome(w*.2,.5,OR,-w*.33,y,d*.36,12),dome(w*.2,.5,OR,w*.33,y,d*.36,12));
  const e=new THREE.TorusGeometry(w*.35,.045,6,20,Math.PI);e.scale(1,.72,1);t.push(tint(e.translate(0,y+.02,d*.42+w*.27*.75+.12),WH));
  t.push(finial(.42,0,y+.75,d*.42),finial(.3,-w*.33,y+.47,d*.36),finial(.3,w*.33,y+.47,d*.36))}
 else t.push(dome(w*.42,.62,OR,0,y,d*.42,14),finial(.4,0,y+.58,d*.42));
 return[skin,merge(t)]}
const SLOTS=['N','L','N','N','L','N','L','N','L','N','N','L','N'];
export function hawaMahal(){const grp=new THREE.Group(),sets={},tex=atlas();
 const skinMat=weather(new THREE.MeshStandardMaterial({map:tex,normalMap:relief(tex,{size:1536,depth:2.6}),roughness:.8,emissiveMap:glow(),emissive:'#ffffff',emissiveIntensity:0}),{peel:.22,bump:.3,streak:.8});
 const total=SLOTS.reduce((a,k)=>a+(k==='L'?WL:WN),0),base=1.1,D=3.4;let x=-total/2;const xs=SLOTS.map(k=>{const w=k==='L'?WL:WN,c=x+w/2;x+=w;return c});
 const put=(k,x,y,z=0,sy=1)=>(sets[k]??=[]).push(new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion(),new THREE.Vector3(1,sy,1)));
 for(let r=0;r<5;r++)SLOTS.forEach((k,i)=>{if(r===4&&(i<2||i>10))return;const glass=r>0&&r<4&&((i*7+r*4)%5<2);
  const mid=r===4?1.06-.055*Math.max(0,Math.abs(i-6)-1):1;put(r===0?'G'+k:k+(glass?'G':''),xs[i],base+r*H,0,mid)});
 for(const[i,s]of[[4,.6],[5,.7],[6,.86],[7,.7],[8,.6]])put(SLOTS[i],xs[i],base+5*H-.12,-.2,s);
 for(const[k,ms]of Object.entries(sets)){const[a,b]=bay(k);for(const[g,m]of[[a,skinMat],[b,wall]]){const im=new THREE.InstancedMesh(g,m,ms.length);ms.forEach((q,i)=>im.setMatrixAt(i,q));im.castShadow=im.receiveShadow=true;im.computeBoundingSphere();grp.add(im)}}
 const wallM=weather(new THREE.MeshStandardMaterial({color:OR,roughness:.88}),{peel:.22});
 const w5=xs[10]-xs[2]+WN,add=(w,h,d,x,y,z)=>{const m=mesh(new THREE.BoxGeometry(w,h,d),wallM);m.position.set(x,y,z);grp.add(m)};
 add(total,4*H-.6,D,0,base+(4*H-.6)/2,-D/2);add(w5,H,D-.6,0,base+4*H+H/2-.6,-D/2-.1);add(xs[8]-xs[4]+WL,1.5,1.6,0,base+5*H+.45,-1.02);add(WL,2.1,1.6,0,base+5*H+.75,-1.03);
 const t=[box(total+1.6,base,D+2.6,'#d9b48f',0,base/2,-D/2+.9),box(total+1.7,.12,D+2.75,WH,0,base,-D/2+.9)];
 for(let i=0;i<4;i++)t.push(box(5,.27,.4,'#cfa983',0,.14+i*.27,2.9-i*.38));
 const cx=xs[1],roofY=base+4*H-.55;for(const s of[-1,1])for(const f of[0,.5,1])t.push(finial(.55,s*(Math.abs(cx)+(f-.5)*2.4),roofY,-D+.2));
 grp.add(mesh(merge(t),wall));
 // flanking block (south) and watch tower (north)
 const win=(n,m)=>canvasTex(1024,1024,(g,W)=>{g.scale(2,2);W=512;g.fillStyle=OR;g.fillRect(0,0,W,W);g.strokeStyle=WH;g.lineWidth=4;g.strokeRect(10,10,W-20,W-20);const a=W/n,b=W/m;for(let i=0;i<n;i++)for(let j=0;j<m;j++){const X=i*a+a*.36,Y=j*b+b*.32,q=a*.28,h=b*.32;g.fillStyle=WH;g.fillRect(X-5,Y-5,q+10,h+10);g.fillStyle='#38190f';g.fillRect(X,Y,q,h);g.fillStyle='#14614c';g.fillRect(X+2,Y+h*.35,q/2-3,h*.65-2);g.fillRect(X+q/2+1,Y+h*.35,q/2-3,h*.65-2);g.strokeStyle='#0a3a2d';g.lineWidth=1;for(let s=0;s<5;s++){const y=Y+h*(.42+s*.11);g.beginPath();g.moveTo(X+3,y);g.lineTo(X+q-3,y);g.stroke()}g.fillStyle=WH;g.fillRect(X-9,Y-11,q+18,5);g.fillRect(X-7,Y+h+5,q+14,4)}});
 const block=(w,h,d,x,z,t)=>{const m=weather(new THREE.MeshStandardMaterial({map:t,normalMap:relief(t,{depth:3}),roughness:.88}),{peel:.22});const o=mesh(new THREE.BoxGeometry(w,h,d),[wallM,wallM,wallM,wallM,m,wallM]);o.position.set(x,h/2,z);grp.add(o)};
 const e=total/2;block(6.6,13.6,8,-e-3.3,-4.6,win(6,7));block(3.6,15,3.6,e+1.8,-2.6,win(2,5));
 const k=[];for(const[x,y,w,d,z]of[[-e-3.3,13.6,6.9,8.3,-4.6],[e+1.8,15,4.3,4.3,-2.6]]){k.push(box(w,.16,d,WH,x,y+.08,z));for(let i=0;i<=Math.round(w/.42);i++)k.push(box(.09,.75,.09,WH,x-w/2+.06+i*(w-.12)/Math.round(w/.42),y+.5,z+d/2-.08));for(let i=0;i<=Math.round(d/.6);i++)for(const s of[-1,1])k.push(box(.09,.75,.09,WH,x+s*(w/2-.06),y+.5,z-d/2+.08+i*(d-.16)/Math.round(d/.6)));k.push(box(w,.1,.14,WH,x,y+.9,z+d/2-.08),box(.14,.1,d,WH,x-w/2+.06,y+.9,z),box(.14,.1,d,WH,x+w/2-.06,y+.9,z))}
 k.push(...chhatri(2.1,OR,-e-4.6,13.75,-3),...chhatri(2.2,OR,e+1.8,15.15,-2.6),cyl(.04,.05,5,'#8f8a83',e+3.2,17.6,-3.9,6),box(1.3,.45,.03,'#e2842b',e+3.85,19.8,-3.9),box(1.3,.2,.031,'#f4e4d2',e+3.85,19.8,-3.9));
 grp.add(mesh(merge(k),wall));grp.userData={halfWidth:e,skinMat};return grp}
