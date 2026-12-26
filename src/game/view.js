// Two ways of looking: the leap across the city from one player to the other, and the film camera for driving.
import * as THREE from 'three';
import {clamp,lerp} from '../util.js';
const V=THREE.Vector3,ease=t=>t*t*(3-2*t),outE=t=>1-(1-t)**4,inE=t=>t**4;
/** Where the other one spends the day when you are not them. */
export const HAUNT={arjun:[-3.2,9.3,2.6],diya:[300,46,1.75]};
/** Up in three pulls, across the roofs, and down in three drops. swap() is called once, high over the middle. */
export function makeLeap({cam,P,sfx}){let L=null;const H=[14,62,210],UP=.62,ACROSS=1.5,p=new V(),look=new V();
 return{get on(){return !!L},get k(){return L?L.t/L.len:0},get height(){return L?cam.position.y:0},
  go(a,b,swap,end){const far=Math.hypot(a.x-b.x,a.z-b.z);L={t:0,a:new V(a.x,a.y,a.z),b:new V(b.x,b.y,b.z),swap,end,len:UP*6+ACROSS,far,n:-1,done:false,from:cam.position.clone(),fq:cam.quaternion.clone()};sfx('whoosh')},
  /** Runs after the ordinary camera and overrides it. */
  frame(dt){if(!L)return false;L.t+=dt;const t=L.t,up=UP*3,A=t<up?0:t<up+ACROSS?1:2,n=A===0?Math.floor(t/UP):A===2?3+Math.floor((t-up-ACROSS)/UP):9;if(n!==L.n){if(L.n>=0)sfx(A===1?'boost':'whoosh');L.n=n}
   if(!L.done&&t>up+ACROSS*.45){L.done=true;L.swap()}
   let x,z,h,g=L.a.y;if(A===0){const i=Math.min(2,n),k=outE(clamp((t-i*UP)/(UP*.55)));h=lerp(i?H[i-1]:2,H[i],k)+(t-i*UP)*1.2;x=L.a.x;z=L.a.z}else if(A===1){const k=ease((t-up)/ACROSS);x=lerp(L.a.x,L.b.x,k);z=lerp(L.a.z,L.b.z,k);g=lerp(L.a.y,L.b.y,k);h=H[2]+Math.sin(k*3.1416)*Math.min(130,L.far*.35)}else{const u=t-up-ACROSS,i=Math.min(2,n-3),k=outE(clamp((u-i*UP)/(UP*.55)));h=lerp(H[2-i],i===2?3.4:H[1-i],k)-(u-i*UP)*(i===2?.2:1.2);x=L.b.x;z=L.b.z;g=L.b.y}
   if(t>=L.len){const e=L.end;L=null;e?.();return false}
   cam.position.set(x,g+Math.max(1.6,h),z+.01);cam.up.set(0,0,-1);cam.lookAt(x,g,z);cam.up.set(0,1,0);const f=50;if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}return true}}}
/** Film camera: a new angle every few seconds, always clear of walls. */
const SHOTS=[
 {n:'chase',s:4.2,f(c,o,k,d,s){o.p.set(-d.x*(6.4-k*.8)+s.x*(1.6-k*3.2),1.15+k*.5,-d.z*(6.4-k*.8)+s.z*(1.6-k*3.2));o.l.set(d.x*4,1,d.z*4);o.v=58}},
 {n:'wheel',s:3,f(c,o,k,d,s){const h=c.S.half;o.p.set(-d.x*(h[0]+1)+s.x*(h[2]+1.05),.6,-d.z*(h[0]+1)+s.z*(h[2]+1.05));o.l.set(d.x*7+s.x*.6,.75,d.z*7+s.z*.6);o.v=70}},
 {n:'front',s:3.6,f(c,o,k,d,s){o.p.set(d.x*(6.6-k*1.4)-s.x*(2.4-k*1.6),.75+k*.35,d.z*(6.6-k*1.4)-s.z*(2.4-k*1.6));o.l.set(0,.95,0);o.v=44}},
 {n:'side',s:3.2,f(c,o,k,d,s){o.p.set(s.x*5.6+d.x*(k*3-1.5),1.05,s.z*5.6+d.z*(k*3-1.5));o.l.set(d.x*.6,.95,d.z*.6);o.v=46}},
 {n:'pass',s:3.4,still:1,f(c,o,k,d,s,a){o.p.copy(a);o.l.set(0,.8,0);o.v=lerp(30,52,Math.abs(k-.5)<.5?1-Math.abs(k-.5)*2:0)}},
 {n:'high',s:3.6,f(c,o,k,d,s){o.p.set(-d.x*(10-k*3),8.5-k*3,-d.z*(10-k*3));o.l.set(d.x*6,0,d.z*6);o.v=50}}];
export function makeFilm({cam,P}){const o={p:new V(),l:new V(),v:50},d=new V(),s=new V(),w=new V(),t=new V(),A=new V(),cur=new V(),cl=new V();let on=false,i=0,k=0,cut=true;
 return{get on(){return on},set on(v){on=v;cut=true;k=0},shot(n){i=SHOTS.findIndex(q=>q.n===n);k=0;cut=true;on=true},hold:0,
  frame(dt,c,T){if(!on||!c)return false;const q=SHOTS[i];if(!this.hold)k+=dt/q.s;else k=Math.min(1,k+dt/(q.s*1.6));if(k>1&&!this.hold){k=0;i=(i+1)%SHOTS.length;cut=true}const Q=SHOTS[i];
   const f=c.dir(),n=Math.hypot(f.x,f.z)||1;t.set(f.x/n,0,f.z/n);if(cut)d.copy(t);else d.lerp(t,Math.min(1,dt*5)).normalize();s.set(-d.z,0,d.x);
   if(cut&&Q.still){const v=Math.max(5,Math.abs(c.speed))*Q.s*.5;A.set(c.pos.x+d.x*v+s.x*4,0,c.pos.z+d.z*v+s.z*4);A.y=(P.ground(A.x,c.pos.y+2.5,A.z,5)??c.pos.y)+.7}
   Q.f(c,o,k,d,s,A);if(Q.still)w.copy(o.p);else{w.copy(c.pos).add(o.p);const h=t.set(c.pos.x,c.pos.y+1.1,c.pos.z),r=w.clone().sub(h),m=r.length();r.divideScalar(m);const hit=P.ray(h,r,m+.2);if(hit!==null&&hit>c.S.half[0]+.2&&hit<m+.2)w.copy(h).addScaledVector(r,Math.max(.8,hit-.25))}
   o.l.add(c.pos);if(cut){cur.copy(w);cl.copy(o.l);cut=false}else{cur.lerp(w,Q.still?1:Math.min(1,dt*14));cl.lerp(o.l,Math.min(1,dt*16))}const gy=P.ground(cur.x,cur.y+.6,cur.z,1.2);if(gy!==null&&cur.y<gy+.28)cur.y=gy+.28;
   const j=Math.min(1,Math.abs(c.speed)/28)*.016*(Q.n==='wheel'?1.6:1);cam.position.set(cur.x+Math.sin(T*31)*j,cur.y+Math.sin(T*43)*j,cur.z+Math.cos(T*37)*j);cam.lookAt(cl);if(Math.abs(cam.fov-o.v)>.02){cam.fov=o.v;cam.updateProjectionMatrix()}return true}}}
/** The name of the part of town you are standing in. */
const AREAS=[['Hawa Mahal',-26,26,-20,14],['Jantar Mantar',-94,-6,-122,-37],['City Palace',3,65,-139,-60],['Bangle Lane',-160,-140,-106,-9],['Badi Chaupar',-184,-116,-9,58],['Handipura',72,90,-98,-9],['Johari Bazaar',-326,-186,-8,51],['Siredeori Bazaar',-116,130,10,51],['Police Station Road',130,290,-14,51],['Man Sagar Lake',291,420,-16,176],['Nahargarh Fort',328,412,-572,-520],['Albert Hall',-600,-400,-151,0],['The Fair',-600,-410,54,160],['Bunty’s Yard',-870,-730,56,160],['Ajmeri Avenue',-900,-330,0,50],['Jawahar Circle',-1000,-900,-25,75],['Patrika Gate',-1045,-994,-10,60]];
export const areaOf=(x,z)=>AREAS.find(a=>x>=a[1]&&x<=a[2]&&z>=a[3]&&z<=a[4])?.[0]||null;
