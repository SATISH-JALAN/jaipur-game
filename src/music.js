// Background music. Chooses a piece for the hour and the moment, and moves between pieces without a jolt.
const DIR='assets/music/',files={},file=n=>files[n]??=fetch(DIR+n+'.mp3').then(r=>r.blob()).then(b=>URL.createObjectURL(new Blob([b],{type:'audio/mpeg'}))).catch(()=>{delete files[n]});
export function makeMusic(sound){let cur=null,want='',quiet=0,level=1,T=0,hold=0;const fade=(p,v,s)=>{const c=sound.ctx;p.g.gain.cancelScheduledValues(c.currentTime);p.g.gain.setTargetAtTime(v,c.currentTime,s)};
 const play=(n,at=0)=>{const c=sound.ctx,a=new Audio(),g=c.createGain();a.preload='auto';g.gain.value=at?0:.0001;const s=c.createMediaElementSource(a);s.connect(g).connect(sound.music);const p={n,a,g,s,t:0};file(n).then(u=>{if(u&&!p.gone){a.src=u;p.ready=true;a.play().catch(()=>{})}});fade(p,1,at?1.2:.35);return p},drop=(p,s)=>{p.gone=true;fade(p,0,s);setTimeout(()=>{p.a.pause();p.a.removeAttribute('src');p.a.load();p.s.disconnect();p.g.disconnect()},s*6000)};
 const M={get now(){return cur?.n||''},get playing(){return !!cur&&!cur.a.paused},
  /** s: {time, fest, chase 0..1, driving, night}. The chase cuts in at once; everything else waits for the current piece to breathe. */
  pick(s){if(s.chase)return'chase';if(s.fest)return'folk';if(s.driving)return'road';const t=s.time;return t<4.5||t>=21?'night':t<8.5?'dawn':t<16.5?'day':'evening'},
  update(dt,s){const c=sound.ctx;if(!sound.on||!c||c.state!=='running'){if(cur&&!cur.a.paused)cur.a.pause();return}if(cur?.ready&&cur.a.paused&&!cur.a.ended)cur.a.play().catch(()=>{});T+=dt;const w=M.pick(s);if(w!==want){want=w;hold=w==='chase'||want==='chase'?0:w==='road'||cur?.n==='road'?3.5:1.5;if(cur?.n==='chase')hold=2}
   if(hold>0)hold-=dt;if(cur&&cur.n!==want&&hold<=0){const hard=want==='chase';drop(cur,hard?.12:1.4);cur=null;quiet=hard?0:want==='road'?.6:2.2}
   if(cur){const d=cur.a.duration;if(d&&cur.a.currentTime>d-3.2){const n=cur.n;drop(cur,1.2);cur=null;quiet=n==='chase'||n==='folk'||n==='road'?0:7+Math.random()*9}}
   if(!cur&&(quiet-=dt)<=0)cur=play(want)},
  stop(){if(cur){drop(cur,.3);cur=null}want=''}};
 return M}
