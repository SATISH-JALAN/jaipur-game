// Cuts the recorded scenes to the music and adds the effects. One beat is 36 frames; a bar is 144.
const W=1920,H=1080,BAR=144,BEAT=36,U='http://127.0.0.1:5190/',PINK='#e8287a',INK='#2b1410',CREAM='#fff3dc',BRASS='#f2b32c';
// clip, first bar, bars, how it comes in, words over it
export const CUT=[
 ['walk',0,4,'open'],['talk',4,3,'kite',['Everyone talks',.35,2.6]],['shop',7,2,'whipL',['Buy it. Wear it.',.2,3.2]],['chai',9,5,'zoom'],['swap',14,3,'whipR',['Two lives, one city',.1,1.9]],['bike',17,3,'flash'],
 ['race',20,5,'whipL',['Race Monty',3.75,2.1]],['jump',25,3,'zoom'],['pots',28,2,'whipR',['Break things',.2,2.6]],['chase',30,4,'glitch'],['bust',34,2,'whipL'],['well',36,3,'spin',['Ride the wall',.3,3]],
 ['kite',39,3,'kite',['Cut his string',.2,2.4]],['holi',42,2,'paint'],['teej',44,2,'whipR',['तीज',.15,3.6]],['ravan',46,2,'whipL',['दशहरा',.15,3.6]],['diwali',48,2,'flash'],['rani',50,2,'zoom'],['passed',52,2,'kite'],['end',54,3,'flash']].map(([clip,b,n,tr,txt])=>({clip,f0:b*BAR,n:n*BAR,tr,txt}));
export const TOTAL=57*BAR;const DROP=[[9,14],[21,27],[27,34],[36,39],[42,52]];
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,out=t=>1-(1-clamp(t))**4,inn=t=>clamp(t)**3,back=t=>{t=clamp(t);return 1+2.6*(t-1)**3+1.6*(t-1)**2},hash=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
const cv=document.querySelector('#c'),gl=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});
const FS=`#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D A,B,P,O;uniform vec2 off,dir;uniform vec3 hot,duoA,duoB;uniform float zoom,rot,rad,split,glitch,seed,flash,sat,con,vig,hudA,duo,wipe,wk,grain,bars,spin,lens;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
vec2 T(vec2 u){u-=.5;u.x*=1.7778;float r2=dot(u,u);u*=1.+lens*r2;float c=cos(rot),s=sin(rot);u=mat2(c,s,-s,c)*u;u/=zoom;u.x/=1.7778;return u+.5+off;}
vec3 G(sampler2D t,vec2 u){if(glitch>.001){float b=floor(u.y*26.);float g=step(1.-glitch*.55,h(vec2(b,floor(seed*7.))));u.x+=g*(h(vec2(b,3.))-.5)*.16*glitch;}
 vec2 q=(u-.5)*split;return vec3(texture(t,u+q).r,texture(t,u).g,texture(t,u-q).b);}
vec3 S(sampler2D t,vec2 uv){vec2 u=T(uv);float m=abs(dir.x)+abs(dir.y)+rad+abs(spin);if(m<.002)return G(t,u);vec3 c=vec3(0.);float j=h(gl_FragCoord.xy*.01);const float N=26.;
 for(float i=0.;i<N;i++){float k=(i+j)/N-.5;vec2 w=u+dir*k;vec2 d=w-.5;w-=d*rad*(k+.5);if(spin!=0.){d=w-.5;d.x*=1.7778;float a=spin*k,cs=cos(a),sn=sin(a);d=mat2(cs,sn,-sn,cs)*d;d.x/=1.7778;w=d+.5;}c+=G(t,w);}return c/N;}
vec3 grade(vec3 c){c=max(vec3(0.),(c-.022)*1.045);c=mix(c,c*c*(3.-2.*c),con);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sat);c+=mix(vec3(-.006,.004,.018),vec3(.014,.004,-.016),smoothstep(.1,.8,l));return c;}
void main(){vec3 c=grade(S(A,v));float l=dot(c,vec3(.299,.587,.114));
 if(duo>.001){vec2 g=mat2(.866,.5,-.5,.866)*gl_FragCoord.xy/9.;float d=length(fract(g)-.5);float k=smoothstep(.05,-.05,d-.62*sqrt(1.-clamp(l*1.25,0.,1.)));c=mix(c,mix(duoB,duoA,k),duo);}
 float hs=split*.7;vec2 hu=vec2(v.x,v.y);vec4 hr=texture(B,hu+vec2(hs*.6,0.)),hg=texture(B,hu),hb=texture(B,hu-vec2(hs*.6,0.));float ha=hudA;vec3 hc=vec3(hr.r,hg.g,hb.b),ham=vec3(hr.a,hg.a,hb.a)*ha;c=c*(1.-ham)+hc*ha;
 if(wipe>.5){vec2 u=(v-.5)*vec2(1.7778,1.);float d;
  if(wipe<1.5){u.y-=.02;d=abs(u.x)*1.05+abs(u.y)*.86;}else{float a=atan(u.y,u.x);d=length(u)*(1.+.16*sin(a*7.+1.3)+.1*sin(a*13.+4.)+.07*sin(a*29.));}
  float r=wk*1.5;vec3 p=grade(texture(P,v).rgb);float e=.012+.05*wk;if(d>r+e*2.)c=p;else if(d>r+e)c=vec3(.91,.157,.478);else if(d>r)c=vec3(.95,.7,.17);}
 vec2 q=v-.5;c*=1.-vig*smoothstep(.25,.95,dot(q,q)*2.2);c=mix(c,hot,flash);c+=(h(v*vec2(91.7,57.3))-.5)*grain;
 vec4 t=texture(O,v);c=c*(1.-t.a)+t.rgb;if(v.y<bars||v.y>1.-bars)c=vec3(0.);o=vec4(c,1.);}`;
const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x},pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,`#version 300 es
out vec2 v;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);v=p;gl_Position=vec4(p*2.-1.,0.,1.);}`));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);gl.useProgram(pr);
const tex=['A','B','P','O'].map((n,i)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);const w=n==='A'?gl.MIRRORED_REPEAT:gl.CLAMP_TO_EDGE;for(const[a,b]of[[gl.TEXTURE_WRAP_S,w],[gl.TEXTURE_WRAP_T,w],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,a,b);gl.uniform1i(gl.getUniformLocation(pr,n),i);return t}),L={};const u=(n,...a)=>gl['uniform'+a.length+'f'](L[n]??=gl.getUniformLocation(pr,n),...a);
const putTex=(i,im,pre)=>{gl.activeTexture(gl.TEXTURE0+i);const bit=im instanceof ImageBitmap;gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,!bit);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!bit&&!!pre);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im)};
// ---- loading
const meta={},bm=new Map(),VER=Date.now();const get=async p=>{if(bm.has(p))return bm.get(p);const j=(async()=>{const r=await fetch(U+p+'?v='+VER);if(!r.ok)throw Error('missing '+p);const b=await r.blob();return createImageBitmap(b,{imageOrientation:'flipY',premultiplyAlpha:p.endsWith('webp')?'premultiply':'none',colorSpaceConversion:'none'})})();bm.set(p,j);if(bm.size>24){const k=bm.keys().next().value,q=bm.get(k);bm.delete(k);q.then(b=>b.close(),()=>0)};return j},pad=n=>String(n).padStart(5,'0');
const info=async c=>meta[c]??=await(await fetch(U+`raw/${c}/hud.json?v=${VER}`)).json();
// ---- words
const ov=document.createElement('canvas');ov.width=W;ov.height=H;const x=ov.getContext('2d');let clean=false;
const word=(t,px,X,Y,k,o={})=>{x.font=`400 ${px}px "Rozha One","Nirmala UI",serif`;const G=[...new Intl.Segmenter('hi',{granularity:'grapheme'}).segment(t)].map(s=>s.segment);let w=0;const A=G.map((g,i)=>{const a=x.measureText(t.slice(0,G.slice(0,i).join('').length)).width;return a});w=x.measureText(t).width;const X0=o.center?X-w/2:X;G.forEach((g,i)=>{const p=back((k*1.6-i*.045)/.55),q=o.leave?inn((o.leave-i*.03)/.5):0;if(p<=0||q>=1)return;x.save();x.translate(X0+A[i],Y+(1-p)*px*.9-q*px*1.1);x.globalAlpha=clamp(p*2)*(1-q);x.transform(1,0,-.12*(1-p),1,0,0);const d=px*.055;x.fillStyle=o.side||PINK;for(let e=1;e<=5;e++)x.fillText(g,d*e/5,d*e/5);x.fillStyle=o.face||CREAM;x.fillText(g,0,0);x.restore()});return w};
/** A strip of block print, like the edge of a cloth. */
const border=(y,h,k,dir=1)=>{x.save();x.beginPath();x.rect(dir>0?0:W*(1-k),y,W*k,h);x.clip();x.fillStyle=PINK;x.fillRect(0,y,W,h);for(let i=-1;i<W/h+1;i++){const a=i*h+h/2,c=y+h/2;x.fillStyle=BRASS;x.beginPath();x.moveTo(a,y+h*.1);x.lineTo(a+h*.4,c);x.lineTo(a,y+h*.9);x.lineTo(a-h*.4,c);x.fill();x.fillStyle=INK;x.beginPath();x.arc(a,c,h*.12,0,7);x.fill()}x.restore()};
const title=(t,txt)=>{if(!txt)return;const[s,a,d]=txt;if(t<a||t>a+d+.6)return;const k=(t-a)*1.05,lv=Math.max(0,(t-a-d)*1.4),hi=/[\u0900-\u097f]/.test(s);const px=hi?190:128;x.save();x.shadowColor='#2b141088';x.shadowBlur=22;const bw=(()=>{x.font=`400 ${px}px "Rozha One","Nirmala UI",serif`;return x.measureText(s).width})();word(s,px,96,690,k,{leave:lv});x.restore();const e=out(k/1.1)*(1-inn(lv/.5));x.fillStyle=BRASS;x.fillRect(100,hi?742:722,bw*e,9)};
const end=t=>{// the last card
 const k=out(t/.7);x.fillStyle=INK;x.globalAlpha=1;x.fillRect(0,0,W,H);x.save();x.translate(W/2,H*.44);for(let r=0;r<5;r++){const R=(640-r*105)*k*(1+.012*Math.sin(t*2+r)),n=48-r*8;x.save();x.rotate((r%2?1:-1)*(t*.05+(1-k)*.8));for(let i=0;i<n;i++){x.rotate(6.28318/n);x.fillStyle=[PINK,'#a8432a',BRASS,PINK,'#a8432a'][r];x.globalAlpha=[.5,.75,.6,.8,.9][r];x.beginPath();x.moveTo(-R*3/n,-R*.86);x.quadraticCurveTo(0,-R*1.1,R*3/n,-R*.86);x.quadraticCurveTo(0,-R*.8,-R*3/n,-R*.86);x.fill()}x.restore()}x.restore();x.globalAlpha=1;x.fillStyle=INK;x.beginPath();x.arc(W/2,H*.44,300*k,0,7);x.fill();
 word('जयपुर',330,W/2,H*.44+100,(t-.12)*1.1,{center:1});const a=out((t-.9)/.6);x.globalAlpha=a;x.textAlign='center';x.fillStyle=CREAM;x.font='600 52px Mukta,sans-serif';x.fillText('An open city, playable in the browser',W/2,H*.88+(1-a)*30);x.textAlign='left';x.globalAlpha=1;border(0,44,out((t-.2)/.8));border(H-44,44,out((t-.2)/.8),-1);const f=clamp((t-6.4)/.75);if(f>0){x.fillStyle='#000';x.globalAlpha=f;x.fillRect(0,0,W,H);x.globalAlpha=1}};
// ---- one frame
export async function frame(F){const i=CUT.findIndex(c=>F>=c.f0&&F<c.f0+c.n),c=CUT[i],f=F-c.f0,t=f/60,nx=CUT[i+1],left=c.n-f,E=c.clip==='end';
 const p={zoom:1,ox:0,oy:0,dx:0,dy:0,rot:0,rad:0,split:.0012,glitch:0,flash:0,hot:[1,.95,.86],sat:1.13,con:.42,vig:.3,hud:1,duo:0,wipe:0,wk:0,bars:0,spin:0,lens:0,grain:.022};
 // the way in
 const a=f/9,ia=1-out(f/16);if(c.tr==='whipL'||c.tr==='whipR'){const s=c.tr==='whipL'?1:-1;p.ox=-s*.62*(1-out(f/15));p.dx=s*.5*(1-out(f/13))}if(c.tr==='zoom'){p.zoom=1+.9*(1-out(f/16));p.rad=.65*(1-out(f/14))}if(c.tr==='flash'){p.flash=.95*(1-clamp(f/14))**1.5;p.zoom=1+.09*ia;p.split+=.02*ia}if(c.tr==='glitch'){const g=1-clamp(f/22);p.glitch=g;p.split+=.03*g}if(c.tr==='spin'){p.rot=1.1*(1-out(f/18));p.spin=.9*(1-out(f/15));p.zoom=1+.5*(1-out(f/18))}if(c.tr==='open'){p.flash=1-clamp(f/40);p.hot=[.09,.043,.03];p.zoom=1.06-.06*out(f/90)}if(c.tr==='kite'||c.tr==='paint'){const k=f/26;if(k<1){p.wipe=c.tr==='kite'?1:2;p.wk=k*k*(1.2-.2*k)}}
 // and the way out, which belongs to the next one
 if(nx){const q=clamp(1-left/9);const e=q*q*q;if(nx.tr==='whipL'||nx.tr==='whipR'){const s=nx.tr==='whipL'?1:-1;p.ox+=s*.5*e;p.dx+=s*.45*e}if(nx.tr==='zoom'){p.zoom+=.5*e;p.rad+=.55*e}if(nx.tr==='glitch')p.glitch=Math.max(p.glitch,e),p.split+=.03*e;if(nx.tr==='spin'){p.rot-=.9*e;p.spin+=.8*e}if(nx.tr==='flash')p.flash=Math.max(p.flash,e*.7);if(!['kite','paint'].includes(nx.tr))p.hud=1-q}
 if(!['kite','paint'].includes(c.tr))p.hud*=clamp((f-7)/9);
 // the beat
 const bar=F/BAR,on=DROP.some(d=>bar>=d[0]&&bar<d[1]);if(on&&!['pots0'].includes(c.clip)){const b=F%BAR,q=b<BEAT?1-out(b/20):0,s=(b>=BEAT&&b<2*BEAT)||b>=3*BEAT?1-out((b%BEAT)/14):0;p.zoom+=.03*q+.012*s;p.split+=.0045*q}
 let src=E?null:Math.min(f,(await info(c.clip)).n-1);const M=E?null:meta[c.clip];
 // things that happen in the picture
 if(M)for(const[ef,k,...v]of M.ev){const d=f-ef;if(d<0)continue;if(k==='over'){const g=clamp(d/5);p.sat=lerp(p.sat,.06,g);p.con=lerp(p.con,.85,g);p.vig=.75;p.zoom+=.16*out(d/170)+.12*(1-out(d/12));p.split+=.016*(1-out(d/22));p.bars=.075*out(d/24);p.rot+=.035*out(d/170)}if(k==='banner'||k==='passed'||k==='comboEnd'){p.split+=.008*(1-clamp(d/12))}if(k==='count'){p.zoom+=.05*(1-out(d/16));p.split+=.008*(1-out(d/16))}if(k==='passed'&&d<30)p.flash=Math.max(p.flash,.8*(1-clamp(d/16)))}
 if(M){const s=M.hud[src];const mv=c.shake?.(t)||0;if(mv){p.ox+=(hash(F)-.5)*mv;p.oy+=(hash(F+.5)-.5)*mv}}
 const B=c.bump||(c.bump=M?hits(M,c.clip):[]);for(const[bf,s]of B){const d=f-bf;if(d>=0&&d<26){const q=(1-d/26)**2*s;p.ox+=(hash(F*1.3)-.5)*.03*q;p.oy+=(hash(F*2.7)-.5)*.045*q;p.rot+=(hash(F*3.1)-.5)*.02*q;p.split+=.014*q;p.zoom+=.045*q}}
 if(!E){const n=M.hud[src],[im,hd,pv]=await Promise.all([get(`raw/${c.clip}/${pad(src)}.jpg`),n>=0?get(`raw/${c.clip}/h${pad(n)}.webp`):null,p.wipe?get(`raw/${CUT[i-1].clip}/${pad(Math.min(CUT[i-1].n,meta[CUT[i-1].clip].n)-1)}.jpg`):null]);for(let q=1;q<5;q++)if(src+q<M.n)get(`raw/${c.clip}/${pad(src+q)}.jpg`).catch(()=>0);putTex(0,im);if(hd)putTex(1,hd,true);else p.hud=0;if(pv)putTex(2,pv)}else p.hud=0;
 const wd=E||c.txt&&t>=c.txt[1]&&t<=c.txt[1]+c.txt[2]+.7;if(wd||!clean){x.clearRect(0,0,W,H);if(E)end(t);else if(wd)title(t,c.txt);putTex(3,ov,true);clean=!wd}
 u('off',p.ox,p.oy);u('dir',p.dx,p.dy);u('zoom',p.zoom);u('rot',p.rot);u('rad',p.rad);u('split',p.split);u('glitch',p.glitch);u('seed',(F%977)*.731);u('flash',p.flash);u('hot',...p.hot);u('sat',p.sat);u('con',p.con);u('vig',p.vig);u('hudA',p.hud);u('duo',p.duo);u('duoA',.17,.08,.06);u('duoB',.95,.7,.2);u('wipe',p.wipe);u('wk',p.wk);u('bars',p.bars);u('spin',p.spin);u('lens',p.lens);u('grain',p.grain);
 gl.viewport(0,0,W,H);gl.drawArrays(gl.TRIANGLES,0,3)}
/** Knocks: a sudden loss of speed on the dial, or a landing. */
const hits=(M,clip)=>{const o=[];let l=-99;for(const e of M.bumps||[])if(e[0]-l>14){o.push([e[0],Math.min(1,e[1])]);l=e[0]}return o};
const blob=q=>new Promise(r=>cv.toBlob(r,'image/jpeg',q));
export async function still(F,name){await frame(F);await fetch(U+`edit/${name||pad(F)}.jpg`,{method:'POST',body:await blob(.9)})}
export async function render(a=0,b=TOTAL,name='picture'){const T=performance.now();await fetch(U+'out/start',{method:'POST',body:JSON.stringify({name})});let last=Promise.resolve();for(let F=a;F<b;F++){await frame(F);const B=await blob(.97),q=last;last=(async()=>{await q;const r=await fetch(U+'out/frame',{method:'POST',body:B});if(!r.ok)throw Error('frame '+F)})();await q;window.bg=`${F-a+1} of ${b-a}, ${((performance.now()-T)/(F-a+1)).toFixed(0)} ms each`}await last;window.bg='ended '+await(await fetch(U+'out/end',{method:'POST',body:''})).text()}
await document.fonts.load('400 100px "Rozha One"','aजयपुर');await document.fonts.load('600 50px Mukta');Object.assign(window,{still,render,frame,CUT,bg:'ready'});
