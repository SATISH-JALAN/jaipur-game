// You: on foot, in the water and at the wheel, and the camera that follows.
import * as THREE from 'three';
import {RAPIER,G,groups,RAY,DT} from './phys.js';
import {makeCar,SPEC} from './drive.js';
import {parts,wheelGeo,GLOSS} from '../vehicles.js';
import {MODELS} from '../traffic.js';
import {person} from '../heroes.js';
import {mesh,lerp,clamp} from '../util.js';
const V=THREE.Vector3,R=.27,HH=.58,CY=HH+R,wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export const LOOKS={arjun:{name:'Arjun',look:{skin:'#9a6340',tache:'#17110e',hair:'#14100e',top:{c:'#3f6f8c',m:'#dbe8ec',p:'buti'},bottom:{c:'#e8dfcb'},long:-.14,half:1,h:1.02}},diya:{name:'Diya',look:{woman:1,skin:'#a87049',bindi:1,top:{c:'#1f6b57',m:'#f0c14a'},bottom:{c:'#c0392b',m:'#f0c14a',b:'#1f3f6b'},bangles:['#d8342a','#f0c14a'],h:.98}}};
const cache={};const model=m=>{if(cache[m])return cache[m];const[k,a]=MODELS[m]||[m,[]];const p=parts(k,a);return cache[m]={kind:k,...p,wheel:wheelGeo(p.wheels[0][2])}};
/** A vehicle on the street that is not moving under physics yet. */
export function parkedCar(scene,P,m,x,y,z,ry){const d=model(m),o=mesh(d.parked,GLOSS);o.position.set(x,y,z);o.rotation.y=ry;scene.add(o);const S=SPEC[d.kind],c=P.w.createCollider(RAPIER.ColliderDesc.cuboid(...S.half).setTranslation(x,y+S.cy,z).setRotation({x:0,y:Math.sin(ry/2),z:0,w:Math.cos(ry/2)}).setCollisionGroups(groups(G.WORLD,0xffff)));return{m,kind:d.kind,mesh:o,col:c,x,y,z,ry,gone(){scene.remove(o);P.w.removeCollider(c,false)}}}
/** A vehicle under full physics, with turning wheels. */
export function liveCar(scene,P,m,x,y,z,ry){const d=model(m),car=makeCar(P,d.kind,x,y,z,ry),g=new THREE.Group(),b=mesh(d.body,GLOSS),W=[],lean=new THREE.Group();lean.add(b);g.add(lean);for(const[wx,wz,r]of d.wheels){const s=new THREE.Group(),w=mesh(d.wheel,GLOSS);s.position.set(wx,r,wz);s.add(w);lean.add(s);W.push({s,w,r,front:wx>0,y:r})}scene.add(g);
 const a={p:new V(),q:new THREE.Quaternion()},c={p:new V(),q:new THREE.Quaternion()};let roll=0,li=0;const grab=()=>{a.p.copy(c.p);a.q.copy(c.q);const t=car.b.translation(),r=car.b.rotation();c.p.set(t.x,t.y,t.z);c.q.set(r.x,r.y,r.z,r.w)};grab();grab();P.steps.add(grab);
 const L=Object.assign(car,{m,group:g,lean,pos:new V(x,y,z),yaw:ry,draw(dt){g.position.lerpVectors(a.p,c.p,P.alpha);g.quaternion.slerpQuaternions(a.q,c.q,P.alpha);const off=new V(0,-car.S.cy+.07,0).applyQuaternion(g.quaternion);g.position.add(off);roll+=car.speed*dt;for(const w of W){w.w.rotation.z=-roll/w.r;if(w.front)w.s.rotation.y=car.steer}
   if(car.S.lean){li+=(clamp(-car.steer*car.speed*.11,-car.S.lean,car.S.lean)-li)*Math.min(1,dt*6);lean.rotation.x=li}L.pos.copy(g.position);const f=car.dir();L.yaw=Math.atan2(-f.z,f.x)},
  remove(){P.steps.delete(grab);scene.remove(g);car.free()}});return L}
export function makePlayer({scene,cam,P,inp,start,who='arjun',wear={},lake}){
 const w=P.w,body=w.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(start.x,start.y+CY,start.z)),col=w.createCollider(RAPIER.ColliderDesc.capsule(HH,R).setCollisionGroups(groups(G.PLAYER,G.WORLD|G.CAR|G.PROP|G.ACTOR)),body),cc=w.createCharacterController(.02);cc.enableAutostep(.34,.12,false);cc.enableSnapToGround(.35);cc.setMaxSlopeClimbAngle(.85);cc.setMinSlopeSlideAngle(1);cc.setApplyImpulsesToDynamicBodies(true);cc.setCharacterMass(70);
 const p={x:start.x,y:start.y+CY,z:start.z},q={...p},ray=new V(),tmp=new V();
 const Y={who,pos:new V(start.x,start.y,start.z),ry:start.ry||0,yaw:(start.ry||0)+Math.PI,pitch:.12,car:null,act:'easy',walk:0,speed:0,vy:0,ground:true,swim:false,down:0,stam:1,punch:0,air:0,safe:{x:start.x,y:start.y,z:start.z},fell:0,frozen:false,col,body,events:[],dist:3.3,wear};
 const dress=()=>{if(Y.g){scene.remove(Y.g);Y.g.traverse(o=>o.geometry?.dispose?.())}const L=LOOKS[Y.who].look;Y.g=person({...L,...Y.wear,id:Y.who,seed:3.3});Y.g.traverse(o=>o.frustumCulled=false);scene.add(Y.g)};dress();Y.dress=x=>{Object.assign(Y.wear,x);dress()};
 Y.put=(x,y,z,ry)=>{p.x=q.x=x;p.y=q.y=y+CY;p.z=q.z=z;body.setTranslation(p,true);body.setNextKinematicTranslation(p);Y.vy=0;if(ry!==undefined){Y.ry=ry;Y.yaw=ry+Math.PI}Y.pos.set(x,y,z)};
 let mantle=null,safeT=0;
 const walkStep=dt=>{Object.assign(q,p);if(Y.car)return;
  if(mantle){mantle.t+=dt/.42;const k=Math.min(1,mantle.t),e=k*k*(3-2*k);p.x=lerp(mantle.a.x,mantle.b.x,Math.max(0,e*1.4-.4));p.y=lerp(mantle.a.y,mantle.b.y,Math.min(1,e*1.5));p.z=lerp(mantle.a.z,mantle.b.z,Math.max(0,e*1.4-.4));if(k>=1)mantle=null;body.setNextKinematicTranslation(p);return}
  const free=!Y.frozen&&!(Y.down>0),ix=free?inp.x:0,iz=free?inp.y:0,m=Math.min(1,Math.hypot(ix,iz)),a=Math.atan2(-ix,iz)+Y.yaw+Math.PI,run=free&&inp.run&&Y.stam>.02&&m>.1;
  // lake: the surface is at -0.5
  const deep=lake&&((p.x-lake.x)/lake.rx)**2+((p.z-lake.z)/lake.rz)**2<1.02&&p.y-CY<-1.15;Y.swim=deep;
  const top=(Y.swim?1.5:run?5.5:1.75)*m,k=Math.min(1,dt*(Y.ground?11:2.4)),vx=Math.sin(a)*top,vz=Math.cos(a)*top;Y.vx=lerp(Y.vx||0,vx,k);Y.vz=lerp(Y.vz||0,vz,k);
  Y.stam=clamp(Y.stam+(run?-dt/16:dt/7),0,1);if(m>.1)Y.ry+=wrap(a-Y.ry)*Math.min(1,dt*(run?9:11));
  if(Y.swim){Y.vy=lerp(Y.vy,clamp((-1.32+CY-p.y)*3,-1.5,1.5),dt*6);Y.air=0}else Y.vy-=19*dt;
  if(free&&inp.jump){inp.jump=false;const f={x:Math.sin(Y.ry),y:0,z:Math.cos(Y.ry)},feet=p.y-CY,h=P.ray({x:p.x,y:feet+.42,z:p.z},f,.95);let hop=null;if(h!==null){for(const o of[.45,.8]){const x=p.x+f.x*(h+o),z=p.z+f.z*(h+o),t=P.ground(x,feet+2.1,z,2.4);if(t!==null&&t-feet>.35&&t-feet<1.65&&P.ray({x,y:t+.3,z},{x:0,y:1,z:0},1.4)===null){hop={x,y:t+CY+.03,z};break}}}
   // a thin rail: go over it instead of onto it
   if(!hop&&h!==null&&P.ray({x:p.x,y:feet+1.3,z:p.z},f,h+1.1)===null){const x=p.x+f.x*(h+.62),z=p.z+f.z*(h+.62),t=P.ground(x,feet+1.3,z,2.2);if(t!==null&&P.ray({x,y:t+.3,z},{x:0,y:1,z:0},1.4)===null)hop={x,y:t+CY+.03,z}}
   if(hop){mantle={t:0,a:{...p},b:hop};Y.vy=0;return}if(Y.ground||Y.swim&&Y.vy>-.4){Y.vy=6;Y.ground=false}}
  cc.computeColliderMovement(col,{x:Y.vx*dt,y:Y.vy*dt,z:Y.vz*dt},undefined,groups(G.PLAYER,G.WORLD|G.CAR|G.PROP));const mv=cc.computedMovement(),was=Y.ground;Y.ground=cc.computedGrounded();p.x+=mv.x;p.y+=mv.y;p.z+=mv.z;
  if(Y.ground){if(!was&&Y.air>.05){const v=-Y.vy;if(v>12.4)Y.events.push(v>17.5?'broken':'stumble')}Y.vy=Math.max(Y.vy,-1.5);if(Y.vy<0)Y.vy=-1.5;Y.air=0}else{Y.air+=dt;if(mv.y>-.001&&Y.vy<-3)Y.vy=-1}
  Y.speed=Math.hypot(mv.x,mv.z)/dt;if(Y.ground&&!Y.swim&&(safeT+=dt)>1.5){safeT=0;Y.safe={x:p.x,y:p.y-CY,z:p.z}}
  if(p.y<-12||!Number.isFinite(p.x+p.y+p.z)){Y.fell++;Y.put(Y.safe.x,Y.safe.y+.3,Y.safe.z);return}
  body.setNextKinematicTranslation(p)};P.steps.add(walkStep);
 Y.enter=car=>{Y.car=car;col.setEnabled(false);car.in.park=0;const f=car.dir();Y.yaw=Math.atan2(-f.x,-f.z);Y.pitch=.2};
 /** Step out on whichever side is free. */
 Y.exit=()=>{const c=Y.car;if(!c)return true;const f=c.dir(),l=Math.hypot(f.x,f.z)||1,fx=f.x/l,fz=f.z/l,E=c.S.exit;for(const[s,b]of[[-1,0],[1,0],[-1,-.8],[1,-.8],[0,-c.S.half[0]-.7],[0,c.S.half[0]+.8]]){const x=c.pos.x-fz*s*E+fx*b,z=c.pos.z+fx*s*E+fz*b,y=P.ground(x,c.pos.y+1.6,z,4);if(y===null||Math.abs(y-c.pos.y)>1.1)continue;const dx=x-c.pos.x,dz=z-c.pos.z,d=Math.hypot(dx,dz);if(P.ray({x:c.pos.x,y:c.pos.y+1,z:c.pos.z},{x:dx/d,y:0,z:dz/d},d+R)!==null)continue;col.setEnabled(true);Y.car=null;c.in.go=c.in.turn=0;c.in.park=1;Y.put(x,y+.02,z,Math.atan2(fx,fz));Y.vx=Y.vz=0;return true}return false};
 let cd=4,shake=0,cf=38;Y.bump=v=>shake=Math.max(shake,v);const seat=new V(),head=new V();
 Y.update=(dt,T)=>{const A=P.alpha,g=Y.g;
  if(Y.car){const c=Y.car;c.in.go=Y.frozen?0:inp.y;c.in.turn=Y.frozen?0:-inp.x;c.in.hand=inp.jump0?1:0;c.in.park=Y.frozen?1:0;const S=c.S;seat.set(...S.seat);c.lean.localToWorld(seat);g.position.copy(seat);const f=c.dir();g.rotation.set(0,Math.atan2(f.x,f.z),0);g.visible=c.kind!=='car'&&c.kind!=='jeep';g.pose('drive',T,dt,0);Y.pos.copy(c.pos);Y.act='drive'}
  else{Y.pos.set(lerp(q.x,p.x,A),lerp(q.y,p.y,A)-CY,lerp(q.z,p.z,A));if(!mantle&&Math.abs(q.x-p.x)>3)Y.pos.set(p.x,p.y-CY,p.z);g.visible=true;const v=Y.speed;Y.down=Math.max(0,Y.down-dt);Y.punch=Math.max(0,Y.punch-dt);let act='easy',wk=0;if(Y.down>0)act='down';else if(Y.punch>0)act='punch';else if(Y.swim)act='swim';else if(mantle||Y.air>.12)act='jump';else if(v>.25){Y.walk+=v*dt;wk=Y.walk;act=v>3?'run':'walk'}else act=Y.busy||'easy';Y.act=act;g.position.copy(Y.pos);if(Y.swim)g.position.y=-.5-.95+.05*Math.sin(T*2);const fl=Y.down>0?Math.min(1,(1.6-Math.min(1.6,Y.down))*4+.2)*Math.min(1,Y.down*2):0;g.rotation.set(-1.45*fl,Y.ry,0,'YXZ');if(fl)g.position.y+=.12*fl;g.pose(act,T,dt,wk)}
  g.live(T,null);
  // ---- camera
  Y.yaw-=inp.lx;Y.pitch=clamp(Y.pitch+inp.ly,-.55,1.15);inp.lookT=inp.lx||inp.ly?0:(inp.lookT||0)+dt;inp.lx=inp.ly=0;
  if(Y.swing!=null){const k=Math.min(1,dt*5);Y.yaw+=wrap(Y.swing-Y.yaw)*k;Y.pitch=lerp(Y.pitch,.08,k)}
  if(Y.car){const f=Y.car.dir(),back=Math.atan2(-f.x,-f.z);if(inp.lookT>.9&&Math.abs(Y.car.speed)>1.5)Y.yaw+=wrap((Y.car.speed>0?back:back+Math.PI)-Y.yaw)*Math.min(1,dt*2.6),Y.pitch=lerp(Y.pitch,.2,Math.min(1,dt*1.5))}
  const want=(Y.car?{scooter:4.6,auto:5.6,erick:5.8}[Y.car.kind]||6.6:Y.dist)+(Y.car?Math.abs(Y.car.speed)*.05:Y.swing!=null?-.75:0);head.copy(Y.pos).y+=Y.car?1.75:Y.swim?.9:1.5;if(Y.swim)head.y=.35;const cp=Math.cos(Y.pitch),dx=Math.sin(Y.yaw)*cp,dy=Math.sin(Y.pitch),dz=Math.cos(Y.yaw)*cp;
  // over the shoulder on foot
  if(!Y.car){head.x+=Math.cos(Y.yaw)*.34;head.z-=Math.sin(Y.yaw)*.34}let lim=want;for(const[a,b]of[[0,0],[.22,0],[-.22,0],[0,.2]]){const o={x:head.x+Math.cos(Y.yaw)*a,y:head.y+b,z:head.z-Math.sin(Y.yaw)*a},h=P.ray(o,{x:dx,y:dy,z:dz},want+.25);if(h!==null)lim=Math.min(lim,Math.max(.45,h-.25))}
  cd=lim<cd?lim:lerp(cd,lim,Math.min(1,dt*3.2));shake=Math.max(0,shake-dt*2.4);const s=shake*shake*.16;cam.position.set(head.x+dx*cd+Math.sin(T*61)*s,Math.max(head.y+dy*cd,-.25)+Math.sin(T*73)*s,head.z+dz*cd);const lo=P.ground(cam.position.x,cam.position.y+.5,cam.position.z,.8);if(lo!==null&&cam.position.y<lo+.22)cam.position.y=lo+.22;cam.lookAt(head.x-dx,head.y-dy,head.z-dz);Y.head=head;if(!Y.car)g.visible=cd>.8;
  const fv=(cam.aspect<1?62:54)+(Y.car?Math.min(12,Math.abs(Y.car.speed)*.45):Y.act==='run'?3:0);cf=lerp(cf,fv,Math.min(1,dt*4));if(Math.abs(cam.fov-cf)>.02){cam.fov=cf;cam.updateProjectionMatrix()}};
 Y.remove=()=>{P.steps.delete(walkStep);scene.remove(Y.g)};return Y}
