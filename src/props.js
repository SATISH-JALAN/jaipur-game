// Market goods, foliage and the hero props. Goods are instanced: one shape, many colours.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {rnd,rr,pick,tint,at,box,cyl,merge,canvasTex} from './util.js';
import {brass,coach,weather} from './surface.js';
const V2=THREE.Vector2,lathe=(p,n)=>new THREE.LatheGeometry(p.map(q=>new V2(...q)),n),G={};
const shade=(g,f)=>{const p=g.attributes.position,c=g.attributes.color;for(let i=0;i<p.count;i++){const k=f(p.getX(i),p.getY(i),p.getZ(i));c.setXYZ(i,c.getX(i)*k,c.getY(i)*k,c.getZ(i)*k)}return g};
const ball=(r,x,y,z)=>tint(at(new THREE.SphereGeometry(r,6,4),x,y,z),'#fff');
const make={
 cloth(){const s=new THREE.Shape(),h=.032,d=.2;s.moveTo(-d,-h);s.lineTo(d,-h);s.absarc(d,0,h,-Math.PI/2,Math.PI/2,false);s.lineTo(-d,h);s.lineTo(-d,.004);s.lineTo(d*.7,.002);s.lineTo(-d,-.004);const g=new THREE.ExtrudeGeometry(s,{depth:.4,bevelEnabled:false,curveSegments:4});g.translate(0,h,-.2);g.rotateY(-Math.PI/2);return shade(tint(g,'#fff'),(x,y,z)=>.72+.28*Math.min(1,y/.05))},
 bangle(){const p=[];for(let i=0;i<7;i++)p.push([.05,i*.034],[.062,i*.034+.017]);p.push([.05,.238]);const g=lathe(p,10);g.translate(0,-.12,0);g.rotateZ(Math.PI/2);return shade(tint(g,'#fff'),(x,y,z)=>Math.hypot(y,z)>.056?1.1:.5)},
 heap(){const l=[];for(const[n,r,y]of[[8,.13,.04],[5,.075,.1],[1,0,.155]])for(let i=0;i<n;i++){const a=i/n*6.283+n;l.push(ball(.05,Math.cos(a)*r,y,Math.sin(a)*r))}return shade(merge(l),(x,y)=>.55+y*2.8)},
 spice(){return shade(tint(lathe([[.2,.0],[.19,.03],[.13,.1],[.06,.175],[.02,.2],[.0001,.205]],14),'#fff'),(x,y)=>.8+y*1.2)},
 sack(){return shade(tint(lathe([[.0001,0],[.2,0],[.25,.08],[.26,.22],[.235,.36],[.225,.4],[.27,.42],[.265,.47],[.215,.46],[.2,.4],[.0001,.4]],14),'#fff'),(x,y,z)=>(.72+y*.6)*(.93+.07*Math.sin(Math.atan2(x,z)*11)))},
 jutti(){const l=[];for(const s of[-1,1]){const g=new THREE.SphereGeometry(1,10,6);const p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(z>.4)y+=(z-.4)*.9,x*=1-(z-.4);if(y<-.35)y=-.35;p.setXYZ(i,x*.042+s*.05,y*.04+.014,z*.12)}l.push(tint(g,'#fff'),tint(at(new THREE.SphereGeometry(1,8,4).scale(.03,.012,.055),s*.05,.047,-.045),'#2a1a14'))}return merge(l)},
 kite(){const s=new THREE.Shape([[0,.3],[.27,.03],[0,-.27],[-.27,.03]].map(q=>new V2(...q))),g=new THREE.ExtrudeGeometry(s,{depth:.012,bevelEnabled:false});g.rotateX(-Math.PI/2);return shade(tint(g,'#fff'),(x,y,z)=>Math.abs(x)<.02?.75:1)},
 firki(){return merge([tint(new THREE.CylinderGeometry(.075,.075,.13,12),'#fff'),tint(at(new THREE.CylinderGeometry(.11,.11,.014,14),0,.07,0),'#caa06a'),tint(at(new THREE.CylinderGeometry(.11,.11,.014,14),0,-.07,0),'#caa06a'),tint(new THREE.CylinderGeometry(.012,.012,.36,5),'#8a5a36')])},
 drape(){const g=new THREE.PlaneGeometry(.5,1.5,14,5),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),q=.5-y/1.5;p.setXYZ(i,x*(.72+.28*q),y,Math.sin(x*38)*(.022+.02*q)+.05*Math.sin(q*3))}g.computeVertexNormals();return shade(tint(g,'#fff'),(x,y,z)=>.78+z*4.5)},
 mari(){const l=[];for(let i=0;i<22;i++){const a=i*2.4,r=.2*Math.sqrt(i/22);l.push(ball(.048,Math.cos(a)*r,.03+.11*(1-r*r/.04),Math.sin(a)*r))}return shade(merge(l),(x,y)=>.5+y*3.6)},
 garland(){const l=[];for(let i=0;i<16;i++){const a=i/16*6.283;l.push(ball(.044,Math.sin(a)*.1,-Math.cos(a)*.3-.3,0))}return merge(l)},
 thali(){return tint(lathe([[.0001,.004],[.2,.004],[.215,.03],[.225,.03],[.205,-.004],[.0001,-.004]],18),'#d9a648')},
 lota(){return tint(lathe([[.0001,0],[.07,0],[.13,.06],[.135,.12],[.09,.19],[.06,.21],[.065,.23],[.1,.25],[.092,.252],[.055,.22]],16),'#d9a648')},
 basket(){const g=lathe([[.0001,0],[.2,0],[.25,.1],[.27,.19],[.285,.2],[.255,.2],[.2,.03],[.0001,.03]],20);return shade(tint(g,'#b98a52'),(x,y,z)=>.68+.32*(Math.sin(Math.atan2(x,z)*20)*Math.sin(y*150)>0?1:.35))}};
const goods=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.88,side:THREE.DoubleSide}),MAT={bangle:coach,thali:brass,lota:brass};
/** Collects goods for one street chunk. put(kind,colour,x,y,z,ry,scale,rx) */
export function shelf(){const L=new Map();return{put(k,c,x,y,z,ry=0,s=1,rx=0){(L.get(k)||L.set(k,[]).get(k)).push([c,x,y,z,ry,s,rx])},
 finish(grp){const M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(0,0,0,'YXZ'),k=new THREE.Color(),p=new THREE.Vector3(),S=new THREE.Vector3();const cells=new Map();for(const[n,l]of L)for(const e of l){const k=n+'|'+Math.floor(e[1]/20);(cells.get(k)||cells.set(k,[]).get(k)).push(e)}
  for(const[id,l]of cells){const n=id.split('|')[0],o=new THREE.InstancedMesh(G[n]??=make[n](),MAT[n]||goods,l.length);l.forEach(([c,x,y,z,ry,s,rx],i)=>{e.set(rx,ry,0);o.setMatrixAt(i,M.compose(p.set(x,y,z),q.setFromEuler(e),S.setScalar(s)));o.setColorAt(i,k.set(c))});o.receiveShadow=true;o.computeBoundingSphere();o.userData.far=n==='drape'||n==='cloth'?62:48;near.push(o);grp.add(o)}}}}
// small goods are only drawn where they can be made out
const near=[],nc=new THREE.Vector3();export const showGoods=cam=>{for(const o of near){nc.copy(o.boundingSphere.center).applyMatrix4(o.matrixWorld);o.visible=nc.distanceTo(cam)-o.boundingSphere.radius<o.userData.far}};
export const lawn=()=>canvasTex(512,512,(g,W)=>{g.fillStyle='#66763a';g.fillRect(0,0,W,W);for(let i=0;i<15000;i++){const x=rnd()*W,y=rnd()*W,l=rr(5,13);g.strokeStyle=pick(['#7f9148','#5a6b32','#93a257','#6d7d3d','#4c5c2b','#a8a562']);g.globalAlpha=.7;g.lineWidth=1.2;for(const[a,b]of[[0,0],[W,0],[-W,0],[0,W],[0,-W]]){if(x+a<-14||x+a>W+14||y+b<-14||y+b>W+14)continue;g.beginPath();g.moveTo(x+a,y+b);g.lineTo(x+a+rr(-4,4),y+b-l);g.stroke()}}},{repeat:true});
// ---- scanned CC0 props for the places the camera comes close to
export async function heroProps(scene,list){const L=new GLTFLoader(),half=t=>{if(!t?.image||t.userData.s)return;const c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').drawImage(t.image,0,0,512,512);t.image.close?.();t.image=c;t.source=new (THREE.TextureSource||THREE.Source)(c);t.userData.s=1;t.needsUpdate=true};
 await Promise.all(Object.entries(list).map(async([key,ps])=>{const[id,part]=key.split('/');try{const g=(await L.loadAsync(`assets/polyhaven/models/${id}/${id}.gltf`)).scene;g.updateMatrixWorld(true);g.traverse(o=>{if(!o.isMesh||part&&!part.split('+').some(p=>o.name===p))return;for(const k of['map','normalMap','roughnessMap','metalnessMap','aoMap'])half(o.material[k]);if(id.startsWith('brass'))brass.userData.also?.(o.material);
  const base=o.matrixWorld.clone();if(part)base.setPosition(0,0,0);const im=new THREE.InstancedMesh(o.geometry,o.material,ps.length),d=new THREE.Object3D();ps.forEach(([x,y,z,s=1,ry=0],i)=>{d.position.set(x,y,z);d.rotation.y=ry;d.scale.setScalar(s);d.updateMatrix();im.setMatrixAt(i,d.matrix.multiply(base))});im.castShadow=im.receiveShadow=true;im.computeBoundingSphere();scene.add(im)})}catch(e){console.warn('prop skipped',id,e.message)}}))}
