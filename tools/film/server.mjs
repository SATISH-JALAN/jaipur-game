// Receives frames and sound from the recorder page and hands them to the editor page. node tools/film/server.mjs WORK_DIR
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';
const root=path.resolve(process.argv[2]),ok=/^[\w-]+(\/[\w-]+)*(\.\w+)?$/;let enc=null;
http.createServer((q,r)=>{const u=new URL(q.url,'http://x'),p=u.pathname.slice(1);r.setHeader('Access-Control-Allow-Origin',/^http:\/\/(localhost|127\.0\.0\.1):5180$/.test(q.headers.origin||'')?q.headers.origin:'null');
 if(q.method==='OPTIONS'){r.setHeader('Access-Control-Allow-Headers','*');return r.end()}if(!ok.test(p)){r.writeHead(400).end();return}const f=path.join(root,p);
 if(q.method==='POST'){const b=[];q.on('data',d=>b.push(d));q.on('end',()=>{const B=Buffer.concat(b);
   if(p==='out/start'){const n=JSON.parse(B).name;if(!/^[\w-]+$/.test(n))return r.writeHead(400).end();fs.mkdirSync(path.join(root,'out'),{recursive:true});enc=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','60','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','4','-x264-params','rc-lookahead=8:bframes=1','-crf','13','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',path.join(root,'out',n+'.mp4')],{stdio:['pipe','inherit','inherit']});return r.end('ok')}
   if(p==='out/frame'){return enc.stdin.write(B)?r.end('ok'):enc.stdin.once('drain',()=>r.end('ok'))}
   if(p==='out/end'){enc.on('close',c=>r.end('closed '+c));enc.stdin.end();return}
   fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFile(f,B,e=>r.writeHead(e?500:200).end(e?'no':'ok'))});return}
 fs.readFile(f,(e,b)=>{if(e)return r.writeHead(404).end();r.writeHead(200,{'Content-Type':{'.jpg':'image/jpeg','.png':'image/png','.json':'application/json'}[path.extname(f)]||'application/octet-stream','Cache-Control':'max-age=600'}).end(b)})
}).listen(5190,'127.0.0.1',()=>console.log('film server on 5190, writing to '+root));
