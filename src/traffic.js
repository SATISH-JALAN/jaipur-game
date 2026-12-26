// Traffic on two loops around the main road. Vehicles keep their distance, brake for people, honk, and turn round at each end.
import * as THREE from 'three';
import {rr} from './util.js';import {VEHICLES,GLOSS} from './vehicles.js';
export const MODELS={a:['auto',[]],a2:['auto',['#2a2c2a','#1f7a3f']],e:['erick',[]],s:['scooter',[]],s2:['scooter',['#8c2320','#6c7f56']],s3:['scooter',['#2b2b2e','#c98a2d']],c:['car',[]],c2:['car',['#8a1f22']]};
const LEN={auto:2.7,erick:2.7,scooter:1.7,car:3.9},WID={auto:.75,erick:.7,scooter:.4,car:.95},TOP={auto:7.2,erick:5.2,scooter:8.4,car:8.2};
const X0=-333,X1=262,LOOPS=[14.4,19.4].map(z=>({z,r:25-z,L:2*(X1-X0)+2*Math.PI*(25-z)}));
/** Where a vehicle s metres along a loop is, and which way it points. */
export function onLoop(l,s,o={}){const A=X1-X0,C=Math.PI*l.r;s=((s%l.L)+l.L)%l.L;if(s<A){o.x=X0+s;o.z=l.z;o.a=0}else if((s-=A)<C){const a=s/l.r;o.x=X1+Math.sin(a)*l.r;o.z=25-Math.cos(a)*l.r;o.a=-a}else if((s-=C)<A){o.x=X1-s;o.z=25+l.r;o.a=Math.PI}else{const a=(s-A)/l.r;o.x=X0-Math.sin(a)*l.r;o.z=25+Math.cos(a)*l.r;o.a=Math.PI-a}
 if(o.x<-138&&o.x>-162)o.z+=Math.sign(o.z-25)*Math.max(0,1-Math.abs(o.x+150)/12)*(l.r<8?1.9:.8);return o}
export function traffic(scene){const order=['a','s','c','a','e','s2','a2','s3','a','c2','e','s'],cars=[],G={};LOOPS.forEach((l,q)=>{let i=0;for(let s=0;s<l.L-18;s+=rr(15,34),i++){const m=order[(i*5+q*3)%12],kind=MODELS[m][0];cars.push({m,kind,l,q,s,off:rr(-.35,.35),v:0,top:TOP[kind]*rr(.8,1.1),wait:0,x:0,z:0,a:0,horn:0})}});
 for(const c of cars)(G[c.m]??=[]).push(c);const ms=Object.entries(G).map(([k,l])=>{const m=new THREE.InstancedMesh(VEHICLES[MODELS[k][0]](...MODELS[k][1]),GLOSS,l.length);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return[m,l]});
 const M=new THREE.Matrix4(),lanes=LOOPS.map((_,q)=>cars.filter(c=>c.q===q));let den=1;
 return{cars,honk:null,set density(v){den=v},remove(c){c.gone=true;c.back=90},
  /** block: things to brake for, as {x,z,r}. */
  update(dt,cam,view,block=[]){for(const lane of lanes)for(let i=0;i<lane.length;i++){const c=lane[i];if(c.gone){if((c.back-=dt)<0&&Math.hypot(c.x-cam.x,c.z-cam.z)>130&&!lane.some(n=>n!==c&&!n.gone&&Math.abs(n.s-c.s)<8))c.gone=false;else continue}let n,j=i,gap=1e9;do{j=(j+1)%lane.length;n=lane[j]}while(n.gone&&j!==i);if(n!==c){gap=((n.s-c.s)%c.l.L+c.l.L)%c.l.L-(LEN[c.kind]+LEN[n.kind])/2}
    const ca=Math.cos(c.a),sa=-Math.sin(c.a);let shy=false;for(const b of block){const dx=b.x-c.x,dz=b.z-c.z;if(Math.abs(dx)>22||Math.abs(dz)>22)continue;const f=dx*ca+dz*sa,s=Math.abs(-dx*sa+dz*ca);if(f>-.2&&s<WID[c.kind]+(b.r||.4)+.25){const g=f-LEN[c.kind]/2-(b.r||.4);if(g<gap){gap=g;shy=true}}}
    const curve=Math.abs(sa)>.05?.45:1,safe=Math.max(0,(gap-1.5)/1.35),want=Math.min(c.top*curve,safe);c.v+=Math.max(-9*dt,Math.min(2.3*dt,want-c.v));if(c.v<.02)c.v=0;c.s+=c.v*dt;
    if(shy&&c.v<.5){c.wait+=dt;if(c.wait>1.3){c.wait=-rr(1.5,4);c.horn=1}}else c.wait=Math.min(0,c.wait+dt);if(c.horn){c.horn=0;this.honk?.(c.x,c.z,c.kind)}
    onLoop(c.l,c.s,c);c.z+=c.off*Math.cos(c.a);if(c.s>c.l.L)c.s-=c.l.L}
   for(const lane of lanes)lane.sort((a,b)=>a.s-b.s);
   for(const[m,l]of ms){let j=0;l.forEach((o,i)=>{if(o.gone||(i*.618)%1>den){o.far=1e9;return}const dx=o.x-cam.x,dz=o.z-cam.z,r=Math.hypot(dx,dz,cam.y);o.far=r;if(r>260||(r<3.2&&cam.y<3.5&&!this.near)||(r>26&&dx*view.x+dz*view.z-cam.y*view.y<r*.3))return;M.makeRotationY(o.a);M.setPosition(o.x,.05,o.z);m.setMatrixAt(j++,M)});m.count=j;m.visible=j>0;m.instanceMatrix.needsUpdate=true}}}}
