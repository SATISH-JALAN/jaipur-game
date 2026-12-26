// Plays the recorded voices from where the speaker stands. Recordings live in assets/voice/<voice>/<key of the line>.mp3
export const keyOf=t=>{let h=2166136261;for(let i=0;i<t.length;i++)h=Math.imul(h^t.charCodeAt(i),16777619)>>>0;return h.toString(36)};
const frac=x=>{x=Math.abs(Math.sin(x)*43758.5453);return x-Math.floor(x)};
/** Everybody keeps one voice for life, and a slightly different pitch from the next person who shares it. */
export const voiceOf=p=>{const s=p.gait?p.gait[0]*3.1+(p.s||1)*17:1;return p.voice??=p.kid?{v:frac(s)<.5?'k1':'k2',r:.96+.1*frac(s*2)}:{v:(!p.cop&&['woman','saree','kameez'].includes(p.t)?'w':'m')+(1+Math.floor(frac(s)*4)),r:.94+.11*frac(s*2+1)}};
export function makeVoice(sound){let have=null,load=null;const buf=new Map(),on=new Set(),now=new Map();
 const ready=()=>load??=fetch('assets/voice/index.json').then(r=>r.ok?r.json():{}).catch(()=>({})).then(j=>have=Object.fromEntries(Object.entries(j).map(([k,l])=>[k,new Set(l)])));
 /** A line may be made of several recorded sentences; find the longest ones that exist. */
 const cut=(v,t)=>{const s=have?.[v];if(!s)return[];const out=[];let rest=t.trim();while(rest){let k=rest;while(k&&!s.has(keyOf(k))){const c=k.slice(0,-1),i=Math.max(c.lastIndexOf('. '),c.lastIndexOf('! '),c.lastIndexOf('? '));k=i<0?'':c.slice(0,i+1)}if(!k)return out;out.push(keyOf(k));rest=rest.slice(k.length).trim()}return out};
 const get=(v,k)=>{const u=v+'/'+k;if(!buf.has(u)){buf.set(u,fetch(`assets/voice/${u}.mp3`).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>sound.ctx.decodeAudioData(b)).catch(()=>{buf.delete(u);return null}));if(buf.size>140)buf.delete(buf.keys().next().value)}return buf.get(u)};
 const Z={on,ready,has:(v,t)=>cut(v,t).length>0,whole(v,t){const c=cut(v,t);return c.length>0&&t.trim().length>0&&c.length<=12&&c.length>0},
  stop(who){const s=now.get(who);if(s){s.dead=true;s.src?.stop?.();now.delete(who);on.delete(s)}},
  /** who: anyone with x,y,z (or pos). o.near: a talk box is open, play it close and clear. o.loud: shouting. Resolves when finished. */
  async say(who,text,o={}){const c=sound.ctx;if(!sound.on||!c||!text)return 0;await ready();const{v,r}=o.v?{v:o.v,r:1}:voiceOf(who),parts=cut(v,text);if(!parts.length)return 0;Z.stop(who);if(on.size>=6&&!o.near){const far=[...on].filter(s=>!s.near)[0];if(!far)return 0;Z.stop(far.who)}
   const g=c.createGain(),p=o.near?null:c.createPanner(),s={who,near:!!o.near,p,g,t0:c.currentTime,an:null};on.add(s);now.set(who,s);g.gain.value=(o.loud?1.5:1)*(o.gain||1);if(p){p.panningModel='equalpower';p.distanceModel='inverse';p.refDistance=o.loud?4.5:2.4;p.rolloffFactor=1.5;g.connect(p).connect(sound.voices);Z.place(s)}else g.connect(sound.voices);
   s.an=c.createAnalyser();s.an.fftSize=256;g.connect(s.an);if(o.near)sound.duck?.(1);
   try{for(const k of parts){const b=await get(v,k);if(!b||s.dead)break;await new Promise(end=>{const q=s.src=c.createBufferSource();q.buffer=b;q.playbackRate.value=r;q.connect(g);q.onended=end;q.start(0);s.len=b.duration/r;s.started=c.currentTime})}}finally{if(now.get(who)===s)now.delete(who);on.delete(s);g.disconnect();p?.disconnect();if(o.near&&![...on].some(x=>x.near))sound.duck?.(0)}return 1},
  place(s){const w=s.who.pos||s.who,p=s.p;if(!p)return;p.positionX.value=w.x;p.positionY.value=(w.y||0)+1.5;p.positionZ.value=w.z},
  /** Ears follow the camera. Also reads how open each speaker's mouth should be (0 to 1). */
  update(cam){const c=sound.ctx;if(!c||!on.size)return;const l=c.listener,e=cam.matrixWorld.elements;if(l.positionX){l.positionX.value=e[12];l.positionY.value=e[13];l.positionZ.value=e[14];l.forwardX.value=-e[8];l.forwardY.value=-e[9];l.forwardZ.value=-e[10];l.upX.value=e[4];l.upY.value=e[5];l.upZ.value=e[6]}else{l.setPosition(e[12],e[13],e[14]);l.setOrientation(-e[8],-e[9],-e[10],e[4],e[5],e[6])}
   for(const s of on){Z.place(s);if(s.an){const d=s.d??=new Uint8Array(256);s.an.getByteTimeDomainData(d);let m=0;for(let i=0;i<256;i+=4)m=Math.max(m,Math.abs(d[i]-128));s.who.mouth=Math.min(1,m/52)}}},
  /** Seconds a line takes, for the bubble. A guess until it has been loaded. */
  length:t=>1.2+t.length*.064};
 return Z}
