import {weld} from './lod.js';import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
/** Solid shapes for the physics, collected while things are built. box: [x0,x1,y0,y1,z0,z1]; post: [x,z,r,y0,y1]; mesh: THREE.Mesh used as it is. */
export const solid={box:[],post:[],mesh:[],shops:[],stall:[]};
let s=1727; export const rnd=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
export const rr=(a,b)=>a+(b-a)*rnd(), pick=a=>a[Math.floor(rnd()*a.length)];
export const lerp=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
/** Bake one colour into a geometry so many parts can merge into a single mesh. */
export function tint(g,c){g=g.index?g.toNonIndexed():g;const n=g.attributes.position.count,k=new THREE.Color(c),a=new Float32Array(n*3);for(let i=0;i<n;i++)k.toArray(a,i*3);
 g.setAttribute('color',new THREE.BufferAttribute(a,3));g.deleteAttribute('uv');return g}
export const at=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{if(rx)g.rotateX(rx);if(ry)g.rotateY(ry);if(rz)g.rotateZ(rz);return g.translate(x,y,z)};
export const box=(w,h,d,c,x,y,z)=>tint(at(new THREE.BoxGeometry(w,h,d),x,y,z),c);
export const cyl=(a,b,h,c,x,y,z,n=10)=>tint(at(new THREE.CylinderGeometry(a,b,h,n),x,y,z),c);
export const merge=l=>mergeGeometries(l,false);
export function mesh(g,m,{cast=true,receive=true}={}){if(!g.index&&g.attributes.position.count>3000)g=weld(g);const o=new THREE.Mesh(g,m);o.castShadow=cast;o.receiveShadow=receive;return o}
export const painted=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.82});
export function canvasTex(w,h,draw,{repeat=false}={}){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);
 t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(repeat)t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
/** Cusped Rajput arch path, centred on x, springing at y1, apex at y0. */
export function arch(g,x,y0,y1,yb,w,cusps=5){const h=w/2;g.beginPath();g.moveTo(x-h,yb);g.lineTo(x-h,y1);
 const P=i=>{const a=Math.PI*(1-i/cusps),px=x+Math.cos(a)*h,k=Math.sin(a);return [px,y1-(y1-y0)*Math.pow(k,.8)]};
 for(let i=1;i<=cusps;i++){const a=P(i-1),b=P(i),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=mx-x,dy=my-y1,l=Math.hypot(dx,dy)||1,o=w*.07;g.quadraticCurveTo(mx+dx/l*o,my+dy/l*o,b[0],b[1])}
 g.lineTo(x+h,yb);g.closePath()}
export function dome(r,h,c,x,y,z,n=16,sz=1){const p=[[0,1],[.12,.97],[.35,.88],[.62,.7],[.86,.45],[1,.2],[.98,.08],[.9,0]].reverse().map(([a,b])=>new THREE.Vector2(Math.max(a*r,1e-4),b*h));
 const g=new THREE.LatheGeometry(p,n);g.scale(1,1,sz);return tint(at(g,x,y,z),c)}
export function finial(h,x,y,z,c='#c79a3c'){const p=[[.0,0],[.16,.02],[.07,.12],[.17,.26],[.06,.4],[.11,.5],[.035,.62],[0.001,1]].map(([a,b])=>new THREE.Vector2(a*h,b*h));return tint(at(new THREE.LatheGeometry(p,8),x,y,z),c)}
export function chhatri(w,c,x,y,z,line='#f3e3cf'){const l=[box(w*1.15,.18,w*1.15,line,x,y+.09,z)],h=w*.62,o=w*.42;
 for(const a of[-1,1])for(const b of[-1,1])l.push(cyl(.07*w/2,.085*w/2,h,line,x+a*o,y+.18+h/2,z+b*o,8));
 l.push(box(w*1.4,.1,w*1.4,line,x,y+.2+h,z),box(w*1.05,.2,w*1.05,c,x,y+.35+h,z),dome(w*.5,w*.5,c,x,y+.45+h,z),finial(w*.38,x,y+.43+h+w*.48,z));return l}
/** Smooth surface through elliptical rings, listed bottom to top: [y, rx, rz, cz, pleat]. a=0 faces +z. */
export function loft(R,seg=16,{a0=0,a1=Math.PI*2,pleats=14}={}){const P=[],U=[],I=[],W=seg+1;R.forEach(([y,rx,rz,cz=0,pl=0],j)=>{for(let i=0;i<=seg;i++){const a=a0+(a1-a0)*i/seg,k=1+pl*Math.sin(a*pleats);P.push(Math.sin(a)*rx*k,y,Math.cos(a)*rz*k+cz);U.push(i/seg,(y-R[0][0])/((R[R.length-1][0]-R[0][0])||1))}});
 for(let j=0;j<R.length-1;j++)for(let i=0;i<seg;i++){const p=j*W+i;I.push(p,p+1,p+W+1,p,p+W+1,p+W)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();
 if(Math.abs(a1-a0-Math.PI*2)<1e-6){const n=g.attributes.normal,a=new THREE.Vector3(),b=new THREE.Vector3();for(let j=0;j<R.length;j++){a.fromBufferAttribute(n,j*W);b.fromBufferAttribute(n,j*W+seg);a.add(b).normalize();n.setXYZ(j*W,...a);n.setXYZ(j*W+seg,...a)}}return g}
export const ell=(rx,ry,rz,c,x,y,z,n=12,m=9)=>tint(at(new THREE.SphereGeometry(1,n,m).scale(rx,ry,rz),x,y,z),c);
/** Vertex-coloured stone that floodlights warm up after dark without costing a real light. */
const glowU={value:0};export const lit=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85});lit.onBeforeCompile=s=>{s.uniforms.uGlow=glowU;s.fragmentShader='uniform float uGlow;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n totalEmissiveRadiance+=vColor.rgb*vec3(1.,.62,.3)*uGlow;')};
export const setGlow=k=>{glowU.value=k};
