// Buildings you can walk into: police station, garage, clinic and home. Also the road up to Nahargarh.
import * as THREE from 'three';
import {solid,tint,at,box,cyl,merge,mesh,lit,canvasTex,chhatri} from './util.js';
import {wall} from './surface.js';
const WH='#f4e4d2';
export const CIVIC={station:{x:150,z:-6,door:[150,3.4],name:'Police station'},garage:{x:190,z:-6,door:[190,4],name:'Garage'},clinic:{x:222,z:-6,door:[222,3.4],name:'Clinic'},home:{x:252,z:-6,door:[252,3.4],name:'Home'}};
const sign=(hi,en,bg,w=7)=>{const t=canvasTex(1024,180,(g,W,H)=>{g.fillStyle=bg;g.fillRect(0,0,W,H);g.strokeStyle='#f4e4d2';g.lineWidth=8;g.strokeRect(12,12,W-24,H-24);g.fillStyle='#fff6e4';g.textAlign='center';g.textBaseline='middle';g.font='700 84px Mukta,"Nirmala UI",sans-serif';g.fillText(hi,W*.29,H/2+8);g.font='700 70px Mukta,sans-serif';g.fillText(en,W*.71,H/2+6)});return new THREE.Mesh(new THREE.PlaneGeometry(w,w*.176),new THREE.MeshStandardMaterial({map:t,roughness:.7,emissiveMap:t,emissive:'#fff',emissiveIntensity:.12}))};
/** A real room: four walls with a doorway, a floor, a roof with a parapet. Each piece is also solid. */
function room(t,{x,w,d=13,h=4.2,c,door=2.6,open=false,back=0,doorH=2.7}){const z1=1.6,z0=z1-d,T=.35,S=(a,b,y0,y1,p,q,col=c)=>{t.push(box(b-a,y1-y0,q-p,col,(a+b)/2,(y0+y1)/2,(p+q)/2));solid.box.push([a,b,y0,y1,p,q])},x0=x-w/2,x1=x+w/2,D=door/2;
 S(x0,x1,0,.17,z0,z1,'#b79a80');S(x0,x0+T,0,h,z0,z1);S(x1-T,x1,0,h,z0,z1);S(x0,x1,0,h,z0,z0+T);
 S(x0,x-D,0,h,z1-T,z1);S(x+D,x1,0,h,z1-T,z1);S(x-D,x+D,doorH,h,z1-T,z1);S(x0-.2,x1+.2,h,h+.25,z0-.2,z1+.5,WH);
 for(const[a,b,p,q]of[[x0,x1,z1-.2,z1+.1],[x0,x1,z0,z0+.3],[x0,x0+.3,z0,z1],[x1-.3,x1,z0,z1]])S(a,b,h+.25,h+1.1,p,q);
 for(let i=0;i<w/1.5-1;i++)t.push(tint(at(new THREE.CylinderGeometry(.42,.42,.24,10,1,false,0,Math.PI),x0+.9+i*1.5,h+1.1,z1-.05,Math.PI/2),c));
 for(const s of[-1,1]){t.push(box(.3,doorH+.3,.16,WH,x+s*(D+.15),(doorH+.3)/2,z1+.05));if(w/2-D>2.6){const X=x+s*(D+(w/2-D)/2);t.push(box(1.7,1.6,.1,WH,X,2,z1+.03),box(1.4,1.3,.12,'#2d2622',X,2,z1+.05));for(let i=0;i<6;i++)t.push(box(.04,1.3,.05,'#8a8580',X-.6+i*.24,2,z1+.13))}}
 return{S,x0,x1,z0,z1,h}}
export function buildCivic(grp){const t=[],g=[],P=(...a)=>solid.box.push(a),put=(m,x,y,z,ry=0)=>{m.position.set(x,y,z);m.rotation.y=ry;grp.add(m)};
 {const x=150,r=room(t,{x,w:22,c:'#cf7a5c',door:3});put(sign('पुलिस थाना','POLICE','#1d3f73',9),x,3.55,1.72);
  // desk, benches, notice board and a barred lock-up
  r.S(x-4.4,x-1,0,1.05,-5.4,-4.5,'#6b4a30');t.push(box(3.6,.06,1.1,'#8a5f3c',x-2.7,1.08,-4.95),box(.5,.36,.05,'#22262c',x-3.4,1.32,-4.9),box(.35,.05,.25,'#e9e2d2',x-2,1.13,-4.8));for(const z of[-3,-1]){t.push(box(.5,.08,1.6,'#7a5236',x-10,.62,z));r.S(x-10.3,x-9.7,0,.6,z-.8,z+.8,'#5b3a24')}
  t.push(box(2.4,1.4,.05,'#6d5a3a',x-6.5,2,-10.98),...[0,1,2,3,4].map(i=>box(.36,.5,.02,['#efe6d2','#f3d79a','#e4ddd0'][i%3],x-7.3+i*.42,2+(i%2?.2:-.15),-10.94)));
  for(const z of[-11,-7.4,-3.8])if(z>-11)r.S(x+4,x+10.6,0,3,z-.08,z+.08,'#c9bfae');for(let i=0;i<26;i++)g.push(cyl(.025,.025,3,'#4a4d52',x+4,1.6,-10.9+i*.275,6));t.push(box(.08,.08,7.2,'#4a4d52',x+4,3.08,-7.3),box(.08,.08,7.2,'#4a4d52',x+4,1.2,-7.3));P(x+3.94,x+4.06,0,3,-10.9,-9.1);P(x+3.94,x+4.06,0,3,-7.8,-3.8);for(const z of[-9.3,-5.7])t.push(box(.7,.35,2,'#8c8272',x+10,.4,z));
  t.push(cyl(.05,.07,9,'#d8d4c8',x+9,4.5,5.5,8),box(1.9,.42,.03,'#f08a24',x+8,8.7,5.5),box(1.9,.42,.03,'#f7f3ea',x+8,8.28,5.5),box(1.9,.42,.03,'#2c8a3f',x+8,7.86,5.5));solid.post.push([x+9,5.5,.12,0,9])}
 {const x=190,r=room(t,{x,w:16,c:'#8fa3a0',door:7,doorH:3.5});put(sign('रंग गैरेज','GARAGE','#7a2430',7),x,3.86,1.72);for(let i=0;i<5;i++){t.push(cyl(.33,.33,.2,'#1b1a19',x-6.8,.3+i*.21,-9.8,14));t.push(cyl(.2,.2,.42,['#c21f4a','#e8b71c','#1f7a3f','#23598a','#efe6d2'][i],x+6.9,.38,-9.6+i*.7,12))}r.S(x-3,x+3,0,.95,-10.9,-10.2,'#5b5148');t.push(box(3.4,1.4,.05,'#3b3f42',x,2.2,-10.98))}
 {const x=222,r=room(t,{x,w:14,c:'#e6ddd0'});put(sign('चिकित्सालय','CLINIC','#1f6b57',7),x,3.55,1.72);t.push(box(1,.3,.06,'#c8232c',x+5.4,3.2,1.68),box(.3,1,.06,'#c8232c',x+5.4,3.2,1.68));for(const z of[-9,-6.4]){r.S(x+3.4,x+5.6,0,.55,z-.5,z+.5,'#f2efe8');t.push(box(.5,.12,.8,'#cfe0e6',x+5.2,.62,z))}r.S(x-4.6,x-2.6,0,1,-6,-5.4,'#7f9a94')}
 {const x=252,r=room(t,{x,w:12,c:'#c9704a',door:1.8});put(sign('घर','HOME','#6b2a50',4.4),x,3.4,1.72);r.S(x+2.6,x+5.4,0,.5,-10.6,-8.6,'#6b4529');t.push(box(2.7,.16,1.9,'#d9a441',x+4,.6,-9.6),box(.5,.14,1.4,'#f4eadb',x+5,.72,-9.6),box(2,.04,3,'#8e2036',x-1,.2,-6.5),box(1.6,.03,2.6,'#d9a441',x-1,.215,-6.5));r.S(x-5.4,x-4.4,0,1.1,-10.8,-7.8,'#7a5236');t.push(...chhatri(3,'#c9704a',x+3.4,4.45,-4,WH))}
 for(let x=132;x<270;x+=22){t.push(cyl(.09,.14,6.4,'#1d2422',x,3.3,9.6,8));solid.post.push([x,9.6,.16,0,6])}
 const m=mesh(merge(t),lit);grp.add(m,mesh(merge(g),lit))}
// ---- the road up to the fort
const WAY=[[300,-14],[300,-90],[300,-200],[306,-330],[340,-398],[430,-415],[560,-417],[600,-434],[560,-451],[430,-450],[350,-451],[312,-468],[350,-485],[430,-486],[560,-492],[598,-513],[560,-535],[480,-538],[412,-538],[396,-538]];
let PATH;export function fortRoad(top){if(PATH)return PATH;const c=new THREE.CatmullRomCurve3(WAY.map(([x,z])=>new THREE.Vector3(x,0,z)),false,'centripetal'),n=560,P=c.getSpacedPoints(n),L=c.getLength(),s0=318/L,s1=1-26/L;P.forEach((p,i)=>{const s=i/n,f=Math.min(1,Math.max(0,(s-s0)/(s1-s0)));p.y=.1+(top-.1)*(f<.04?f*f/.08:f>.96?1-(1-f)**2/.08:(f-.02)/.96)});return PATH={P,L}}
// ---- the ring road: from Jawahar Circle in the south, round the west of the old city, to the foot of the fort road
const LOOP=[[-950,-22],[-951,-110],[-938,-230],[-880,-318],[-780,-344],[-600,-338],[-420,-346],[-240,-334],[-60,-344],[110,-336],[215,-330],[272,-306],[296,-262]];
let RING;export function ringRoad(){if(RING)return RING;const c=new THREE.CatmullRomCurve3(LOOP.map(([x,z])=>new THREE.Vector3(x,.07,z)),false,'centripetal');return RING={P:c.getSpacedPoints(480),L:c.getLength()}}
/** Cut and fill: the hillside bends to meet the road. */
export const carve=(x,z,h)=>{let d=1e9,y=0;for(let i=130;i<PATH.P.length;i+=2){const p=PATH.P[i],q=(p.x-x)**2+(p.z-z)**2;if(q<d){d=q;y=p.y}}d=Math.sqrt(d);const k=Math.min(1,Math.max(0,(d-7.5)/11)),e=k*k*(3-2*k);return(y-.35)*(1-e)+h*e};
export const roadGap=(x,z)=>{let d=1e9;for(let i=0;i<PATH.P.length;i+=4){const p=PATH.P[i];d=Math.min(d,(p.x-x)**2+(p.z-z)**2)}d=Math.sqrt(d);const R=ringRoad().P;let e=1e9;for(let i=0;i<R.length;i+=3){const p=R[i];e=Math.min(e,(p.x-x)**2+(p.z-z)**2)}return Math.min(d,Math.sqrt(e)-3.2)};
export function buildFortRoad(grp,mat,{P,L}=PATH,W=4.1,from=150){const V=[],U=[],I=[],st=[],d=new THREE.Vector3();P.forEach((p,i)=>{d.subVectors(P[Math.min(i+1,P.length-1)],P[Math.max(0,i-1)]).setY(0).normalize();const nx=-d.z,nz=d.x,v=i/(P.length-1)*L/8;for(const[o,y]of[[-W-.1,-1.6],[-W,0],[W,0],[W+.1,-1.6]]){V.push(p.x+nx*o,p.y+y,p.z+nz*o);U.push(o/(W*1.95)+.5,v)}
  if(from>900){if(i%4===0)st.push(at(tint(new THREE.BoxGeometry(.13,.02,2.4),'#e9dfc9'),0,0,0,0,Math.atan2(d.x,d.z)).translate(p.x,p.y+.012,p.z));for(const s of[-1,1])st.push(at(tint(new THREE.BoxGeometry(.12,.02,L/P.length+.1),'#d9b64a'),0,0,0,0,Math.atan2(d.x,d.z)).translate(p.x+nx*s*(W-.35),p.y+.012,p.z+nz*s*(W-.35)))}
  if(i>from&&i%2===0)for(const s of[-1,1])if(i<P.length-14){const x=p.x+nx*s*(W+.25),z=p.z+nz*s*(W+.25),a=Math.atan2(d.x,d.z);st.push(at(tint(new THREE.BoxGeometry(.4,.62,2.1),i%4?'#e8dfcd':'#2b2724'),0,0,0,0,a).translate(x,p.y+.2,z))}});
 for(let i=0;i<P.length-1;i++)for(let k=0;k<3;k++){const a=i*4+k,b=a+4;I.push(a,b,a+1,a+1,b,b+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();if(g.attributes.normal.getY(4*50+1)<0){for(let i=0;i<I.length;i+=3)[I[i],I[i+1]]=[I[i+1],I[i]];g.setIndex(I);g.computeVertexNormals()}
 const m=mesh(g,mat,{cast:false}),k=mesh(merge(st),lit);grp.add(m,k);m.userData.ground='road';solid.mesh.push(m,k)}
