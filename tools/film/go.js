// Loads the game, the recorder and the scenes in one go. window.bg says how far it has got.
import {begin} from '/tools/play-check.js';window.bg='loading';
export const ready=(async()=>{await begin('arjun');const M=window.M=await import('./rec.js');window.J=window.__jaipur;window.bg='setting up '+await M.setup(window.SECS||60);const Z=window.Z=await import('./scenes.js');window.R=M.R;
 window.peek=async(l,every=.8)=>{const o=[];for(const n of l){try{const q=Z.S[n];window.bg='peek '+n+' '+o.join();q.prep();o.push(n+': '+await M.peek(n,q.s,q.o(),every))}catch(e){o.push(n+' ERR '+e.stack.slice(0,300))}}window.bg='done '+o.join(' | ')+' errs '+R.errs.concat(window.errs||[]).join('|')};
 window.shoot=async(l,id)=>{const o=[];for(const n of l){try{const q=Z.S[n];window.bg='shoot '+n+' '+o.join();q.prep();o.push(n+': '+await M.clip(n,q.s,q.o()))}catch(e){o.push(n+' ERR '+e.stack.slice(0,300))}}window.bg='sound '+o;const s=await M.finish(id);window.bg='done '+o.join(' | ')+' sound '+s+' errs '+R.errs.concat(window.errs||[]).join('|')};
 window.bg='ready'})().catch(e=>window.bg='ERR '+e.stack);
