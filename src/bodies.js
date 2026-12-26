// People made in Blender: anatomy, skin and motion from free (CC0) libraries, clothes draped by simulation.
// They answer to the same .pose/.live/.limp as the sculpted people in heroes.js.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone} from 'three/addons/utils/SkeletonUtils.js';
import {acts} from './heroes.js';
import {skinMat} from './skin.js';
import {pagri} from './cloth.js';
import {lerp} from './util.js';
const Q=THREE.Quaternion,V=THREE.Vector3,DIR='assets/bodies/',UP=new V(0,1,0),A={},T={};let M=null;
export const isReal=o=>!!(M&&A[o.id]);
const FOLK={arjun:{suit:1},diya:{}};
export async function loadBodies(ids=Object.keys(FOLK)){
 const L=new THREE.TextureLoader(),tex=async(n,srgb,wrap)=>{if(T[n])return T[n];const t=await L.loadAsync(DIR+n);if(srgb)t.colorSpace=THREE.SRGBColorSpace;if(wrap)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;t.flipY=false;return T[n]=t},G=new GLTFLoader();
 const[j,b]=await Promise.all([fetch(DIR+'moves.json').then(r=>r.json()),fetch(DIR+'moves.bin').then(r=>r.arrayBuffer())]);M={...j,d:new Int16Array(b),w:4+j.bones.length*4,ix:Object.fromEntries(j.bones.map((n,i)=>[n,i])),dir:j.bones.map(n=>new V(...j.dirs[n]).normalize())};
 await Promise.all([tex('strands.png',1),tex('eye.png',1),...['choli','lehenga','border','dupatta'].flatMap(n=>[tex(n+'.jpg',1,1),tex(n+'_n.jpg',0,1)]),tex('arjun_suit.jpg',1),tex('arjun_suit_n.jpg'),tex('arjun_suit_m.png'),...ids.flatMap(id=>[tex(id+'_skin.jpg',1),tex(id+'_skin_n.jpg')])]);
 for(const id of ids)A[id]=await G.loadAsync(DIR+id+'.glb')}
const std=o=>new THREE.MeshStandardMaterial(o),DS=THREE.DoubleSide;
/** Dye the shirt: its own print and shading, in the colours of what you bought. */
function dyed(c,m){const w=1024,cv=document.createElement('canvas');cv.width=cv.height=w;const g=cv.getContext('2d',{willReadFrequently:true});g.drawImage(T['arjun_suit.jpg'].image,0,0,w,w);const a=g.getImageData(0,0,w,w);g.drawImage(T['arjun_suit_m.png'].image,0,0,w,w);const k=g.getImageData(0,0,w,w).data,C=new THREE.Color(c).getRGB({},THREE.SRGBColorSpace),D=m?new THREE.Color(m).getRGB({},THREE.SRGBColorSpace):C,d=a.data;for(let i=0;i<d.length;i+=4){const s=k[i]/255;if(!s)continue;const p=k[i+1]/255,l=k[i+2];d[i]=d[i]*(1-s)+s*l*(C.r*(1-p)+D.r*p);d[i+1]=d[i+1]*(1-s)+s*l*(C.g*(1-p)+D.g*p);d[i+2]=d[i+2]*(1-s)+s*l*(C.b*(1-p)+D.b*p)}g.putImageData(a,0,0);const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;return t}
const tinted=(n,o,k=.7)=>{const m=std({map:T[n+'.jpg'],normalMap:T[n+'_n.jpg'],normalScale:new THREE.Vector2(k,k),side:DS,roughness:.78});if(o?.tint)m.color.set(o.tint);return m};
const hairM=()=>{const m=std({map:T['strands.png'],color:'#3a2c25',alphaTest:.36,side:DS,roughness:.5});m.onBeforeCompile=s=>{// a soft band of light across the strands instead of a plastic shine
  s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(.72,.4,diffuseColor.r*2.);')};m.customProgramCacheKey=()=>'strands';return m};
const MAT={skin:o=>skinMat({map:T[o.id+'_skin.jpg'],normalMap:T[o.id+'_skin_n.jpg'],color:new THREE.Color(1,1,1).multiplyScalar(o.woman?1.12:1.38)}),eyes:()=>std({map:T['eye.png'],alphaTest:.5,roughness:.12}),hair:hairM,braid:hairM,brow:o=>new THREE.MeshLambertMaterial({color:o.woman?'#17100c':'#2b1b13'}),lash:()=>new THREE.MeshLambertMaterial({color:'#0c0806'}),
 suit:o=>std({map:o.top&&o.wearTop?dyed(o.top.c,o.top.m):T['arjun_suit.jpg'],normalMap:T['arjun_suit_n.jpg'],roughness:.88,side:DS}),shoe:o=>std({color:o.shoe||(o.woman?'#7a1f26':'#2a1a12'),roughness:.45}),choli:()=>tinted('choli'),choli_edge:()=>tinted('border'),lehenga:()=>tinted('lehenga'),lehenga_edge:()=>tinted('border'),dupatta:()=>tinted('dupatta'),dupatta_edge:()=>tinted('border'),
 gold:()=>std({color:'#e6ac45',metalness:1,roughness:.3}),ruby:()=>std({color:'#a50a24',roughness:.15}),pearl:()=>std({color:'#efe6d2',roughness:.25}),bangles:o=>std({color:o.bangles?.[0]||'#c4182c',roughness:.22}),bindi:()=>std({color:'#8f0f1a',roughness:.6})};
// which way each bone points when the arms and legs simply hang: what the old joint turns are measured from
const DOWN=new V(0,-1,0),PLAN={pelvis:['hip'],spine_01:['s1'],spine_02:['s2'],spine_03:['torso'],neck_01:['neck'],head:['head'],...Object.fromEntries(['l','r'].flatMap(s=>{const n=s==='l'?'L':'R';return[['clavicle_'+s,['torso']],['upperarm_'+s,['arm'+n,1]],['lowerarm_'+s,['fore'+n,1]],['hand_'+s,['fore'+n,1]],['thigh_'+s,['leg'+n,1]],['calf_'+s,['shin'+n,1]],['foot_'+s,['foot'+n]],['ball_'+s,['foot'+n]]]}))};
const a=new Q,b=new Q,c=new Q,v=new V;
export function realPerson(o){
 const src=A[o.id],G=new THREE.Group(),rig=clone(src.scene);G.add(rig);G.updateMatrixWorld(true);
 let sk=null;const face=[],mats=[];rig.traverse(m=>{if(!m.isMesh)return;const n=m.name.replace(/\.?\d+$/,'');m.material=(MAT[n]||MAT.gold)(o);mats.push(m.material);m.castShadow=!/brow|lash|eyes|ruby|pearl|bindi/.test(n);m.receiveShadow=true;m.frustumCulled=false;if(m.isSkinnedMesh)sk??=m.skeleton;if(m.morphTargetDictionary)face.push(m);m.userData.part=n;if(n==='lash'&&!o.woman)m.visible=false});
 const part=n=>{const r=[];rig.traverse(m=>m.userData.part===n&&r.push(m));return r};
 // ---- bones, parents first, with their rest turns in the person's own space
 const inv=new Q;rig.getWorldQuaternion(inv);const B=[];rig.traverse(q=>{if(q.isBone){const w=q.getWorldQuaternion(new Q),up=q.parent.isBone?B.find(x=>x.b===q.parent):null,d=UP.clone().applyQuaternion(w),n=q.name,i=M.ix[n],p=PLAN[n];B.push({b:q,n,up,i,w0:w,p0:up?null:q.parent.getWorldQuaternion(new Q),w:w.clone(),
   src:i===undefined?null:new Q().setFromUnitVectors(d,M.dir[i]).multiply(w),key:p?.[0],old:p?(p[1]?new Q().setFromUnitVectors(d,DOWN):new Q()).multiply(w):null})}});
 const hipB=B.find(x=>x.n==='pelvis'),hip0=hipB.b.getWorldPosition(new V),hipL=hipB.b.position.clone(),rootQ=hipB.b.parent.getWorldQuaternion(new Q).invert(),off=new V;
 // ---- the old joints, turned by the same poses as everyone else
 const J={},body=new THREE.Group(),jt=(n,p)=>{const g=new THREE.Group();(p||body).add(g);return J[n]=g};jt('torso');jt('head',J.torso);for(const s of['L','R']){jt('arm'+s,J.torso);jt('fore'+s,J['arm'+s]);jt('leg'+s);jt('shin'+s,J['leg'+s]);jt('foot'+s,J['shin'+s]);jt('hold'+s,J['fore'+s])}
 const oo={...o,seed:o.seed||1};acts(G,J,oo,false,body);const plain=G.pose,D={};for(const k of['hip','s1','s2','neck',...Object.keys(J)])D[k]=new Q;
 const mul=(k,p,n)=>D[k].copy(D[p]).multiply(J[n].quaternion),I=new Q;
 const joints=()=>{D.torso.copy(J.torso.quaternion);D.hip.copy(I).slerp(D.torso,.12);D.s1.copy(I).slerp(D.torso,.4);D.s2.copy(I).slerp(D.torso,.7);mul('head','torso','head');D.neck.copy(D.torso).slerp(D.head,.5);for(const s of['L','R']){mul('arm'+s,'torso','arm'+s);mul('fore'+s,'arm'+s,'fore'+s);D['leg'+s].copy(J['leg'+s].quaternion);mul('shin'+s,'leg'+s,'shin'+s);mul('foot'+s,'shin'+s,'foot'+s)}};
 // ---- clips
 const clip=(k,ph,i,out)=>{const C=M.clips[k],x=(ph%1+1)%1*(C.n-1),f=Math.floor(x),u=x-f,at=(C.at+f)*M.w+4+i*4,at2=at+M.w,d=M.d;out.set(d[at],d[at+1],d[at+2],d[at+3]).normalize();b.set(d[at2],d[at2+1],d[at2+2],d[at2+3]).normalize();return out.slerp(b,u)};
 const hips=(k,ph,out)=>{const C=M.clips[k],x=(ph%1+1)%1*(C.n-1),f=Math.floor(x),u=x-f,at=(C.at+f)*M.w,d=M.d;return out.set(lerp(d[at],d[at+M.w],u),lerp(d[at+1],d[at+M.w+1],u),lerp(d[at+2],d[at+M.w+2],u)).multiplyScalar(hip0.y/16000)};
 const SEED=oo.seed,leg=hip0.y/M.hip;let was='',mix=1,from=B.map(()=>new Q),fromHip=new V,limp=false;const now=new V;
 const PICK={easy:'idle',talk:'talk',swim:'swim',jump:'jump',sit:'sit',dance:'dance'};
 // open fingers: they simply follow the hand
 const palm=q=>{let u=q;while(u&&!u.n.startsWith('hand'))u=u.up;return u};for(const x of B)if(x.i!==undefined&&!x.key){x.palm=palm(x);if(x.palm)x.rel=x.palm.w0.clone().invert().multiply(x.w0)}
 const hand=(x,o)=>x.palm?o.copy(x.palm.w).multiply(x.rel):o.copy(x.w0);
 G.pose=(act,t,dt,walk=0)=>{plain(act,t,dt,walk);joints();limp=false;
  // walking and running are our own heel-to-toe gait; the rest comes from the clips
  let k=null,ph=0;if(walk>0);else if(PICK[act]&&!o.prop){k=PICK[act];ph=t/M.clips[k].sec+SEED*.37}
  const key=k||act;if(key!==was){if(was){B.forEach((x,i)=>from[i].copy(x.w));fromHip.copy(now);mix=0}was=key}mix=Math.min(1,mix+dt/(walk?.2:.32));const m=mix*mix*(3-2*mix);
  if(k&&(walk||act!=='easy'&&act!=='talk')){hips(k,ph,now)}else{const l=body.position.y;now.set(body.position.x,l+(.92-hip0.y)*Math.min(1,Math.abs(l)/.4),0)}if(m<1)now.lerpVectors(fromHip,now,m);
  B.forEach((x,i)=>{if(x.i===undefined)return;const low=/^(thigh|calf|foot|ball|pelvis)/.test(x.n),cl=(act==='easy'||act==='talk')&&!walk&&low?null:k||(x.key?null:'idle');if(cl){clip(cl,k?ph:0,x.i,a).multiply(x.src);if(!x.key&&act!=='punch'){hand(x,c);a.slerp(c,k?.62:.5)}}else a.copy(D[x.key]).multiply(x.old);
   // look about while standing still
   if(k==='idle'&&(x.n==='head'||x.n==='neck_01')){c.setFromAxisAngle(UP,Math.sin(t*.43+SEED)*(x.n==='head'?.24:.12));a.premultiply(c)}
   if(o.woman&&walk>0&&/^(thigh|calf)/.test(x.n)){c.copy(x.old);a.slerp(c,act==='run'?.52:.2)} // a long skirt shortens the stride
   if(m<1)a.copy(c.copy(from[i]).slerp(a,m));x.w.copy(a)});put()};
 const put=()=>{for(const x of B){if(x.i===undefined&&x.n!=='Root')continue;b.copy(x.up?x.up.w:x.p0).invert();x.b.quaternion.copy(b).multiply(x.w)}hipB.b.position.copy(hipL).add(off.copy(now).applyQuaternion(rootQ))};
 const drop=G.limpOld={};G.limp=q=>{plain('easy',0,1);const s=(j,r)=>j.quaternion.set(r.x,r.y,r.z,r.w),rel=(j,p,r)=>s(j,p).invert().multiply(c.set(r.x,r.y,r.z,r.w)),r=q.rel;G.quaternion.set(q.q.x,q.q.y,q.q.z,q.q.w);G.position.set(q.pos.x,q.pos.y,q.pos.z);J.torso.rotation.set(0,0,0);s(J.head,r[0]);s(J.armL,r[1]);rel(J.foreL,r[1],r[2]);s(J.armR,r[3]);rel(J.foreR,r[3],r[4]);s(J.legL,r[5]);rel(J.shinL,r[5],r[6]);s(J.legR,r[7]);rel(J.shinR,r[7],r[8]);J.footL.quaternion.copy(I);J.footR.quaternion.copy(I);joints();now.set(0,0,0);for(const x of B)if(x.i!==undefined)x.key?x.w.copy(D[x.key]).multiply(x.old):clip('idle',0,x.i,x.w).multiply(x.src);put();was='';G._first=true};
 // ---- the face: blinks, and lips that move with the voice
 let next=1+SEED%3,mouth=0;G.saying=0;const set=(n,x)=>{for(const m of face){const i=m.morphTargetDictionary[n];if(i!==undefined)m.morphTargetInfluences[i]=x}};
 G.live=t=>{if(t>next+.17)next=t+1.6+3.6*Math.abs(Math.sin(t*12.9+SEED));const q=t-next;set('blink',q>0&&q<.17?Math.sin(q/.17*Math.PI):0);const talk=G.saying||was==='talk'||was==='sittalk';mouth=lerp(mouth,talk?Math.max(0,.16+.2*Math.sin(t*17)+.16*Math.sin(t*11.3+1)):0,.4);set('open',mouth);set('smile',.12+.1*Math.sin(t*.3+SEED))};
 // ---- what they bought
 const hb=B.find(x=>x.n==='head').b;if(o.turban){const m=std({vertexColors:true,roughness:.85}),t=new THREE.Mesh(pagri(o.turban.c||o.turban,o.turban.m,o.turban.p),m),box=new THREE.Box3();const hp=hb.getWorldPosition(new V);t.castShadow=true;t.position.set(0,hp.y+.055,hp.z+.0);t.rotation.x=-.17;t.scale.set(1.04,1.04,1.04);G.add(t);G.updateMatrixWorld(true);hb.attach(t);for(const h of part('hair'))h.visible=false}
 G.joints=J;G.detail=[];G.real=true;G.part=part;G.height=src.h;for(const q of mats)q.shadowSide??=q.side===DS?DS:null;G.pose('easy',SEED,1);return G}
