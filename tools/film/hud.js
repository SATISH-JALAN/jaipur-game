// Photographs the game's own heads-up display on the film clock: the live page elements are drawn through an SVG, with every CSS animation set to the exact moment.
const VW=1422,VH=800,W=1920,H=1080;let css='',last='',seen=new Map(),serial=new XMLSerializer();
const b64=async u=>{const b=await(await fetch(u)).blob();return new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})};
export async function hudReady(){const g=document.querySelector('link[href*="googleapis.com/css2"]').href,t=await(await fetch(g)).text();let fonts='';
 for(const m of t.matchAll(/\/\*\s*([\w-]+)\s*\*\/\s*(@font-face\s*{[^}]*})/g)){if(!['latin','latin-ext','devanagari'].includes(m[1]))continue;const u=m[2].match(/url\(([^)]+)\)/)[1];fonts+=m[2].replace(u,await b64(u))}
 css=(fonts+(await(await fetch('/style.css')).text()).replace(/@import[^;]*;/g,'')).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
/** Every running animation is held and moved by hand. */
const clock=t=>{for(const a of document.getAnimations()){let s=seen.get(a);if(s===undefined){seen.set(a,s=t);a.pause()}const e=a.effect?.getComputedTiming?.().endTime??1e9,q=(t-s)*1000;try{if(q>=e&&Number.isFinite(e))a.finish();else a.currentTime=q}catch{}}};
const canv=(c,x)=>{const r=c.getBoundingClientRect();return r.width>0};
/** Draws the display into a 1920x1080 canvas. Returns false when nothing has changed. */
export async function hud(cx,t){clock(t);const g=document.querySelector('#game'),live=[g,...g.querySelectorAll('*')],k=g.cloneNode(true),copy=[k,...k.querySelectorAll('*')];const C=[];
 live.forEach((e,i)=>{const o=copy[i];if(e.tagName==='CANVAS'){const s=document.createElement('i');s.style.cssText='display:block;width:100%;height:100%';if(!e.closest('[hidden]')&&e.clientWidth)C.push(e);o.replaceWith(s);return}
  if(e.namespaceURI.includes('svg'))return;const an=e.getAnimations?.();o.style&&(o.style.animation='none',o.style.transition='none');if(an?.length){const c=getComputedStyle(e);o.style.opacity=c.opacity;const m=c.transform;if(m!=='none'){const base=/g-(job|gains|prompt|result|box)/.test(e.className);o.style.transform=m}}else if(e.classList.contains('g-fade'))o.style.opacity=getComputedStyle(e).opacity});
 // the pointer to a pseudo element's animation is not needed: none of them move
 k.querySelectorAll('.g-touch,[hidden]').forEach(e=>e.remove());const x=serial.serializeToString(k),key=x+C.map(c=>c.width).join();const same=key===last&&!C.length;last=key;if(same)return false;
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${VW} ${VH}"><foreignObject width="${VW}" height="${VH}"><body xmlns="http://www.w3.org/1999/xhtml" style="margin:0;background:none;width:${VW}px;height:${VH}px;position:relative;overflow:hidden"><style>${css}
html,body{background:none!important}.g-mini,.g-dial{width:192px!important}#game{position:absolute!important;inset:0!important;width:${VW}px;height:${VH}px}</style>${x}</body></foreignObject></svg>`;
 const im=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);await im.decode();cx.clearRect(0,0,W,H);const s=W/VW;for(const c of C){if(c.closest('.g-mini'))cx.drawImage(c,28.8*s,(VH-28.8-192)*s,192*s,192*s);else if(c.closest('.g-dial'))cx.drawImage(c,(VW-24-192)*s,(VH-24-192)*s,192*s,192*s)}cx.drawImage(im,0,0,W,H);return true}
