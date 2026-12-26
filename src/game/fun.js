// Why you keep playing: respect, stunts and boost, daily goals, golden kites, tuning and property.
import * as THREE from 'three';
import {clamp,lerp,mesh,merge,tint} from '../util.js';import {RAMPS} from '../south.js';
/** Izzat is respect. Each level has a name the street gives you, and most of them open something. */
export const RANKS=['New in town','Seen around','Known at the chai stall','Somebody’s cousin','Regular of the bazaar','Trusted with parcels','Talk of Badi Chaupar','Friend of every shop','Kite-cutter','King of the avenue','Ustad','Pride of Jaipur'];
export const OPENS={2:'Garage tuning, and the Bullet is for sale',3:'The Well of Death will let you ride',4:'Shares in the chai stall and the kite shop',5:'The painted truck is for sale',6:'The Grand Tour race',8:'Gulabi Rani is for sale',10:'Slow the big wheel. You own the fair now, if you can pay'};
export const need=l=>Math.round(120*l**1.55/10)*10;
export const PROPS=[['chai','Kishan’s second chai stall',-7,10.4,2500,220,3],['kite','A kite shop in Handipura',79,-40,4200,380,3],['bangle','A lac workshop in the bangle lane',-150,-46,6500,600,4],['lassi','A lassi corner on Johari Bazaar',-232,6,9000,850,5],['taxi','Two taxis on the avenue',-640,7,16000,1500,6],['wheel','The big wheel at the fair',-545,122,38000,4000,9]];
// name, how many, pay in rupees, respect, which counter
const GOALS=[['Pull off {n} near misses',12,150,60,'miss'],['Drift for {n} seconds in all',12,180,60,'drift'],['Spend {n} seconds in the air',6,200,70,'air'],['Bank a combo of {n}',1500,220,80,'combo',1],['Carry {n} passengers',2,200,70,'fare'],['Deliver {n} parcels',2,200,70,'parcel'],['Break {n} pots, crates or baskets',12,120,50,'smash'],['Cut {n} kite',1,180,70,'cut'],['Earn ₹{n}',800,150,60,'earn'],['Win {n} medals at events',2,260,90,'medal'],['Talk to {n} people',8,100,50,'talk'],['Drive {n} km',6,160,60,'km'],['Find {n} golden kites',2,200,80,'gold'],['Land a jump of {n} metres',28,240,80,'jump',1]];
// golden kites: on streets, terraces and in the air over ramps
const GOLD=[[-150,4.2,-98],[-150,2,-60],[80,2,-88],[80,3.2,-34],[-50,2,-104],[-84,2,-60],[34,2,-120],[12,2,-94],[0,2.6,4],[-29,2,-6],[116,2,45],[-178,2,50],[-122,2,50],[-250,2,44],[-312,2,5],[303,2,168],[303,2,2],[230,2,20],[370,-1,-538],[392,-1,-552],[340,-1,-520],[300,2,-180],[-500,3.4,-55],[-462,3.4,-60],[-538,3.4,-96],[-500,2,-140],[-590,2,-100],[-410,2,-20],[-545,2,134],[-446,2,132],[-508,2,142],[-596,2,68],[-1024,2,25],[-1036,2,12],[-950,2.4,38],[-700,2,60],[-846,2,150],[-752,2.4,140],[-770,2,64],[-938,2,-232],[-600,2,-338],[-240,2,-334],[110,2,-336]];
export function makeFun(X){const{S,Y,P,H,scene,fx,toast,sfx,tr}=X,U=S.fun??={};Object.assign(U,{xp:U.xp||0,lv:U.lv||1,gold:U.gold||[],jump:U.jump||{},up:U.up||{engine:0,tyre:0,boost:0},own:U.own||{},medal:U.medal||{},done:U.done||[],stat:U.stat||{},goals:U.goals||null,gday:U.gday??-1,fleet:U.fleet||[]});
 const F={U,boost:.4,slow:1,combo:null,far:0,
  title:()=>RANKS[Math.min(RANKS.length,U.lv)-1],next:()=>need(U.lv),
  /** Earn respect. */
  xp(n,why){if(n<=0)return;U.xp+=Math.round(n);if(why)H.gain?.(`+${Math.round(n)} izzat`,why);while(U.lv<RANKS.length&&U.xp>=need(U.lv)){U.xp-=need(U.lv);U.lv++;H.banner?.({k:'level',big:F.title(),small:`Izzat ${U.lv}`,note:OPENS[U.lv]||''});sfx('level')}X.save()},
  count(k,n=1,max){const s=U.stat;s[k]=max?Math.max(s[k]||0,n):(s[k]||0)+n;for(const g of U.goals||[])if(!g.ok&&g.k===k){g.at=g.max?Math.max(g.at,n):g.at+n;if(g.at>=g.n){g.ok=1;g.at=g.n;X.cash(g.pay);sfx('goal');H.banner?.({k:'goal',big:'Done for today',small:g.t,note:`₹${g.pay}`});F.xp(g.xp);if(U.goals.every(g=>g.ok)){X.cash(400,'All three of today’s goals');F.xp(120)}}}},
  day(d){if(U.gday===d&&U.goals)return;U.gday=d;let s=d*977+13;const r=n=>{s=(s*1103515245+12345)&0x7fffffff;return(s>>8)%n},p=GOALS.map((g,i)=>i),l=[];while(l.length<3){const i=p.splice(r(p.length),1)[0],[t,n,pay,xp,k,max]=GOALS[i],m=Math.max(1,Math.round(n*(1+Math.min(1.5,U.lv*.12))));l.push({t:t.replace('{n}',m.toLocaleString('en-IN')),n:m,pay:Math.round(pay*(1+U.lv*.1)/10)*10,xp,k,max:max?1:0,at:0,ok:0})}U.goals=l;let inc=0;for(const[id,,,,,day_]of PROPS)if(U.own[id])inc+=day_;if(inc)setTimeout(()=>X.cash(inc,'Your shares paid out'),2500)}};
 // ---- golden kites
 const g=(()=>{const v=[[0,.62,0],[-.5,.08,0],[0,-.55,0],[.5,.08,0]],t=[];for(const s of[-1,1])for(const[a,b]of[[0,1],[1,2],[2,3],[3,0]])s>0?t.push(...v[a],...v[b],0,.05,.1):t.push(...v[b],...v[a],0,.05,-.1);const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(t,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(t.length/3*2),2));q.computeVertexNormals();return merge([tint(q,'#f2a100'),...[0,1,2].map(i=>tint(new THREE.TetrahedronGeometry(.07).translate(0,-.7-i*.14,0),i%2?'#f2a100':'#e0407a'))])})(),gold=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({vertexColors:true,metalness:.55,roughness:.25,emissive:'#ff9d1c',emissiveIntensity:.55}),GOLD.length),M=new THREE.Matrix4(),E=new THREE.Euler(),Q=new THREE.Quaternion(),one=new THREE.Vector3(1,1,1),V=new THREE.Vector3();gold.frustumCulled=false;scene.add(gold);const at=GOLD.map(([x,y,z])=>({x,y:y<0?null:y,z,q:y}));F.gold=at;
 // ---- stunts: each trick adds to one running score; keep it alive or lose it in a crash
 const trick=(name,pts,fill=0)=>{const c=F.combo??={sum:0,mult:0,t:0,last:'',names:[]};c.sum+=pts;if(c.last!==name||!/Drift|Wrong/.test(name))c.mult=Math.min(9,c.mult+1);c.last=name;c.t=3.2;c.shown=name;c.pts=Math.round(pts);c.flash=1;F.boost=Math.min(1,F.boost+fill)};F.trick=trick;
 const bank=()=>{const c=F.combo;F.combo=null;if(!c)return;const n=Math.round(c.sum*c.mult);if(n<120)return;F.count('combo',n,1);F.xp(clamp(n/45,2,140));X.cash(Math.min(300,Math.round(n/90)*5));H.comboEnd?.(n,true);if(n>1200)sfx('goal')};
 const lost=()=>{if(F.combo&&F.combo.sum*F.combo.mult>150)H.comboEnd?.(0,false);F.combo=null};
 let slowT=0,drift=0,wrong=0,kmx=null,ramp=null,jump=null;const passed=new Map();
 F.update=(dt,T,inp)=>{const c=Y.car;
  // boost: hold Shift. The tank fills when you drive well, and a little on its own
  if(c){const cap=1+U.up.boost*.25,on=inp.run&&F.boost>.02&&!Y.frozen&&c.speed>.5&&inp.y>0;c.boost=lerp(c.boost,on?1:0,Math.min(1,dt*9));if(on){F.boost-=dt/(3.2*cap);if(!F.was)sfx('boost');const f=c.dir(),h=c.S.half[0];const l=c.b.linvel(),j=()=>(Math.random()-.5)*.1;for(const s of c.S.lean?[0]:[-.3,.3])for(let k=0;k<4;k++){const b=h+k*.13;fx.puff(c.pos.x-f.x*b-f.z*s+j(),c.pos.y+.36+j(),c.pos.z-f.z*b+f.x*s+j(),l.x*.9-f.x*2,.3,l.z*.9-f.z*2,k<1?'#fff0c0':k<3?'#ffa03a':'#f0407a',.75,.26-k*.03,.05,.1,{glow:2.6,drag:.2})}}else F.boost=Math.min(1,F.boost+dt*.012);F.was=on;
   const tuned=c.own?1:0;c.power=(c.tune||1)*(1+.13*U.up.engine*tuned);c.grip=1+.07*U.up.tyre*tuned;
   const l=c.b.linvel(),v=Math.hypot(l.x,l.z);if(kmx)F.count('km',Math.min(.05,Math.hypot(c.pos.x-kmx[0],c.pos.z-kmx[1])/1000));kmx=[c.pos.x,c.pos.z];
   // near miss: something passed close by at speed and nothing touched
   if(v>8.5)for(const t of tr.cars){if(t.gone||Math.abs(t.x-c.pos.x)>7||Math.abs(t.z-c.pos.z)>7)continue;const f=c.dir(),dx=t.x-c.pos.x,dz=t.z-c.pos.z,al=dx*f.x+dz*f.z,la=Math.abs(-dx*f.z+dz*f.x)-c.S.half[2]-({truck:1.05,bus:1.12,car:.78,taxi:.76}[t.kind]||.55);if(Math.abs(al)<2.2&&la>0&&la<1.15&&T-(passed.get(t)||-9)>4){passed.set(t,T);trick(la<.5?'Hair’s breadth':'Near miss',la<.5?90:55,.09);F.count('miss');sfx('whoosh')}}
   // drift
   const f=c.dir(),side=Math.abs(l.x*-f.z+l.z*f.x);if(c.ground&&v>6&&side/v>.24&&c.slide>.15){drift+=dt;if(drift>.45){trick('Drift',v*side*dt*2.2,dt*.13);F.count('drift',dt)}}else drift=0;
   // the wrong side of the avenue
   if(v>11&&c.pos.z>11&&c.pos.z<39&&Math.abs(c.pos.z-25)>3&&c.pos.x>-880&&c.pos.x<290&&(l.x>0)===(c.pos.z>25)){wrong+=dt;if(wrong>1.2){wrong=.7;trick('Wrong side',40,.03)}}else wrong=0;
   // air
   if(c.air>.12&&!jump){jump={x:c.pos.x,z:c.pos.z,y:c.pos.y,top:c.pos.y,r:RAMPS.findIndex(r=>Math.hypot(r[0]-c.pos.x,r[2]+(r[7]||0)-c.pos.z)<9)}}
   if(jump){jump.top=Math.max(jump.top,c.pos.y);if(c.air>.55&&jump.r>=0&&!jump.slow&&S.slow!==0){jump.slow=1;slowT=.75}
    if(c.landed||!c.air&&c.ground){const t=c.landed;c.landed=0;const d=Math.hypot(c.pos.x-jump.x,c.pos.z-jump.z);if(t>.45){F.count('air',t);trick(t>1.5?'Flying':'Air',t*160,Math.min(.5,t*.22));if(jump.r>=0&&d>6){F.count('jump',d,1);const b=U.jump[jump.r]||0,k=`Ramp ${jump.r+1}`;if(d>b){U.jump[jump.r]=+d.toFixed(1);H.gain?.(`${d.toFixed(1)} m`,b?`Your best off ${k.toLowerCase()}`:`First jump off ${k.toLowerCase()}`);if(b<30&&d>=30){X.cash(150);F.xp(70,'A thirty-metre jump')}}else H.gain?.(`${d.toFixed(1)} m`,`Best here is ${b} m`);F.onJump?.(d,jump.r)}}jump=null}}
   if(c.hitNow>4.2)lost()}else{kmx=null;jump=null;F.was=false}
  slowT-=dt;F.slow=lerp(F.slow,slowT>0?.38:1,Math.min(1,dt*(slowT>0?14:5)));
  if(F.combo&&(F.combo.t-=dt)<0)bank();
  // golden kites turn in the wind until somebody takes them
  let n=0;const p=Y.pos;for(let i=0;i<at.length;i++){if(U.gold.includes(i))continue;const a=at[i],d=Math.hypot(a.x-p.x,a.z-p.z);if(d>160)continue;if(a.y===null)a.y=(P.ground(a.x,400,a.z,500)??0)-a.q+.4;const h=a.y+.25*Math.sin(T*1.7+i);if(d<(Y.car?3:1.5)&&Math.abs(h-p.y-.8)<2.6){U.gold.push(i);sfx('goal');fx.spark(a.x,h,a.z,0,0,22);F.count('gold');X.cash(50);F.xp(45);H.banner?.({k:'gold',big:`${U.gold.length} of ${at.length}`,small:'Golden kite',note:U.gold.length%10===0?'Ten more found: ₹1,000':''});if(U.gold.length%10===0)X.cash(1000);X.save();continue}
   E.set(0,T*1.4+i,.18*Math.sin(T*1.3+i));gold.setMatrixAt(n++,M.compose(V.set(a.x,h,a.z),Q.setFromEuler(E),one))}gold.count=n;gold.visible=n>0;gold.instanceMatrix.needsUpdate=true};
 F.drop=lost;F.hold=t=>slowT=Math.max(slowT,t);F.hide=()=>gold.visible=false;
 /** The nearest thing worth doing, for the diary. */
 F.lines=()=>U.goals||[];return F}
