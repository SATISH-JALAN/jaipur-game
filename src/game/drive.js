// How each vehicle drives. No graphics here, so the same code can be tested from the command line.
import {RAPIER,G,groups,DT} from './phys.js';
// L wheelbase, T track, r wheel radius, half: body box, cg: how low the weight sits, F drive force, B brake, top km/h, lock steering, grip
export const SPEC={
 auto:{name:'Auto rickshaw',mass:380,half:[1.25,.42,.62],cy:.78,cg:-.42,front:1.02,rear:-.98,T:1.06,r:.24,F:2100,B:26,top:65,lock:.62,grip:2.1,seat:[.05,.42,0],exit:1.15,lean:0,price:9000},
 erick:{name:'E-rickshaw',mass:460,half:[1.3,.38,.56],cy:.75,cg:-.36,front:1.05,rear:-.9,T:1.04,r:.27,F:1500,B:24,top:32,lock:.55,grip:2.1,seat:[.35,.36,0],exit:1.15,lean:0,price:6500},
 scooter:{name:'Scooter',mass:190,half:[.82,.32,.2],cy:.66,cg:-.38,front:.62,rear:-.58,T:.34,r:.22,F:1250,B:15,top:72,lock:.5,grip:2.3,seat:[-.3,.45,0],exit:.8,lean:.55,price:5000},
 car:{name:'Car',mass:960,half:[1.88,.42,.78],cy:.82,cg:-.34,front:1.15,rear:-1.15,T:1.46,r:.3,F:6200,B:62,top:108,lock:.56,grip:2.4,seat:[-.1,.1,0],exit:1.35,lean:0,price:24000},
 jeep:{name:'Police jeep',mass:1300,half:[1.95,.5,.84],cy:.98,cg:-.45,front:1.2,rear:-1.2,T:1.5,r:.36,F:9000,B:85,top:104,lock:.55,grip:2.4,seat:[-.1,.2,0],exit:1.45,lean:0,price:0}};
export function makeCar(P,kind,x,y,z,ry=0){const S=SPEC[kind],w=P.w,q=Math.sin(ry/2),b=w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x,y+S.cy,z).setRotation({x:0,y:q,z:0,w:Math.cos(ry/2)}).setLinearDamping(.05).setAngularDamping(1.4).setCanSleep(false).setCcdEnabled(true).setAdditionalMassProperties(S.mass*.92,{x:0,y:S.cg,z:0},{x:S.mass*.3*S.half[2]*2,y:S.mass*.55*S.half[0],z:S.mass*.5*S.half[0]},{x:0,y:0,z:0,w:1}));
 const e=.12,col=w.createCollider(RAPIER.ColliderDesc.roundCuboid(S.half[0]-e,S.half[1]-e,S.half[2]-e,e).setMass(S.mass*.08).setFriction(.25).setRestitution(.12).setCollisionGroups(groups(G.CAR,G.WORLD|G.CAR|G.PROP|G.ACTOR)),b);
 const v=w.createVehicleController(b);v.indexUpAxis=1;v.setIndexForwardAxis=0;const y0=-S.cy+S.r+.26;
 for(const[a,s]of[[S.front,1],[S.front,-1],[S.rear,1],[S.rear,-1]])v.addWheel({x:a,y:y0,z:s*S.T/2},{x:0,y:-1,z:0},{x:0,y:0,z:1},.26,S.r);
 for(let i=0;i<4;i++){v.setWheelSuspensionStiffness(i,34);v.setWheelSuspensionCompression(i,3.6);v.setWheelSuspensionRelaxation(i,5.2);v.setWheelMaxSuspensionTravel(i,.2);v.setWheelMaxSuspensionForce(i,S.mass*32);v.setWheelFrictionSlip(i,S.grip);v.setWheelSideFrictionStiffness(i,1)}
 const C={kind,S,b,col,v,steer:0,speed:0,in:{go:0,turn:0,hand:0},health:1,wet:0,hit:0,flipped:0,prev:{x:0,y:0,z:0},up:1,free(){P.steps.delete(C.step);w.removeVehicleController(v);w.removeRigidBody(b)},
  dir(){const r=b.rotation();return{x:1-2*(r.y*r.y+r.z*r.z),y:2*(r.x*r.y+r.w*r.z),z:2*(r.x*r.z-r.w*r.y)}},
  right(){const p=b.translation(),r=b.rotation(),a=Math.atan2(2*(r.w*r.y+r.x*r.z),1-2*(r.y*r.y+r.z*r.z));b.setTranslation({x:p.x,y:p.y+.9,z:p.z},true);b.setRotation({x:0,y:Math.sin(a/2),z:0,w:Math.cos(a/2)},true);b.setAngvel({x:0,y:0,z:0},true);b.setLinvel({x:0,y:0,z:0},true)},
  step(){const d=C.dir(),l=b.linvel(),sp=l.x*d.x+l.y*d.y+l.z*d.z,k=Math.abs(sp)*3.6,I=C.in;C.speed=sp;
   // a crash is a sudden change of speed that brakes could not explain
   const dv=Math.hypot(l.x-C.prev.x,l.z-C.prev.z);if(dv>1.6)C.hit=Math.max(C.hit,dv);C.prev=l;
   const lock=S.lock/(1+(k/34)**1.5),want=I.turn*lock;C.steer+=(want-C.steer)*Math.min(1,DT*(Math.abs(want)>Math.abs(C.steer)?7:11));
   let drive=0,brake=0;const eng=S.F*(.45+.55*C.health);if(I.go>0){if(sp<-.6)brake=S.B;else drive=eng*I.go*Math.max(0,1-(k/(S.top*1.07))**2)}else if(I.go<0){if(sp>.6)brake=S.B*-I.go;else drive=k<16?eng*.5*I.go:0}else brake=S.B*.035;
   if(I.park)brake=S.B;const g=S.grip*(1-.38*C.wet);for(let i=0;i<4;i++){const r=i>1;v.setWheelSteering(i,r?0:C.steer);v.setWheelEngineForce(i,drive/4);v.setWheelBrake(i,(I.hand&&r?S.B*1.3:brake)*.25*(1-.35*C.wet));v.setWheelFrictionSlip(i,I.hand&&r?g*.55:g)}
   // hidden help: hold the body level and stop spins from running away
   const r=b.rotation(),ux=2*(r.x*r.y-r.w*r.z),uy=1-2*(r.x*r.x+r.z*r.z),uz=2*(r.y*r.z+r.w*r.x);C.up=uy;let touching=0;for(let i=0;i<4;i++)if(v.wheelIsInContact(i))touching++;C.ground=touching;if(uy>.25){const m=S.mass*(S.lean?14:4.5)*DT;b.applyTorqueImpulse({x:-uz*m,y:0,z:ux*m},true)}
   const a=b.angvel();if(touching>1){const y=Math.max(-2.6,Math.min(2.6,a.y));b.setAngvel({x:a.x*(S.lean?.9:.985),y,z:a.z*.985},true)}C.flipped=uy<.35&&Math.abs(sp)<1.5?C.flipped+DT:0;
   v.updateVehicle(DT,undefined,groups(0xffff,G.WORLD))}};
 P.steps.add(C.step);return C}
