import {makeDoc} from './doc.js';
import * as THREE from './node_modules/three/build/three.module.js';
import {feature} from './node_modules/topojson-client/src/index.js';
const W=1080,H=1920,out=document.getElementById('c'),g=out.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const meta=await (await fetch('./meta.json')).json();
const atlas=await (await fetch('./node_modules/world-atlas/countries-50m.json')).json();
const feats=feature(atlas,atlas.objects.countries).features;
const polys=f=>f.geometry?(f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).map(p=>p[0]):[];
const byName=n=>feats.filter(f=>f.properties.name===n).flatMap(polys);
const allR=feats.flatMap(polys);
function pathR(x,rings,P){x.beginPath();for(const r of rings){r.forEach((p,i)=>{const [a,b]=P(p);i&&Math.abs(p[0]-r[i-1][0])<180?x.lineTo(a,b):x.moveTo(a,b)})}}
const load=u=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=u});
const relief=await load('shadedrelief.jpg'),topo=await load('etopo1.jpg');
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
function tex(c){const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const ren=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});ren.setSize(W,H,false);ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.1;
const cam=new THREE.PerspectiveCamera(48,W/H,.1,900);
const MC={};const lam=(c,o)=>o?new THREE.MeshLambertMaterial({color:c,flatShading:true,...o}):(MC[c]||=new THREE.MeshLambertMaterial({color:c,flatShading:true}));
const bas=(c,o={})=>new THREE.MeshBasicMaterial({color:c,...o});
function mesh(s,geo,m,x=0,y=0,z=0){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);s.add(o);return o}
const GC={};const box=(a,b,c)=>GC['b'+[a,b,c]]||=new THREE.BoxGeometry(a,b,c),cyl=(a,b,c,n=8)=>GC['c'+[a,b,c,n]]||=new THREE.CylinderGeometry(a,b,c,n),sph=(r,n=10)=>GC['s'+[r,n]]||=new THREE.SphereGeometry(r,n,Math.max(6,n-2)),cone=(r,h,n=6)=>GC['o'+[r,h,n]]||=new THREE.ConeGeometry(r,h,n);
const glowT=tex(canvas(128,128,x=>{const gr=x.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.3,'rgba(255,255,255,.45)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,128,128)}));
function sprite(s,color,size,x=0,y=0,z=0,op=1,add=true){const o=new THREE.Sprite(new THREE.SpriteMaterial({map:glowT,color,transparent:true,opacity:op,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,depthWrite:false}));o.scale.setScalar(size);o.position.set(x,y,z);s.add(o);return o}
function sky(top,mid,bot){return tex(canvas(4,512,x=>{const gr=x.createLinearGradient(0,0,0,512);gr.addColorStop(0,top);gr.addColorStop(.55,mid);gr.addColorStop(1,bot);x.fillStyle=gr;x.fillRect(0,0,4,512)}))}
function scene(top,mid,bot,fogN,fogF,amb=1.5,sunC=0xfff0d8,sunI=2.3){const s=new THREE.Scene();s.background=sky(top,mid,bot);if(fogN)s.fog=new THREE.Fog(new THREE.Color(mid),fogN,fogF);s.hemi=new THREE.HemisphereLight(0xcfe2ff,0x35301f,amb);s.add(s.hemi);s.sun=new THREE.DirectionalLight(sunC,sunI);s.sun.position.set(-14,22,10);s.add(s.sun);return s}
/* ---- props ---- */
function soldier(s,x,z,o={}){const g_=new THREE.Group();s.add(g_);g_.position.set(x,0,z);const u=o.coat||0x55632f,legs=[];
 for(const k of [-.17,.17]){const l=new THREE.Group();l.position.set(k,.95,0);g_.add(l);mesh(l,cyl(.13,.11,.95),lam(o.pants||0x46512a),0,-.47,0);mesh(l,box(.22,.14,.36),lam(0x221a12),0,-.93,.07);legs.push(l)}
 mesh(g_,box(.62,.8,.36),lam(u),0,1.38,0);mesh(g_,sph(.25),lam(o.skin||0xd9a57a),0,2.04,0);
 if(o.helmet!==false){const h=mesh(g_,new THREE.SphereGeometry(.31,12,8,0,TAU,0,Math.PI/2),lam(0x3b4a27),0,2.1,0);mesh(g_,cyl(.33,.33,.05,12),lam(0x33401f),0,2.1,0)}else mesh(g_,sph(.27),lam(o.hair||0x3a2616),0,2.14,-.05);
 const arms=[];for(const k of [-.4,.4]){const a=new THREE.Group();a.position.set(k,1.68,0);g_.add(a);mesh(a,cyl(.09,.08,.7),lam(u),0,-.34,0);mesh(a,sph(.09,8),lam(o.skin||0xd9a57a),0,-.72,0);arms.push(a)}
 if(o.pack!==false)mesh(g_,box(.5,.6,.26),lam(0x4a4a26),0,1.42,-.3);if(o.rifle)mesh(g_,box(.09,.1,1.15),lam(0x151515),.18,1.28,.35).rotation.set(-.2,-.5,0);
 g_.walk=(t,sp=6,am=.55)=>{legs[0].rotation.x=Math.sin(t*sp)*am;legs[1].rotation.x=-legs[0].rotation.x;arms[0].rotation.x=-legs[0].rotation.x*.6;arms[1].rotation.x=legs[0].rotation.x*.6};g_.arms=arms;return g_}
function person(s,x,z,coat,scale=1,hat=false){const p=soldier(s,x,z,{coat,pants:0x2b2b33,helmet:false,pack:false});p.scale.setScalar(scale);if(hat){mesh(p,cone(.55,.3,14),lam(0xd9bd7a),0,2.4,0)}return p}
function heli(s,x,y,z,sc=1){const h=new THREE.Group();s.add(h);h.position.set(x,y,z);h.scale.setScalar(sc);const m=lam(0x3a4429),d=lam(0x15170f);
 const b=mesh(h,sph(1,16),m);b.scale.set(1,.85,1.7);mesh(h,sph(.72,12),lam(0x8fc4e0),0,.05,1.15);mesh(h,cyl(.34,.13,3.4,8),m,0,.2,-2.9).rotation.x=Math.PI/2;mesh(h,box(.08,1.1,.55),m,0,.65,-4.5);
 const tr=new THREE.Group();h.add(tr);tr.position.set(.22,.5,-4.55);mesh(tr,box(.04,1.5,.12),d);mesh(tr,box(.04,.12,1.5),d);
 for(const k of [-.8,.8]){mesh(h,box(.1,.1,2.8),d,k,-1.15,.1);mesh(h,box(.07,.6,.07),d,k*.85,-.85,.6);mesh(h,box(.07,.6,.07),d,k*.85,-.85,-.5)}mesh(h,box(.05,.7,.9),d,.99,-.05,.1);
 const r=new THREE.Group();h.add(r);r.position.y=1.1;mesh(r,cyl(.08,.08,.4),d,0,-.1,0);mesh(r,box(7.6,.05,.3),d,0,.1,0);mesh(r,box(.3,.05,7.6),d,0,.1,0);const disc=mesh(r,new THREE.CircleGeometry(3.8,28),bas(0x222222,{transparent:true,opacity:.16,side:THREE.DoubleSide,depthWrite:false}),0,.1,0);disc.rotation.x=-Math.PI/2;
 h.spin=t=>{r.rotation.y=t*23;tr.rotation.x=t*31};return h}
function plane(s,sc=1,color=0x22262c){const p=new THREE.Group();s.add(p);const m=lam(color);mesh(p,cyl(.35,.35,5,10),m).rotation.x=Math.PI/2;mesh(p,cone(.35,.9,10),m,0,0,2.95).rotation.x=Math.PI/2;
 for(const k of [-1,1]){const w=mesh(p,box(3.6,.08,.9),m,k*1.9,0,.1);w.rotation.y=k*.42;mesh(p,cyl(.16,.16,.8),m,k*1.3,-.22,.5).rotation.x=Math.PI/2;mesh(p,cyl(.16,.16,.8),m,k*2.4,-.22,.05).rotation.x=Math.PI/2;mesh(p,box(1.3,.06,.5),m,k*.65,0,-2.2)}mesh(p,box(.08,1.2,.7),m,0,.6,-2.3);p.scale.setScalar(sc);return p}
function palms(s,n,place,leafC=0x2f7d3b){const tr=new THREE.InstancedMesh(cyl(.13,.22,1,6),lam(0x6b4a2b),n),lf=new THREE.InstancedMesh(new THREE.ConeGeometry(.42,2.6,4),lam(leafC,{}),n*7),d=new THREE.Object3D();tr.frustumCulled=lf.frustumCulled=false;s.add(tr,lf);
 for(let i=0;i<n;i++){const [x,z,y=0]=place(i),h=3+hash(i+5)*3.5;d.rotation.set((hash(i)-.5)*.16,0,(hash(i+1)-.5)*.16);d.position.set(x,y+h/2,z);d.scale.set(1,h,1);d.updateMatrix();tr.setMatrixAt(i,d.matrix);
  for(let k=0;k<7;k++){const a=k/7*TAU+hash(i+k),q=new THREE.Quaternion().setFromEuler(new THREE.Euler(0,-a,-Math.PI/2-.35-hash(i*7+k)*.25,'YZX'));d.quaternion.copy(q);const dir=V(0,1,0).applyQuaternion(q);d.position.set(x,y+h,z).addScaledVector(dir,1.15);d.scale.set(.9,1,.22);d.updateMatrix();lf.setMatrixAt(i*7+k,d.matrix)}}return lf}
function bushes(s,n,place,c=0x2b6433){const m=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0),lam(c,{}),n),d=new THREE.Object3D();m.frustumCulled=false;s.add(m);for(let i=0;i<n;i++){const [x,z]=place(i),k=.3+hash(i+9)*.8;d.position.set(x,k*.45,z);d.scale.set(k,k*.8,k);d.rotation.set(hash(i),hash(i+1)*3,0);d.updateMatrix();m.setMatrixAt(i,d.matrix)}return m}
function ground(s,color,size=300,y=0,bump=.25){const q=new THREE.PlaneGeometry(size,size,80,80);q.rotateX(-Math.PI/2);const a=q.attributes.position;for(let i=0;i<a.count;i++)a.setY(i,y+hash(i)*bump);q.computeVertexNormals();return mesh(s,q,lam(color,{}))}
function rain(s,n=900){const p=new Float32Array(n*6);const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(p,3));const l=new THREE.LineSegments(b,new THREE.LineBasicMaterial({color:0xbcd8ee,transparent:true,opacity:.5}));l.frustumCulled=false;s.add(l);
 l.fall=t=>{for(let i=0;i<n;i++){const x=(hash(i)-.5)*40,z=(hash(i+1)-.5)*40,y=14-((hash(i+2)*14+t*22)%14);p.set([x,y,z,x-.08,y+.7,z],i*6)}b.attributes.position.needsUpdate=true};return l}
const wrap=(v,a,b)=>a+((v-a)%(b-a)+(b-a))%(b-a);
function txt(s,x,y,size,color='#fff',stroke=true,a='center'){g.font=`900 ${size}px Mont`;g.textAlign=a;g.textBaseline='middle';if(stroke){g.lineJoin='round';g.lineWidth=size*.17;g.strokeStyle='#07080d';g.strokeText(s,x,y)}g.fillStyle=color;g.fillText(s,x,y)}
function big(u,s,y,size,color='#ffd23f'){if(u<0)return;const k=sm(u/.14);g.save();g.translate(W/2,y);g.scale(lerp(2.6,1,k),lerp(2.6,1,k));g.rotate((1-k)*-.14);g.globalAlpha=k;g.font=`900 ${size}px Mont`;const m=g.measureText(s).width;if(m>980)g.scale(980/m,980/m);txt(s,0,0,size,color);g.restore()}
function disc(x,y,r,fill){g.beginPath();g.arc(x,y,r,0,TAU);g.fillStyle=fill;g.fill()}
function rr(x,y,w,h,r,fill){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=fill;g.fill()}
function bg(c0,c1){const gr=g.createRadialGradient(W/2,H*.42,60,W/2,H*.42,1250);gr.addColorStop(0,c0);gr.addColorStop(1,c1);g.fillStyle=gr;g.fillRect(0,0,W,H)}
function rays(t,c){g.save();g.translate(W/2,820);g.rotate(t*.25);g.fillStyle=c;for(let i=0;i<18;i++){g.rotate(TAU/18);g.beginPath();g.moveTo(0,0);g.lineTo(1500,-90);g.lineTo(1500,90);g.fill()}g.restore()}
/* ===== helpers ===== */
function look(p,l){cam.position.copy(p);cam.lookAt(l)}
function path(u,d,p0,p1,l0,l1=l0){const q=sm(u/d)*.5+clamp(u/d)*.5;look(p0.clone().lerp(p1,q),l0.clone().lerp(l1,q))}
function r3(s){ren.render(s,cam);g.drawImage(ren.domElement,0,0)}
/* ===== TIMING: cuts fall on word starts ===== */
const S={};meta.forEach(m=>S[m.id]=m);
const clean=s=>s.toLowerCase().replace(/[.,?!: ]/g,'');
const at=(id,w,n=0)=>{const l=S[id].words.filter(x=>clean(x.w).startsWith(clean(w)));return (l[n]||S[id].words[0]).t};
/* ===== ET SI TU ÉTAIS UN ENFANT À GAZA ? ===== */
const conc=[0xcfc3ab,0xbdae92,0xd9cfba,0xa99c86,0xc7b8a0],canv=[0xd8d0bc,0x8fa0b0,0xb9a98c,0x6f86a8];
function kid(s,x,z,coat=0xb4523a,sc=.66){const p=person(s,x,z,coat,sc);return p}
function tent(s,x,z,sc=1,i=0){const t_=new THREE.Group();s.add(t_);t_.position.set(x,0,z);t_.scale.setScalar(sc);t_.rotation.y=(hash(i)-.5)*.5;const m=lam(canv[i%4],{side:THREE.DoubleSide});for(const k of [-1,1]){const p=mesh(t_,box(2.3,.06,3),m,k*.75,1.05,0);p.rotation.z=-k*.95}const tri=new THREE.BufferGeometry();tri.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1.4,0,-1.5,1.4,0,-1.5,0,2,-1.5]),3));tri.computeVertexNormals();mesh(t_,tri,lam(canv[(i+1)%4],{side:THREE.DoubleSide}));for(const k of [-1,1])mesh(t_,box(.06,2.1,.06),lam(0x5a4632),0,1.05,k*1.5);return t_}
function block(s,x,z,i,broken){const b=new THREE.Group();s.add(b);b.position.set(x,0,z);const h=3+hash(i)*6,w=3+hash(i+1)*2,m=lam(conc[i%5]);mesh(b,box(w,h,w),m,0,h/2,0);for(let f=1;f<h-.6;f+=1.3)for(const k of [-.9,0,.9]){mesh(b,box(.5,.7,.05),bas(hash(i+f*7+k*3)<(broken?0:.12)?0xffd27a:0x23201f),k*w/3.2,f,w/2+.02);mesh(b,box(.05,.7,.5),bas(0x23201f),(x<0?1:-1)*(w/2+.02),f,k*w/3.2)}
 if(broken){for(let j=0;j<7;j++){const c=mesh(b,box(.5+hash(i+j)*1.6,.25+hash(i+j+3),.5+hash(i+j+5)*1.4),m,(hash(i+j+7)-.5)*w,h+hash(j)*.4,(hash(i+j+9)-.5)*w);c.rotation.set(hash(j+i),hash(j+2),hash(j+4)-.5)}for(let j=0;j<4;j++)mesh(b,box(.06,1.4+hash(j),.06),lam(0x3a2a22),(hash(i+j+11)-.5)*w,h+.6,(hash(i+j+13)-.5)*w).rotation.z=hash(j+i)-.5}return b}
function rubble(s,n,place){const m=new THREE.InstancedMesh(box(1,1,1),lam(0x9d9486,{}),n),d=new THREE.Object3D();m.frustumCulled=false;s.add(m);for(let i=0;i<n;i++){const [x,z]=place(i),k=.15+hash(i+9)*.8;d.position.set(x,k*.3,z);d.scale.set(k,k*.6,k*.8);d.rotation.set(hash(i)*3,hash(i+1)*3,hash(i+2));d.updateMatrix();m.setMatrixAt(i,d.matrix)}}
/* city */
function makeCity(night){const s=night?scene('#060a1c','#1a2040','#0a0c14',35,130,.75,0x8fa6d8,.9):scene('#6f93b8','#d8c6a4','#77674f',50,190,1.7,0xffe2b8,2.3);ground(s,0x8d8170,300,0,.15);mesh(s,box(7,.1,120),lam(0x5d5850,{}),0,.12,0);
 for(let i=0;i<13;i++)for(const sd of [-1,1]){const n=i*2+(sd>0);block(s,sd*(7+hash(n+30)*1.5),16-i*6.4,n,!night?hash(n+4)<.75:hash(n+4)<.45)}
 for(let i=0;i<30;i++)block(s,(i%2?1:-1)*(15+hash(i+60)*18),12-hash(i+61)*85,i+70,hash(i+62)<.5);rubble(s,420,i=>[(i%2?1:-1)*(2.2+hash(i)*5),18-hash(i+1)*85]);return s}
const cityD=makeCity(false),cityN=makeCity(true);
const walkers=[];for(let i=0;i<14;i++)walkers.push(i%3?person(cityD,(hash(i)-.5)*5,10-i*4,[0x5b6b7a,0x7a5a48,0x55603a][i%3],.95):kid(cityD,(hash(i)-.5)*5,10-i*4,0x8a3f46));
function walk(t){walkers.forEach((p,i)=>{p.rotation.y=i%2?0:Math.PI;p.position.z=wrap(10-i*4+(i%2?1:-1)*t*.9,-45,12);p.walk(t+i,4,.4)})}
const lights=[];for(let i=0;i<5;i++)lights.push(sprite(cityN,0xffb060,30,(hash(i+90)-.5)*70,8+hash(i+91)*16,-70-hash(i+92)*20,0));
const smoke=[];for(let i=0;i<90;i++)smoke.push(sprite(cityD,[0x6b625a,0x8a8078,0x4e4844][i%3],1,0,0,0,0,false));
function puffs(t,a){smoke.forEach((p,i)=>{const c=i%3,u=(t*.12+hash(i))%1;p.position.set([-13,11,-4][c]+(hash(i+1)-.5)*3+u*5,4+u*22,[-38,-30,-60][c]+(hash(i+2)-.5)*3);p.scale.setScalar(2+u*9);p.material.opacity=a*.6*(1-u)})}
function flashes(t){lights.forEach((l,i)=>{const u=(t*.55+hash(i+5))%1;l.material.opacity=u<.16?(1-u/.16)*.85:0})}
const stn=scene('#050920','#141b3a','#080a12',0,0,1,0x8fa6d8,.8);{const p=new Float32Array(1500*3);for(let i=0;i<1500;i++)p.set([(hash(i)-.5)*300,8+hash(i+1)*140,-90-hash(i+2)*60],i*3);const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(p,3));stn.add(new THREE.Points(b,new THREE.PointsMaterial({color:0xdfe6ff,size:.55})))}for(let i=0;i<26;i++)block(stn,(i-13)*5.5+hash(i)*2,-45-hash(i+1)*12,i+5,hash(i+2)<.5);ground(stn,0x14141a,300,0,.2);
/* bedroom at night: the child lies on a mattress, dressed, shoes beside */
const rm=scene('#0b1024','#141a33','#0a0b12',0,0,.95,0x8fa6ff,.7);
mesh(rm,box(12,.2,12),lam(0x5a4638),0,-.1,0);mesh(rm,box(12,7,.2),lam(0x76839c),0,3.5,-4);mesh(rm,box(.2,7,12),lam(0x67728c),-5,3.5,0);mesh(rm,box(.2,7,12),lam(0x67728c),5,3.5,0);
const win=mesh(rm,box(3,2.4,.05),bas(0x1c2a55),1.4,3.8,-3.86);for(const [w,h,x,y] of [[3.3,.14,1.4,5.05],[3.3,.14,1.4,2.55],[.14,2.6,-.17,3.8],[.14,2.6,2.97,3.8],[.1,2.4,1.4,3.8]])mesh(rm,box(w,h,.14),lam(0xcfc6b4),x,y,-3.82);
for(let i=0;i<30;i++)mesh(rm,box(.05,.05,.02),bas(0xdfe6ff),.1+hash(i)*2.6,3+hash(i+1)*1.9,-3.82);
mesh(rm,box(2.2,.4,4),lam(0xb9aa90),-1,.2,-.6);mesh(rm,box(1.5,.28,.8),lam(0xeae4d4),-1,.55,-2.1);
const child=new THREE.Group();rm.add(child);child.position.set(-1,.62,-.3);mesh(child,sph(.36,16),lam(0xc99470),0,.18,-1.55);mesh(child,new THREE.SphereGeometry(.39,16,10,0,TAU,0,Math.PI*.6),lam(0x2a1a10),0,.24,-1.62).rotation.x=-.7;mesh(child,box(.85,.42,1.1),lam(0xb4523a),0,.08,-.65);for(const k of [-.55,.55])mesh(child,cyl(.12,.11,1.05),lam(0xb4523a),k,.06,-.6).rotation.x=Math.PI/2;for(const k of [-.22,.22]){mesh(child,cyl(.17,.14,1.3),lam(0x34425c),k,.05,.55).rotation.x=Math.PI/2;mesh(child,sph(.15),lam(0xe6e0d2),k,.05,1.25)}
function shoes(s,x,z){for(const k of [-.22,.22]){mesh(s,box(.3,.2,.6),lam(0xd8d0c0),x+k,.15,z);mesh(s,box(.32,.08,.66),lam(0x8a3a2a),x+k,.04,z)}}shoes(rm,.9,.8);
const lamp=sprite(rm,0xffa040,2.6,2.6,1.1,-2,.7);mesh(rm,cyl(.18,.22,.5),lam(0x8a7a50),2.6,.25,-2);const wfl=sprite(rm,0xffb060,6,1.4,3.8,-3.7,0);
function room(t){const u=(t*.42)%1;const f=u<.12?1-u/.12:0;wfl.material.opacity=f;win.material.color.set(0x1c2a55).lerp(new THREE.Color(0xffa860),f);lamp.material.opacity=.55+.15*Math.sin(t*8)}
/* tent camp by the sea */
function makeCamp(mood){const night=mood==='night',wet=mood==='rain';const s=night?scene('#070b1e','#222a48','#101014',30,110,.9,0x9ab0e0,.9):wet?scene('#48566a','#8b95a2','#4c4840',30,110,1.6,0xc8d4e8,1.2):scene('#5b93c8','#eed9b0','#8a7250',50,180,1.8,0xffdca8,2.4);ground(s,wet?0x6f604a:0xb99f74,300,0,.2);mesh(s,box(300,.1,60),new THREE.MeshPhongMaterial({color:wet?0x3f5260:0x2a6f96,shininess:70}),0,.15,-95);
 let n=0;for(let r=0;r<12;r++)for(let c=-5;c<=5;c++){if(c===0)continue;tent(s,c*4.2+(hash(n)-.5)*1.4,8-r*5.2+(hash(n+1)-.5)*1.6,.8+hash(n+2)*.3,n++)}
 if(wet)for(let i=0;i<60;i++){const p=mesh(s,new THREE.CircleGeometry(.4+hash(i)*1.4,20),new THREE.MeshPhongMaterial({color:0x8fa4b4,shininess:120,transparent:true,opacity:.75}),(hash(i+1)-.5)*30,.23+hash(i)*.02,12-hash(i+2)*50);p.rotation.x=-Math.PI/2}
 s.folk=[];for(let i=0;i<12;i++){const p=i%2?kid(s,(hash(i)-.5)*2.4,9-i*3.6,[0xb4523a,0x3f6f8f,0xc99a2e][i%3]):person(s,(hash(i)-.5)*2.4,9-i*3.6,0x55606a,.95);s.folk.push(p)}
 s.tick=t=>s.folk.forEach((p,i)=>{p.rotation.y=i%2?0:Math.PI;p.position.z=wrap(9-i*3.6+(i%2?1:-1)*t*.8,-32,11);p.walk(t+i,4,.4)});return s}
const campD=makeCamp('day'),campR=makeCamp('rain'),campN=makeCamp('night');const rn=rain(campR,1400);
const lamps=[];for(let i=0;i<14;i++)lamps.push(sprite(campN,0xffa040,1.6,(i%2?1:-1)*(3.5+hash(i)*9),1,6-i*3,.75));
/* inside a flooded tent */
const ins=scene('#3a4252','#59606c','#2a2620',0,0,1.5,0xd0d8e8,1.1);
mesh(ins,box(10,.2,12),lam(0x6b5c46),0,-.1,0);for(const k of [-1,1]){const p=mesh(ins,box(6.4,.1,12),lam(0xa99c80,{side:THREE.DoubleSide}),k*2.3,2.7,0);p.rotation.z=-k*.95}mesh(ins,box(10,7,.1),lam(0x8d8268),0,2,-4.5);for(const k of [-1,1])mesh(ins,cyl(.07,.07,5.4),lam(0x4a3a28),0,2.7,k*3);
mesh(ins,box(2.2,.3,3.6),lam(0x8a6f8f),-1,.2,-.8);mesh(ins,box(1.4,.25,.7),lam(0xcfc8b8),-1,.45,-2.1);
const wetm=mesh(ins,new THREE.CircleGeometry(2.6,32),new THREE.MeshPhongMaterial({color:0x8fb0c8,shininess:140,transparent:true,opacity:.55}),0,.37,0);wetm.rotation.x=-Math.PI/2;
for(let i=0;i<6;i++){const b=mesh(ins,box(.7,.09,.95),lam([0x2f5f8f,0x9c2f2f,0xc99a2e][i%3]),1+hash(i)*1.6,.45+i*.02,-.5+(hash(i+1)-.5)*3);b.rotation.y=hash(i+2)*3}
for(let i=0;i<4;i++)mesh(ins,sph(.45,10),lam([0x3f5f7a,0x8a3f46,0x55603a,0x8a8070][i]),2.2,.35,-3+i*.5).scale.y=.45;
const drops=[];for(let i=0;i<40;i++)drops.push(mesh(ins,sph(.045,8),bas(0xbfe0ff),0,0,0));
const inC=kid(ins,.4,-1.8,0xb4523a,.8);
function inside(t){drops.forEach((d,i)=>{const u=(t*(.9+hash(i)*.5)+hash(i+3))%1;d.position.set((hash(i+1)-.5)*3.4,4.2-u*u*4,(hash(i+2)-.5)*5);d.scale.set(1,2.4,1)})}
/* water queue */
const wq=scene('#5a9ad8','#f2dfb8','#8a7250',45,160,1.8,0xfff0d0,2.5);ground(wq,0xb59c72,300,0,.2);for(let i=0;i<60;i++)tent(wq,(i%2?1:-1)*(8+hash(i)*22),6-hash(i+1)*45,.9,i);
const truck=new THREE.Group();wq.add(truck);truck.position.set(0,0,-7);mesh(truck,cyl(1.3,1.3,4.4,20),lam(0x3f78a8),.5,2,0).rotation.z=Math.PI/2;mesh(truck,box(1.6,2.2,2.4),lam(0xe8e2d2),-2.7,1.9,0);mesh(truck,box(1,.8,2.45),lam(0x2b3a4a),-2.9,2.35,0);mesh(truck,box(6.4,.3,2.2),lam(0x333333),-.6,.8,0);for(const x of [-2.6,.6,2.2])for(const z of [-1.2,1.2])mesh(truck,cyl(.55,.55,.4,16),lam(0x161616),x,.55,z).rotation.x=Math.PI/2;
const stream=mesh(wq,cyl(.05,.08,1.1),bas(0x9fd8ff,{transparent:true,opacity:.8}),1.6,.95,-5.6);
function can(s,x,y,z,c){const j=new THREE.Group();s.add(j);j.position.set(x,y,z);mesh(j,box(.42,.55,.26),lam(c),0,0,0);mesh(j,box(.14,.14,.14),lam(c),.1,.33,0);return j}
const queue=[];for(let i=0;i<9;i++){const p=i%2?person(wq,1.6+i*.1,-4.6+i*1.5,[0x5b6b7a,0x7a5a48][i%4>>1],.95):kid(wq,1.6+i*.1,-4.6+i*1.5,[0xb4523a,0x3f6f8f,0xc99a2e][i%3]);p.rotation.y=Math.PI;queue.push(p);can(p,.5,.7,0,[0xe0b02e,0x2f8f6f,0xc0392b][i%3])}
for(let i=0;i<14;i++)can(wq,.2+hash(i)*3,.45,-5.6+hash(i+1)*1.5,[0xe0b02e,0x2f8f6f,0xc0392b][i%3]);
/* classroom under a tarp */
const cl=scene('#69a0d0','#efdcb4','#8a7250',40,140,1.9,0xfff0d0,2.3);ground(cl,0xb59c72,300,0,.15);for(let i=0;i<50;i++)tent(cl,(i%2?1:-1)*(9+hash(i)*20),2-hash(i+1)*45,.9,i+9);
const tarp=mesh(cl,box(12,.08,13),lam(0x2f6fb0,{side:THREE.DoubleSide}),0,4.6,-1);tarp.rotation.x=.05;for(const x of [-5.6,5.6])for(const z of [-7,0,5])mesh(cl,cyl(.09,.09,4.7),lam(0x5a4632),x,2.3,z);
mesh(cl,box(4.4,2.3,.15),lam(0x23402f),0,2.3,-6);for(let i=0;i<12;i++)mesh(cl,box(.3+hash(i)*.9,.07,.02),bas(0xe8efe4),-1.5+(i%3)*1.4,3.1-Math.floor(i/3)*.45,-5.9);
const teach=person(cl,2.8,-5,0x6a4a6a,1);teach.arms[0].rotation.x=-2;
const pupils=[];for(let r=0;r<4;r++)for(let c=-2;c<=2;c++){const i=pupils.length,p=kid(cl,c*1.7,-2.6+r*1.8,[0xb4523a,0x3f6f8f,0xc99a2e,0x5a7a4a,0x8a5a8a][i%5]);p.position.y=-.45;p.rotation.y=Math.PI;mesh(cl,box(1.2,.05,1),lam(0x8a3f46),c*1.7,.2,-2.6+r*1.8);mesh(cl,box(.5,.06,.4),lam(0xf4efe0),c*1.7,.65,-3.1+r*1.8);pupils.push(p)}
function lesson(t){pupils.forEach((p,i)=>{p.arms[i%2].rotation.x=Math.sin(t*2+i*1.7)>.75?-2.9:-.8+Math.sin(t*7+i)*.15});teach.arms[1].rotation.x=Math.sin(t*3)*.4-.4}
/* ---- 2D ---- */
const pal=feats.filter(f=>f.properties.name==='Palestine').flatMap(polys),gazaR=pal.filter(r=>Math.min(...r.map(p=>p[0]))<34.7);
function mapG(z,c=[34.6,31.6]){const P=([lo,la])=>[540+(lo-c[0])*z*.85,800-(la-c[1])*z];fill('#0d3152');g.strokeStyle='rgba(255,255,255,.05)';g.lineWidth=2;for(let i=0;i<20;i++){g.beginPath();g.moveTo(0,i*110);g.lineTo(W,i*110);g.stroke();g.beginPath();g.moveTo(i*110,0);g.lineTo(i*110,H);g.stroke()}
 pathR(g,allR,P);g.fillStyle='#cdbb8e';g.fill('evenodd');g.strokeStyle='#8a7650';g.lineWidth=4;g.stroke();pathR(g,pal,P);g.fillStyle='#e2cf9c';g.fill();g.stroke();pathR(g,gazaR,P);g.fillStyle='#e8503a';g.fill();g.strokeStyle='#fff';g.lineWidth=7;g.stroke();return P}
function label(P,p,name,u,size=62,color='#fff'){if(u<0)return;const [x,y]=P(p),k=sm(u/.2);g.save();g.translate(x,y);g.scale(k,k);txt(name,0,0,size,color);g.restore()}
const GZ=[34.38,31.42];
function figure(x,y,s,c){disc(x,y-s*1.05,s*.34,c);rr(x-s*.36,y-s*.66,s*.72,s*.86,s*.3,c);rr(x-s*.3,y+s*.1,s*.24,s*.7,s*.1,c);rr(x+s*.06,y+s*.1,s*.24,s*.7,s*.1,c)}
function candles(t,u,n){bg('#24161a','#030102');for(let i=0;i<n;i++){const x=95+(i%12)*81,y=940+Math.floor(i/12)*92,a=sm((u-i*.008)/.3);if(a<=0)continue;g.globalAlpha=a;rr(x-9,y,18,42,4,'#e8e0cc');g.fillStyle='#ffd27a';g.beginPath();g.ellipse(x+Math.sin(t*9+i)*2,y-16,7,16,0,0,TAU);g.fill();g.globalAlpha=1}}
function tentIcon(x,y,s,c){g.fillStyle=c;g.beginPath();g.moveTo(x-s,y);g.lineTo(x,y-s*1.25);g.lineTo(x+s,y);g.fill();g.fillStyle='#171a22';g.beginPath();g.moveTo(x-s*.22,y);g.lineTo(x,y-s*.55);g.lineTo(x+s*.22,y);g.fill()}
function tents2d(t,u){bg('#1d3550','#060a12');const n=Math.floor(sm(u/1.6)*96);for(let i=0;i<n;i++)tentIcon(115+(i%8)*122,760+Math.floor(i/8)*92,48,['#d8d0bc','#8fa0b0','#c9a96e'][i%3])}
function ten(t,u){bg('#2b2440','#06040c');rays(t,'rgba(120,150,255,.06)');for(let i=0;i<10;i++){const x=180+(i%5)*180,y=760+Math.floor(i/5)*300;figure(x,y,100,i<9&&u>i*.1?'#ffd23f':'#525a72')}}
function schools(t,u){bg('#3a2a1e','#0a0604');for(let i=0;i<50;i++){const x=130+(i%5)*205,y=760+Math.floor(i/5)*130,bad=i!==22&&u>.2+hash(i)*1.2;g.save();g.translate(x,y);if(bad)g.rotate((hash(i+1)-.5)*.3);g.fillStyle=bad?'#8a3a30':'#e6d3a8';g.fillRect(-70,-40,140,80);g.beginPath();g.moveTo(-82,-40);g.lineTo(0,-85);g.lineTo(82,-40);g.fill();g.fillStyle='#24140c';g.fillRect(-18,0,36,40);for(const k of [-45,45])g.fillRect(k-14,-18,28,26);if(bad){g.strokeStyle='#1a0c08';g.lineWidth=7;g.beginPath();g.moveTo(-30,-75);g.lineTo(5,-30);g.lineTo(-12,-5);g.lineTo(20,40);g.stroke()}g.restore()}}
function soundRings(t,u){fill('#0a0c18');for(let i=0;i<7;i++){const p=(u*.8+i/7)%1;g.strokeStyle=`rgba(255,120,70,${(1-p)*.9})`;g.lineWidth=14;g.beginPath();g.arc(540,800,40+p*800,0,TAU);g.stroke()}g.strokeStyle='#fff';g.lineWidth=10;g.beginPath();for(let x=0;x<=W;x+=12){const a=Math.exp(-(((x-540)/300)**2))*230*Math.sin(x*.09+t*31)*(.4+.6*hash(Math.floor(t*30)+x));x?g.lineTo(x,800+a):g.moveTo(x,800+a)}g.stroke()}
function cover(){fill('#000');walk(12);puffs(3,0);look(V(1.5,3.4,13),V(-.5,4,-12));r3(cityD);g.fillStyle='rgba(4,8,20,.45)';g.fillRect(0,0,W,H);
 g.fillStyle='rgba(6,10,22,.82)';g.fillRect(0,640,W,640);g.fillStyle='#ff2d55';g.fillRect(0,640,W,14);g.fillRect(0,1266,W,14);txt('ENFANT',540,800,190,'#fff');txt('À GAZA',540,1010,230,'#ffd23f');txt('SA JOURNÉE',540,1180,100,'#fff')}
const CUT={hook:["Elle", "Et", "au"],war:['La','après','qui','Depuis','détruit'],bang:['Tes','Le','Tu','Personne'],ceasefire:['Mais','Selon','plus'],toll:['plus','Des'],tent:['Environ','vivent','Ta#1','partagés'],winter:['La','Ton','Tes','Tes#1'],cold:['des','des#1'],water:['il','Pour','en'],orphan:['Selon','ont','ou'],school:['Près','Pourtant','sous','Pendant'],mind:['Près','disent'],night2:['Tu','Et'],end:["Et", "elle"]};
const cuts=[],shots=[];for(const m of meta){const starts=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const t=at(m.id,w,+(n||0));if(t-starts[starts.length-1]>(t<5?1.5:2.8)&&m.b-t>1.2)starts.push(t-.06)}
 const all=[];starts.forEach((s,i)=>{const e=starts[i+1]??m.b,n=Math.max(1,Math.round((e-s)/(s<5?2:3.5)));for(let k=0;k<n;k++)all.push(s+(e-s)*k/n)});
 all.forEach((s,k)=>{cuts.push(s);shots.push({id:m.id,a:s,b:all[k+1]??m.b,k,m})})}
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
const END=meta[meta.length-1].b,COVER=END-.2;
const DOC=await makeDoc(g,meta,[{"id": "ceasefire", "word": "380", "type": "stat", "value": 380, "prefix": "+ ", "label": "enfants tués depuis le cessez-le-feu (UNICEF, déc. 2026)", "title": "SELON L’UNICEF", "dur": 3}, {"id": "tent", "word": "1", "type": "stat", "value": 1400000, "label": "personnes sous des tentes ou des abris", "title": "SANS MAISON"}, {"id": "winter", "word": "quatrième", "type": "timeline", "title": "4e HIVER", "items": [["2023", "La guerre commence"], ["2025", "Cessez-le-feu annoncé"], ["2026", "Toujours sous la tente"]], "on": 2, "dur": 2.6}, {"id": "orphan", "word": "60", "type": "stat", "value": 60000, "label": "enfants ont perdu un parent ou les deux", "title": "SELON L’UNICEF"}, {"id": "school", "word": "98", "type": "donut", "pct": 98, "label": "des bâtiments scolaires abîmés ou détruits"}, {"id": "mind", "word": "neuf", "type": "people", "total": 10, "on": 9, "value": "9 sur 10", "label": "disent avoir besoin d’une aide psychologique", "dur": 3}],{"particles": "rain", "accent": "#ff2d55", "reframe": false});
E.push(...DOC.events);
export const info={cuts:DOC.cuts(cuts),end:END,events:E};
function fill(c){g.fillStyle=c;g.fillRect(-100,-100,1300,2200)}
function stars(t,c0='#141a30',c1='#02030a'){bg(c0,c1);for(let i=0;i<260;i++)disc(hash(i)*W,hash(i+1)*H,1+hash(i+2)*2.6,`rgba(230,235,255,${.3+.45*Math.abs(Math.sin(t+i))})`)}
function calendar(u,top,year,size=230){bg('#2a2030','#050408');rays(u,'rgba(255,190,80,.08)');const k=sm(u/.2);g.save();g.translate(540,780);g.scale(lerp(2.4,1,k),lerp(2.4,1,k));g.rotate(lerp(-.5,-.04,k));rr(-400,-280,800,560,36,'#f5efe0');rr(-400,-280,800,160,36,'#8a2f22');for(const x of [-230,230]){disc(x,-290,28,'#2a2a2a');disc(x,-290,12,'#999')}txt(top,0,-195,90,'#fff',false);txt(year,0,80,size,'#17171c',false);g.restore()}
/* big counter that runs up to n */
function counter(u,n,label,y=720,color='#fff',d=1){const v=Math.round(n*sm(clamp(u/d)));big(u,String(v).replace(/\B(?=(\d{3})+(?!\d))/g,' '),y,250,color);big(u-.2,label,y+200,90,'#ffd23f')}
ev(.02,'slam',.8);ev(at('hook','huit'),'heart',1);ev(at('hook','courir'),'riser',.7);ev(at('war','Gaza'),'ping',.8);ev(at('war','octobre'),'flip',.8);ev(at('war','Hamas'),'slam',.7);ev(at('war','bombardements'),'boom',.6);ev(at('war','détruit'),'rumble',.8);
ev(at('bang','bruit'),'jet',1);ev(at('bang','taisent'),'heart',1);ev(at('bang','tremble'),'rumble',1);ev(at('bang','tremble'),'boom',.8);ev(at('bang','Personne'),'low',.8);
ev(at('ceasefire','cessez-le-feu'),'ping',.7);ev(at('ceasefire','frappes'),'boom',.6);ev(at('ceasefire','380'),'slam',.8);ev(at('toll','20'),'low',1);ev(at('tent','tente'),'flip',.7);ev(at('tent','1'),'riser',.7);
ev(at('winter','hiver'),'wind',1);ev(at('winter','pluie'),'rain',1);ev(at('winter','matelas'),'spray',.4);ev(at('cold','froid'),'wind',.8);ev(at('cold','cèdent'),'slam',.6);
ev(S.water.a,'birds',.6);ev(at('water',"l'eau"),'ping',.6);ev(at('water','combat'),'slam',.5);ev(at('orphan','parents'),'heart',1);ev(at('orphan','60'),'low',1);
ev(at('school','98'),'slam',.7);ev(at('school','classe'),'birds',.8);ev(at('school','enfant'),'ping',.8);ev(at('mind','neuf'),'ping',.8);ev(at('night2','nuit'),'low',.8);ev(at('night2','ciel'),'jet',.5);ev(at('end','peur'),'heart',1);ev(COVER,'slam',.6);
function draw(t,sh){const {id,k,m}=sh,u=t-sh.a,d=sh.b-sh.a,su=t-m.a;const T=(w,n)=>t-at(id,w,n||0),after=(w,n)=>t>=at(id,w,n)-.06;
 const C=(s,p0,p1,l0,l1)=>{path(u,d,p0,p1,l0,l1);r3(s)};
 const Rm=(p0,p1,l0,l1)=>{room(t);C(rm,p0,p1,l0,l1)};
 const Ci=(p0,p1,l0,l1,sm_=1)=>{walk(t);puffs(t,sm_);C(cityD,p0,p1,l0,l1)},Cn=(p0,p1,l0,l1)=>{flashes(t);C(cityN,p0,p1,l0,l1)};
 const Ca=(s,p0,p1,l0,l1)=>{s.tick(t);if(s===campR)rn.fall(t);C(s,p0,p1,l0,l1)};
 const Cq=(p0,p1,l0,l1)=>{stream.scale.x=1+.3*Math.sin(t*20);C(wq,p0,p1,l0,l1)},Cl=(p0,p1,l0,l1)=>{lesson(t);C(cl,p0,p1,l0,l1)},In=(p0,p1,l0,l1)=>{inside(t);C(ins,p0,p1,l0,l1)};
 switch(id){
 case 'hook': if(!after('Elle')){Rm(V(.6,7,5.5),V(0,5,4),V(-1,.3,-1));big(su-.15,'GAZA',300,240,'#ffd23f')}else if(!after('Et'))Rm(V(2.6,2.4,3.4),V(1.6,1.9,2.6),V(-.4,.5,0));else Rm(V(-2.5,3,4.5),V(-1,3.2,3),V(.8,2.6,-3));break;
 case 'war': if(!after('La')){const P=mapG(lerp(130,520,sm(su/1.6)));label(P,[34.95,31.4],'ISRAËL',su-.5,56,'#3a2a10');label(P,[33.7,30.7],'ÉGYPTE',su-.6,56,'#3a2a10');label(P,[34.2,31.62],'GAZA',T('Gaza'),96,'#ffd23f')}else if(!after('après'))calendar(T('La'),'OCTOBRE','2023');else if(!after('qui')){const P=mapG(520+u*30);label(P,[34.95,31.4],'ISRAËL',u+.3,80,'#3a2a10');label(P,[34.2,31.62],'GAZA',u+.3,80,'#ffd23f');big(T('Hamas'),'ATTAQUE DU HAMAS',330,100,'#fff')}else if(!after('Depuis')){candles(t,T('qui'),48);big(T('qui')-.2,'≈ 1 200 MORTS',560,130,'#fff')}else if(!after('détruit'))Cn(V(0,3,14),V(0,2.6,9),V(0,7,-30));else Ci(V(3,14,20),V(-2,10,10),V(0,2,-18));break;
 case 'bang': {const q=T('tremble'),a=q>=0&&q<1.3?(1-q/1.3):0;g.save();g.translate(Math.sin(t*71)*22*a,Math.cos(t*59)*18*a);if(!after('Tes'))soundRings(t,su);else if(!after('Le'))Rm(V(1.6,2.6,2.4),V(.9,2.2,1.6),V(-1.1,.8,-1.6));else if(!after('Tu'))Rm(V(.5,4,5.5),V(.3,3.6,5),V(-.5,1.5,-2));else if(!after('Personne'))Cn(V(0,1.6,8),V(0,1.8,6),V(0,14,-30));else Rm(V(-.6,5.5,3),V(-.8,4.2,2),V(-1,.4,-1));g.restore()}break;
 case 'ceasefire': if(!after('Mais')){calendar(su,'OCTOBRE','2025');big(T('cessez-le-feu'),'CESSEZ-LE-FEU',330,130,'#7fe08a')}else if(!after('Selon')){Cn(V(-3,3,10),V(1,2.6,7),V(2,6,-20));big(T('Mais'),'LES FRAPPES CONTINUENT',330,90,'#ff6a50')}else if(!after('plus'))Ca(campD,V(0,9,20),V(0,6,14),V(0,1,-14));else{candles(t,T('plus'),96);counter(T('plus'),380,'ENFANTS TUÉS',430);big(T('plus')-.4,'DEPUIS LE CESSEZ-LE-FEU · UNICEF',760,52,'#fff')}break;
 case 'toll': if(!after('Des')){candles(t,su+.4,108);counter(T('plus'),20000,'ENFANTS TUÉS',400,'#fff',1.4)}else Ci(V(0,2,4),V(0,2.4,-2),V(-4,3,-20),undefined,.7);break;
 case 'tent': if(!after('Environ'))Ca(campD,V(1,2,9),V(.4,1.8,5),V(0,1.2,-8));else if(!after('vivent'))tents2d(t,T('Environ')),counter(T('Environ'),1400000,'PERSONNES',390,'#fff',1.3);else if(!after('Ta',1))Ca(campD,V(-10,16,22),V(8,13,16),V(0,0,-16));else if(!after('partagés'))In(V(1,2.4,5),V(.4,2.1,3.6),V(-.6,.8,-1.5));else In(V(-2,3.4,4.5),V(-.5,2.8,4),V(.3,.7,-1.5));break;
 case 'winter': if(!after('La')){Ca(campR,V(0,4,14),V(0,3,9),V(0,2,-12));big(T('quatrième'),'4e HIVER',320,210,'#fff')}else if(!after('Ton'))Ca(campR,V(2,1.4,7),V(1,1.2,4),V(-2,1.4,-6));else if(!after('Tes'))In(V(.6,3,3.6),V(0,2.2,2.6),V(-1,.3,-1.2));else if(!after('Tes',1))In(V(-1,2,4),V(0,1.8,3.2),V(.6,.9,-2));else In(V(.4,2.2,3),V(1.2,1.8,2),V(1.8,.3,-.4));break;
 case 'cold': if(!after('des')){Ca(campN,V(0,8,18),V(0,5,12),V(0,1,-12))}else if(!after('des',1)){Ca(campR,V(-9,10,16),V(-6,8,12),V(0,0,-10));big(T('froid'),'LE FROID',320,180,'#9fd8ff')}else{Ca(campR,V(3,2,9),V(1.6,1.6,6),V(-3,1,-3))}break;
 case 'water': if(!after('il'))Cq(V(9,7,12),V(7,5,8),V(0,1,-4));else if(!after('Pour'))Cq(V(5,2.4,3),V(3.6,2,0),V(.6,1.4,-4));else if(!after('en'))Cq(V(0,1.6,-1),V(.6,1.5,-2.6),V(1.8,.8,-5.8));else{Cq(V(-3,3,8),V(-1,2.6,6),V(1.8,1,0));big(T('combat'),'CHAQUE JOUR',330,150,'#ffd23f')}break;
 case 'orphan': if(!after('Selon')){bg('#241c30','#050308');rays(t,'rgba(255,200,120,.05)');const gone=sm(T('parents')/1.2);g.globalAlpha=1-gone*.85;figure(300,850,190,'#8a93ad');figure(780,850,190,'#8a93ad');g.globalAlpha=1;figure(540,980,125,'#ffd23f')}else if(!after('ont'))Ca(campD,V(2,6,14),V(1,4,10),V(0,1,-10));else if(!after('ou')){bg('#1d2740','#04060c');for(let i=0;i<60;i++)figure(130+(i%10)*91,820+Math.floor(i/10)*140,44,u>i*.012?'#ffd23f':'#2c3450');counter(T('Selon'),60000,'ENFANTS',380,'#fff',1.2)}else{Ca(campN,V(1,2.4,10),V(.4,2,7),V(0,1.4,-6))}break;
 case 'school': if(!after('Près'))Ci(V(-3,2.4,8),V(-1,2.2,5),V(5,3,-8),undefined,.5);else if(!after('Pourtant')){schools(t,T('Près'));big(T('98'),'98 %',380,260,'#fff');big(T('98')-.2,'DES BÂTIMENTS SCOLAIRES',560,72,'#ffd23f')}else if(!after('sous'))Cl(V(9,6,12),V(6,4.6,9),V(0,1.4,-2));else if(!after('Pendant'))Cl(V(0,2.8,9),V(0,2.6,5.5),V(0,1.8,-5));else Cl(V(-3.4,1.9,-4.6),V(-1.6,1.8,-4.6),V(.6,.9,0));break;
 case 'mind': if(!after('Près'))Rm(V(1.4,2.2,2.2),V(.8,2,1.8),V(-1.1,.8,-1.8));else if(!after('disent')){ten(t,T('Près'));big(T('neuf'),'9 SUR 10',370,200,'#fff')}else{ten(t,9);big(u+.2,'BESOIN D’AIDE',370,130,'#ffd23f')}break;
 case 'night2': if(!after('Tu'))Ca(campN,V(-6,12,20),V(-3,9,16),V(0,2,-14));else if(!after('Et'))Rm(V(2.6,2,3.6),V(1.8,1.3,2.6),V(.8,.2,.5));else{path(u,d,V(0,2,8),V(0,2.4,8),V(0,9,-20),V(0,22,-20));r3(stn)}break;
 case 'end': if(!after('Et'))Rm(V(1.4,3.4,4),V(.6,3,3),V(-1,.6,-1.6));else if(!after('elle'))Rm(V(.2,3.8,2),V(-.4,2.8,.8),V(-1,.8,-1.9));else Rm(V(-1,4.6,1.6),V(-1,7,4),V(-1,.6,-1.8));break;
 }}
const grain=[0,1,2,3].map(n=>canvas(270,480,x=>{const im=x.createImageData(270,480);for(let i=0;i<im.data.length;i+=4){const v=hash(i*.017+n*7919)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=26}x.putImageData(im,0,0)}));
const vig=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,600,W/2,H/2,1250);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const words=meta.flatMap(m=>m.words.map(w=>({...w,end:m.a+m.d})));const groups=[];{let cur=[];words.forEach((w,i)=>{cur.push(w);const n=words[i+1];if(cur.length===3||/[.?!:]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>12||!n||n.end!==w.end){groups.push(cur);cur=[]}})}
function captions(t){let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i][0].t<=t+.03)gi=i;if(gi<0)return;const G=groups[gi];if(t>G[G.length-1].end+.3)return;const W_=G.map(c=>c.w.replace(/(\d\d)(?=\d{3}$)/,'$1 ').toUpperCase());let size=96;g.font=`900 ${size}px Mont`;const gap=26;let tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1);if(tw>930){size*=930/tw;g.font=`900 ${size}px Mont`;tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1)}
 const k=sm((t-G[0].t)/.09);g.save();g.translate(W/2,1390);g.scale(lerp(.75,1,k),lerp(.75,1,k));let x=-tw/2,on=0;G.forEach((c,i)=>{if(t+.03>=c.t)on=i});G.forEach((c,i)=>{g.font=`900 ${size}px Mont`;const w=g.measureText(W_[i]).width;if(i===on)rr(x-14,-size*.66,w+28,size*1.3,18,'#ff2d55');txt(W_[i],x+w/2,0,size,i===on?'#fff':'#ffe45c');x+=w+gap});g.restore()}
const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const tg=tmp.getContext('2d');
const impacts=E.filter(e=>e[1]==='boom'||e[1]==='slam'||e[1]==='explo'||e[1]==='shot').map(e=>[e[0],e[2]]);
function frame(t){if(t>=COVER){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';cover();return}let i=0;for(let j=0;j<shots.length;j++)if(t>=shots[j].a-1e-4)i=j;const sh=shots[i],since=t-sh.a,hit=Math.exp(-since*13),style=i===0?0:[0,1,0,2,1,3][i%6];
 let sc=1.04+since*.02,dx=0,rot=0;if(style===0)sc+=.2*hit;if(style===1)dx=280*hit*(i%2?1:-1);if(style===2){rot=.08*hit;sc+=.14*hit}
 let sx=0,sy=0;for(const [tt,v] of impacts){const a=t-tt;if(a>=0&&a<.45){const k=v*(1-a/.45)**2;sx+=Math.sin(a*95)*26*k;sy+=Math.cos(a*77)*22*k;sc+=.07*k}}
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle='#000';g.fillRect(0,0,W,H);g.save();g.translate(W/2+dx+sx,H/2+sy);g.rotate(rot);g.scale(sc,sc);g.translate(-W/2,-H/2);draw(t,sh);g.restore();
 if(since<.22&&i>0){tg.drawImage(out,0,0);
  if(style===1){g.globalAlpha=.3;for(let k=1;k<5;k++)g.drawImage(tmp,k*50*hit*(i%2?-1:1),0);g.globalAlpha=1}
  if(style===3){const f=Math.floor(t*30);for(let k=0;k<12;k++){const y=hash(f+k)*H,h=20+hash(f+k+9)*120;g.drawImage(tmp,0,y,W,h,(hash(f+k+4)-.5)*260*(1-since/.22),y,W,h)}g.globalCompositeOperation='screen';g.globalAlpha=.3;g.drawImage(tmp,20,0);g.globalCompositeOperation='source-over';g.globalAlpha=1}
  if(style===0&&since<.12){g.fillStyle=`rgba(255,240,215,${.6*(1-since/.12)})`;g.fillRect(0,0,W,H)}
  if(style===2){const q=since/.22;const gr=g.createRadialGradient(lerp(-200,1300,q),500,20,lerp(-200,1300,q),500,900);gr.addColorStop(0,`rgba(255,150,50,${.75*(1-q)})`);gr.addColorStop(1,'rgba(255,80,0,0)');g.globalCompositeOperation='screen';g.fillStyle=gr;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}}
 g.drawImage(grain[Math.floor(t*15)%4],0,0,W,H);if(hash(Math.floor(t*12))<.12){g.fillStyle='rgba(255,255,255,.22)';g.fillRect(hash(Math.floor(t*12)+3)*W,0,2,H)}g.drawImage(vig,0,0);DOC.draw(t);captions(t)}
window.info=info;window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.9)};window.ready=true;
