// Falling bodies. When somebody is knocked down, their skeleton is handed to the physics: ten parts joined at the neck,
// shoulders, elbows, hips and knees, each with a natural weight. Muscles are weak springs that pull toward a loose pose,
// stronger at first (people brace) and slack once they are down. When it is over the pose is blended back to standing.
import {RAPIER,G,groups,DT} from './phys.js';
const V=(x=0,y=0,z=0)=>({x,y,z}),I={x:0,y:0,z:0,w:1},HITS=groups(G.ACTOR,G.WORLD|G.CAR|G.PROP);
export const mul=(a,b)=>({x:a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,y:a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,z:a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,w:a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z}),inv=a=>({x:-a.x,y:-a.y,z:-a.z,w:a.w}),turn=(q,v)=>{const a=2*(q.y*v.z-q.z*v.y),b=2*(q.z*v.x-q.x*v.z),c=2*(q.x*v.y-q.y*v.x);return{x:v.x+q.w*a+q.y*c-q.z*b,y:v.y+q.w*b+q.z*a-q.x*c,z:v.z+q.w*c+q.x*b-q.y*a}},
 blend=(a,b,t)=>{const s=a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w<0?-1:1,o={x:a.x+(b.x*s-a.x)*t,y:a.y+(b.y*s-a.y)*t,z:a.z+(b.z*s-a.z)*t,w:a.w+(b.w*s-a.w)*t},l=1/(Math.hypot(o.x,o.y,o.z,o.w)||1);o.x*=l;o.y*=l;o.z*=l;o.w*=l;return o};
// [name, parent, joint x,y,z, hangs down by, radius, kg]. Lengths match the drawn figures. +x is the left side.
export const PARTS=[['chest',-1,0,1.12,0,0,.145,33],['head',0,0,1.47,0,-.17,.105,5],['armL',0,.19,1.32,0,.275,.045,2.2],['foreL',2,.19,1.045,0,.26,.04,1.7],['armR',0,-.19,1.32,0,.275,.045,2.2],['foreR',4,-.19,1.045,0,.26,.04,1.7],['legL',0,.085,.9,0,.42,.07,8.5],['shinL',6,.085,.48,0,.42,.055,4.5],['legR',0,-.085,.9,0,.42,.07,8.5],['shinR',8,-.085,.48,0,.42,.055,4.5]];
// Rapier 0.21 hands ball joints back as a plainer type without their motor calls, so borrow them.
const ball=(j,f,...a)=>RAPIER.SphericalImpulseJoint.prototype[f].call(j,...a);
export function makeBodies(P){const w=P.w,free=[0,1,2,3,4,5],live=new Set(),B={live,
 /** Let go of a standing person at x,y,z facing ry. push(h) gives the speed of the part at height h (metres above the feet). */
 fall(x,y,z,ry,s,push,o={}){let slot=free.shift();if(slot===undefined){const old=[...live].filter(b=>!b.keep).sort((a,b)=>b.t-a.t)[0];if(!old)return null;old.drop();old.taken=true;slot=free.shift()}
  const q0={x:0,y:Math.sin(ry/2),z:0,w:Math.cos(ry/2)},parts=PARTS.map(([n,p,jx,jy,jz,len,r,m])=>{const mid=n==='chest'?0:-len/2,c=turn(q0,V(jx*s,(jy+mid)*s,jz*s)),v=push(jy+mid),b=w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x+c.x,y+c.y+.03,z+c.z).setRotation(q0).setLinvel(v.x,v.y,v.z).setLinearDamping(.12).setAngularDamping(1.1).setCcdEnabled(n==='chest'||n==='head'));
   const col=n==='chest'?RAPIER.ColliderDesc.capsule(.16*s,r*s):n==='head'?RAPIER.ColliderDesc.ball(r*s):RAPIER.ColliderDesc.capsule(Math.max(.02,len/2-r)*s,r*s);w.createCollider(col.setMass(m*s*s*s).setFriction(.75).setRestitution(.04).setCollisionGroups(HITS),b);return{n,b,p,j:V(jx,jy,jz),mid}});
  const joints=[];parts.forEach(a=>{if(a.p<0)return;const u=parts[a.p],up=V((a.j.x-u.j.x)*s,(a.j.y-u.j.y-u.mid)*s,(a.j.z-u.j.z)*s),me=V(0,-a.mid*s,0),fore=a.n.startsWith('fore'),shin=a.n.startsWith('shin');
   if(fore||shin){const d=RAPIER.JointData.revolute(up,me,V(1,0,0)),j=w.createImpulseJoint(d,u.b,a.b,true);j.setLimits(fore?-2.35:0,fore?0:2.2);j.configureMotorModel(RAPIER.MotorModel.AccelerationBased);j.configureMotorPosition(fore?-.5:.35,40,9);joints.push({j,hinge:true})}
   else{const j=w.createImpulseJoint(RAPIER.JointData.spherical(up,me),u.b,a.b,true),k=a.n==='head'?150:a.n.startsWith('leg')?46:26;for(const ax of[RAPIER.JointAxis.AngX,RAPIER.JointAxis.AngY,RAPIER.JointAxis.AngZ]){ball(j,'configureMotorModel',ax,RAPIER.MotorModel.AccelerationBased);ball(j,'configureMotorPosition',ax,ax===RAPIER.JointAxis.AngZ&&a.n.startsWith('arm')?(a.j.x>0?.5:-.5):0,k,k*.22)}joints.push({j,k,z:a.n.startsWith('arm')?(a.j.x>0?.5:-.5):0,head:a.n==='head'})}});
  const chest=parts[0].b,R={slot,s,t:0,still:0,ry,q:q0,pos:V(x,y,z),rel:PARTS.slice(1).map(()=>I),state:'fall',rise:0,impact:0,keep:o.keep,at:()=>parts.length?chest.translation():R.pos,
   drop(){for(const p of parts)w.removeRigidBody(p.b);parts.length=0;live.delete(R);P.steps.delete(step);if(!free.includes(slot))free.push(slot)},
   /** Read the parts back as one root and nine turns measured from it, which is what the drawing code wants. */
   read(){if(!parts.length)return;const q=R.q=chest.rotation(),t=chest.translation(),o=turn(q,V(0,-1.12*s,0));R.pos={x:t.x+o.x,y:t.y+o.y,z:t.z+o.z};const iq=inv(q);for(let i=1;i<10;i++)R.rel[i-1]=mul(iq,parts[i].b.rotation())},
   speed(){const v=chest.linvel();return Math.hypot(v.x,v.y,v.z)},
   /** Begin to stand up, facing wherever the body points. Returns the spot to stand on, or null while still falling. */
   stand(){R.read();const f=turn(R.q,V(0,0,1)),u=turn(R.q,V(0,1,0)),t=chest.translation(),face=Math.abs(u.y)>.7?R.ry:f.y>0?Math.atan2(-u.x,-u.z):Math.atan2(u.x,u.z);let g=P.ground(t.x,t.y+.35,t.z,4);if(g===null)g=t.y-.2;R.from={q:R.q,rel:R.rel.slice(),c:V(t.x,t.y,t.z),up:f.y>0};R.to={ry:face,q:{x:0,y:Math.sin(face/2),z:0,w:Math.cos(face/2)},x:t.x,y:g,z:t.z};for(const p of parts)w.removeRigidBody(p.b);parts.length=0;P.steps.delete(step);R.state='rise';R.rise=0;return R.to},
   /** Getting up: tuck the knees, come over the feet, straighten. True once standing. */
   lift(dt){R.rise=Math.min(1,R.rise+dt/1.25);const k=R.rise,F=R.from,T=R.to,e=k*k*(3-2*k),crouch=Math.sin(Math.min(1,k*1.05)*Math.PI),q=R.q=blend(F.q,T.q,Math.max(0,Math.min(1,(k-.12)/.7))**1.25);
    // chest height goes from lying to standing by way of a crouch
    const cy=F.c.y+(T.y+1.12*s-F.c.y)*e-crouch*.1*s,o=turn(q,V(0,-1.12*s,0));R.pos={x:F.c.x+o.x*(1-e),y:cy+o.y,z:F.c.z+o.z*(1-e)};const X=(a,z=0)=>{const h=a/2;return{x:Math.sin(h),y:0,z,w:Math.cos(h)}},c=crouch,want=[X(.25*c),X(-.9*c),X(-1.5*c),X(-.7*c),X(-1.2*c),X(-1.7*c),X(-1.7*c+2.1*c),X(-.6*c),X(-.6*c+1.2*c)];for(let i=0;i<9;i++)R.rel[i]=blend(F.rel[i],want[i],Math.min(1,k*2.4));return k>=1},
   end(){R.drop()}};
  const step=()=>{R.t+=DT;const v=chest.linvel(),sp=Math.hypot(v.x,v.y,v.z);R.still=sp<.45?R.still+DT:0;if(R.v0!==undefined&&R.v0-sp>1.6)R.impact=Math.max(R.impact,R.v0-sp);R.v0=sp;
   // muscles let go over the first second
   if(R.t>.25&&!R.slack){R.slack=1;for(const a of joints)a.hinge?a.j.configureMotorPosition(.0+(a.j.limitsMax()>1?.25:-.3),14,5):a.head||[0,1,2].forEach((_,i)=>ball(a.j,'configureMotorPosition',[RAPIER.JointAxis.AngX,RAPIER.JointAxis.AngY,RAPIER.JointAxis.AngZ][i],i===2?a.z:0,a.k*.4,a.k*.13))}
   if(P.water){const t=chest.translation(),l=P.water(t.x,t.z);if(l!==null&&t.y<l)for(const p of parts){const c=p.b.translation(),d=Math.min(1,Math.max(0,(l-c.y)/.25)),m=p.b.mass();if(d>0){const u=p.b.linvel();p.b.applyImpulse({x:-u.x*m*2*DT,y:(9.81*1.06*d-u.y*3)*m*DT,z:-u.z*m*2*DT},true)}}}};
  P.steps.add(step);live.add(R);R.read();return R}};
 return B}
