// Writes assets/voice/index.json, the list of what has been recorded, and reports lines that are missing.
import {readdirSync,writeFileSync,readFileSync,statSync} from 'node:fs';import {keyOf} from '../../src/voice.js';
const D=new URL('../../assets/voice/',import.meta.url),I={};let n=0,b=0;for(const v of readdirSync(D,{withFileTypes:true}))if(v.isDirectory()){I[v.name]=readdirSync(new URL(v.name+'/',D)).filter(f=>/^\w+\.mp3$/.test(f)).map(f=>{n++;b+=statSync(new URL(v.name+'/'+f,D)).size;return f.slice(0,-4)})}
writeFileSync(new URL('index.json',D),JSON.stringify(I));console.log(n,'recordings,',(b/1e6).toFixed(1),'MB');if(process.argv[2]){const m=JSON.parse(readFileSync(process.argv[2],'utf8')).filter(([v,t])=>!I[v]?.includes(keyOf(t)));console.log(m.length,'missing',m.slice(0,3))}
