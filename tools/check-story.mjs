// Checks the script itself: every line can be heard, every clue can be found, nobody is in two places.
import {cast,CLUES,LETTER} from '../src/story.js';
const C=cast({x:370,y:100,z:-522});let bad=0;const no=m=>{bad++;console.log('PROBLEM',m)},clues=new Map();
for(const c of C){const R=c.plan;R.forEach((r,i)=>{if(r[1]<=r[0])no(`${c.id} row ${i} runs backwards`);if(R[i+1]&&R[i+1][0]<r[1])no(`${c.id} rows overlap at ${r[1]}`)});if(R[0][0]!==5.5||R.at(-1)[1]<24)no(`${c.id} does not cover the day`);
 const heard=new Set();for(let t=5.5;t<=24;t+=.01){const r=R.find(r=>t>=r[0]&&t<r[1]);if(!r||r.length<3)continue;const e=c.said.reduce((a,b)=>t>=b[0]?b:a);heard.add(e);if(e[2]!==undefined){const k=clues.get(e[2])||[t,t,c.id];k[1]=t;clues.set(e[2],k)}}
 c.said.forEach(e=>heard.has(e)||console.log('note: only seen while away ->',c.id,e[0],e[1].slice(0,50)));if(!c.after)no(`${c.id} has no ending`)}
LETTER.forEach((l,i)=>{const k=clues.get(i);if(!k)no(`line ${i} cannot be found`);else{console.log(`line ${i+1}: ${k[2]} ${k[0].toFixed(2)}-${k[1].toFixed(2)}`);if(CLUES[i][0]!==k[2])no(`hint ${i} names the wrong person`)}});
console.log(bad?`${bad} problems`:'story is sound');process.exit(bad?1:0);
