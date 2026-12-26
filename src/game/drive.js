// How each vehicle drives. No graphics here, so the same code can be tested from the command line.
//
// Each wheel is a ray with a spring, a damper and a tyre. Every step:
//   1. the spring pushes with the load that wheel really carries, so weight moves forward when you brake and outward in a bend;
//   2. the engine turns the driven wheels through a gearbox, following a torque curve;
//   3. the tyre compares how fast it turns with how fast the road passes (slip ratio) and how far sideways it is dragged (slip angle),
//      and answers with one force that can never exceed load x grip (the friction circle).
// Sources: Marco Monster, "Car Physics for Games"; Pacejka's "magic formula"; Brian Beckman, "The Physics of Racing".
import {RAPIER,G,groups,DT} from './phys.js';
const AIR=1.2,g0=9.81,clamp=(v,a,b)=>v<a?a:v>b?b:v;
/** What a tyre finds on each kind of ground: grip dry, grip soaked, drag, roughness. */
export const GROUND={road:[1,.68,.013,0],stone:[.9,.55,.016,.004],soil:[.68,.42,.05,.011],grass:[.55,.35,.07,.013]};
// wheels: [x, z, steers, driven]. engine: [idle, best, limit rpm, peak Nm]. mu: grip. hz: how firm the springs are. cgy: height of the weight above the ground.
export const SPEC={
 auto:{name:'Auto rickshaw',mass:380,half:[1.25,.42,.62],cy:.78,cgy:.4,r:.24,wheels:[[1.02,0,1,0],[-.98,.53,0,1],[-.98,-.53,0,1]],engine:[1100,3400,5400,19.5],gears:[17.5,10.2,6.6,4.6],rev:18,eta:.86,cda:1.5,brake:1.05,bias:.4,top:65,lock:.72,mu:.86,hz:1.9,zeta:.36,bar:.5,seat:[.10,.40,0],exit:1.15,lean:0,price:9000},
 erick:{name:'E-rickshaw',mass:460,half:[1.3,.38,.56],cy:.75,cgy:.36,r:.27,wheels:[[1.05,0,1,0],[-.9,.52,0,1],[-.9,-.52,0,1]],electric:[46,1500],gears:[10],rev:10,eta:.88,cda:1.6,brake:.95,bias:.4,top:32,lock:.66,mu:.84,hz:1.9,zeta:.36,bar:.5,seat:[.32,.33,0],exit:1.15,lean:0,price:6500},
 scooter:{name:'Scooter',mass:190,half:[.82,.32,.2],cy:.66,cgy:.52,r:.22,wheels:[[.62,0,1,0],[-.58,0,0,1]],engine:[1700,5500,8500,9.4],cvt:[21,5.4],rev:0,eta:.82,cda:.78,brake:1,bias:.5,top:72,lock:.7,mu:.95,hz:1.8,zeta:.42,bar:0,seat:[-.3,.37,0],exit:.8,lean:.72,price:5000},
 car:{name:'Car',mass:960,half:[1.88,.42,.78],cy:.82,cgy:.5,r:.3,wheels:[[1.15,.73,1,1],[1.15,-.73,1,1],[-1.15,.73,0,0],[-1.15,-.73,0,0]],engine:[850,3200,6000,92],gears:[14.2,8,5.3,3.9,3.1],rev:13.4,eta:.86,cda:1.12,brake:1.15,bias:.62,top:118,lock:.62,mu:.95,hz:1.35,zeta:.34,bar:.35,seat:[0,.16,.35],exit:1.35,lean:0,price:24000},
 jeep:{name:'Police jeep',mass:1300,half:[1.95,.5,.84],cy:.98,cgy:.58,r:.36,wheels:[[1.2,.75,1,0],[1.2,-.75,1,0],[-1.2,.75,0,1],[-1.2,-.75,0,1]],engine:[750,2400,4600,205],gears:[14.5,8.6,5.4,3.9],rev:14,eta:.84,cda:2.3,brake:1.1,bias:.6,top:112,lock:.62,mu:.95,hz:1.4,zeta:.34,bar:.35,seat:[-.05,.40,.36],exit:1.45,lean:0,price:0},
 bullet:{name:'Bullet motorcycle',mass:255,half:[.98,.34,.2],cy:.68,cgy:.5,r:.31,wheels:[[.72,0,1,0],[-.68,0,0,1]],engine:[1000,4000,5800,29],gears:[17,10.6,7.4,5.6,4.7],rev:0,eta:.86,cda:.72,brake:1.05,bias:.55,top:118,lock:.62,mu:1,hz:1.75,zeta:.42,bar:0,seat:[-.2,.38,0],exit:.8,lean:.78,price:14000},
 taxi:{name:'Black and yellow taxi',mass:1180,half:[2.08,.44,.76],cy:.88,cgy:.54,r:.33,wheels:[[1.22,.71,1,0],[1.22,-.71,1,0],[-1.22,.71,0,1],[-1.22,-.71,0,1]],engine:[750,2600,4800,126],gears:[14.5,8.4,5.4,3.8],rev:14,eta:.84,cda:1.4,brake:1.05,bias:.6,top:104,lock:.62,mu:.9,hz:1.2,zeta:.3,bar:.25,seat:[.06,.25,.34],exit:1.35,lean:0,price:18000},
 rani:{name:'Gulabi Rani',mass:1080,half:[2.08,.34,.84],cy:.64,cgy:.4,r:.335,wheels:[[1.32,.8,1,0],[1.32,-.8,1,0],[-1.3,.8,0,1],[-1.3,-.8,0,1]],engine:[950,4600,7200,250],gears:[12.6,8.2,6,4.6,3.8],rev:12,eta:.88,cda:.85,brake:1.25,bias:.58,top:172,lock:.6,mu:1.18,hz:1.7,zeta:.42,bar:.6,seat:[-.12,-.14,.32],exit:1.4,lean:0,price:90000},
 truck:{name:'Painted truck',mass:4200,half:[3.25,.78,1.05],cy:1.5,cgy:.9,r:.48,wheels:[[2.1,.92,1,0],[2.1,-.92,1,0],[-1.9,.9,0,1],[-1.9,-.9,0,1]],engine:[650,1700,3000,520],gears:[22,12.6,8,5.6,4.2],rev:21,eta:.84,cda:4.6,brake:.95,bias:.5,top:84,lock:.62,mu:.88,hz:1.5,zeta:.4,bar:.6,seat:[2.02,.78,.52],exit:1.8,lean:0,price:40000},
 bus:{name:'City bus',mass:5600,half:[4.2,1.05,1.12],cy:1.62,cgy:.95,r:.46,wheels:[[2.7,1.04,1,0],[2.7,-1.04,1,0],[-2.3,1.04,0,1],[-2.3,-1.04,0,1]],engine:[600,1500,2700,720],gears:[21,12.4,7.8,5.4,4.1],rev:20,eta:.84,cda:4.8,brake:.95,bias:.5,top:78,lock:.7,mu:.88,hz:1.35,zeta:.4,bar:.7,seat:[3.27,.78,.58],exit:1.9,lean:0,price:0}};
for(const S of Object.values(SPEC))S.L=S.wheels[0][0]-S.wheels.at(-1)[0];
/** The magic formula, scaled so that its peak is 1 at a slip of 1, falling to about 0.8 when the tyre slides. */
const MF=s=>Math.sin(1.45*Math.atan(1.82*s-.05*(1.82*s-Math.atan(1.82*s))))/.9998;
const S0=.11,A0=.15,V0=2.4,TR=.2;   // slip ratio and slip angle at the peak; below V0 the tyre acts like a damper; spring travel
const V=(x=0,y=0,z=0)=>({x,y,z}),dot=(a,b)=>a.x*b.x+a.y*b.y+a.z*b.z,rot=(q,x,y,z,o)=>{const a=2*(q.y*z-q.z*y),b=2*(q.z*x-q.x*z),c=2*(q.x*y-q.y*x);o.x=x+q.w*a+q.y*c-q.z*b;o.y=y+q.w*b+q.z*a-q.x*c;o.z=z+q.w*c+q.x*b-q.y*a;return o};
export function makeCar(P,kind,x,y,z,ry=0){const S=SPEC[kind],w=P.w,q=Math.sin(ry/2),[hx,hy,hz]=S.half,n=S.wheels.length,bike=n===2,cg=S.cgy-S.cy,m=S.mass;
 // the mass sits low in the body, and turns like a box of that size
 const I={x:m/12*((2*hy)**2+(2*hz)**2)*1.25+(bike?6:0),y:m/12*((2*hx)**2+(2*hz)**2)*.95,z:m/12*((2*hx)**2+(2*hy)**2)*1.05};
 const b=w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x,y+S.cy,z).setRotation({x:0,y:q,z:0,w:Math.cos(ry/2)}).setLinearDamping(0).setAngularDamping(.25).setCanSleep(false).setCcdEnabled(true).setAdditionalMassProperties(m,{x:0,y:cg,z:0},I,{x:0,y:0,z:0,w:1}));
 const e=Math.min(.12,hz*.6),col=w.createCollider(RAPIER.ColliderDesc.roundCuboid(hx-e,hy-e,hz-e,e).setDensity(0).setFriction(.32).setRestitution(.12).setCollisionGroups(groups(G.CAR,G.WORLD|G.CAR|G.PROP|G.ACTOR)),b);
 // springs: stiffness from the wanted bounce frequency; standing height puts the body exactly where it is drawn
 const xs=S.wheels.map(q=>q[0]),front=S.wheels.filter(q=>q[2]).length,L=S.L,af=-S.wheels.at(-1)[0]/L;
 const W=S.wheels.map(([wx,wz,steers,driven])=>{const share=wx>0?af/front:(1-af)/(n-front),k=m*share*(2*Math.PI*S.hz)**2,sag=m*share*g0/k,I_=.5*(bike?7:kind==='auto'||kind==='erick'?8:14)*S.r*S.r;return{x:wx,z:wz,steers,driven,share,k,c:2*S.zeta*Math.sqrt(k*m*share),y:-S.cy+S.r+TR*.5+sag*.5,rest:TR*.5+sag*1.5,I:I_,w:0,a:0,comp:sag,x0:sag,N:0,slip:0,spin:0,side:0,on:false,px:0,py:0,pz:0,g:'road'}});
 const nd=W.filter(o=>o.driven).length,vols=8*hx*hy*hz;
 const C={kind,S,b,col,W,steer:0,speed:0,in:{go:0,turn:0,hand:0},health:1,wet:0,hit:0,hitAt:null,flipped:0,prev:null,up:1,boost:0,grip:1,power:1,rpm:0,gear:0,shift:0,load:0,slide:0,air:0,landed:0,tilt:0,ground:n,sunk:0,down:0,bent:0,free(){P.steps.delete(C.step);w.removeRigidBody(b)},
  dir(){const r=b.rotation();return{x:1-2*(r.y*r.y+r.z*r.z),y:2*(r.x*r.y+r.w*r.z),z:2*(r.x*r.z-r.w*r.y)}},
  right(){const p=b.translation(),r=b.rotation(),a=Math.atan2(2*(r.w*r.y+r.x*r.z),1-2*(r.y*r.y+r.z*r.z));b.setTranslation({x:p.x,y:p.y+.5,z:p.z},true);b.setRotation({x:0,y:Math.sin(a/2),z:0,w:Math.cos(a/2)},true);b.setAngvel(V(),true);b.setLinvel(V(),true);C.down=0;C.prev=null},
  /** Shove the vehicle so that it already moves at v metres a second. */
  roll(v){const f=C.dir();b.setLinvel({x:f.x*v,y:0,z:f.z*v},true);for(const o of W)o.w=v/S.r;C.prev=null;let g=0;while(S.gears&&g<S.gears.length-1&&v/S.r*S.gears[g]*9.55>S.engine?.[1]*1.25)g++;C.gear=g}};
 const F=V(),R=V(),U=V(),o=V(),fw=V(),sd=V(),pt=V(),at=V(),J=V(),dn=V(),ray=new RAPIER.Ray(o,dn),mask=groups(0xffff,G.WORLD);let bx=0,bz=0,bt=0;
 C.step=()=>{const T=b.translation(),r=b.rotation(),l=b.linvel(),av=b.angvel(),com=b.worldCom(),In=C.in;rot(r,1,0,0,F);rot(r,0,1,0,U);rot(r,0,0,1,R);
  const sp=dot(l,F),v=Math.abs(sp);C.speed=sp;C.up=U.y;
  // a crash is a change of speed that tyres and brakes cannot explain. A blow lasts several steps, so add it up until it ends
  if(C.prev){const dx=l.x-C.prev.x,dz=l.z-C.prev.z,dv=Math.hypot(dx,dz);if(dv>.42){bx+=dx;bz+=dz;bt+=DT}if(bt>0&&(dv<=.42||bt>.16)){const h=Math.hypot(bx,bz);if(h>C.hit){C.hit=h;C.hitAt={x:-(bx*F.x+bz*F.z)/h,z:-(bx*R.x+bz*R.z)/h}}bx=bz=bt=0}}C.prev={x:l.x,z:l.z};
  // ---- pedals. The driver's foot eases on; it is not a switch
  const go=In.go,want=In.park?0:go;let thr=0,brk=0,rev=false;if(want>0){if(sp<-.6)brk=want;else thr=want}else if(want<0){if(sp>.6)brk=-want;else{thr=-want;rev=true}}if(In.park)brk=1;else if(!want&&v<.6)brk=.35;C.load+=(thr-C.load)*Math.min(1,DT*(thr>C.load?6:12));thr=Math.min(thr,C.load+.25);C.braking=brk>0;C.rev=rev;
  // ---- steering: the wheel turns as far as the front tyres can use, plus a little opposite lock when the tail steps out
  const mu=S.mu*(1-.32*C.wet),need=v>1?Math.atan(L*mu*g0/(v*v))+A0*.9:9,lock=Math.min(S.lock,need);let turn=In.turn*lock;
  const vs=dot(l,R),beta=v>4&&sp>0?Math.atan2(vs,sp):0;if(!bike&&Math.abs(beta)>.06)turn=clamp(turn-(beta-Math.sign(beta)*.06)*.75,-S.lock,S.lock);turn+=C.bent*.05;
  if(bike){// a two-wheeler is steered by leaning: pick a lean, and the bars follow the lean the bike really has
   const lm=Math.min(S.lean,Math.atan(mu*.88)),tl=In.turn*lm*clamp((v-1.5)/3.5,0,1),have=Math.asin(clamp(-R.y,-1,1)),k=clamp((v-2)/3,0,1),bars=-Math.atan(L*g0*Math.tan(clamp(have,-1,1))/Math.max(4,v*v));turn=turn*(1-k)+bars*k;C.tilt=have;
   if(C.down>0){C.down-=DT}else if(U.y>.25){const rate=dot(av,F),err=-tl-have; // a roll to the right is a positive turn about the forward axis
    const t=clamp(err*m*26-rate*m*4.2,-m*9,m*9);b.applyTorqueImpulse({x:F.x*t*DT,y:F.y*t*DT,z:F.z*t*DT},true)}}
  C.steer+=clamp(turn-C.steer,-DT*(bike?4:3.4),DT*(bike?4:3.4));
  // ---- wheels on the ground: springs first, because every tyre needs its load
  rot(r,0,-1,0,dn);let touch=0,sum=0;
  for(const u of W){rot(r,u.x,u.y+.25,u.z,o);o.x+=T.x;o.y+=T.y;o.z+=T.z;const h=w.castRayAndGetNormal(ray,u.rest+S.r+.25,true,undefined,mask);u.was=u.comp;
   if(h&&h.normal.y>.35){const d=h.timeOfImpact-.25;u.comp=Math.min(u.rest+.06,u.rest+S.r-d);u.on=true;touch++;u.nx=h.normal.x;u.ny=h.normal.y;u.nz=h.normal.z;u.px=o.x+dn.x*(d+.25);u.py=o.y+dn.y*(d+.25);u.pz=o.z+dn.z*(d+.25);u.g=h.collider.ground||P.under(u.px,u.pz)}else{u.on=false;u.comp=Math.max(0,u.comp-DT*3);u.N=0}}
  for(const u of W)if(u.on){const vel=(u.comp-u.was)/DT,over=u.comp-u.rest+TR*.12;let f=u.k*u.comp+u.c*clamp(vel,-3,3)*(vel>0?.8:1.25);if(over>0)f+=u.k*7*over;const pair=S.bar&&W.find(p=>p!==u&&p.x===u.x);if(pair)f+=S.bar*u.k*(u.comp-pair.comp);
   const gr=GROUND[u.g];if(gr[3]&&v>1)f+=m*u.share*g0*gr[3]*20*Math.sin(u.px*5.1+u.pz*3.7)*Math.min(1,v/6);u.N=clamp(f,0,m*g0*2.6)*u.ny;sum+=u.N}C.ground=touch;C.weight=sum;
  // ---- engine and gearbox
  let drive=0,ratio=0,ieng=0,wd=0;for(const u of W)if(u.driven)wd+=u.w/nd;
  const hp=(.4+.6*C.health)*C.power*(1+.75*C.boost);if(S.electric){ratio=S.gears[0]*(rev?-1:1);const lim=wd*S.r*3.6*(rev?-1:1),tq=Math.min(S.electric[0],S.electric[1]/Math.max(1,Math.abs(wd*ratio)));C.rpm=Math.abs(wd*ratio)*9.55;drive=(thr*tq*hp*clamp((( rev?10:S.top)*1.04-lim)/3,0,1)-(thr?0:3)*Math.sign(wd*ratio)*Math.min(1,Math.abs(wd)))*ratio*S.eta}
  else{const[idle,best,limit,peak]=S.engine;if(S.cvt){const free=Math.abs(wd)*9.55;ratio=rev?6:clamp((idle+(best-idle)*Math.max(.35,thr))/Math.max(1,free),S.cvt[1],S.cvt[0]);C.gear=0}
   else if(rev){ratio=-S.rev;C.gear=0}else{ratio=S.gears[C.gear];const rp=Math.abs(wd*ratio)*9.55;if(C.shift>0)C.shift-=DT;else if(touch){if(C.gear<S.gears.length-1&&rp>(thr>.6?limit*.86:best*.95)){C.gear++;C.shift=.22}else if(C.gear>0&&Math.abs(wd*S.gears[C.gear-1])*9.55<(thr>.6?limit*.66:best*.52)){C.gear--;C.shift=.16}}ratio=S.gears[C.gear]}
   const rpm=Math.max(idle,Math.abs(wd*ratio)*9.55),x=rpm/best;C.rpm+=(Math.max(rpm,idle+thr*(best-idle)*.45*(v<3?1:0))-C.rpm)*.35;
   // torque rises to its best speed and fades after it; the clutch slips when pulling away
   const tq=peak*hp*(x<1?.62+.76*x-.38*x*x:1-.42*(x-1)**1.6)*(rpm>limit?0:1),off=peak*(.1+.13*rpm/limit)*Math.min(1,Math.abs(wd)*.2);
   drive=(C.shift>0?0:thr*tq-(1-thr)*off*(Math.sign(wd)*Math.sign(ratio)||0))*ratio*S.eta;if(rev&&v>4.5)drive=0;if(!rev)drive*=clamp((S.top*(1.02+.3*C.boost)-v*3.6)/7,0,1);ieng=S.cvt?0:.012*(peak/20)*ratio*ratio*.25}
  // ---- tyres
  let slide=0;for(const u of W){const st=u.steers?C.steer:0,cs=Math.cos(st),sn=Math.sin(st),Iw=u.I+(u.driven?ieng/nd:0),gr=GROUND[u.g],Tq=u.driven?drive/nd:0;
   // steering +1 is left, which is toward minus the right-hand axis
   fw.x=F.x*cs-R.x*sn;fw.y=F.y*cs-R.y*sn;fw.z=F.z*cs-R.z*sn;
   const bias=u.steers?S.bias/front:(1-S.bias)/(n-front),pm=(gr[0]+(gr[1]-gr[0])*C.wet)*S.mu*C.grip,hand=In.hand&&!u.steers;let Tb=brk*S.brake*m*g0*bias*S.r;
   if(!u.on){Tb+=.4;const nw=u.w+Tq/Iw*DT;u.w=Math.abs(nw)<Tb/Iw*DT?0:nw-Math.sign(nw)*(hand?1e3:Tb)/Iw*DT;if(hand)u.w=0;u.w=clamp(u.w,-190,190);u.slip=u.spin=u.side=0;continue}
   // directions along the road surface
   let d=fw.x*u.nx+fw.y*u.ny+fw.z*u.nz;fw.x-=d*u.nx;fw.y-=d*u.ny;fw.z-=d*u.nz;d=1/(Math.hypot(fw.x,fw.y,fw.z)||1);fw.x*=d;fw.y*=d;fw.z*=d;sd.x=fw.y*u.nz-fw.z*u.ny;sd.y=fw.z*u.nx-fw.x*u.nz;sd.z=fw.x*u.ny-fw.y*u.nx;
   const rx=u.px-com.x,ry_=u.py-com.y,rz=u.pz-com.z,vx_=l.x+av.y*rz-av.z*ry_,vy_=l.y+av.z*rx-av.x*rz,vz_=l.z+av.x*ry_-av.y*rx,vx=vx_*fw.x+vy_*fw.y+vz_*fw.z,vy=vx_*sd.x+vy_*sd.y+vz_*sd.z;
   // more load gives more grip, but not in proportion
   const N=u.N,cap=N*pm*(1.06-.06*Math.min(2.5,N/(m*u.share*g0))),den=Math.max(Math.abs(vx),V0),ty=vy/den/A0;
   const Fx=w_=>{const sx=(w_*S.r-vx)/den/S0,s=Math.hypot(sx,ty);return s<1e-6?0:cap*MF(s)*sx/s};
   // brakes hold a rolling wheel just short of locking, the way a careful foot does; the handbrake does not care
   if(hand)Tb=m*g0*S.r;else Tb=Math.min(Tb,cap*S.r*1.02+Math.abs(Tq));Tb+=N*gr[2]*S.r;
   // The wheel is light and the tyre is stiff, so its new speed is solved rather than stepped; stepping it would shake
   const kI=Iw/DT,solve=t=>{let a=u.w+(t-S.r*cap)/kI,c=u.w+(t+S.r*cap)/kI;for(let i=0;i<13;i++){const mid=(a+c)/2;if(kI*(mid-u.w)-t+S.r*Fx(mid)>0)c=mid;else a=mid}return(a+c)/2},R0=kI*u.w+Tq-S.r*Fx(0);
   u.w=Math.abs(R0)<=Tb?0:solve(Tq-Tb*Math.sign(R0));
   const sx=(u.w*S.r-vx)/den/S0,s=Math.hypot(sx,ty),k=s<1e-6?0:cap*MF(s)/s;let fx=k*sx,fy=-k*ty;
   // never push harder than what stops the sideways motion within this step
   const lim=m*u.share*Math.abs(vy)/DT*1.1;if(Math.abs(fy)>lim)fy=Math.sign(fy)*lim;
   u.slip=s;u.spin=(u.w*S.r-vx);u.side=vy;const sk=v>1.2||Math.abs(u.spin)>2?clamp((s-1.15)*.8,0,1):0;u.skid=sk;slide=Math.max(slide,sk);
   J.x=(u.nx*N/u.ny+fw.x*fx+sd.x*fy)*DT;J.y=(N+fw.y*fx+sd.y*fy)*DT;J.z=(u.nz*N/u.ny+fw.z*fx+sd.z*fy)*DT;
   // side force acts a little above the ground: the real axles have linkages that do the same
   const lift=bike?0:n===3?.3:.1;pt.x=u.px+U.x*S.cgy*lift;pt.y=u.py+U.y*S.cgy*lift;pt.z=u.pz+U.z*S.cgy*lift;b.applyImpulseAtPoint(J,pt,true)}
  // boost: a shove along the road, less as the speed climbs
  if(C.boost>0&&touch&&sp>1){const lim=S.top/3.6*1.28,f=m*4.2*C.boost*clamp((lim-sp)/6,0,1)*DT;b.applyImpulse({x:F.x*f,y:F.y*f,z:F.z*f},true)}
  // in the air a driver can swing it a little, and it tends to come down on its wheels
  if(!touch&&!C.afloat){C.air=(C.air||0)+DT;const p=(-F.y*3.2-In.go*.35)*I.z*DT,o=bike?0:R.y*3.6*I.x*DT,y=In.turn*.8*I.y*DT,a=b.angvel(),k=1-DT*1.1;b.setAngvel({x:a.x*k,y:a.y*k,z:a.z*k},true);b.applyTorqueImpulse({x:R.x*p+F.x*o+U.x*y,y:R.y*p+F.y*o+U.y*y,z:R.z*p+F.z*o+U.z*y},true)}else{if(C.air>.3)C.landed=C.air;C.air=0}
  C.slide=slide;for(const u of W)u.a+=u.w*DT;
  // ---- air
  const vv=Math.hypot(l.x,l.y,l.z),dr=.5*AIR*S.cda*vv*DT;if(vv>.5)b.applyImpulse({x:-l.x*dr,y:-l.y*dr,z:-l.z*dr},true);
  // ---- water: it lifts what is under it, drags, and slowly fills the vehicle
  if(P.water){const s=P.water(com.x,com.z);let wet=0;if(s!==null)for(const sx of[-1,1])for(const sz of[-1,1]){at.x=T.x+F.x*hx*.7*sx+R.x*hz*.7*sz;at.y=T.y-hy*.2+F.y*hx*.7*sx+R.y*hz*.7*sz;at.z=T.z+F.z*hx*.7*sx+R.z*hz*.7*sz;const d=clamp((s-at.y+hy)/(2*hy),0,1);if(d<=0)continue;wet+=d/4;const up=1000*vols/4*d*g0*.72*(1-C.sunk)*DT;b.applyImpulseAtPoint({x:0,y:Math.min(up,m*g0*.55*DT),z:0},at,true)}
   if(wet>0){C.sunk=Math.min(.95,C.sunk+DT*wet*.12);const k=1-Math.min(.2,DT*2.2*wet);b.setLinvel({x:b.linvel().x*k,y:b.linvel().y*k,z:b.linvel().z*k},true);const a=b.angvel();b.setAngvel({x:a.x*k,y:a.y*k,z:a.z*k},true);C.load=0}else C.sunk=Math.max(0,C.sunk-DT*.05);C.afloat=wet}
  // ---- help that a driver's own balance gives: catch a slow tip, but let a hard hit roll it
  if(!bike&&U.y>.3&&U.y<.985&&touch&&!C.down){const t=m*7*(1-U.y)/.1*DT;b.applyTorqueImpulse({x:-U.z*Math.min(t,m*2.2*DT),y:0,z:U.x*Math.min(t,m*2.2*DT)},true)}
  C.flipped=U.y<.35&&v<1.5?C.flipped+DT:0;
  // stand still when parked, instead of creeping downhill
  if(brk>0&&touch===n&&v<.12&&Math.hypot(l.x,l.z)<.12&&Math.abs(av.y)<.08){b.setLinvel({x:0,y:b.linvel().y,z:0},false);const a=b.angvel();b.setAngvel({x:a.x*.9,y:0,z:a.z*.9},false)}};
 P.steps.add(C.step);return C}
