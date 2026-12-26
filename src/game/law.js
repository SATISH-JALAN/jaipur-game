// Crime, witnesses, officers on foot, jeeps and the lock-up.
import * as THREE from 'three';
import {tint,mesh,painted,merge,at,box} from '../util.js';
import {CHASE} from './lines.js';import {liveCar,parkedCar} from './player.js';import {POSE} from '../crowd.js';import {CIVIC} from '../civic.js';
export function makeLaw({scene,P,pe,folk,say,sfx,onBust}){
 const cops=pe.actors.filter(a=>a.cop),spare=pe.actors.filter(a=>!a.cop),jeeps=[],blocks=[];let heat=0,seen=0,grab=0,T=0,whistle=0,reported=[],road=0;
 const cg=merge([tint(at(new THREE.CylinderGeometry(.118,.104,.075,16),0,.03,-.005),'#7a2a22'),tint(at(new THREE.CylinderGeometry(.128,.12,.03,16),0,.075,-.005),'#8a3128'),box(.17,.012,.09,'#1b1614',0,-.004,.12),box(.03,.035,.01,'#e3b04b',0,.035,.105)]),caps=new THREE.InstancedMesh(cg,painted,cops.length),M=new THREE.Matrix4(),E=new THREE.Euler();caps.frustumCulled=false;caps.count=0;scene.add(caps);
 const show=(p,x,y,z,ry)=>{p.x=x;p.y=y;p.z=z;p.ry=ry;p.hide=0;p.fall=0;p.role='';p.gait[2]=0;p.pose=POSE.easy;p.touch()},hide=p=>{p.hide=1;p.role='';folk.end(p);p.touch()};
 const face=(p,a,dt)=>{const d=a-p.ry;p.ry+=Math.atan2(Math.sin(d),Math.cos(d))*Math.min(1,dt*8)};
 /** Walk toward a point, sliding along whatever is in the way. */
 const go=(p,x,z,v,dt)=>{const dx=x-p.x,dz=z-p.z,l=Math.hypot(dx,dz);if(l<.3)return true;let a=Math.atan2(dx,dz);const clear=q=>P.ray({x:p.x,y:p.y+.65,z:p.z},{x:Math.sin(q),y:0,z:Math.cos(q)},1.1)===null;if(p.side&&(p.side.t-=dt)<0)p.side=null;if(p.side)a+=p.side.a;if(!clear(a)){let f=null;for(const o of[.6,-.6,1.2,-1.2,1.8,-1.8,2.5])if(clear(a+o)){f=o;break}if(f===null)return false;a+=f;p.side={a:(p.side?.a||0)+f,t:.7};if(Math.abs(p.side.a)>3.2)p.side=null}p.x+=Math.sin(a)*v*dt;p.z+=Math.cos(a)*v*dt;const y=P.ground(p.x,p.y+.9,p.z,3);if(y!==null)p.y=y;face(p,a,dt);p.zone.stale=true;return false};
 const gait=(p,g,pose=0)=>{if(p.gait[2]!==g||p.pose!==pose){p.gait[2]=g;p.gait[1]=g>1?10:4.5;p.pose=pose;p.touch()}};
 const spawn=(Y,r0=24,r1=38)=>{const p=cops.find(c=>c.hide);if(!p)return;for(let k=0;k<14;k++){const a=Math.random()*6.28,r=r0+Math.random()*(r1-r0),x=Y.pos.x+Math.sin(a)*r,z=Y.pos.z+Math.cos(a)*r,y=P.ground(x,Y.pos.y+1.2,z,3.5);if(y===null||Math.abs(y-Y.pos.y)>1.5||y<-.4)continue;show(p,x,y,z,a+Math.PI);p.role='chase';return p}};
 const L={cops,spare,jeeps,show,hide,go,gait,get heat(){return heat},get level(){return Math.min(5,Math.ceil(heat))},near:[],
  /** Something happened. It only counts once somebody who saw it has called it in. */
  crime(w,x,z,what){const eyes=folk.near.filter(p=>Math.hypot(p.x-x,p.z-z)<24&&p.busy?.k!=='down');if(!eyes.length&&!cops.some(c=>!c.hide&&Math.hypot(c.x-x,c.z-z)<40))return;reported.push({t:cops.some(c=>!c.hide&&Math.hypot(c.x-x,c.z-z)<18)?.2:2.2,w,what})},
  /** Straight to a wanted level, for the story. */
  raise(n){const was=L.level;heat=Math.max(heat,Math.min(5,n));seen=0;if(L.level>was)L.onLevel?.(L.level,'Someone made a phone call.')},
  /** A police car in a given place, already moving. */
  jeep(x,z,a,v=0){const j=liveCar(scene,P,'jeep',x,.1,z,a);j.stuck=0;j.back=0;j.crew=2;j.b.setLinvel({x:Math.cos(a)*v,y:0,z:-Math.sin(a)*v},true);jeeps.push(j);return j},
  clear(){heat=0;reported=[];seen=0;grab=0;for(const c of cops)if(c.role==='chase')hide(c);for(const j of jeeps.splice(0))j.remove();for(const b of blocks.splice(0))b.gone()},
  update(dt,Y,tr){T+=dt;reported=reported.filter(r=>{if((r.t-=dt)>0)return true;const was=L.level;heat=Math.min(5,heat+r.w);if(L.level>was)L.onLevel?.(L.level,r.what);seen=0;return false});
   const lv=L.level,pos=Y.pos,head={x:pos.x,y:pos.y+1.2,z:pos.z};let saw=false;const chasing=cops.filter(c=>c.role==='chase');
   if(lv>0){if(chasing.length<Math.min(6,lv+1)&&Math.random()<dt*.55)spawn(Y);
    if(lv>=3&&jeeps.length<lv-2&&jeeps.length<2&&Math.random()<dt*.4&&pos.z>-6&&pos.z<60&&pos.y<2){const s=Math.random()>.5?1:-1,x=Math.max(-870,Math.min(275,pos.x+s*70)),z=s>0?33:17;if(P.ray({x,y:1.4,z},{x:1,y:0,z:0},4)===null&&!tr.cars.some(c=>!c.gone&&Math.hypot(c.x-x,c.z-z)<7)){const j=liveCar(scene,P,'jeep',x,.1,z,s>0?Math.PI:0);j.stuck=0;j.back=0;j.crew=2;jeeps.push(j)}}
    if(lv>=5&&!blocks.length&&Y.car&&Math.abs(Y.car.speed)>5&&pos.z>10&&pos.z<40&&(road-=dt)<0){const s=Math.sign(Y.car.dir().x)||1,x=pos.x+s*85;if(x>-870&&x<255&&Math.abs(x+319)>14){road=45;for(const z of pos.z<25?[14,19.5]:[30.5,36])blocks.push(parkedCar(scene,P,'jeep',x,.03,z,Math.PI/2+.25))}}}
   for(const c of chasing){const d=Math.hypot(c.x-pos.x,c.z-pos.z),dy=Math.abs(c.y-pos.y);if(c.busy?.k==='down')continue;if(lv<1||d>75||dy>9){if(d>28||lv<1&&d>12){hide(c);continue}if(lv<1){gait(c,1);go(c,c.x+Math.sin(c.gait[0])*9,c.z+Math.cos(c.gait[0])*9,1.2,dt);continue}}
     const eye=d<42&&P.sees({x:c.x,y:c.y+1.5,z:c.z},head);if(eye){saw=true;c.last=[pos.x,pos.z]}const t=c.last||[pos.x,pos.z];if(d<1.25&&dy<1.4){gait(c,0,POSE.point);face(c,Math.atan2(pos.x-c.x,pos.z-c.z),dt);if(!Y.car||Math.abs(Y.car.speed)<1.2)grab+=dt*1.15}else{gait(c,1.5);if(go(c,t[0],t[1],lv>2?4.75:4.35,dt)&&!eye)c.last=[pos.x+(Math.random()-.5)*24,pos.z+(Math.random()-.5)*24]}
     if(eye&&d<26&&T>whistle){whistle=T+3+Math.random()*3;sfx('whistle',d);if(Math.random()<.5)say(c,CHASE[Math.floor(Math.random()*(Y.car?4:3))])}}
   for(const j of[...jeeps]){j.draw(dt);const dx=pos.x-j.pos.x,dz=pos.z-j.pos.z,d=Math.hypot(dx,dz);if(d>190||lv<1&&d>45){j.remove();jeeps.splice(jeeps.indexOf(j),1);continue}if(j.flipped>2)j.right();
     const f=j.dir();let e=Math.atan2(-dz,dx)-Math.atan2(-f.z,f.x);e=Math.atan2(Math.sin(e),Math.cos(e));if(d<45&&P.sees({x:j.pos.x,y:j.pos.y+1.8,z:j.pos.z},head))saw=true;const foot=!Y.car;
     if(lv<1){j.in.go=0;j.in.park=1;continue}if(foot&&d<13||!foot&&d<6&&Math.abs(Y.car.speed)<1.5){j.in.go=j.speed>1?-1:0;j.in.park=1;if(j.crew&&Math.abs(j.speed)<1.5){j.crew--;const c=cops.find(c=>c.hide);if(c){show(c,j.pos.x-f.z*1.7*(j.crew?1:-1),j.pos.y,j.pos.z+f.x*1.7*(j.crew?1:-1),0);c.role='chase'}}continue}j.in.park=0;
     if(j.back>0){j.back-=dt;j.in.go=-1;j.in.turn=-Math.sign(e)*.8}else{const v=Math.abs(e)>1?.4:1;j.in.go=Math.abs(j.speed)>24?0:v;j.in.turn=Math.max(-1,Math.min(1,e*1.7));if(Math.abs(j.speed)<.8){if((j.stuck+=dt)>1.6){j.stuck=0;j.back=1.5}}else j.stuck=0}}
   if(lv<4&&blocks.length&&!blocks.some(b=>Math.hypot(b.x-pos.x,b.z-pos.z)<60))for(const b of blocks.splice(0))b.gone();
   grab=Math.max(0,grab-dt*.45);L.grab=grab;if(grab>1.5){grab=0;const l=lv;for(const c of chasing)if(c.busy?.k!=='down'&&Math.hypot(c.x-pos.x,c.z-pos.z)<9)c.role='held';L.clear();onBust(l)}
   // the officers who made the arrest stay until you have been taken away
   for(const c of cops)if(c.role==='held'){if(Math.hypot(c.x-pos.x,c.z-pos.z)>14)hide(c);else{gait(c,0,POSE.point);face(c,Math.atan2(pos.x-c.x,pos.z-c.z),dt)}}
   if(heat>0){seen=saw?0:seen+dt;L.lost=seen;L.need=9+5*lv;if(seen>L.need){L.clear();L.onLevel?.(0)}}else seen=0;
   // officers on their beat
   for(const[i,x,z,a]of[[0,CIVIC.station.x-3,3.1,0],[1,CIVIC.station.x-2.7,-5.9,0]]){const c=cops[i];if(Math.abs(pos.x-x)<70&&pos.y<8){if(c.hide){show(c,x,.17,z,a);c.role='desk'}}else if(c.role==='desk')hide(c)}
   const beat=cops[2];if(lv<1){if(beat.hide){const x=pos.x+(Math.random()>.5?34:-34);if(pos.z>-8&&pos.z<60&&pos.y<2&&Math.abs(x)<112){show(beat,x,.17,9.4,0);beat.role='beat';beat.way=Math.sign(pos.x-x)}}else if(beat.role==='beat'&&!beat.busy){if(Math.abs(beat.x-pos.x)>60||pos.y>8)hide(beat);else{gait(beat,1);go(beat,beat.x+beat.way*4,9.5,1.1,dt);if(Math.abs(beat.x)>112)beat.way*=-1}}}else if(beat.role==='beat')beat.role='chase';
   let n=0;for(const c of cops)if(!c.hide&&c.on&&!c.rag){const s=c.s,b=1.655*s;E.set(c.fall||0,c.ry,0,'YXZ');M.makeRotationFromEuler(E);const u=new THREE.Vector3(0,b,.012).applyMatrix4(M);M.scale(new THREE.Vector3(s,s,s));M.setPosition(c.x+u.x,c.y+u.y,c.z+u.z);caps.setMatrixAt(n++,M)}caps.count=n;caps.visible=n>0;caps.instanceMatrix.needsUpdate=true}};
 return L}
