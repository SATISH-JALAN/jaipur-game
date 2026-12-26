import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {hawaMahal} from './hawa.js'; import {street,traffic} from './street.js'; import {people,kites,pigeons,lanterns,cast} from './life.js'; import {makeSky} from './sky.js'; import {smooth,clamp} from './util.js';
const $=s=>document.querySelector(s),Q=new URLSearchParams(location.search),still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const START=5.5,END=24;let time=clamp(+(Q.get('t')||8.1),START,END),playing=!Q.has('t')&&!still,open=null;
const VIEWS={street:{p:[-7,10.5,46],t:[1,8.2,0]},facade:{p:[-9,3.2,16.5],t:[1.5,9.5,0]},bazaar:{p:[-22,2.5,11.4],t:[4,6.4,3]},rooftops:{p:[-24,27,33],t:[16,11,-22]}};
async function boot(){
 const renderer=new THREE.WebGLRenderer({canvas:$('#view'),antialias:false,powerPreference:'high-performance'});renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1;
 await Promise.race([Promise.all([document.fonts.load('700 58px Mukta','पतंग'),document.fonts.load('40px "Rozha One"','जयपुर')]),new Promise(r=>setTimeout(r,3500))]);
 const L=new THREE.TextureLoader(),T=async(id,f)=>{const t=await L.loadAsync(`assets/polyhaven/textures/${id}/${f}.jpg`);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(f==='diff')t.colorSpace=THREE.SRGBColorSpace;return t},P=id=>Promise.all([T(id,'diff'),T(id,'normal')]);
 const[plaster,road,pave,soil,rock]=await Promise.all([T('red_plaster_weathered','normal'),P('worn_asphalt'),P('rectangular_paving'),P('dry_ground_rocks'),P('rock_face_03')]);plaster.repeat.set(3,2);
 const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(38,1,.3,4000),sky=makeSky(scene),hm=hawaMahal(plaster);scene.add(hm);
 const st=street({road,pave,soil,rock},hm.userData.halfWidth+3.4),tr=traffic(),pe=people(st.roofs),ki=kites(pe.fly),pi=pigeons(),la=lanterns(),ca=cast(st.roofs,pe.mat);scene.add(st.group,tr.group,pe.group,ki.group,pi.mesh,la.mesh,ca.group);
 // floodlights stand in the forecourt and throw warm light up the front, as they do in life
 const floods=[-6,6].map(x=>{const l=new THREE.SpotLight('#ffbe72',0,50,1.0,.9,1.1);l.position.set(x,3.4,10.5);l.target.position.set(x*.7,9,0);scene.add(l,l.target);return l});
 const lamps=[-27,0,27].map(x=>{const l=new THREE.PointLight('#ffb866',0,60,1.5);l.position.set(x,6.6,25);scene.add(l);return l}),shopL=[-23,23].map(x=>{const l=new THREE.PointLight('#ffa552',0,34,1.4);l.position.set(x,3,5.4);scene.add(l);return l});
 const ctl=new OrbitControls(cam,renderer.domElement);Object.assign(ctl,{enableDamping:true,dampingFactor:.06,maxPolarAngle:1.55,minDistance:5,maxDistance:66,zoomSpeed:.7});
 let tween=null;const go=(k,ms=2600)=>{const v=VIEWS[k];document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===k));const p=new THREE.Vector3(...v.p),t=new THREE.Vector3(...v.t);if(cam.aspect<1)p.sub(t).multiplyScalar(1.35).add(t);if(!ms||still){cam.position.copy(p);ctl.target.copy(t);tween=null;return}tween={a:cam.position.clone(),b:p,c:ctl.target.clone(),d:t,s:performance.now(),ms}};
 ctl.addEventListener('start',()=>{tween=null;document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',false))});
 const rt=new THREE.WebGLRenderTarget(1,1,{type:THREE.HalfFloatType,samples:2}),comp=new EffectComposer(renderer,rt),bloom=new UnrealBloomPass(new THREE.Vector2(1,1),.2,.55,.95);comp.addPass(new RenderPass(scene,cam));comp.addPass(bloom);const bs=bloom.setSize.bind(bloom);bloom.setSize=(w,h)=>bs(w/3,h/3);renderer.shadowMap.autoUpdate=false;let tick=0;comp.addPass(new OutputPass());
 let ratio=Math.min(devicePixelRatio,1.75);const size=()=>{const w=innerWidth,h=innerHeight;renderer.setPixelRatio(ratio);renderer.setSize(w,h,false);comp.setPixelRatio(ratio);comp.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?52:38;cam.updateProjectionMatrix()};size();addEventListener('resize',size);
 // interface
 const range=$('#time'),clock=$('#clock'),phase=$('#phase'),play=$('#play'),card=$('#card'),tags=$('#tags');
 const fmt=t=>{let m=Math.round(t*60)%1440;const h=Math.floor(m/60);return`${h%12||12}:${String(m%60).padStart(2,'0')} ${h<12?'am':'pm'}`},names=[[6.8,'Before dawn'],[8.6,'Winter mist'],[11.5,'Morning'],[15.5,'Kites up'],[17.2,'Late sun'],[18.3,'Sunset'],[19.6,'Lamps lit'],[25,'Lantern hour']];
 const line=c=>c.said.reduce((a,b)=>time>=b[0]?b:a)[1];let last='';
 const paint=()=>{const s=fmt(time);if(s!==last){last=s;clock.textContent=s;phase.textContent=names.find(n=>time<n[0])[1];range.value=time;range.setAttribute('aria-valuetext',s);range.style.setProperty('--f',(time-START)/(END-START));if(open){const l=line(open);if($('#said').textContent!==l)$('#said').textContent=l}}};
 const setPlay=v=>{playing=v;play.textContent=v?'Pause':'Play';play.setAttribute('aria-label',v?'Pause the day':'Play the day')};setPlay(playing);play.onclick=()=>{if(!playing&&time>=END)time=START;setPlay(!playing)};range.oninput=()=>{time=+range.value;setPlay(false)};
 document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view));
 const close=()=>{const b=open&&open.el;open=null;card.hidden=true;b?.focus()};$('#close').onclick=close;addEventListener('keydown',e=>e.key==='Escape'&&open&&close());
 for(const c of ca.list){const b=document.createElement('button');b.className='tag';b.textContent=c.name;b.onclick=()=>{open=c;$('#who').textContent=c.name;$('#role').textContent=c.role;$('#said').textContent=line(c);card.hidden=false;$('#close').focus();const a=c.anchor,out=new THREE.Vector3(c.roof?-3:2,c.roof?2.5:1.2,9);tween={a:cam.position.clone(),b:a.clone().add(out),c:ctl.target.clone(),d:a.clone().add(new THREE.Vector3(1.6,-.5,0)),s:performance.now(),ms:still?1:2000};document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',false))};tags.append(b);c.el=b}
 const v=new THREE.Vector3(),env=()=>{const n=sky.set(time);const lit=smooth(17.6,18.6,time)+(1-smooth(6.4,7.2,time));st.night(Math.min(1,lit));hm.userData.skinMat.emissiveIntensity=lit*.55;floods.forEach(l=>l.intensity=lit*36);lamps.forEach(l=>l.intensity=lit*95);shopL.forEach(l=>l.intensity=lit*20);bloom.strength=.5*Math.max(n,lit*.6);bloom.enabled=bloom.strength>.02;renderer.toneMappingExposure=1.22-.05*n;document.body.classList.toggle('night',n>.5)};
 go(VIEWS[Q.get('view')]?Q.get('view'):'street',0);if(!Q.has('t')&&!still){const e=cam.position.clone();cam.position.set(-34,20,58);tween={a:cam.position.clone(),b:e,c:new THREE.Vector3(10,12,-10),d:ctl.target.clone(),s:performance.now()+300,ms:5200}}
 let prev=performance.now(),T0=0,slow=0,frames=0,acc=0;window.__jaipur={info:renderer.info,get fps(){return this._f},scene,cam,get ratio(){return ratio},set time(v){time=v},go,comp,sun:sky.sun,renderer,async bench(n=25){const g=renderer.getContext(),b=new Uint8Array(4);env();comp.render();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);const s=performance.now();for(let i=0;i<n;i++){comp.render();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b)}return+((performance.now()-s)/n).toFixed(1)}};renderer.info.autoReset=false;
 renderer.setAnimationLoop(now=>{const raw=(now-prev)/1000,dt=Math.min(.05,raw);prev=now;T0+=dt;if(playing){time+=dt*.14;if(time>=END){time=END;setPlay(false)}}
  if(raw<.2){frames++;acc+=raw}else frames=acc=slow=0;if(acc>1){const f=frames/acc;window.__jaipur._f=Math.round(f);frames=acc=0;slow=f<40?slow+1:0;if(slow>=3&&ratio>.8){ratio=Math.max(.8,ratio-.25);slow=0;size()}}
  if(tween){const k=clamp((now-tween.s)/tween.ms),e=k<.5?4*k**3:1-(-2*k+2)**3/2;cam.position.lerpVectors(tween.a,tween.b,e);ctl.target.lerpVectors(tween.c,tween.d,e);if(k>=1)tween=null}
  ctl.target.clamp(new THREE.Vector3(-60,1,-40),new THREE.Vector3(60,24,40));ctl.update();cam.position.y=Math.max(cam.position.y,cam.position.z>46.5||cam.position.z<2?10:1.5);cam.position.z=Math.max(cam.position.z,Math.abs(cam.position.x)<75&&cam.position.y<20?3:-30);
  env();tr.update(dt);pe.update(dt,T0);ki.update(T0,smooth(6.8,11,time)*(1-smooth(17.7,18.9,time)),.35+.65*smooth(7,8.6,time)*(1-smooth(17.2,18.7,time)));pi.update(T0,time>6.9&&time<18.2);la.update(T0,smooth(18.3,20,time));paint();
  for(const c of ca.list){v.copy(c.anchor).project(cam);const on=v.z<1&&Math.abs(v.x)<.97&&Math.abs(v.y)<.95&&cam.position.distanceTo(c.anchor)<75;c.el.style.visibility=on&&open!==c?'visible':'hidden';c.el.style.transform=`translate(-50%,-100%) translate(${(v.x+1)/2*innerWidth}px,${(1-v.y)/2*innerHeight}px)`}
  renderer.info.reset();renderer.shadowMap.needsUpdate=tick++%3===0;comp.render()});
 requestAnimationFrame(()=>document.body.classList.add('ready'))}
boot().catch(e=>{console.error(e);$('#load').textContent='The city could not load. Check that the local server is running and your browser supports WebGL 2, then reload.'});
