// The solid world. Rapier does collisions; this file decides what is solid and keeps a steady 60 steps a second.
import RAPIER from '@dimforge/rapier3d-compat';
export {RAPIER};
export const G={WORLD:1,PLAYER:2,CAR:4,PROP:8,ACTOR:16},groups=(is,hits)=>(is<<16)|hits,DT=1/60;
export const SOLID=groups(G.WORLD,0xffff),RAY=groups(0xffff,G.WORLD);
export async function makeWorld(){await RAPIER.init();const w=new RAPIER.World({x:0,y:-9.81,z:0});w.timestep=DT;
 const steps=new Set(),far=[];let acc=0,ox=1e9,oz=1e9;
 const hold=(desc,x,z,r)=>{const c=w.createCollider(desc);if(r<45)far.push({desc,c,x,z,r});return c};
 const P={w,R:RAPIER,alpha:0,steps,/* what the ground is made of, and the height of open water; the city fills these in */under:()=>'road',water:null,
  box(x0,x1,y0,y1,z0,z1,friction=.9){if(x1-x0<.01||y1-y0<.005||z1-z0<.01)return;return hold(RAPIER.ColliderDesc.cuboid((x1-x0)/2,(y1-y0)/2,(z1-z0)/2).setTranslation((x0+x1)/2,(y0+y1)/2,(z0+z1)/2).setFriction(friction).setCollisionGroups(SOLID),(x0+x1)/2,(z0+z1)/2,Math.hypot(x1-x0,z1-z0)/2)},
  post(x,z,r,y0,y1){return hold(RAPIER.ColliderDesc.cylinder((y1-y0)/2,r).setTranslation(x,(y0+y1)/2,z).setCollisionGroups(SOLID),x,z,r)},
  tri(pos,idx){return w.createCollider(RAPIER.ColliderDesc.trimesh(pos,idx).setFriction(.95).setCollisionGroups(SOLID))},
  /** Shapes further than about 75 m are put away, so the whole city can be solid without costing time. */
  around(x,z){if(Math.hypot(x-ox,z-oz)<12)return false;ox=x;oz=z;for(const f of far){const on=Math.hypot(f.x-x,f.z-z)-f.r<75;if(on&&!f.c)f.c=w.createCollider(f.desc);else if(!on&&f.c){w.removeCollider(f.c,false);f.c=null}}return true},
  /** Distance to the first wall along a line, or null. */
  ray(o,d,max,mask=RAY,skip){const h=w.castRay(new RAPIER.Ray(o,d),max,true,undefined,mask,undefined,skip);return h?h.timeOfImpact:null},
  rayN(o,d,max,mask=RAY){const h=w.castRayAndGetNormal(new RAPIER.Ray(o,d),max,true,undefined,mask);return h&&{t:h.timeOfImpact,n:h.normal}},
  ground(x,y,z,max=60){const t=P.ray({x,y,z},{x:0,y:-1,z:0},max);return t===null?null:y-t},
  sees(a,b){const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,l=Math.hypot(dx,dy,dz)||1;return P.ray(a,{x:dx/l,y:dy/l,z:dz/l},l-.3)===null},
  update(dt){acc=Math.min(acc+dt,DT*5);while(acc>=DT){for(const f of steps)f(DT);w.step();acc-=DT}P.alpha=acc/DT}};
 return P}
/** Turns the shapes gathered while the city was built into colliders. */
export function solidCity(P,solid,foot){let n=0;for(const b of solid.box){P.box(...b);n++}for(const[x,z,r,y0,y1]of solid.post){P.post(x,z,r,y0,y1);n++}for(const[a,b,c,d,h,skip]of foot)if(!skip){P.box(a,b,-1,h,c,d);n++;
   // parapets keep you from strolling off low roofs by accident
   }
 for(const m of solid.mesh){m.updateWorldMatrix(true,false);const p=m.geometry.attributes.position,a=new Float32Array(p.count*3),e=m.matrixWorld.elements;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);a[i*3]=e[0]*x+e[4]*y+e[8]*z+e[12];a[i*3+1]=e[1]*x+e[5]*y+e[9]*z+e[13];a[i*3+2]=e[2]*x+e[6]*y+e[10]*z+e[14]}const ix=m.geometry.index;const c=P.tri(a,ix?new Uint32Array(ix.array):Uint32Array.from({length:p.count},(_,i)=>i));if(m.userData.ground)c.ground=m.userData.ground;n++}
 return n}
