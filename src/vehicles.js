// Every vehicle on the road. The bodies are built in Blender (tools/blender/veh) and loaded here; one mesh, one material each.
// A number on each corner says what it is made of; its fraction holds how shaded the spot is by the parts around it:
// 0 fixed paint, 1 cloth and rubber, 2 glass, 3 chrome, 4 lamp reflector, 5 tail lamp, 6 police light, 7 lit window, 8 paint, 9 amber,
// 10 plastic, 11 bare metal, 12 clear lens, 13 second paint, 14 tyre, 15 canvas, 16 skin.
import * as THREE from 'three';
import {reflects,U} from './surface.js';
export const lamps={value:0},siren={value:0};
const NOISE=`float hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float nn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}`;
export function gloss(brake={value:0}){const m=reflects(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.3,metalness:0,transparent:true,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor}),1.1);m.userData.brake=brake;m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uLamp:lamps,uBrake:brake,uSiren:siren,uGr:U.uGr});
 s.vertexShader='attribute float matte;varying float vMt;varying vec3 vLoc,vLn;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vMt=matte;vLoc=position;vLn=normal;').replace('#include <color_vertex>','#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\n if(matte<7.9||matte>8.9)vColor.rgb=color;\n#endif');
 s.fragmentShader=`varying float vMt;varying vec3 vLoc,vLn;uniform float uLamp,uBrake,uSiren;uniform sampler2D uGr;float mt,Ao,dst,gA;${NOISE}\n`+s.fragmentShader
 .replace('#include <color_fragment>',`#include <color_fragment>
 mt=floor(vMt+.06);Ao=clamp(1.-(vMt-mt)/.9,0.,1.);gA=1.;dst=0.;vec3 an=abs(vLn);vec2 gu=an.y>.6?vLoc.xz:an.x>an.z?vLoc.zy:vLoc.xy;vec4 g1=texture2D(uGr,gu*.41+.17),g2=texture2D(uGr,gu*vec2(1.7,1.1)+.4);bool pnt=mt==0.||mt==8.||mt==13.;
 // road dust: thick low down and behind the wheels, a film on flat tops, washed into streaks by rain
 float lowd=1.-smoothstep(.12,.62,vLoc.y+.34*(g1.a-.5)),film=smoothstep(.35,1.,vLn.y)*.15*(.4+g1.g),str=(1.-an.y)*smoothstep(.55,.8,texture2D(uGr,vec2(gu.x*1.9,gu.y*.22)).a)*.06;dst=clamp(lowd*.46+film+str+.02,0.,.9);
 if(pnt){diffuseColor.rgb*=.96+.08*g1.g;float sc=smoothstep(.55,1.,g2.r)*step(.6,g1.g)*.2;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.30,.235),dst*.62);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.32,.31,.30),sc);}
 else if(mt==1.||mt==15.){diffuseColor.rgb*=.80+.34*nn(vLoc.xy*60.+vLoc.z*50.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.33,.28,.22),dst*.3);}
 else if(mt==10.)diffuseColor.rgb=mix(diffuseColor.rgb*(.85+.3*g2.g),vec3(.33,.28,.22),dst*.42);
 else if(mt==11.)diffuseColor.rgb=mix(diffuseColor.rgb*(.8+.3*g2.g),vec3(.27,.225,.18),dst*.5);
 else if(mt==14.){diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.27,.235,.195),.08+.30*g2.g*g2.g);}
 else if(mt==4.)diffuseColor.rgb*=.5+.3*step(.5,fract(atan(vLn.y,vLn.z)*4.));
 else if(mt==12.)diffuseColor.rgb=vec3(.34,.36,.38)*(.55+.45*smoothstep(.2,.8,abs(fract(vLoc.z*70.)-.5)*2.));
 else if(mt==5.)diffuseColor.rgb*=.62+.38*step(.45,fract(vLoc.y*62.));`)
 .replace('#include <roughnessmap_fragment>',`float roughnessFactor=pnt?mix(.11,.8,clamp(dst*1.2+.07*g2.g,0.,1.)):mt==1.||mt==15.?.94:mt==2.?.04+.25*smoothstep(.5,.9,g1.g)*g1.a:mt==3.?.09+.5*dst:mt==4.?.14:mt==10.?.52+.3*dst:mt==11.?.34+.45*dst:mt==14.?.92:mt==16.?.52:.1;`)
 .replace('#include <metalnessmap_fragment>','float metalnessFactor=mt==3.?.96:mt==4.?.85:mt==11.?.8*(1.-dst):mt==8.||mt==13.?.16*(1.-dst):0.;')
 .replace('#include <emissivemap_fragment>',`if(mt==4.)totalEmissiveRadiance+=vec3(1.,.86,.62)*4.6*uLamp;
 else if(mt==12.)totalEmissiveRadiance+=vec3(1.,.88,.66)*.5*uLamp;
 else if(mt==5.)totalEmissiveRadiance+=vec3(1.,.04,.02)*(.03+.6*uLamp+2.8*uBrake);
 else if(mt==9.)totalEmissiveRadiance+=vec3(1.,.42,.05)*(.03+.3*uLamp);
 else if(mt==6.)totalEmissiveRadiance+=diffuseColor.rgb*4.*uSiren*step(.5,fract(vLoc.z*.5+.25+floor(mod(uSiren*1e3,2.))*.5));
 else if(mt==7.)totalEmissiveRadiance+=vec3(1.,.8,.55)*(.03+1.1*uLamp);`)
 .replace('#include <aomap_fragment>',`{float a2=Ao*Ao;reflectedLight.indirectDiffuse*=Ao;reflectedLight.directDiffuse*=mix(1.,Ao,.3);reflectedLight.indirectSpecular*=pnt||mt==3.||mt==4.||mt==11.?mix(a2,1.,.12):a2;}`)
 .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\n if(pnt)material.specularColor=max(material.specularColor,vec3(.085*(1.-dst)));else if(mt==2.||mt==12.)material.specularColor=vec3(.075);')
 .replace('#include <opaque_fragment>',`if(mt==2.||mt==12.){float f=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),4.);gA=mt==2.?mix(.36,.96,f)+.1*dst:mix(.22,.7,f);outgoingLight=reflectedLight.directSpecular+reflectedLight.indirectSpecular+totalEmissiveRadiance+(reflectedLight.directDiffuse+reflectedLight.indirectDiffuse)*(mt==2.?.8:.45);}
 gl_FragColor=vec4(outgoingLight,gA);`)
 .replace('#include <fog_fragment>',THREE.ShaderChunk.fog_fragment.replace('fogColor','fogColor*gA'))
 .replace('#include <premultiplied_alpha_fragment>','')};return m}
export const GLOSS=gloss();
// ---- the models
const LIB={},FILES=['car','taxi','rani','jeep','auto','erick','scooter','bullet','truck','bus'],K=new THREE.Color();
const look=(b,[o,nv,ni])=>{const pad=n=>n+(-n&3),P=new Int16Array(b,o,nv*3);o=pad(o+nv*6);const N=new Int16Array(b,o,nv*3);o=pad(o+nv*6);const C=new Uint8Array(b,o,nv*5);o=pad(o+nv*5);const I=nv>65535?new Uint32Array(b,o,ni):new Uint16Array(b,o,ni),pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),col=new Float32Array(nv*3),mt=new Float32Array(nv);
 for(let i=0;i<nv*3;i++){pos[i]=P[i]/3600;nor[i]=N[i]/32767}for(let i=0;i<nv;i++){K.setRGB(C[i*5]/255,C[i*5+1]/255,C[i*5+2]/255,THREE.SRGBColorSpace);col[i*3]=K.r;col[i*3+1]=K.g;col[i*3+2]=K.b;mt[i]=C[i*5+3]+(1-C[i*5+4]/255)*.9}return{pos,nor,col,mt,ix:I}};
export async function loadVehicles(base='/assets/vehicles/'){await Promise.all(FILES.map(async k=>{const r=await fetch(base+k+'.bin');if(!r.ok){if(k==='car')throw Error('vehicle '+k);const o=await fetch(base+'car.bin').then(r=>r.arrayBuffer());return LIBtmp(k,o)}const b=await r.arrayBuffer(),h=new DataView(b).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,h))),d=b.slice(4+h),p={};for(const n in H.parts)p[n]=look(d,H.parts[n]);LIB[k]={...H.info,p}}));
 try{const r=await fetch(base+'riders.bin');if(r.ok){const b=await r.arrayBuffer(),h=new DataView(b).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,h))),d=b.slice(4+h);RIDERS={};for(const n in H.parts)RIDERS[n]=look(d,H.parts[n])}}catch{}}
let RIDERS=null;const LIBtmp=(k,b)=>{const h=new DataView(b).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,h))),d=b.slice(4+h),p={};for(const n in H.parts)p[n]=look(d,H.parts[n]);LIB[k]={...H.info,p}};
/** Puts pieces together: [piece, matrix or null, {code: colour}]. Whatever you can see through is drawn last. */
function join(L){let nv=0,ni=0;for(const[p]of L){nv+=p.mt.length;ni+=p.ix.length}const pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),col=new Float32Array(nv*3),mt=new Float32Array(nv),A=[],B=[],v=new THREE.Vector3();let o=0;
 for(const[p,M,c]of L){pos.set(p.pos,o*3);nor.set(p.nor,o*3);col.set(p.col,o*3);mt.set(p.mt,o);const n=p.mt.length;if(M){for(let i=0;i<n;i++){v.fromArray(p.pos,i*3).applyMatrix4(M).toArray(pos,(o+i)*3);v.fromArray(p.nor,i*3).transformDirection(M).toArray(nor,(o+i)*3)}}
  if(c)for(let i=0;i<n;i++){const k=c[Math.floor(p.mt[i]+.06)];if(k){col[(o+i)*3]=k.r;col[(o+i)*3+1]=k.g;col[(o+i)*3+2]=k.b}}
  for(let i=0;i<p.ix.length;i+=3){const k=Math.floor(p.mt[p.ix[i]]+.06);(k===2||k===12?B:A).push(p.ix[i]+o,p.ix[i+1]+o,p.ix[i+2]+o)}o+=n}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nor,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setAttribute('matte',new THREE.BufferAttribute(mt,1));const I=A.concat(B);g.setIndex(new THREE.BufferAttribute(nv>65535?new Uint32Array(I):new Uint16Array(I),1));g.computeBoundingBox();g.computeBoundingSphere();return g}
/** First and second colour of each kind when nobody asks for another. */
export const COATS={auto:['#d9ab1e','#1f6b3d'],erick:['#a8231f','#1d4f8c'],scooter:['#2c4f7c'],bullet:['#4a0f1a'],car:['#d6d5cf'],taxi:['#141416','#e0a51a'],rani:['#b8175a'],jeep:['#e9e8e2'],truck:['#c4501a','#1d5c7a'],bus:['#b8406f','#e9dfc8']};
const RIDE={auto:[['khaki',.10,.40,0],['ladyback',-.42,.34,.26]],erick:[['shirt',.32,.33,0],['ladyback',-1.12,.40,.25],['manback',-.94,.40,-.25]],scooter:[['scoot',-.3,.37,0]],bullet:[['moto',-.2,.38,0]],car:[['manfront',.0,.16,.35]],taxi:[['khaki',.06,.25,.34]],rani:[['manfront',-.12,-.14,.32]],jeep:[['khaki',-.05,.40,.36],['khaki',-.05,.40,-.36]],truck:[['shirt',2.02,.78,.52]],bus:[['khaki',3.27,.78,.58],['manback',.95,.90,.42],['ladyback',-1.45,.90,.8],['shirt',-3.0,.90,-.75],['manback',-2.2,.90,.6]]};
const make=(kind,cols=[],{wheels=true,rider=true,far=0}={})=>{const L=LIB[kind];if(!L)throw Error('no model '+kind);const t=far?'1':'',d=COATS[kind],a=new THREE.Color(cols[0]||d[0]),b=new THREE.Color(cols[1]||d[1]||cols[0]||d[0]),c=kind==='auto'?{8:b,15:a}:{8:a,13:b},l=[[L.p['body'+t],null,c]];
 if(wheels)for(const[x,z,r,w]of L.wheels){const M=new THREE.Matrix4();if(z<0)M.makeRotationY(Math.PI);M.setPosition(x,r,z);l.push([L.p['wheel_'+w+t],M,c])}
 if(rider&&RIDERS)for(const[n,x,y,z]of RIDE[kind]||[])if(RIDERS[n+t])l.push([RIDERS[n+t],new THREE.Matrix4().makeTranslation(x,y,z),null]);return join(l)};
/** The pieces of one vehicle for driving: an empty body, and where its wheels sit. */
export function parts(kind,args=[]){return{body:make(kind,args,{wheels:false,rider:false}),wheels:LIB[kind].wheels.map(([x,z,r,w])=>[x,z,r,0,kind+'/'+w]),parked:make(kind,args,{rider:false}),get manned(){return this.man??=make(kind,args,{wheels:false})}}}
/** One vehicle with everybody in it. */
export const whole=(kind,args=[])=>make(kind,args);
/** Traffic: the full model and the light one. Paint is white, to be coloured one by one; autos keep their own two colours. */
export const herd=(kind,args=[])=>{const a=kind==='auto'?args:['#ffffff',...args.slice(1)];return[make(kind,a),make(kind,a,{far:1})]};
export const wheelGeo=(r,t,name,s=1)=>{const[k,w]=name.split('/');return join([[LIB[k].p['wheel_'+w],s<0?new THREE.Matrix4().makeRotationY(Math.PI):null,null]])};
