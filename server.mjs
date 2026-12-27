import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url)), port=+process.env.PORT||5180;
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.webp':'image/webp','.json':'application/json','.ogg':'audio/ogg','.mp3':'audio/mpeg'};
http.createServer((q,r)=>{let p;try{p=path.join(root,decodeURIComponent(new URL(q.url,'http://x').pathname))}catch{r.writeHead(400).end();return}
 if(p!==root+path.sep&&!p.startsWith(root+path.sep)){r.writeHead(403).end();return}
 if(p.endsWith(path.sep))p+='index.html';
 fs.readFile(p,(e,b)=>{if(e){r.writeHead(404).end('Not found');return} r.writeHead(200,{'Content-Type':mime[path.extname(p)]||'application/octet-stream','Cache-Control':'no-cache'}).end(b)})
}).listen(port,'127.0.0.1',()=>console.log(`Jaipur is open at http://localhost:${port}`));
