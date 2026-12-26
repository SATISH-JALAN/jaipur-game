// Faces and hands: loads the baked CC0-based anatomy from assets/people and gives it skin, hair and eye materials.
import * as THREE from 'three';
const DIR='assets/people/',S=1/2e4,A={};let D;
const bin=f=>fetch(DIR+f).then(r=>{if(!r.ok)throw new Error(f+' is missing');return r.arrayBuffer()}),json=f=>fetch(DIR+f).then(r=>r.json());
const attr=(a,n,norm=false)=>new THREE.BufferAttribute(a,n,norm);
/** Load everything the named people need. Call once before building them. */
export async function loadPeople(ids){
 const L=new THREE.TextureLoader(),tex=async(f,srgb)=>{const t=await L.loadAsync(DIR+f);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
 const[meta,ix,uv,w,hair,hands,hj,eye,h0,h1,hn]=await Promise.all([json('people.json'),bin('head.idx'),bin('head.uv'),bin('head.w'),bin('head.hair'),bin('hands.bin'),json('hands.json'),tex('eye.jpg',1),tex('hand.jpg',1),tex('hand_henna.jpg',1),tex('hand_n.jpg')]);
 D={meta,ix:new Uint16Array(ix),uv:new Uint16Array(uv),w:new Uint8Array(w),hair:new Int8Array(hair),eye,hand:[h0,h1],hn};
 let o=0;const[hv,hi]=hj.hand,[fv,fi]=hj.fore,take=(T,n)=>{const a=new T(hands,o,n);o+=n*T.BYTES_PER_ELEMENT;return a};const HI=take(Uint16Array,hi*3),FI=take(Uint16Array,fi*3);o+=(4-o%4)%4;const HU=take(Uint16Array,hv*2),FU=take(Uint16Array,fv*2);D.hands={};
 const geo=(n,I,U)=>{const g=new THREE.BufferGeometry(),p=take(Int16Array,n*3),q=take(Int16Array,n*3);g.setAttribute('position',attr(Float32Array.from(p,x=>x*S),3));g.setAttribute('normal',attr(Float32Array.from(q,x=>x/32000),3));g.setAttribute('uv',attr(U,2,true));g.setIndex(attr(I,1));return g};
 for(const s of['male','female'])D.hands[s]={open:geo(hv,HI,HU),grip:geo(hv,HI,HU),fore:geo(fv,FI,FU)};
 await Promise.all(ids.map(async id=>{const[b,map,n]=await Promise.all([bin(id+'.bin'),tex(id+'.jpg',1),tex(id+'_n.jpg')]);A[id]={b,map,n,m:meta.people[id]}}));
}
/** Red light bleeds past the shadow edge on skin, and fine down catches light at the rim. */
const soften=(s,edge)=>s.replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.specularF90=.3;').replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;',`float rawNL=dot(geometryNormal,directLight.direction);vec3 wrapNL=${edge};vec3 irradiance=saturate((vec3(rawNL)+wrapNL)/(1.+wrapNL))*directLight.color;`).replace('reflectedLight.directSpecular += irradiance *','reflectedLight.directSpecular += saturate(rawNL) * directLight.color *'));
const BLINK='attribute vec3 lid;uniform float uBlink;\n';
function skinMat(o,blink){
 const m=new THREE.MeshStandardMaterial({roughness:1,...o,normalScale:new THREE.Vector2(.85,.85)});
 m.onBeforeCompile=s=>{if(blink){s.uniforms.uBlink=blink;s.vertexShader=BLINK+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=lid*uBlink/8000.;')}
  s.fragmentShader=soften(s.fragmentShader,'vec3(.24,.11,.07)')
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=texture2D(normalMap,vNormalMapUv).b;')
   .replace('#include <normal_fragment_maps>',THREE.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;','mapN.xy*=normalScale;mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy)));'))
   .replace('#include <opaque_fragment>','{float rim=1.-saturate(dot(normal,normalize(vViewPosition)));outgoingLight+=totalDiffuse*vec3(1.,.8,.7)*rim*rim*rim*.35;}\n#include <opaque_fragment>')};
 m.customProgramCacheKey=()=>'skin'+!!blink;return m;
}
/** Strands run along meridians from `axis`, so combed hair, buns and plaits all read as hair. */
export function hairMat(color,axis=[0,-.35,-1],centre=[0,.07,0],freq=60){
 const m=new THREE.MeshStandardMaterial({color,roughness:.5,side:THREE.DoubleSide}),a=new THREE.Vector3(...axis).normalize(),c=new THREE.Vector3(...centre);
 m.onBeforeCompile=s=>{s.uniforms.uAx={value:a};s.uniforms.uCe={value:c};s.uniforms.uFr={value:freq};s.vertexShader='varying vec3 vHP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvHP=position;');
  s.fragmentShader='varying vec3 vHP;uniform vec3 uAx,uCe;uniform float uFr;\nfloat hh(float x){return fract(sin(x*127.1)*43758.5);}float hn(float x){float i=floor(x),f=fract(x);return mix(hh(i),hh(i+1.),f*f*(3.-2.*f));}\nfloat strand(vec3 p){vec3 q=p-uCe;vec3 e=normalize(cross(uAx,vec3(.3,1.,.2))),f=cross(uAx,e);float t=atan(dot(q,e),dot(q,f)),l=dot(q,uAx);t+=.03*sin(l*60.+t*9.);t=t/6.28318+.5;return hn(t*uFr*4.)*.5+hn(t*uFr*11.+3.)*.3+hn(t*uFr*1.3+7.)*.4;}\n'+soften(s.fragmentShader,'vec3(.12)')
   .replace('#include <color_fragment>','#include <color_fragment>\nfloat st=strand(vHP);diffuseColor.rgb*=.35+1.15*st;')
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.62,.36,st);')
   .replace('#include <normal_fragment_maps>','{vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);float fc=smoothstep(.15,.5,abs(dot(normal,normalize(vViewPosition))));float sx=dFdx(st)*fc,sy=dFdy(st)*fc;vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);normal=normalize(abs(dt)*normal-.0006*sign(dt)*(sx*r1+sy*r2)*-1.);}')};
 m.customProgramCacheKey=()=>'hair';return m;
}
const eyeMat=()=>{if(D.eyeMat)return D.eyeMat;const m=new THREE.MeshStandardMaterial({map:D.eye,roughness:.16});m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','{vec3 V=normalize(vViewPosition),R=reflect(-V,normal);float g=smoothstep(.982,.992,dot(R,normalize(vec3(-.35,.62,.72))));outgoingLight+=vec3(g*.75)*(.25+luminance(totalDiffuse/max(diffuseColor.rgb,vec3(.05)))*.9);}\n#include <opaque_fragment>')};return D.eyeMat=m};
let lashTex;const lashes=()=>{if(lashTex)return lashTex;const c=document.createElement('canvas');c.width=256;c.height=64;const g=c.getContext('2d');g.strokeStyle='#fff';g.lineCap='round';for(let i=0;i<46;i++){const x=(i+.5)*256/46+(Math.random()-.5)*4,h=30+Math.random()*24;g.lineWidth=2.4;g.beginPath();g.moveTo(x,64);g.quadraticCurveTo(x,64-h*.5,x+(x-128)*.07,64-h);g.stroke()}return lashTex=new THREE.CanvasTexture(c)};

export const measure=id=>A[id].m;
/** Head, neck, eyes, lashes and every grown hair. Positions are relative to the chin, facing +z. `pivot` is where the head turns. */
export function buildHead(id,{woman,hair,shell,hatted},pivot){
 const{b,map,n,m}=A[id],N=D.meta.verts,blink={value:0};let o=0;const take=(T,k)=>{const a=new T(b,o,k);o+=k*T.BYTES_PER_ELEMENT;return a},F=a=>Float32Array.from(a,x=>x*S);
 const pos=F(take(Int16Array,N*3)),nor=take(Int8Array,N*3),lid=take(Int8Array,N*3),B=m.blades,bp=F(take(Int16Array,B*3)),bn=take(Int8Array,B*3),bc=take(Uint8Array,B*3),K=m.lash,lp=F(take(Int16Array,K*3)),lu=take(Uint16Array,K*2),ld=take(Int8Array,K*3);
 for(let i=0;i<N;i++){const x=pos[i*3],e=Math.abs(x)-.064;if(pos[i*3+1]<.02&&e>0&&D.w[i]<235){pos[i*3]=Math.sign(x)*(.064+e*.4);pos[i*3+1]-=e*.75}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',attr(pos,3));g.setAttribute('normal',attr(nor,3,true));g.setAttribute('uv',attr(D.uv,2,true));g.setAttribute('lid',new THREE.Float32BufferAttribute(Float32Array.from(lid),3));g.setIndex(attr(D.ix,1));
 const si=new Uint16Array(N*4),sw=new Float32Array(N*4);for(let i=0;i<N;i++){si[i*4+1]=1;sw[i*4+1]=D.w[i]/255;sw[i*4]=1-D.w[i]/255}g.setAttribute('skinIndex',attr(si,4));g.setAttribute('skinWeight',attr(sw,4));
 const local=a=>{for(let i=0;i<a.length;i+=3){a[i]-=pivot[0];a[i+1]-=pivot[1];a[i+2]-=pivot[2]}return a},out={skin:{g,mat:skinMat({map,normalMap:n},blink)},parts:[],blink,eyes:[]};
 // hairs
 const q=new THREE.BufferGeometry();q.setAttribute('position',attr(local(bp),3));q.setAttribute('normal',attr(bn,3,true));const col=new Float32Array(B*3),cc=new THREE.Color();for(let i=0;i<B;i++){cc.setRGB(bc[i*3]/255,bc[i*3+1]/255,bc[i*3+2]/255,THREE.SRGBColorSpace).toArray(col,i*3)}q.setAttribute('color',attr(col,3));
 out.hairs=new THREE.Mesh(q,D.hairs??=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.62,side:THREE.DoubleSide}));out.hairs.receiveShadow=true;
 // lashes
 {const e=new THREE.BufferGeometry(),U=new Float32Array(K*2);let a=[9e9,-9e9,9e9,-9e9];for(let i=0;i<K;i++){const x=lu[i*2]/65535,y=lu[i*2+1]/65535;a=[Math.min(a[0],x),Math.max(a[1],x),Math.min(a[2],y),Math.max(a[3],y)]}for(let i=0;i<K;i++){U[i*2]=(lu[i*2]/65535-a[0])/(a[1]-a[0]);U[i*2+1]=(lu[i*2+1]/65535-a[2])/(a[3]-a[2])}
  e.setAttribute('position',attr(local(lp),3));e.setAttribute('uv',attr(U,2));e.setAttribute('lid',new THREE.Float32BufferAttribute(Float32Array.from(ld),3));e.computeVertexNormals();const t=new THREE.MeshBasicMaterial({color:'#0c0706',alphaMap:lashes(),transparent:true,depthWrite:false,side:THREE.DoubleSide,opacity:woman?.95:.5});t.onBeforeCompile=s=>{s.uniforms.uBlink=blink;s.vertexShader=BLINK+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=lid*uBlink/8000.;')};out.lash=new THREE.Mesh(e,t)}
 // eyes
 for(const s of['r','l']){const[x,y,z,r]=m.eyes[s],e=new THREE.SphereGeometry(r*.985,24,18),p=e.attributes.position,u=e.attributes.uv;for(let i=0;i<p.count;i++){const X=p.getX(i)/r,Y=p.getY(i)/r,Z=p.getZ(i)/r;u.setXY(i,X*.43+.5,Y*.43+.5);const c=Math.exp(-(((X*X+Y*Y)/.17)**2))*(Z>0);p.setZ(i,p.getZ(i)+c*r*.05)}e.computeVertexNormals();const h=new THREE.Mesh(e,eyeMat());h.position.set(x-pivot[0],y-pivot[1],z-pivot[2]);h.receiveShadow=true;out.eyes.push(h)}
 // combed hair over the scalp
 if(shell){const H=D.hair.subarray(woman?N:0,woman?2*N:N),keep=[],P=new Float32Array(N*3),st=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};for(let i=0;i<N;i++){const d=H[i]/200,part=Math.exp(-((pos[i*3]/.006)**2))*(pos[i*3+2]>.0?1:0),t=-.0012+(.0095*st(-.02,.22,d)+.005*st(.3,.6,d))*(1-.62*part)*shell;for(let k=0;k<3;k++)P[i*3+k]=pos[i*3+k]+nor[i*3+k]/127*t}
  for(let i=0;i<D.ix.length;i+=3){const a=D.ix[i],b_=D.ix[i+1],c=D.ix[i+2];if(H[a]>-10&&H[b_]>-10&&H[c]>-10&&pos[a*3+1]>.0)keep.push(a,b_,c)}
  const h=new THREE.BufferGeometry();h.setAttribute('position',attr(local(P),3));h.setIndex(keep);const w=h.attributes.position;h.setAttribute('normal',attr(Float32Array.from(nor,x=>x/127),3));out.shell=new THREE.Mesh(h,hairMat(hair,[0,-.55,-1],[0,.03,0]));out.shell.castShadow=out.shell.receiveShadow=true}
 return out;
}
/** Plain skin for the little of the chest that shows inside a neckline. */
export const chestMat=c=>{const m=new THREE.MeshStandardMaterial({color:new THREE.Color(c).multiplyScalar(1.12),roughness:.62});m.onBeforeCompile=s=>{s.fragmentShader=soften(s.fragmentShader,'vec3(.24,.11,.07)')};m.customProgramCacheKey=()=>'chest';return m};
const handMats={};
export function buildHand(sex,grip,skin,henna){const k=skin+henna,c=new THREE.Color(skin).multiplyScalar(1.35*1.12);handMats[k]??=skinMat({map:D.hand[henna?1:0],normalMap:D.hn,color:c});const H=D.hands[sex];if(!H.wrist){const g=H.fore,p=g.attributes.position,ix=g.index.array,k=[];for(let i=0;i<ix.length;i+=3)if(Math.max(p.getY(ix[i]),p.getY(ix[i+1]),p.getY(ix[i+2]))<-.13)k.push(ix[i],ix[i+1],ix[i+2]);H.wrist=g.clone();H.wrist.setIndex(k)}return{wrist:H.wrist,hand:D.hands[sex][grip?'grip':'open'],fore:D.hands[sex].fore,mat:handMats[k]}}
