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
/* ===== DANS LA PEAU D'UN PASSAGER DU TITANIC ===== */
function starfield(s){const p=new Float32Array(1800*3);for(let i=0;i<1800;i++){const a=hash(i)*TAU,e=.03+hash(i+1)*1.3,r=400;p.set([Math.cos(a)*Math.cos(e)*r,Math.sin(e)*r,Math.sin(a)*Math.cos(e)*r],i*3)}const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(p,3));s.add(new THREE.Points(b,new THREE.PointsMaterial({color:0xdfe6ff,size:1.4,fog:false})))}
function sea(s,c){const q=new THREE.PlaneGeometry(700,700,90,90);q.rotateX(-Math.PI/2);const m=mesh(s,q,new THREE.MeshPhongMaterial({color:c,shininess:90,specular:0x5a7090,flatShading:true}));const a=q.attributes.position,X=Float32Array.from({length:a.count},(_,i)=>a.getX(i)),Z=Float32Array.from({length:a.count},(_,i)=>a.getZ(i));m.wave=(t,am=.25)=>{for(let i=0;i<a.count;i++)a.setY(i,(Math.sin(X[i]*.21+t*1.4)+Math.sin(Z[i]*.27+t*1.1))*am+hash(i)*am*.5);a.needsUpdate=true;q.computeVertexNormals()};return m}
/* the liner: bow towards +z, two halves so it can break */
function hullPart(s,z0,z1,bowZ){const n=14,g_=new THREE.Group();s.add(g_);const black=lam(0x16161c),red_=lam(0x8a2a22),white=lam(0xe6e2d6),buff=lam(0xd9a04a),dk=lam(0x141414),deck=lam(0xa88a62);
 const L=(z1-z0)/n;for(let i=0;i<n;i++){const z=z0+L*(i+.5),e=clamp((bowZ-Math.abs(z))/7),w=.5+4.2*Math.sqrt(e);mesh(g_,box(w,2.6,L+.03),black,0,2.1,z);mesh(g_,box(w*.96,1,L+.03),red_,0,.3,z);mesh(g_,box(w+.04,.14,L+.03),buff,0,3.35,z);mesh(g_,box(w*.98,.1,L+.03),deck,0,3.47,z);
  if(e>.35){mesh(g_,box(w*.72,1,L+.03),white,0,4,z);mesh(g_,box(w*.55,.8,L+.03),white,0,4.9,z)}
  for(let k=0;k<3;k++){const zz=z-L/2+L*(k+.5)/3;for(const sd of [-1,1]){mesh(g_,box(.04,.16,.16),bas(0xffd98a),sd*(w/2+.02),2.7,zz);mesh(g_,box(.04,.16,.16),bas(0xffd98a),sd*(w/2+.02),1.9,zz);if(e>.35)mesh(g_,box(.04,.24,.2),bas(0xffe6ae),sd*(w*.36+.02),4.1,zz)}}}
 g_.funnel=z=>{mesh(g_,cyl(.82,.9,3.1,18),buff,0,6.6,z).rotation.x=-.14;mesh(g_,cyl(.84,.84,.8,18),dk,0,8.5,z-.27).rotation.x=-.14};return g_}
function liner(s){const L=new THREE.Group();s.add(L);const bow=hullPart(L,0,20,20),stern=hullPart(L,-20,0,20);bow.funnel(7.5);bow.funnel(2.5);stern.funnel(-2.5);stern.funnel(-7.5);
 for(const [p,z] of [[bow,14],[stern,-14]]){mesh(p,cyl(.08,.12,9),lam(0x6a5a40),0,7.8,z)}for(let i=0;i<8;i++)for(const sd of [-1,1]){const zz=-10+i*2.8,p=zz<0?stern:bow,b=mesh(p,sph(.5,8),lam(0xf0ece0),sd*2.15,4,zz);b.scale.set(.6,.5,1.9)}L.bow=bow;L.stern=stern;return L}
function makeNight(){const s=scene('#02040c','#0d1730','#060a14',90,520,.85,0x9fb6e8,.9);starfield(s);s.sea=sea(s,0x0c2038);return s}
/* main night sea with the ship */
const ns=makeNight(),ship=liner(ns);
const berg=new THREE.Group();ns.add(berg);for(let i=0;i<9;i++){const m=mesh(berg,new THREE.IcosahedronGeometry(2+hash(i)*3,0),lam(0xbfd8ea),(hash(i+1)-.5)*8,hash(i+2)*3+(i<2?3:0),(hash(i+3)-.5)*6);m.rotation.set(hash(i+4)*3,hash(i+5)*3,0);m.scale.y=1.2+hash(i+6)*.8}
const boats=new THREE.Group();ns.add(boats);
function boat(s,n,c=0xe8e2d0){const b=new THREE.Group();s.add(b);const h=mesh(b,sph(1,10),lam(0xb9ad95),0,.2,0);h.scale.set(.75,.4,1.9);mesh(b,box(1.2,.12,3.1),lam(0x6a4a30),0,.42,0);for(let i=0;i<n;i++){const x=(i%2?.3:-.3),z=-1.1+Math.floor(i/2)*.44;mesh(b,box(.28,.4,.22),lam([0x3a3a4a,0x6a3a30,0x2f4a5a,0x5a5040][i%4]),x,.7,z);mesh(b,sph(.14,8),lam(0xd9a57a),x,1.02,z)}return b}
for(let i=0;i<7;i++)boat(boats,6+i%5).position.set((i%2?1:-1)*(8+hash(i)*9),0,-14+i*5.5+hash(i+1)*3);
/* state of the ship: sink 0..1, split 0..1, lights */
function night(t,o={}){ns.sea.wave(t,o.calm?.08:.16);const s=o.sink||0,sp=o.split||0;ship.visible=!o.gone;ship.rotation.x=s*.42*(1-sp);ship.position.set(0,-s*4.2,o.move?wrap(t*1.5,0,6):0);
 ship.bow.rotation.x=sp*.55;ship.bow.position.set(0,-sp*9,sp*3);ship.stern.rotation.x=sp*1.05;ship.stern.position.set(0,sp*2.5,-sp*3);
 berg.visible=!!o.berg;if(o.berg)berg.position.set(o.berg[0],0,o.berg[1]);boats.visible=!!o.boats}
/* deck with a lifeboat being lowered */
const dk=makeNight();dk.hemi.intensity=1.4;mesh(dk,box(9,.5,50),lam(0x9a7c56),-4.5,3,0);for(let i=0;i<60;i++)mesh(dk,box(9,.02,.04),lam(0x5a452e),-4.5,3.27,-25+i*.85);mesh(dk,box(.2,6,50),lam(0x16161c),-.1,0,0);mesh(dk,box(2,3.4,50),lam(0xe6e2d6),-8.6,4.9,0);for(let i=0;i<24;i++)mesh(dk,box(.05,.8,.7),bas(0xffdf9a),-7.58,5.3,-23+i*2);
for(let i=0;i<50;i++)mesh(dk,cyl(.05,.05,1.1),lam(0xd8d4c8),-.15,3.8,-25+i);mesh(dk,box(.14,.12,50),lam(0x6a4a30),-.15,4.38,0);
const davit=boat(dk,14);davit.position.set(1.4,3.4,0);const ropes=[-1.4,1.4].map(z=>{mesh(dk,cyl(.09,.09,2.6),lam(0x2a2a2a),.1,5.4,z).rotation.z=-.75;return mesh(dk,cyl(.02,.02,1,5),lam(0xc9b98a),1.4,5,z)});
const crowd_=[];for(let i=0;i<34;i++){const p=person(dk,-1.1-hash(i)*5,(hash(i+1)-.5)*18,[0x2a2a36,0x6a3a30,0x2f4a5a,0x5a5040,0x8a3f46][i%5],i%7===3?.65:.95);p.position.y=3.25;p.rotation.y=Math.PI/2+(hash(i+2)-.5);crowd_.push(p)}
const band_=[];for(let i=0;i<4;i++){const p=person(dk,-5.5+i*.8,-11,0x14141c,1);p.position.y=3.25;mesh(p,sph(.3,10),lam(0x9a5a28),.25,1.45,.35).scale.set(.8,1.3,.4);mesh(p.arms[1],box(.04,.04,.9),lam(0xe0c890),0,-.7,.3);band_.push(p)}
function deck(t,low,tilt=0){dk.sea.wave(t,.15);const y=3.4-low*2.6;davit.position.y=y;davit.position.x=1.5;ropes.forEach(r=>{const h=Math.max(.2,6.2-y);r.scale.y=h;r.position.y=6.2-h/2});crowd_.forEach((p,i)=>{p.arms[0].rotation.x=i%3===0?-2.4+Math.sin(t*7+i)*.4:Math.sin(t*3+i)*.2;p.position.z=(hash(i+1)-.5)*18+Math.sin(t*1.7+i)*.3});band_.forEach((p,i)=>{p.arms[1].rotation.x=-1.3+Math.sin(t*9+i)*.25;p.arms[0].rotation.x=-1.5});dk.tilt=tilt}
/* a corridor filling with water */
const cr=scene('#10141c','#1a2030','#0a0c10',0,0,1.9,0xffe0b0,1.2);mesh(cr,box(5,.2,30),lam(0x6a3a30),0,-.1,-8);for(const k of [-1,1]){mesh(cr,box(.2,5,30),lam(0xd8d0bc),k*2.5,2.5,-8);for(let i=0;i<8;i++){mesh(cr,box(.06,3,1.3),lam(0x6a4a30),k*2.38,1.5,3-i*3);mesh(cr,sph(.07),bas(0xffd070),k*2.3,1.5,2.55-i*3)}}mesh(cr,box(5,.2,30),lam(0xc9c2b0),0,4.6,-8);for(let i=0;i<8;i++)sprite(cr,0xffc870,1.2,0,4.3,3-i*3,.8);mesh(cr,box(5,5,.2),lam(0x6a4a30),0,2.5,-22);
const flood=mesh(cr,box(4.8,1,30),new THREE.MeshPhongMaterial({color:0x2f7a90,transparent:true,opacity:.78,shininess:120}),0,-.5,-8);
function corridor(t,h){flood.position.y=h-.5+Math.sin(t*3)*.03}
/* wheelhouse lookout view and the sea floor */
const df=scene('#01040a','#04131f','#02080c',12,70,1.1,0x6fa8c8,1);ground(df,0x3a3a2e,200,0,1.2);const wr=liner(df);wr.bow.position.set(2,-1.4,2);wr.bow.rotation.z=.12;wr.stern.position.set(-13,-1.6,-6);wr.stern.rotation.set(.1,.7,-.25);
for(const g_ of [wr.bow,wr.stern])g_.traverse(o=>{if(o.isMesh)o.material=lam([0x6a3a22,0x55361f,0x7a4a2a,0x463020][Math.floor(hash(o.position.z*7+o.position.y)*4)])});
const motes=[];for(let i=0;i<120;i++)motes.push(sprite(df,0x9fc8d8,.18,0,0,0,.5));const beam=sprite(df,0xbfe8ff,14,3,5,8,.35);
function deep(t){motes.forEach((m,i)=>m.position.set((hash(i)-.5)*40,(hash(i+1)*16+16-((t*.35)%16))%16,(hash(i+2)-.5)*40+6))}
/* ---- 2D ---- */
function atlantic(){const P=([lo,la])=>[540+(lo+37)*13.2,800-(la-45)*19];fill('#0c2d4e');pathR(g,allR,P);g.fillStyle='#c9b98c';g.fill('evenodd');g.strokeStyle='#7a6a44';g.lineWidth=3;g.stroke();return P}
const SOU=[-1.4,50.9],CHE=[-1.6,49.65],QUE=[-8.3,51.8],ICE=[-49.95,41.73],NY=[-74,40.7];
function route(u,q,full){const P=atlantic(),pts=[SOU,CHE,QUE,[-20,50],[-35,45.5],ICE];g.strokeStyle='#ff2d55';g.lineWidth=10;g.lineCap='round';g.beginPath();const n=(pts.length-1)*clamp(q);for(let i=0;i<=Math.floor(n);i++){const [x,y]=P(pts[i]);i?g.lineTo(x,y):g.moveTo(x,y)}let tip=pts[Math.floor(n)];if(n<pts.length-1){const a=pts[Math.floor(n)],b=pts[Math.floor(n)+1],f=n%1;tip=[lerp(a[0],b[0],f),lerp(a[1],b[1],f)];g.lineTo(...P(tip))}g.stroke();
 if(full){g.setLineDash([16,18]);g.strokeStyle='#fff';g.lineWidth=6;g.beginPath();g.moveTo(...P(ICE));g.lineTo(...P(NY));g.stroke();g.setLineDash([])}const [x,y]=P(tip);disc(x,y,22,'#fff');disc(x,y,13,'#ff2d55');
 for(const [p,name,dx,dy] of [[SOU,'SOUTHAMPTON',-200,-55],[NY,'NEW YORK',110,-55]]){const [a,b]=P(p);disc(a,b,14,'#ffd23f');txt(name,a+dx,b+dy,46,'#fff')}return P}
function clockFace(u,h,m,label){bg('#10182c','#02040a');stars(u,'#141c34','#02040a');const k=sm(u/.2);g.save();g.translate(540,790);g.scale(lerp(1.6,1,k),lerp(1.6,1,k));disc(0,0,330,'#caa04a');disc(0,0,300,'#f4efe2');for(let i=0;i<12;i++){const a=i/12*TAU;g.save();g.rotate(a);g.fillStyle='#17171c';g.fillRect(-8,-285,16,i%3?30:55);g.restore()}for(const [a,l,w] of [[(h%12+m/60)/12*TAU,165,24],[m/60*TAU+u*.02,250,14]]){g.save();g.rotate(a);rr(-w/2,-l,w,l+30,w/2,'#17171c');g.restore()}disc(0,0,22,'#8a2f22');g.restore();if(label)big(u-.15,label,330,190,'#fff')}
function radio(t,u){bg('#14283a','#03070c');for(let r=0;r<3;r++){const y=640+r*240,a=sm((u-r*.35)/.25);if(a<=0)continue;g.globalAlpha=a;rr(130,y,820,180,24,'#e9dfc4');txt('ALERTE GLACE',540,y+62,66,'#8a2f22',false);let x=190;for(let i=0;x<890;i++){const w=hash(r*31+i)<.5?14:44;if(i<u*30)rr(x,y+118,w,18,9,'#17171c');x+=w+18}g.globalAlpha=1}}
function cross(t,u){bg('#0e1c30','#02050a');g.fillStyle='#0f3a5a';g.fillRect(-100,940,1300,1100);g.save();g.translate(540,900);g.rotate(sm(u/3)*.09);g.fillStyle='#22222a';g.beginPath();g.moveTo(-480,-120);g.lineTo(500,-120);g.lineTo(440,130);g.lineTo(-430,130);g.fill();for(let i=0;i<4;i++){g.fillStyle='#d9a04a';g.fillRect(-270+i*150,-330,70,170);g.fillStyle='#141414';g.fillRect(-270+i*150,-360,70,45)}g.fillStyle='#e6e2d6';g.fillRect(-330,-180,660,60);
 for(let i=0;i<16;i++){const x=-430+i*54;g.fillStyle='#4a4a55';g.fillRect(x,-95,46,205);const c=15-i;if(c<6){const q=sm((u-c*.3)/.8);g.fillStyle='#3fb0e0';g.fillRect(x,110-205*q,46,205*q)}}g.restore();g.fillStyle='rgba(30,110,160,.45)';g.fillRect(-100,975,1300,1100)}
function seats(t,u){bg('#1c2238','#04060c');const n=Math.floor(sm(u/1.4)*220);for(let i=0;i<220;i++){const x=95+(i%20)*47,y=660+Math.floor(i/20)*62;if(i<n){const has=i<118;disc(x,y-12,11,has?'#7fe08a':'#ff5a48');rr(x-13,y,26,32,10,has?'#7fe08a':'#ff5a48')}}}
function thermo(t,u){bg('#0d3050','#020812');for(let i=0;i<60;i++){const x=hash(i)*W,y=wrap(hash(i+1)*H-t*60,0,H);g.strokeStyle='rgba(190,230,255,.35)';g.lineWidth=4;g.beginPath();g.arc(x,y,6+hash(i+2)*18,0,TAU);g.stroke()}rr(470,520,140,620,70,'#e8f2fa');disc(540,1150,120,'#e8f2fa');disc(540,1150,90,'#5ab8ff');const q=lerp(.85,.16,sm(u/1.6));rr(505,1100-520*q,70,520*q+40,35,'#5ab8ff')}
function figures(t,u){bg('#241c30','#050308');for(let i=0;i<22;i++){const x=150+(i%6)*156,y=700+Math.floor(i/6)*170,alive=i<7,a=u>i*.05;if(!a)continue;disc(x,y-52,22,alive?'#ffd23f':'#4a5270');rr(x-24,y-26,48,70,20,alive?'#ffd23f':'#4a5270')}}
function cover(){night(3,{sink:.55});ns.hemi.intensity=2.2;look(V(22,9,27),V(0,-5,5));r3(ns);ns.hemi.intensity=.85;g.fillStyle='rgba(6,10,22,.82)';g.fillRect(0,640,W,640);g.fillStyle='#ff2d55';g.fillRect(0,640,W,14);g.fillRect(0,1266,W,14);txt('LE',540,775,120,'#fff');txt('TITANIC',540,975,230,'#ffd23f');txt('TU ES À BORD',540,1165,92,'#fff')}
const CUT={hook:['Tu','Il#1','deux'],depart:['le','tu','Direction',"C'est"],warn:['la#1','Mais','en'],hit:['voit','Trop',"L'iceberg",'Toi'],flood:["l'eau",'Trop','Le'],boats:['Il','et','De'],empty:['Au','Beaucoup','pour'],first:['Si','ta','Si#1','les#2'],sink:['Les',"L'avant","L'arrière"],last:['le','Puis','Il'],water:['Le','En'],dawn:['un','Il','Environ#1'],wreck:['à'],end:['Tu','ou']};
const cuts=[],shots=[];for(const m of meta){const starts=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const t=at(m.id,w,+(n||0));if(t-starts[starts.length-1]>.55&&m.b-t>.55)starts.push(t-.06)}
 const all=[];starts.forEach((s,i)=>{const e=starts[i+1]??m.b,n=Math.max(1,Math.round((e-s)/2.3));for(let k=0;k<n;k++)all.push(s+(e-s)*k/n)});
 all.forEach((s,k)=>{cuts.push(s);shots.push({id:m.id,a:s,b:all[k+1]??m.b,k,m})})}
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
const END=meta[meta.length-1].b,COVER=END-.2;
export const info={cuts,end:END,events:E};
function fill(c){g.fillStyle=c;g.fillRect(-100,-100,1300,2200)}
function stars(t,c0='#141a30',c1='#02030a'){bg(c0,c1);for(let i=0;i<260;i++)disc(hash(i)*W,hash(i+1)*H,1+hash(i+2)*2.6,`rgba(230,235,255,${.3+.45*Math.abs(Math.sin(t+i))})`)}
function calendar(u,top,year,size=230){bg('#2a2030','#050408');rays(u,'rgba(255,190,80,.08)');const k=sm(u/.2);g.save();g.translate(540,780);g.scale(lerp(2.4,1,k),lerp(2.4,1,k));g.rotate(lerp(-.5,-.04,k));rr(-400,-280,800,560,36,'#f5efe0');rr(-400,-280,800,160,36,'#8a2f22');for(const x of [-230,230]){disc(x,-290,28,'#2a2a2a');disc(x,-290,12,'#999')}txt(top,0,-195,90,'#fff',false);txt(year,0,80,size,'#17171c',false);g.restore()}
/* big counter that runs up to n */
function counter(u,n,label,y=720,color='#fff',d=1){const v=Math.round(n*sm(clamp(u/d)));big(u,String(v).replace(/\B(?=(\d{3})+(?!\d))/g,' '),y,250,color);big(u-.2,label,y+200,90,'#ffd23f')}
ev(.02,'slam',.8);ev(at('hook','Titanic'),'boom',.8);ev(at('hook','reste'),'tick',1);ev(at('depart','Southampton'),'ping',.8);ev(at('depart','premier'),'slam',.6);ev(S.depart.a,'birds',.7);ev(at('warn','radio'),'tv',.8);ev(at('warn','icebergs'),'ping',.6);ev(at('warn','nuit'),'low',.8);
ev(at('hit','guetteur'),'riser',1);ev(at('hit','tard'),'slam',.8);ev(at('hit','racle'),'rumble',1);ev(at('hit','racle'),'boom',.8);ev(at('flood',"l'eau"),'wave',1);ev(at('flood','flotter'),'low',1);ev(at('boats','pont'),'crowd',.7);ev(at('boats','vingt'),'slam',.8);ev(at('empty','vides'),'slam',.6);ev(at('first','femmes'),'crowd',.6);ev(at('first','troisième'),'heart',1);
ev(at('sink','incline'),'rumble',1);ev(at('sink','musiciens'),'ping',.5);ev(at('sink','disparaît'),'wave',1);ev(at('last','brise'),'explo',.7);ev(at('last','brise'),'boom',1);ev(at('last','nuit'),'low',1);ev(at('water','froid'),'wind',1);ev(at('water','mains'),'heart',1);
ev(at('dawn','navire'),'ping',.8);ev(at('dawn','jamais'),'low',1);ev(at('wreck','1985'),'flip',.8);ev(at('wreck','profondeur'),'low',.8);ev(at('end','canot'),'ping',.8);ev(at('end','attendu'),'heart',1);ev(COVER,'slam',.6);
function draw(t,sh){const {id,k,m}=sh,u=t-sh.a,d=sh.b-sh.a,su=t-m.a;const T=(w,n)=>t-at(id,w,n||0),after=(w,n)=>t>=at(id,w,n)-.06;
 const C=(s,p0,p1,l0,l1)=>{path(u,d,p0,p1,l0,l1);r3(s)};
 const N=(o,p0,p1,l0,l1)=>{night(t,o);C(ns,p0,p1,l0,l1)},D=(low,p0,p1,l0,l1)=>{deck(t,low);C(dk,p0,p1,l0,l1)},Co=(h,p0,p1,l0,l1)=>{corridor(t,h);C(cr,p0,p1,l0,l1)},F=(p0,p1,l0,l1)=>{deep(t);C(df,p0,p1,l0,l1)};
 const shake=(a,fn)=>{g.save();g.translate(Math.sin(t*67)*24*a,Math.cos(t*53)*18*a);fn();g.restore()};
 switch(id){
 case 'hook': if(!after('Tu'))clockFace(su,11,40,'23 H 40');else if(!after('Il',1))N({move:true},V(34,9,34),V(24,7,27),V(0,4,2));else if(!after('deux'))N({move:true},V(9,6,27),V(6,5,23),V(0,4,8));else{N({move:true},V(-26,16,30),V(-20,12,24),V(0,3,0));big(T('deux'),'2 H 40',330,230,'#ff4438')}break;
 case 'depart': if(!after('le'))D(0,V(9,7,14),V(6,6,10),V(-2,4,0));else if(!after('tu')){calendar(T('le'),'AVRIL 1912','10',300)}else if(!after('Direction'))route(u,u*.25,true);else if(!after("C'est"))route(u,.25+T('Direction')*.45,true);else N({calm:true,move:true},V(20,3,38),V(12,8,30),V(0,5,4));break;
 case 'warn': if(!after('la',1)){calendar(su,'AVRIL 1912','14',300)}else if(!after('Mais'))radio(t,T('la',1));else if(!after('en')){N({calm:true,move:true},V(16,2.5,26),V(11,2.5,18),V(0,3,6));big(T('quarante'),'≈ 40 KM/H',330,170,'#ffd23f')}else N({calm:true,move:true},V(0,14,-40),V(0,10,-30),V(0,4,20));break;
 case 'hit': if(!after('voit'))N({calm:true,move:true,berg:[9,70]},V(0,9,16),V(0,8.5,20),V(1,4,60));else if(!after('Trop'))N({calm:true,berg:[8,50-u*5]},V(0,7,22),V(1,6.5,24),V(5,3,48));else if(!after("L'iceberg")){N({calm:true,berg:[8,38-u*5]},V(-6,6,6),V(-3,6,10),V(7,3,32));big(T('Trop'),'TROP TARD',330,190,'#ff4438')}else if(!after('Toi')){const q=1-clamp(u/1.5);shake(q,()=>N({berg:[8.2,22-T("L'iceberg")*7]},V(17,4,30),V(14,3.5,24),V(3,2.5,12)))}else shake(Math.max(0,.5-u*.4),()=>Co(0,V(0,2,5),V(0,2,2),V(0,1.8,-10)));break;
 case 'flood': if(!after("l'eau"))Co(.1,V(0,3,5),V(0,2.4,3),V(0,0,-6));else if(!after('Trop'))Co(.3+T("l'eau")*.5,V(1,2.6,4),V(0,2.2,1),V(0,.8,-9));else if(!after('Le'))cross(t,u+.3);else{cross(t,2+u);big(T('flotter'),'CONDAMNÉ',420,180,'#ff4438')}break;
 case 'boats': if(!after('Il'))D(0,V(3,6,12),V(1,5.4,8),V(-3,4,-1));else if(!after('et')){D(0,V(-1,12,13),V(-1,9,10),V(-3,3,-1));big(T('2'),'2 200',330,250,'#fff');big(T('2')-.2,'PERSONNES',520,100,'#ffd23f')}else if(!after('De')){N({sink:.08,boats:true},V(12,6,14),V(10,5,8),V(2,4,0));big(T('vingt'),'20 CANOTS',330,180,'#ffd23f')}else{seats(t,u);big(T('De'),'1 178 PLACES',400,150,'#7fe08a')}break;
 case 'empty': if(!after('Au'))D(.1,V(7,6,7),V(6,5,5),V(1,4,0));else if(!after('Beaucoup')){D(.25+u*.15,V(5,8,5),V(4,7,3),V(1.2,3,0));big(T('moitié'),'À MOITIÉ VIDES',330,130,'#ffd23f')}else if(!after('pour'))D(.6,V(-4.5,8,8),V(-3.5,7.2,5.5),V(1.5,3,0));else D(.75+u*.15,V(10,1.6,9),V(8,1.4,6),V(1,2,0));break;
 case 'first': if(!after('Si'))D(.15,V(-7,7,11),V(-5,5.6,8),V(0,3.8,-1));else if(!after('ta'))D(.3,V(-6,4.8,0),V(-4.5,4.7,0),V(1.4,3.4,0));else if(!after('Si',1))D(.55+u*.1,V(-2,5.4,3),V(-1.6,5.2,1.5),V(2,2.4,0));else if(!after('les',2))Co(.35,V(0,1.8,5),V(0,1.8,3),V(0,1.6,-14));else{Co(.8,V(0,3.4,4),V(0,2.8,2),V(0,1,-12));big(T('troisième'),'3e CLASSE',330,190,'#fff')}break;
 case 'sink': if(!after('Les'))N({sink:.3+u*.05,boats:true},V(30,7,22),V(25,6,18),V(0,3,2));else if(!after("L'avant")){deck(t,1);path(u,d,V(-1,7.5,-2),V(-2.5,6.4,-5),V(-4.8,4.2,-11));cam.rotateZ(.14);r3(dk)}else if(!after("L'arrière"))N({sink:.55+u*.12,boats:true},V(14,3,32),V(11,3,27),V(0,2,10));else N({sink:.85+u*.1,boats:true},V(34,3,4),V(30,4,-2),V(0,6,-6));break;
 case 'last': if(!after('le'))clockFace(su,2,20,'2 H 20');else if(!after('Puis'))shake(1-clamp(T('brise')/1.2),()=>N({sink:1,split:sm(T('brise')/1.4),boats:true},V(32,6,14),V(29,5,10),V(0,4,0)));else if(!after('Il'))N({sink:1,split:1+u*.25,boats:true},V(26,4,12),V(24,4,8),V(0,2,0));else N({gone:true,boats:true},V(0,9,30),V(0,13,34),V(0,2,0),V(0,9,0));break;
 case 'water': if(!after('Le')){N({gone:true,boats:true},V(9,1.6,14),V(8,1.2,9),V(2,1,-4));big(T('moins'),'-2 °C',360,260,'#9fd8ff')}else if(!after('En')){thermo(t,u);big(u,'-2 °C',370,240,'#9fd8ff')}else N({gone:true,boats:true},V(-6,2,4),V(-8,3,8),V(-12,0,-6));break;
 case 'dawn': if(!after('un'))clockFace(su,4,0,'4 H DU MATIN');else if(!after('Il')){night(t,{gone:true,boats:true});ship.visible=true;ship.position.set(-30,0,30);ship.rotation.set(0,1.9,0);path(u,d,V(16,6,-22),V(11,5,-16),V(-18,3,18));r3(ns);ship.rotation.set(0,0,0);big(T('Carpathia'),'LE CARPATHIA',330,140,'#fff')}else if(!after('Environ',1)){N({gone:true,boats:true},V(4,14,16),V(2,10,12),V(0,0,-2));counter(T('Il'),700,'SURVIVANTS',350,'#7fe08a',.9)}else{figures(t,u);counter(u,1500,'NE REVIENDRONT PAS',330,'#fff',.9)}break;
 case 'wreck': if(!after('à')){F(V(22,14,30),V(16,10,22),V(-1,1,0));big(T('1985'),'1985',330,250,'#ffd23f')}else{F(V(8,4,30),V(5,5,24),V(1,2,6));big(T('à'),'3 800 m',330,230,'#9fd8ff')}break;
 case 'end': if(!after('Tu'))N({sink:.25,boats:true},V(28,10,32),V(24,8,28),V(0,3,2));else if(!after('ou')){D(.5,V(7,6,8),V(5,5,5),V(1.2,3,0))}else{N({sink:.7,boats:true},V(22,4,26),V(30,9,32),V(0,3,3));big(T('ou'),'ET TOI ?',330,220,'#fff')}break;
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
 g.drawImage(grain[Math.floor(t*15)%4],0,0,W,H);if(hash(Math.floor(t*12))<.12){g.fillStyle='rgba(255,255,255,.22)';g.fillRect(hash(Math.floor(t*12)+3)*W,0,2,H)}g.drawImage(vig,0,0);captions(t)}
window.info=info;window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.9)};window.ready=true;
