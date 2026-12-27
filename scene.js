import {makeDoc} from './doc.js';
import * as THREE from './node_modules/three/build/three.module.js';
import {EffectComposer} from './node_modules/three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from './node_modules/three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from './node_modules/three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from './node_modules/three/examples/jsm/postprocessing/OutputPass.js';
const W=1080,H=1920,out=document.getElementById('c'),g=out.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const meta=await (await fetch('./meta.json')).json();const S={};meta.forEach(m=>S[m.id]=m);
const ren=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});ren.setSize(W,H,false);ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.2;ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFSoftShadowMap;
const cam=new THREE.PerspectiveCamera(48,W/H,.1,2000);
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
const std=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.8,...o});
function mesh(s,geo,m,x=0,y=0,z=0){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;s.add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),sph=(r,n=16)=>new THREE.SphereGeometry(r,n,n),cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,n),cone=(r,h,n=4)=>new THREE.ConeGeometry(r,h,n);
const glowT=new THREE.CanvasTexture(canvas(128,128,x=>{const gr=x.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.3,'rgba(255,255,255,.4)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,128,128)}));
function sprite(s,color,size,x,y,z,op=1){const o=new THREE.Sprite(new THREE.SpriteMaterial({map:glowT,color,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false}));o.position.set(x,y,z);o.scale.setScalar(size);s.add(o);return o}
function sky(s,top,hor,sunC,dirv){const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new THREE.Color(top)},b:{value:new THREE.Color(hor)},c:{value:new THREE.Color(sunC)},d:{value:dirv.clone().normalize()},t:{value:0}},
 vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`uniform vec3 a,b,c,d;uniform float t;varying vec3 p;float h(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}float n(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 void main(){vec3 q=normalize(p);float y=max(q.y,0.);vec3 col=mix(b,a,pow(y,.5));vec2 u=q.xz/(y+.12)*1.6+t*.03;float cl=n(u)*.6+n(u*2.7)*.3+n(u*7.)*.1;col=mix(col,b*1.25+.08,smoothstep(.5,.85,cl)*smoothstep(0.,.25,y)*.8);float s=max(dot(q,d),0.);col+=c*(pow(s,700.)*3.+pow(s,12.)*.45);gl_FragColor=vec4(col,1.);}`});
 s.add(new THREE.Mesh(new THREE.SphereGeometry(900,32,16),m));return m.uniforms}
function lights(s,sunC,sunI,p,amb=1.1){s.add(new THREE.HemisphereLight(0xbfd8ff,0x4a3a28,amb));const l=new THREE.DirectionalLight(sunC,sunI);l.position.copy(p);l.castShadow=true;l.shadow.mapSize.set(2048,2048);const c=l.shadow.camera;c.left=c.bottom=-45;c.right=c.top=45;c.far=200;l.shadow.bias=-.0006;s.add(l);return l}
/* ---- un atoll : mer animée, îlots de sable, cocotiers, maisons ---- */
function atoll(o){const s=new THREE.Scene();s.fog=new THREE.Fog(o.hor,60,330);const sun=V(...o.sun);const sk=sky(s,o.top,o.hor,o.sunC,sun);lights(s,o.sunC,o.sunI,sun.clone().setLength(70),o.amb);
 const seaG=new THREE.PlaneGeometry(700,700,170,170).rotateX(-Math.PI/2),base=seaG.attributes.position.array.slice();
 const sea=mesh(s,seaG,std(o.sea,{roughness:.18,metalness:.45,flatShading:true,transparent:true,opacity:.9}),0,0,0);sea.castShadow=false;
 mesh(s,new THREE.PlaneGeometry(700,700).rotateX(-Math.PI/2),std(0x0c4a55),0,-4,0);
 const sand=std(0xe3cf9c),green=std(0x2f7a43,{flatShading:true}),trunk=std(0x6d5236),leaf=std(0x2f8a4a,{side:THREE.DoubleSide,emissive:0x0a2a14}),walls=[0xf2ece0,0x9fd0d8,0xe8a878,0xf0d070].map(c=>std(c)),roof=[0xb9483a,0x3d6f8f,0x8a8f99].map(c=>std(c,{roughness:.5,metalness:.2}));
 const lagoon=mesh(s,new THREE.CircleGeometry(33,64).rotateX(-Math.PI/2),std(0x2fc4bd,{roughness:.1,metalness:.2,transparent:true,opacity:.75,emissive:0x0a3a3a}),0,.12,0);lagoon.castShadow=false;
 const fronds=[],people=[];let k=0;
 function palm(x,y,z,h,i){let p=V(x,y,z);const lean=(hash(i)-.5)*.5;for(let j=0;j<5;j++){const q=V(x+lean*(j+1)*(j+1)*.09,y+(j+1)*h/5,z);const d=q.clone().sub(p),m=mesh(s,cyl(.11-j*.012,.14-j*.012,d.length(),7),trunk,0,0,0);m.position.copy(p).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());p=q}
  const c=new THREE.Group();c.position.copy(p);s.add(c);fronds.push(c);for(let a=0;a<8;a++){const f=new THREE.Group();f.rotation.y=a/8*TAU;c.add(f);for(let j=0;j<5;j++){const l=mesh(f,box(.42,.03,.55*(1-j*.15)),leaf,.25+j*.36,.18-j*j*.06,0);l.rotation.z=-j*.2}}}
 function house(x,y,z,a,i){const h=new THREE.Group();h.position.set(x,y,z);h.rotation.y=a;s.add(h);for(const dx of [-.55,.55])for(const dz of [-.45,.45])mesh(h,cyl(.07,.07,.4,6),trunk,dx,.2,dz);mesh(h,box(1.5,.8,1.2),walls[i%4],0,.8,0);const r=mesh(h,cone(1.2,.6),roof[i%3],0,1.5,0);r.rotation.y=Math.PI/4;r.scale.z=.85;mesh(h,box(.3,.5,.04),std(0x3a2a1c),0,.66,.62);mesh(h,box(.3,.28,.04),new THREE.MeshBasicMaterial({color:o.win}),.45,.9,.62)}
 /* 26 îlots en anneau ; le plus proche (angle 0) porte le village */
 for(let i=0;i<26;i++){const a=i/26*TAU,r=36+(hash(i)-.5)*3,x=Math.sin(a)*r,z=Math.cos(a)*r,big=i===0||i===13;if(!big&&hash(i+9)<.22)continue;
  const len=big?11:3+hash(i+1)*3.5,wid=big?3.6:1.4+hash(i+2);const il=mesh(s,cyl(1,1.16,.75,28),sand,x,.22,z);il.scale.set(len,1,wid);il.rotation.y=a;
  const gr=mesh(s,sph(1,10),green,x,.5,z);gr.scale.set(len*.7,.32,wid*.62);gr.rotation.y=a;
  const tx=Math.cos(a),tz=-Math.sin(a);for(let j=0;j<(big?16:5);j++){const u=(hash(k+j*3)-.5)*len*1.6,v=(hash(k+j*5)-.5)*wid*1.3;palm(x+tx*u+Math.sin(a)*v,.55,z+tz*u+Math.cos(a)*v,2.4+hash(k+j)*1.8,k+j)}
  for(let j=0;j<(big?11:(hash(i+4)<.4?2:0));j++){const u=(j/(big?10:1)-.5)*len*1.5,v=(j%2?1:-1)*wid*.3;house(x+tx*u+Math.sin(a)*v,.6,z+tz*u+Math.cos(a)*v,a+(j%2?0:Math.PI),j+i)}
  if(big)for(let j=0;j<14;j++){const p=new THREE.Group();s.add(p);mesh(p,new THREE.CapsuleGeometry(.16,.34,6,10),std([0xd7263d,0x2b6cb0,0xf6ad55,0x805ad5,0x38a169][j%5]),0,.5,0);mesh(p,sph(.15,12),std(0x8a5a3a),0,.95,0);p.userData={a,u:(j/13-.5)*len*1.5,x,z,tx,tz,j};people.push(p)}
  k+=20}
 const boats=[0,1,2,3,4].map(i=>{const b=new THREE.Group();s.add(b);mesh(b,box(.7,.3,2.2),walls[i%4],0,.15,0);mesh(b,cyl(.04,.04,1.4,6),trunk,0,.9,0);mesh(b,new THREE.ConeGeometry(.55,1.2,3),std(0xffffff),0,1.05,.2).scale.z=.12;return b});
 const glints=Array.from({length:140},(_,i)=>sprite(s,0xfff2cc,.6+hash(i),(hash(i+1)-.5)*130,.2,(hash(i+2)-.5)*130,.5));
 const birds=Array.from({length:14},(_,i)=>{const b=new THREE.Group();s.add(b);for(const d of [-1,1]){const w=mesh(b,box(.6,.03,.18),std(0xffffff),d*.3,0,0);w.userData.d=d}return b});
 function update(t,level=0,rough=1){sk.t.value=t;const P=seaG.attributes.position;for(let i=0;i<P.count;i++){const x=base[i*3],z=base[i*3+2];P.setY(i,(Math.sin(x*.19+t*1.5)*.16+Math.sin(z*.27-t*1.9+x*.07)*.14+Math.sin((x+z)*.7+t*3)*.05)*rough-.1)}P.needsUpdate=true;seaG.computeVertexNormals();
  sea.position.y=level;lagoon.position.y=level+.3;lagoon.visible=rough===1;
  fronds.forEach((c,i)=>{c.rotation.z=Math.sin(t*1.8+i)*.07*rough;c.rotation.x=Math.cos(t*1.4+i*2)*.05*rough});
  people.forEach(p=>{const u=p.userData,w=u.u+Math.sin(t*.45+u.j)*1.2;p.position.set(u.x+u.tx*w+Math.sin(u.a)*((u.j%3)-1)*.7,.55+Math.abs(Math.sin(t*5+u.j))*.05,u.z+u.tz*w+Math.cos(u.a)*((u.j%3)-1)*.7)});
  boats.forEach((b,i)=>{const a=t*.05+i*1.3,r=12+i*4;b.position.set(Math.sin(a)*r,level+Math.sin(t*2+i)*.08,Math.cos(a)*r);b.rotation.y=a+Math.PI/2;b.rotation.z=Math.sin(t*1.7+i)*.08});
  glints.forEach((q,i)=>{q.position.y=level+.15;q.material.opacity=.5*Math.max(0,Math.sin(t*2.5+i*7))});
  birds.forEach((b,i)=>{const a=t*.18+i*.5,r=16+i*1.4;b.position.set(Math.sin(a)*r,7+hash(i)*5+Math.sin(t+i),Math.cos(a)*r+12);b.rotation.y=a+Math.PI/2;b.children.forEach(w=>w.rotation.z=w.userData.d*Math.sin(t*9+i)*.5)})}
 return {s,update}}
const day=atoll({top:0x2f78c8,hor:0xbfe3f2,sunC:0xfff1d0,sunI:2.4,amb:1.2,sea:0x1583a0,sun:[-.5,.55,.6],win:0x35506a});
const dusk=atoll({top:0x1c2250,hor:0xd9785a,sunC:0xffab60,sunI:2.2,amb:.9,sea:0x1d4e6e,sun:[.55,.12,-.8],win:0xffc46a});
const storm=atoll({top:0x141c2c,hor:0x55667a,sunC:0xa8c0e0,sunI:1.3,amb:1.1,sea:0x1c4a5a,sun:[.3,.5,.4],win:0xffc46a});
/* ---- la Terre côté Pacifique ---- */
const globeS=new THREE.Scene();globeS.background=new THREE.Color(0x02040b);const tl=new THREE.TextureLoader(),dayT=await tl.loadAsync('./day.jpg'),cloudT=await tl.loadAsync('./clouds.jpg');dayT.colorSpace=THREE.SRGBColorSpace;
const ll=(lon,lat,r)=>{const a=(lon+180)/360*TAU,b=(90-lat)/180*Math.PI;return V(-Math.cos(a)*Math.sin(b)*r,Math.cos(b)*r,Math.sin(a)*Math.sin(b)*r)};
mesh(globeS,sph(10,96),std(0xffffff,{map:dayT,roughness:.9}),0,0,0);const clouds=mesh(globeS,sph(10.12,96),std(0xffffff,{alphaMap:cloudT,transparent:true,opacity:.55,depthWrite:false}),0,0,0);
globeS.add(new THREE.HemisphereLight(0x9fc0ff,0x10142a,1.1));{const l=new THREE.DirectionalLight(0xffffff,1.6);l.position.copy(ll(150,10,40));globeS.add(l)}
for(let i=0;i<900;i++){const v=V(hash(i)-.5,hash(i+.3)-.5,hash(i+.7)-.5).setLength(200+hash(i+1)*200);sprite(globeS,0xbfd4ff,.7+hash(i+2)*1.2,v.x,v.y,v.z,.8)}
const TUV=ll(178.5,-8,10.2);const pin=sprite(globeS,0xff2d55,.9,TUV.x,TUV.y,TUV.z);const rings=[0,1,2].map(()=>{const m=mesh(globeS,new THREE.TorusGeometry(.5,.025,8,48),new THREE.MeshBasicMaterial({color:0xff2d55,transparent:true}),TUV.x,TUV.y,TUV.z);m.lookAt(TUV.clone().multiplyScalar(2));return m});
/* ---- nation numérique : les îles redessinées en lumière ---- */
const digi=new THREE.Scene();digi.background=new THREE.Color(0x030716);digi.fog=new THREE.Fog(0x030716,30,120);
{const gd=new THREE.GridHelper(200,100,0x1fb6ff,0x123a6a);digi.add(gd)}
const wire=new THREE.MeshBasicMaterial({color:0x38d6ff,wireframe:true}),wire2=new THREE.MeshBasicMaterial({color:0xff4d8d,wireframe:true}),blocks=[];
for(let i=0;i<22;i++){const a=i/22*TAU,x=Math.sin(a)*14,z=Math.cos(a)*14;const il=mesh(digi,cyl(2,2.4,.6,12),wire,x,.3,z);il.scale.x=1.2+hash(i);for(let j=0;j<4;j++){const h=mesh(digi,j%2?cone(.55,1.1,4):box(.8,.8,.8),j%3?wire:wire2,x+(hash(i*4+j)-.5)*3,1.2+hash(j+i)*.4,z+(hash(i+j*9)-.5)*2);blocks.push(h)}}
const bits=Array.from({length:520},(_,i)=>sprite(digi,i%5?0x38d6ff:0xff4d8d,.18+hash(i)*.25,(hash(i+1)-.5)*46,0,(hash(i+2)-.5)*46,.9));
/* ---- rendu ---- */
function label(s,y,size,color,from,t){if(t<from)return;const k=sm((t-from)/.2);g.save();g.translate(540,y);g.scale(lerp(1.8,1,k),lerp(1.8,1,k));g.globalAlpha=k;g.font=`900 ${size}px Mont`;const w=g.measureText(s).width;if(w>960)g.scale(960/w,960/w);txt(s,0,0,size,color);g.restore()}
function txt(s,x,y,size,color){g.font=`900 ${size}px Mont`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=size*.17;g.strokeStyle='#07080d';g.strokeText(s,x,y);g.fillStyle=color;g.fillText(s,x,y)}
const words=meta.flatMap(m=>m.words.map(w=>({...w,end:m.a+m.d})));const groups=[];{let cur=[];words.forEach((w,i)=>{cur.push(w);const n=words[i+1];if(cur.length===3||/[.?!:]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>12||!n||n.end!==w.end){groups.push(cur);cur=[]}})}
function captions(t){let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i][0].t<=t+.03)gi=i;if(gi<0)return;const G=groups[gi];if(t>G[G.length-1].end+.3)return;const Ws=G.map(c=>c.w.toUpperCase());let size=88;g.font=`900 ${size}px Mont`;const gap=24;const tot=()=>Ws.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(Ws.length-1);let tw=tot();if(tw>920){size*=920/tw;g.font=`900 ${size}px Mont`;tw=tot()}
 const k=sm((t-G[0].t)/.09);g.save();g.translate(W/2,1420);g.scale(lerp(.8,1,k),lerp(.8,1,k));let x=-tw/2,on=0;G.forEach((c,i)=>{if(t+.03>=c.t)on=i});G.forEach((c,i)=>{g.font=`900 ${size}px Mont`;const w=g.measureText(Ws[i]).width;if(i===on){g.fillStyle='#ff2d55';g.beginPath();g.roundRect(x-13,-size*.66,w+26,size*1.3,18);g.fill()}txt(Ws[i],x+w/2,0,size,i===on?'#fff':'#ffe45c');x+=w+gap});g.restore()}
const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
const comp=new EffectComposer(ren,rt),pass=new RenderPass(day.s,cam),bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.45,.5,.86);comp.addPass(pass);comp.addPass(bloom);comp.addPass(new OutputPass());
const vign=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,500,W/2,H/2,1220);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,4,.7)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const look=(p,l,fov=48)=>{cam.position.copy(p);cam.fov=fov;cam.lookAt(l);cam.updateProjectionMatrix()};
/* plans : [départ, arrivée, visée départ, visée arrivée] ; le village est sur l'îlot z = +36 */
const P={air:[V(0,52,88),V(10,36,66),V(0,0,4),V(2,0,10)],high:[V(-20,90,30),V(10,74,44),V(0,0,0),V(0,0,4)],
 village:[V(13,3.6,45),V(5,2.6,43),V(-2,1.2,36),V(-4,1.2,35)],street:[V(-13,3.6,43),V(-5,3.2,42),V(1,1.2,35),V(7,1.2,35)],shore:[V(2,1.5,50),V(0,1.8,46),V(0,1.2,36),V(0,1.4,34)],
 side:[V(30,6,52),V(20,4.5,50),V(2,1,34),V(0,1,32)],lagoon:[V(0,7,12),V(0,4.5,20),V(0,1,36),V(0,1.4,36)]};
const at=(id,w)=>{const x=S[id].words.find(x=>x.w.toLowerCase().replace(/[.,?!:]/g,'').startsWith(w.toLowerCase()));return (x||S[id].words[0]).t};
/* [scène, mot qui ouvre le plan, décor, mouvement, niveau de la mer] */
const L=[['hook',null,day,'air',0],['hook','mer',storm,'shore',[0,1.0]],['hook',"C'est",day,'village',0],
 ['where',null,'globe'],['where','entre','globe2'],['size',null,day,'high',0],['low',null,day,'shore',0],['low','Le',day,'side',0],
 ['capital',null,day,'street',0],['capital','sur',day,'air',0],['capital','Ici',day,'shore',0],['rise',null,dusk,'shore',[0,.45]],['rise','Selon',dusk,'village',.3],['rise','Une',dusk,'side',.45],
 ['flood',null,storm,'street',[.4,1]],['flood','Et',storm,'village',.95],['future',null,storm,'air',[.4,1.1]],['future','pourrait',storm,'shore',[.9,1.4]],
 ['century',null,storm,'side',1.15],['century','plus',storm,'street',1.2],['treaty',null,dusk,'lagoon',.2],['treaty','Chaque',day,'air',0],
 ['ballot',null,dusk,'village',.1],['ballot','La',dusk,'shore',.1],['stay',null,day,'village',0],['stay','Sur',day,'side',0],['stay','Car',dusk,'street',0],['stay','ancêtres',dusk,'lagoon',0],
 ['law',null,dusk,'air',.3],['law','même',storm,'high',[.4,1.5]],['digital',null,'digi'],['digital','recréant','digi2'],['tv',null,'digi'],['tv','appartiennent',day,'lagoon',0],
 ['end',null,dusk,'side',.1],['end','qui',dusk,'air',.1],['end','même','globe2']];
const shots=L.map(([id,w,set,mv,lv])=>({a:w?at(id,w)-.06:S[id].a,set,mv,lv,id})).sort((a,b)=>a.a-b.a);shots.forEach((s,i)=>s.b=shots[i+1]?.a??meta[meta.length-1].b);
function view(t,sh){const q=clamp((t-sh.a)/Math.max(.1,sh.b-sh.a)),k=q*.5+sm(q)*.5;
 if(typeof sh.set==='string'){
  if(sh.set.startsWith('globe')){pass.scene=globeS;bloom.strength=.6;clouds.rotation.y=t*.008;const near=sh.set==='globe2';const p=ll(lerp(near?170:192,near?176:172,k),near?-14:6,lerp(near?22:34,near?19:27,k));look(p,near?TUV.clone().multiplyScalar(.6):V(0,0,0),44);
   pin.scale.setScalar(.8+Math.sin(t*6)*.15);rings.forEach((r,i)=>{const u=(t*.7+i/3)%1;r.scale.setScalar(.4+u*2.2);r.material.opacity=1-u})}
  else{pass.scene=digi;bloom.strength=1.1;const a=t*.16+(sh.set==='digi2'?2:0),r=sh.set==='digi2'?lerp(21,16,k):lerp(34,27,k);look(V(Math.sin(a)*r,sh.set==='digi2'?5:13,Math.cos(a)*r),V(0,1,0),50);
   blocks.forEach((b,i)=>{b.rotation.y=t*.7+i;b.position.y=1.2+Math.sin(t*1.5+i)*.3});bits.forEach((s,i)=>s.position.y=(hash(i+5)*14+t*(.8+hash(i+6)*1.6))%14)}
 }else{pass.scene=sh.set.s;bloom.strength=.38;const lv=Array.isArray(sh.lv)?lerp(sh.lv[0],sh.lv[1],sm(q)):sh.lv;sh.set.update(t,lv,sh.set===storm?2.2:1);const [p0,p1,l0,l1]=P[sh.mv];look(p0.clone().lerp(p1,k),l0.clone().lerp(l1,k),sh.mv==='high'?52:48)}
 comp.render();g.drawImage(ren.domElement,0,0);g.drawImage(vign,0,0)}
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
ev(.05,'slam',.8);ev(at('hook','mer'),'wave',1);ev(at('hook','Tuvalu'),'ping',.8);ev(S.where.a,'riser',.7);ev(S.low.a,'wave',.6);ev(S.capital.a,'birds',.8);ev(at('rise','monte'),'low',1);ev(at('rise','quinze'),'boom',.6);
ev(S.flood.a,'rain',1);ev(at('flood','inondent'),'wave',1);ev(at('future','pourrait'),'wave',1);ev(at('future','marée'),'low',.8);ev(at('century','cent'),'heart',1);ev(at('treaty','accord'),'slam',.6);ev(at('ballot','tirage'),'rattle',.8);
ev(at('stay','renforce'),'door',.7);ev(at('law','Constitution'),'slam',.8);ev(at('law','disparaissent'),'low',1);ev(at('digital','numérique'),'tv',1);ev(at('digital','virtuel'),'riser',.7);ev(at('tv','argent'),'ping',1);ev(at('end','terre'),'wave',1);
const DOC=await makeDoc(g,meta,[
 {id:'where',word:'entre',type:'map',title:'OÙ EST TUVALU ?',center:[160,-18],zoom:17,focus:['Australia'],pins:[[[178.5,-8],'TUVALU'],[[137,-25],'AUSTRALIE']],dur:2.6},
 {id:'where',word:'11',type:'stat',value:11000,prefix:'≈ ',label:'habitants sur neuf petites îles'},
 {id:'size',word:'26',type:'stat',value:26,unit:'KM²',label:'toutes les terres réunies'},
 {id:'low',word:'deux',type:'bars',title:'AU-DESSUS DE LA MER',items:[['Sol, en moyenne',2,'≈ 2 m'],['Point le plus haut',5,'moins de 5 m']]},
 {id:'rise',word:'quinze',type:'stat',value:15,prefix:'+ ',unit:'CM',label:'de mer en plus en 30 ans, selon la NASA',title:'LA MER MONTE'},
 {id:'rise',word:'demie',type:'bars',title:'PLUS VITE QU’AILLEURS',items:[['Moyenne mondiale',10,'× 1'],['Tuvalu',15,'× 1,5']],dur:2.8},
 {id:'future',word:'2050',type:'timeline',title:'SELON LA NASA',items:[['2023','+ 15 cm en 30 ans'],['2050','Sous la marée haute ?'],['2100','Plus de 100 jours inondés ?']],on:1,dur:3},
 {id:'century',word:'cent',type:'stat',value:100,prefix:'+ ',unit:'JOURS',label:'d’inondation par an à la fin du siècle, sans nouvelles protections'},
 {id:'treaty',word:'280',type:'stat',value:280,label:'personnes par an peuvent s’installer en Australie',title:'L’ACCORD DE 2023'},
 {id:'ballot',word:'8',type:'stat',value:8000,prefix:'+ ',label:'inscrits au premier tirage au sort',title:'2025'}
],{particles:'dust',reframe:false});
E.push(...DOC.events);
const END=meta[meta.length-1].b,COVER=END-.2;
window.info={cuts:DOC.cuts(shots.map(s=>s.a)),end:END,events:E};
function frame(t){if(t>=COVER){view(at('end','qui')+.8,shots.find(s=>s.id==='hook'));DOC.cover([['TUVALU',250,'#ffd23f'],['LE PAYS QUE LA MER',100,'#fff'],['MENACE',180,'#fff']]);return}
 let sh=shots[0];for(const s of shots)if(t>=s.a-1e-4)sh=s;view(t,sh);const since=t-sh.a;
 if(sh.id==='hook')label('TUVALU',360,230,'#ffd23f',at('hook','Tuvalu'),t);if(sh.id==='digital')label('NATION NUMÉRIQUE',430,110,'#38d6ff',at('digital','numérique'),t);if(sh.id==='tv')label('.TV',560,330,'#ffd23f',at('tv','point'),t);if(sh.id==='law')label('UN PAYS SANS TERRE ?',430,100,'#fff',at('law','même'),t);
 if(since<.16&&sh.a>0){g.fillStyle=`rgba(255,255,255,${.35*(1-since/.16)})`;g.fillRect(0,0,W,H)}
 DOC.draw(t);captions(t)}
window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.93)};
window.ready=true;
