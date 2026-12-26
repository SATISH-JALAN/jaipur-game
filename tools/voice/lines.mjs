// Lists every spoken line with the voices that need it. node tools/voice/lines.mjs > lines.json
import * as L from '../../src/game/lines.js';import {cast,LETTER,ENDING} from '../../src/story.js';import {readFileSync} from 'node:fs';
const src=f=>readFileSync(new URL('../../src/game/'+f,import.meta.url),'utf8'),M=['m1','m2','m3','m4'],W=['w1','w2','w3','w4'],A=[...M,...W],K=['k1','k2'],out=new Map(),add=(t,v)=>{for(const x of[t].flat(9))for(const y of v)out.set(y+'\t'+x,[y,x])};
const fests=[...src('days.js').matchAll(/\{id:'(\w+)',m:\d+,d:\d+,name:'([^']+)',say:'([^']+)'/g)].map(m=>[m[2],m[3]]),places=[...src('town.js').match(/PLACES=\[(.*?)\];/s)[1].matchAll(/\['([^']+)'/g)].map(m=>m[1]);if(fests.length<9||places.length<10)throw Error('lists moved');
add([...Object.values(L.SMALL),L.ANY,L.WET,L.NIGHT,...Object.values(L.FEST),L.NEWS,L.RUDE,L.SORRY,L.HIT,L.DODGE,L.HELLO,L.WELCOME,L.AGAIN,L.GRUDGE,L.WANTED,L.FRIEND,L.RAINHI,L.FRIENDNAME('Arjun'),L.FRIENDNAME('Diya'),L.THANKS,L.HOLIYOU,L.HOLIHIT,L.HITBACK,L.STOCK,L.SHOPHI,L.SHOPBACK,L.SHUT,L.POOR,L.ATE,L.WORE,L.SOLD,L.YIELD,L.FIRM,L.HAIL,L.BUMP,L.PAID,L.CALLS,L.CHAT,L.OUCH,L.HORN,L.THIEF,L.CRASH],A);
add(places.map(p=>L.RIDE(p)),A);for(const[n,s]of fests)add([L.SOON(n,1),L.SOON(n,3),L.SOON(n,8),s],A);
const women=['flower seller','lac worker','puppet-show singer','potter','school teacher','bank clerk','grandmother of six','tailor','nurse','college student','block-print designer','receptionist','reporter','gem sorter'];for(const[j,t]of Object.entries(L.JOBTALK))add(t,women.includes(j)?W:M);
add([L.COP,L.COPHI,L.COPSTOP,L.CHASE,L.DESK,L.DESKCALM],M);add(L.NURSE,['w2']);add([L.KID,L.KIDHI,L.HIT,L.DODGE,L.OUCH,L.HOLIYOU,L.HOLIHIT,L.THANKS,L.HORN,Object.values(L.FEST)],K);
for(const c of cast({x:0,y:0,z:0})){for(const s of c.said){add(s[1],[c.id]);add(`${s[1]} ${c.after}`,[])}add(c.after,[c.id])}add(LETTER,['yusuf']);add(ENDING,['kishan']);
process.stdout.write(JSON.stringify([...out.values()]));
