// Gathers everything the game needs into dist/, ready for any static host. node tools/build.mjs
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const root=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'), out=path.join(root,'dist');
const copy=(from,to=from)=>fs.cpSync(path.join(root,from),path.join(out,to),{recursive:true});
fs.rmSync(out,{recursive:true,force:true});
for(const f of ['style.css','src','assets']) copy(f);
// hosts do not publish node_modules, so the libraries move to lib/
copy('node_modules/three/build','lib/three/build');
copy('node_modules/three/examples/jsm','lib/three/examples/jsm');
copy('node_modules/@dimforge/rapier3d-compat/dist','lib/@dimforge/rapier3d-compat/dist');
// Vercel Web Analytics: Vercel serves this script itself, so it goes only into the published page
const count=`<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)}</script>\n<script defer src="/_vercel/insights/script.js"></script>\n`;
const page=fs.readFileSync(path.join(root,'index.html'),'utf8').replaceAll('./node_modules/','./lib/').replace('</head>',()=>count+'</head>');
if(page.includes('node_modules')) throw Error('index.html still points at node_modules');
if(!page.includes(count)) throw Error('index.html has no </head> for the analytics script');
fs.writeFileSync(path.join(out,'index.html'),page);
console.log('dist/ is ready');
