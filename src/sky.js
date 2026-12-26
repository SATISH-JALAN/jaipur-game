import * as THREE from 'three'; import {lerp,clamp,smooth} from './util.js';
// Colours through the day: [hour, zenith, horizon, light, lightPower, fill, fogDensity]
const K=[[0,'#050a1e','#171c3a','#8fa5da',.42,.36,.0018],[4.2,'#060c22','#1a2042','#8fa5da',.4,.38,.004],[5.5,'#0b1330','#27304f','#8fa5da',.35,.42,.0085],[6.9,'#33497a','#c99a92','#ffb68a',.25,.75,.0125],[7.8,'#6d93bd','#f0cfae','#ffbd84',2.3,.95,.0062],[9.5,'#4f8ac4','#d5dfe0','#ffe3c0',3.4,1.2,.00135],[12.5,'#3a7cc4','#c2d8e6','#fff1dc',3.8,1.3,.00085],[15.8,'#4581bf','#dfd3b8','#ffdcaa',3.3,1.15,.00095],[17.4,'#4e659c','#f3a866','#ff9a52',2.2,.95,.0013],[18.1,'#2d3568','#de7259','#ff7a50',.3,.8,.0016],[18.9,'#141c47','#5b4168','#8fa5da',.3,.55,.0016],[20.5,'#070d26','#1f2446','#8fa5da',.42,.4,.0016],[24,'#050a1e','#171c3a','#8fa5da',.42,.36,.0018]]
 .map(k=>[k[0],new THREE.Color(k[1]),new THREE.Color(k[2]),new THREE.Color(k[3]),...k.slice(4)]);
const φ=26.92*Math.PI/180,REF=-21.3*Math.PI/180;let δ=REF,rise=7.36,set_=17.84,mist=1;
const GREY=new THREE.Color('#8d979e');
/** The colour table is written for January; other dates are stretched to their own sunrise and sunset. */
const warp=t=>t<rise?t/rise*7.36:t<12.6?7.36+(t-rise)/(12.6-rise)*5.24:t<set_?12.6+(t-12.6)/(set_-12.6)*5.24:17.84+(t-set_)/(24-set_)*6.16;
/** True sun direction for Jaipur on 14 January. +x is north, +z is east. */
export function sunDir(t,v){const h=(t-12.6)*Math.PI/12;return v.set(Math.cos(φ)*Math.sin(δ)-Math.sin(φ)*Math.cos(δ)*Math.cos(h),Math.sin(φ)*Math.sin(δ)+Math.cos(φ)*Math.cos(δ)*Math.cos(h),-Math.cos(δ)*Math.sin(h))}
export function makeSky(scene){
 const u={top:{value:new THREE.Color()},hor:{value:new THREE.Color()},sun:{value:new THREE.Vector3()},glow:{value:new THREE.Color()},t:{value:0},star:{value:0},moon:{value:new THREE.Vector3(.35,.62,.55).normalize()}};
 const dome=new THREE.Mesh(new THREE.SphereGeometry(1800,32,20),new THREE.ShaderMaterial({uniforms:u,side:THREE.BackSide,depthWrite:false,fog:false,vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform vec3 top,hor,sun,glow,moon;uniform float star,t;float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.71)))*43758.5);}
 void main(){vec3 n=normalize(d);float y=max(n.y,0.);vec3 c=mix(hor,top,pow(smoothstep(0.,.75,y),.62));float s=max(dot(n,sun),0.);
 c+=glow*(pow(s,6.)*.16+pow(s,60.)*.35+smoothstep(.99965,.9998,s)*9.);
 if(n.y>.015){vec2 w=n.xz/(n.y+.16)*vec2(1.1,2.3)+vec2(t*.004,0.);w+=.55*vec2(vn(w*1.7),vn(w*1.7+9.));float f=vn(w)*.5+vn(w*2.1+3.)*.26+vn(w*4.4+7.)*.14+vn(w*9.1)*.08;float d=smoothstep(.5,.86,f)*smoothstep(.02,.22,n.y);vec3 lc=mix(hor*1.08,vec3(max(hor.r,max(hor.g,hor.b)))*1.12,.35)+glow*(.05+.3*pow(s,5.));c=mix(c,lc,d*.62);}
 vec3 q=n*170.,i=floor(q);float r=h(i);c+=star*step(.9935,r)*smoothstep(.42,.05,length(fract(q)-.5))*(.3+1.6*h(i+3.))*smoothstep(.04,.3,n.y);
 float m=dot(n,moon);c+=star*(smoothstep(.99985,.9999,m)*vec3(1.5,1.45,1.3)+pow(max(m,0.),300.)*.12);gl_FragColor=vec4(c,1.);}`}));dome.frustumCulled=false;dome.renderOrder=-1;scene.add(dome);
 const sun=new THREE.DirectionalLight();sun.castShadow=true;sun.shadow.mapSize.set(3072,3072);Object.assign(sun.shadow.camera,{left:-62,right:62,top:48,bottom:-42,near:10,far:520});sun.shadow.bias=-.0004;sun.shadow.normalBias=.05;scene.add(sun,sun.target);
 const hemi=new THREE.HemisphereLight();scene.add(hemi);scene.fog=new THREE.FogExp2(0,0);const S=new THREE.Vector3(),ground=new THREE.Color('#a8754f');
 const center=new THREE.Vector3(0,4,8);return{rain:0,warp,season(d){const n=(d-Date.UTC(d.getUTCFullYear(),0,1))/864e5,m=d.getUTCMonth();δ=-23.44*Math.PI/180*Math.cos(6.28319*(n+10)/365);if(m===0&&d.getUTCDate()===14)δ=REF;const h=Math.acos(-Math.tan(φ)*Math.tan(δ))*12/Math.PI;rise=12.6-h;set_=12.6+h;mist=m<2||m>9?1:.25},sun,u,center,hemi,dome,set(t0){const t=warp(t0),r=this.rain;let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],f=clamp((t-a[0])/(b[0]-a[0])),m=j=>lerp(a[j],b[j],f);
  u.top.value.lerpColors(a[1],b[1],f);u.hor.value.lerpColors(a[2],b[2],f);sun.color.lerpColors(a[3],b[3],f);sunDir(t0,S);if(r){const g=GREY.clone().multiplyScalar(.12+.88*smooth(-.1,.25,S.y));u.top.value.lerp(g,r*.8);u.hor.value.lerp(g,r*.8)}u.sun.value.copy(S);
  const night=1-smooth(-.12,.03,S.y);u.star.value=smooth(.7,1,night);u.glow.value.copy(sun.color).multiplyScalar(smooth(-.14,.02,S.y));
  const day=S.y>-.015;sun.position.copy(day?S:u.moon.value);if(day)sun.position.y=Math.max(sun.position.y,.05);sun.position.normalize().multiplyScalar(220);sun.target.position.copy(center);sun.position.add(sun.target.position);
  sun.intensity=m(4)*(day?smooth(-.015,.09,S.y):smooth(.015,.16,-S.y))*(1-.82*r);hemi.intensity=m(5)*1.75;hemi.color.lerpColors(u.top.value,u.hor.value,.45).lerp(new THREE.Color('#ffffff'),.25*(1-night));hemi.groundColor.copy(ground).multiplyScalar(lerp(1.25,.12,night));
  scene.fog.color.copy(u.hor.value);scene.fog.density=(t<9.5?lerp(Math.min(m(6),.0018),m(6),mist):m(6))+r*.0035;u.glow.value.multiplyScalar(1-r*.9);return night}}}
