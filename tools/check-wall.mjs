// Is the Well of Death fair? Four simple riders try it. node tools/check-wall.mjs
import {readFileSync} from 'node:fs';
const s=readFileSync(new URL('../src/game/events.js',import.meta.url),'utf8'),a=s.indexOf('const wall_='),b=s.indexOf('export function makeEvents');
const wall=new Function(`const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));${s.slice(a,b)};return wall_`)();
for(const[n,f]of[['careful',s=>s.v<11?0:s.h<5.9?.6:s.h>6.7?-.6:.35],['taps keys',s=>s.v<10?0:s.h<6?1:-1],['holds A',()=>1],['only W',()=>0]]){let s={v:5,h:.05,psi:0},out='',red=0,over=0,pts=0;for(let t=0;t<55;t+=1/30){s=wall(s,1,f(s),1/30);const z=s.h>5.6&&s.h<7.1;if(z)red+=1/30;if(s.h>3)pts+=(8+s.h*3)*(z?3:1)/30;if(Math.round(t*30)%60===0&&t<24)out+=s.h.toFixed(1)+' ';if(s.h>8.45){over=t;break}}console.log(n.padEnd(10),'red',red.toFixed(0).padStart(3),'s  points',String(pts|0).padStart(5),over?` over the rail at ${over.toFixed(1)} s`:'',' height',out)}
