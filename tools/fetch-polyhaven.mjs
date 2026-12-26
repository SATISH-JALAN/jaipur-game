// Downloads a curated set of CC0 assets from Poly Haven and verifies each MD5.
import fs from 'node:fs/promises'; import path from 'node:path'; import {createHash} from 'node:crypto';
const out=process.argv[2], UA={'User-Agent':'asset-search/1.0'}, MAX_MODEL=30e6;
const want={
 textures:['painted_plaster_wall','yellow_plaster','yellow_plaster_02','worn_plaster_wall','red_plaster_weathered','white_plaster_02','red_sandstone_wall','red_sandstone_pavement','red_sandstone_tiles','large_sandstone_blocks_01','marble_01','worn_asphalt','rectangular_paving','rock_face_03','dry_ground_rocks','floral_jacquard'],
 hdris:['kloofendal_misty_morning_puresky','qwantani_dawn_puresky','qwantani_mid_morning_puresky','qwantani_sunset_puresky','qwantani_night_puresky'],
 models:['brass_diya_lantern','brass_pot_01','brass_pot_02','brass_vase_01','tea_set_01','wicker_basket_01','wicker_basket_02','wooden_crate_01','painted_wooden_bench','plastic_monobloc_chair_01','carved_wooden_elephant','folding_wooden_stool','planter_pot_clay','spinning_wheel_01','wooden_ladder','modular_electricity_poles','street_lamp_01','tree_small_02','island_tree_01','namaqualand_boulder_02']};
const safe=(base,rel)=>{const p=path.resolve(base,rel); if(!p.startsWith(path.resolve(base)+path.sep)) throw Error('unsafe path '+rel); return p};
const jobs=[],notes=[];
await Promise.all(Object.entries(want).flatMap(([type,ids])=>ids.map(async id=>{
 try{const r=await fetch('https://api.polyhaven.com/files/'+id,{headers:UA}); if(!r.ok) throw Error('HTTP '+r.status); const f=await r.json(); const dir=path.join(out,type,id);
  if(type==='textures'){for(const [k,n] of [['Diffuse','diff'],['nor_gl','normal'],['Rough','rough']]){const e=f[k]?.['1k']?.jpg; e?jobs.push([e,safe(dir,n+'.jpg')]):notes.push(id+' lacks '+k)}}
  else if(type==='hdris') jobs.push([f.hdri['1k'].hdr,safe(dir,id+'.hdr')]);
  else {const g=f.gltf['1k'].gltf, inc=Object.entries(g.include||{}); const size=g.size+inc.reduce((s,[,e])=>s+e.size,0);
   if(size>MAX_MODEL) return notes.push(`SKIPPED ${id}: ${(size/1e6).toFixed(0)} MB`);
   jobs.push([g,safe(dir,id+'.gltf')]); for(const [rel,e] of inc) jobs.push([e,safe(dir,rel)])}
 }catch(e){notes.push('FAILED '+id+': '+e.message)}})));
let bytes=0,ok=0; const q=[...jobs];
await Promise.all(Array.from({length:6},async()=>{for(let j;j=q.shift();){const [e,p]=j; try{
 const r=await fetch(e.url,{headers:UA,signal:AbortSignal.timeout(60000)}); if(!r.ok) throw Error('HTTP '+r.status); const b=Buffer.from(await r.arrayBuffer());
 if(e.md5&&createHash('md5').update(b).digest('hex')!==e.md5) throw Error('checksum mismatch'); await fs.mkdir(path.dirname(p),{recursive:true}); await fs.writeFile(p,b); bytes+=b.length; ok++;
 }catch(x){notes.push('FAILED '+p+': '+x.message)}}}));
console.log(`${ok}/${jobs.length} files verified, ${(bytes/1e6).toFixed(1)} MB`); console.log(notes.join('\n'));
