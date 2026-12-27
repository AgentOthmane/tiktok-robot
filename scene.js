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
/* ===== DANS LA PEAU D'UN HABITANT DE POMPÉI ===== */
const red=lam(0xb4523a),stone=lam(0xd9cdb2),wall=[0xd9a066,0xc9694a,0xe6d3a8,0xb98a5e,0xd8b48a];
function column(s,x,z,h=3.6){mesh(s,cyl(.24,.3,h,10),stone,x,h/2,z);mesh(s,box(.75,.2,.75),stone,x,h+.1,z)}
function volcanoMesh(s,x,y,z,sc,c=0x5c6e3e){const v=new THREE.Group();s.add(v);v.position.set(x,y,z);v.scale.setScalar(sc);const q=new THREE.CylinderGeometry(4,30,19,40,8,true),a=q.attributes.position;for(let i=0;i<a.count;i++){const k=1+(hash(Math.floor(i/41)*41+i%41%40)-.5)*.16;a.setX(i,a.getX(i)*k);a.setZ(i,a.getZ(i)*k)}q.computeVertexNormals();mesh(v,q,lam(c,{side:THREE.DoubleSide}),0,9.5,0);return v}
function roman(s,x,z,c,sc=.9){const p=person(s,x,z,c,sc);mesh(p,cyl(.34,.56,1.15,10),lam(c),0,.9,0);return p}
/* town street, mount in the distance */
const tw=scene('#3d7fc4','#e9d7b0','#7a6548',60,220,1.7,0xffe2b0,2.6);ground(tw,0x9a8458,400,0,.1);mesh(tw,box(7,.1,90),lam(0x6c6660,{}),0,.1,0);
for(let i=0;i<150;i++)mesh(tw,box(.8+hash(i),.08,.8+hash(i+1)),lam([0x7d766e,0x5f5a55,0x8a8279][i%3]),(hash(i+2)-.5)*6,.17,(hash(i+3)-.5)*80);
const roofs=[];for(let i=0;i<11;i++)for(const sd of [-1,1]){const n=i*2+(sd>0),x=sd*8,z=16-i*6.2,h=2.8+hash(n)*2,b=new THREE.Group();tw.add(b);b.position.set(x,0,z);mesh(b,box(4.6,h,5.4),lam(wall[n%5]),0,h/2,0);mesh(b,box(4.7,.7,5.5),lam(0x8a3a2a),0,.35,0);
 const r=new THREE.Group();b.add(r);r.position.y=h;for(const k of [-1,1]){const t_=mesh(r,box(2.8,.2,5.8),red,k*1.25,.55,0);t_.rotation.z=-k*.42}roofs.push({r,h,k:n});
 mesh(b,box(.1,1.8,1.1),lam(0x3a2414),-sd*2.32,.9,0);for(const w of [-1.8,1.8])mesh(b,box(.1,.7,.7),bas(0x2a1c10),-sd*2.32,1.9,w);mesh(b,box(1,.1,2.4),lam([0x9c2f2f,0x2f5f8f,0xc99a2e][n%3]),-sd*2.8,2.5,0).rotation.z=sd*-.25}
for(let i=0;i<14;i++)for(const sd of [-1,1])column(tw,sd*4.6,14-i*4.6,2.8);
const mount=volcanoMesh(tw,0,-2,-130,2.1);
const stall=new THREE.Group();tw.add(stall);stall.position.set(-3.4,0,4);mesh(stall,box(1.6,1,2.6),lam(0x7a5230),0,.5,0);mesh(stall,box(2,.12,3),lam(0xb03a2e),-.2,2.7,0).rotation.z=-.15;for(const z of [-1.35,1.35])mesh(stall,box(.1,2.7,.1),lam(0x4a3220),.7,1.35,z);
for(let i=0;i<12;i++){const l=mesh(stall,sph(.24,12),lam(0xd99a45),-.35+(i%3)*.4,1.12,-.9+Math.floor(i/3)*.6);l.scale.set(1,.55,1)}
const baker=roman(tw,-4.6,4,0xe6dcc8);baker.rotation.y=Math.PI/2;const buyer=roman(tw,-1.9,4.3,0x8a3f46);buyer.rotation.y=-Math.PI/2;buyer.arms[0].rotation.x=-1.4;
const folk=[];for(let i=0;i<22;i++)folk.push(roman(tw,(hash(i)-.5)*5.5,12-i*2.6,[0xe6dcc8,0x8a3f46,0x3f5f7a,0xc99a2e,0x5a6a3a][i%5]));
const dust=[];for(let i=0;i<70;i++)dust.push(sprite(tw,0x8a8078,1,0,0,0,0,false));
const NP=1400,stones=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.11,0),lam(0xbfb6a8,{}),NP),dm=new THREE.Object3D();stones.frustumCulled=false;tw.add(stones);
const pile=mesh(tw,box(60,1,100),lam(0x8d857a,{}),0,-1,0);
function town(t,o){const dk=o.dark||0;tw.background=dk>.5?new THREE.Color(0x15100f):tw.userData.sky||(tw.userData.sky=tw.background);tw.fog.color.set(0xe9d7b0).lerp(new THREE.Color(0x15100f),dk);tw.fog.near=60-dk*48;tw.fog.far=220-dk*150;tw.hemi.intensity=1.7-dk*.9;tw.sun.intensity=2.6-dk*2.2;mount.visible=dk<.5;
 folk.forEach((f,i)=>{f.visible=!o.empty;const run=o.run;f.rotation.y=run?0:(i%2?0:Math.PI);f.position.z=wrap(12-i*2.6+(run?1:i%2?1:-1)*t*(run?4.5:.8),-42,18);f.walk(t+i,run?11:4,run?.7:.4)});
 baker.visible=buyer.visible=!!o.shop;
 dm.scale.setScalar(1);for(let i=0;i<NP;i++){const y=13-((hash(i+2)*13+t*(8+hash(i+5)*5))%13);dm.position.set((hash(i)-.5)*22,y,(hash(i+1)-.5)*40+4);dm.rotation.set(t*3+i,i,t*2);dm.scale.setScalar(o.fall?.6+hash(i+7):0);dm.updateMatrix();stones.setMatrixAt(i,dm.matrix)}stones.instanceMatrix.needsUpdate=true;
 pile.position.y=-1+(o.pile||0)*1.4;
 roofs.forEach(q=>{const c=clamp((o.collapse||0)*1.6-hash(q.k)*.6);q.r.position.y=q.h-c*c*(q.h-1);q.r.rotation.z=c*(hash(q.k+1)-.5)*.7;q.r.rotation.x=c*(hash(q.k+2)-.5)*.4});
 dust.forEach((s,i)=>{const u=(t*.6+hash(i))%1,q=roofs[i%roofs.length];s.material.opacity=o.collapse?.55*(1-u)*clamp(o.collapse*3):0;s.position.set(Math.sign(q.r.parent.position.x)*(6+hash(i+1)*2),1+u*3,q.r.parent.position.z+(hash(i+2)-.5)*5);s.scale.setScalar(1.5+u*4)})}
/* volcano seen from the bay */
const vo=scene('#3f6f9f','#d8b88a','#33404a',90,330,1.6,0xffd9a0,2.4);ground(vo,0x6f7a42,500,0,.6);mesh(vo,box(400,.2,90),new THREE.MeshPhongMaterial({color:0x1f5f86,shininess:80}),0,.6,62);
volcanoMesh(vo,0,0,-20,1.6);const crater=sprite(vo,0xff7a1c,16,0,31,-20,0);
for(let i=0;i<150;i++){const x=(hash(i+3)-.5)*55,z=38+(hash(i+4)-.5)*20;mesh(vo,box(1.3,1+hash(i)*1.4,1.3),lam(wall[i%5]),x,1,z);mesh(vo,cone(1.1,.6,4),red,x,2+hash(i)*.8,z).rotation.y=Math.PI/4}
const trees=bushes(vo,700,i=>[(hash(i+51)-.5)*190,-30+hash(i+52)*55],0x2f5a2c);
const column_=[];for(let i=0;i<230;i++)column_.push(sprite(vo,[0x6e625c,0x8a7d74,0x4e4644,0xa09286][i%4],1,0,0,0,0,false));
const flow=[];for(let i=0;i<220;i++)flow.push(sprite(vo,[0x7a6a60,0x9a8a7c,0x54474a][i%3],1,0,0,0,0,false));
const embers=[];for(let i=0;i<60;i++)embers.push(sprite(vo,0xff9a2a,.8,0,0,0,0));
/* erupt: 0..1 growth of the column; surge: 0..1 the avalanche going down towards the town */
function volcano(t,o){const e=o.erupt||0,q=o.surge;const dk=o.dark||0;vo.fog.color.set(0xd8b88a).lerp(new THREE.Color(0x221a18),dk);vo.hemi.intensity=1.6-dk;vo.sun.intensity=2.4-dk*2;crater.material.opacity=e?.85+.15*Math.sin(t*9):0;
 column_.forEach((s,i)=>{const u=(hash(i)+t*.09)%1,h=u*62*e,sp=2+u*u*26*e,a=hash(i+1)*TAU+t*.2,top=u>.78?(u-.78)*90:0;s.position.set(Math.cos(a)*(sp*hash(i+2)+top*hash(i+4))+u*u*8,31+h-top*.25,-20+Math.sin(a)*(sp*hash(i+3)+top*hash(i+5)));s.scale.setScalar(4+u*15);s.material.opacity=e?clamp(u*8)*.93:0});
 embers.forEach((s,i)=>{const u=(t*.7+hash(i))%1,a=hash(i+1)*TAU;s.position.set(Math.cos(a)*u*16,31+u*26-u*u*30,-20+Math.sin(a)*u*10);s.material.opacity=e?1-u:0});
 flow.forEach((s,i)=>{const lag=hash(i)*.45,p=q==null?0:clamp(q*1.45-lag),r=4+p*52,y=Math.max(0,19*1.6*(1-(r-6.4)/41))+3;s.position.set((hash(i+1)-.5)*(8+p*46),y+hash(i+2)*5*(1+p)+Math.sin(t*4+i)*.4,-20+r*(.92+hash(i+3)*.16));s.scale.setScalar(3+p*9+hash(i+4)*3);s.material.opacity=q==null||p<=0?0:.92})}
/* excavation site: broken walls, columns, diggers */
const dg=scene('#5a9ad8','#f0dfba','#8a6f4a',50,190,1.9,0xfff0d0,2.6);ground(dg,0xa8905f,400,0,.35);volcanoMesh(dg,30,-3,-120,1.6,0x6f7488);
for(let i=0;i<70;i++){const x=(hash(i+201)-.5)*46,z=(hash(i+202)-.5)*46-8;if(Math.abs(x)<3)continue;const h=.6+hash(i+203)*2.8,w=2+hash(i+204)*3,hor=i%2;mesh(dg,box(hor?w:.5,h,hor?.5:w),lam(wall[i%5]),x,h/2,z);mesh(dg,box((hor?w:.5)*.5,.6,(hor?.5:w)*.5),lam(wall[(i+2)%5]),x,h+.2,z)}
for(let i=0;i<9;i++)for(const sd of [-1,1])column(dg,sd*3.6,10-i*4,i%3===0?3.8:1+hash(i*5+sd)*2);
for(let i=0;i<60;i++)mesh(dg,box(.9,.1,.9),lam(i%2?0x8d867c:0x6f6962),(i%5-2)*1.1,.22,11-Math.floor(i/5)*3);
for(let i=0;i<14;i++){const m=mesh(dg,cone(1.6+hash(i),1.4+hash(i+1),8),lam(0x8a7558),(i%2?1:-1)*(9+hash(i+2)*6),.7,12-i*3)}
const workers=[];for(let i=0;i<6;i++){const p=person(dg,(i%2?1:-1)*(1.6+hash(i)),7-i*3.6,[0x6a4a3a,0x3a4a6a,0x55603a][i%3],.95);mesh(p,cyl(.34,.34,.07,12),lam(0xd9c089),0,2.3,0);mesh(p.arms[1],box(.09,1.3,.09),lam(0x5a4020),0,-1,.2);workers.push(p)}
function dig(t){workers.forEach((p,i)=>{p.rotation.y=(i%2?-1:1)*1.3;p.arms[1].rotation.x=-1+Math.sin(t*6+i)*.8;p.arms[0].rotation.x=-.8+Math.sin(t*6+i)*.5})}
/* ---- 2D ---- */
const RB={lo0:13.6,lo1:15.0,la0:40.3,la1:41.25};
function mapBay(u,zoom,o={}){const c=o.c||[14.36,40.75],s=zoom,P=([lo,la])=>[540+(lo-c[0])*s*.76,800-(la-c[1])*s];g.fillStyle='#0b2a45';g.fillRect(0,0,W,H);
 g.save();pathR(g,allR,P);g.clip('evenodd');const k=relief.width/360;const [x0,y0]=P([c[0]-6,c[1]+6]),[x1,y1]=P([c[0]+6,c[1]-6]);g.filter='saturate(1.3) brightness(.95)';g.drawImage(relief,(c[0]-6+180)*k,(90-c[1]-6)*k,12*k,12*k,x0,y0,x1-x0,y1-y0);g.filter='none';g.restore();pathR(g,allR,P);g.strokeStyle='#ffe9a8';g.lineWidth=5;g.stroke();return P}
function pin(P,p,name,u,color='#ffd23f',dy=-52){if(u<0)return;const [x,y]=P(p),k=sm(u/.2);g.save();g.translate(x,y);g.scale(k,k);disc(0,0,16,color);g.strokeStyle=color;g.lineWidth=6;g.globalAlpha=1-(u*1.3)%1;g.beginPath();g.arc(0,0,20+((u*1.3)%1)*60,0,TAU);g.stroke();g.globalAlpha=1;txt(name,0,dy,54,'#fff');g.restore()}
const VES=[14.426,40.821],POM=[14.487,40.749],NAP=[14.25,40.85],MIS=[14.085,40.785];
function phone(t,u){bg('#3a1020','#08040a');rays(t,'rgba(255,120,60,.08)');const k=sm(u/.2);g.save();g.translate(540,770);g.scale(lerp(.5,1,k),lerp(.5,1,k));g.fillStyle='#caa04a';rr(-290,-420,580,60,20,'#caa04a');rr(-290,360,580,60,20,'#caa04a');const q=clamp(u/6+.25);g.strokeStyle='#e8f4ff';g.lineWidth=14;g.beginPath();g.moveTo(-240,-360);g.bezierCurveTo(-240,-150,-28,-90,-28,0);g.bezierCurveTo(-28,90,-240,150,-240,360);g.moveTo(240,-360);g.bezierCurveTo(240,-150,28,-90,28,0);g.bezierCurveTo(28,90,240,150,240,360);g.stroke();
 g.fillStyle='#e8b45a';g.beginPath();g.moveTo(-190*(1-q),-250+q*200);g.lineTo(190*(1-q),-250+q*200);g.lineTo(14,-10);g.lineTo(-14,-10);g.fill();g.beginPath();g.moveTo(-220,355);g.quadraticCurveTo(0,330-q*330,220,355);g.fill();g.fillRect(-7,0,14,350-q*120);g.restore();big(u-.2,'24 H',270,230,'#ff4438')}
function cracks(t,u){const P=mapBay(u,900);for(let i=0;i<5;i++){const p=(u*.9+i*.2)%1,[x,y]=P(POM);g.strokeStyle=`rgba(255,80,50,${1-p})`;g.lineWidth=12;g.beginPath();g.arc(x,y,30+p*430,0,TAU);g.stroke()}pin(P,POM,'POMPÉI',u)}
function strata(t,u){const gr=g.createLinearGradient(0,0,0,700);gr.addColorStop(0,'#2a2226');gr.addColorStop(1,'#8a6a55');g.fillStyle=gr;g.fillRect(-100,-100,1300,2200);const q=sm(u/3),base=1300;
 for(const [x,h,c] of [[90,230,'#d9a066'],[300,330,'#c9694a'],[520,200,'#e6d3a8'],[720,300,'#b98a5e'],[900,240,'#d8b48a']]){g.fillStyle=c;g.fillRect(x,base-h,170,h);g.fillStyle='#8a3a2a';g.beginPath();g.moveTo(x-20,base-h);g.lineTo(x+85,base-h-80);g.lineTo(x+190,base-h);g.fill();g.fillStyle='#2a1c10';g.fillRect(x+65,base-90,44,90)}
 g.fillStyle='#4a3a2a';g.fillRect(-100,base,1300,800);const layers=[['#b9ada0',.45],['#7d7068',.3],['#5f524c',.25]];let y=base;for(const [c,f] of layers){const h=640*f*q;g.fillStyle=c;g.beginPath();g.moveTo(-100,y);for(let x=-100;x<=1180;x+=80)g.lineTo(x,y-h+Math.sin(x*.01+f*20)*18);g.lineTo(1180,y);g.fill();y-=h}
 for(let i=0;i<300;i++)disc(hash(i)*W,wrap(hash(i+1)*H+t*300,0,base-640*q),2+hash(i+2)*4,'rgba(220,210,200,.6)')}
function fresco(t,u){bg('#8a2f22','#3a100c');const k=sm(u/.25);g.save();g.translate(540,780);g.scale(lerp(1.4,1,k),lerp(1.4,1,k));rr(-430,-470,860,940,10,'#d9a441');rr(-400,-440,800,880,6,'#a8382a');rr(-300,-340,600,520,4,'#e9d9b0');g.fillStyle='#5a8a5a';g.beginPath();g.moveTo(-300,180);g.quadraticCurveTo(-100,-60,60,100);g.quadraticCurveTo(180,0,300,120);g.lineTo(300,180);g.fill();for(const [x,y] of [[-160,-160],[40,-230],[180,-120]]){g.strokeStyle='#3a2a20';g.lineWidth=8;g.beginPath();g.moveTo(x-40,y);g.quadraticCurveTo(x-20,y-30,x,y);g.quadraticCurveTo(x+20,y-30,x+40,y);g.stroke()}for(let i=0;i<9;i++)disc(-240+i*60,300,18,i%2?'#e9d9b0':'#d9a441');g.restore();for(let i=0;i<70;i++){g.fillStyle='rgba(120,105,90,.9)';const x=hash(i)*W,y=hash(i+1)*H+sm(u/1.2)*1900;g.beginPath();g.arc(x,y,20+hash(i+2)*60,0,TAU);g.fill()}}
/* plaster poured into hollows: only abstract, rounded shapes, no bodies */
function plaster(t,u,fill){const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#8d8074');gr.addColorStop(1,'#4a4038');g.fillStyle=gr;g.fillRect(-100,-100,1300,2200);for(let i=0;i<900;i++)disc(hash(i+400)*W,hash(i+401)*H,2+hash(i+402)*8,'rgba(0,0,0,.2)');
 const holes=[[300,860,120,250,-.3],[640,760,100,290,.15],[800,1110,190,95,.1]];holes.forEach(([x,y,rx,ry,a],i)=>{g.save();g.translate(x,y);g.rotate(a);g.beginPath();g.ellipse(0,0,rx,ry,0,0,TAU);g.fillStyle='#17110d';g.fill();g.strokeStyle='#b5a796';g.lineWidth=14;g.stroke();g.clip();const q=sm((fill-i*.18)/.8);g.fillStyle='#f4efe4';g.fillRect(-rx-10,ry-2*ry*q,2*rx+20,2*ry*q+10);g.restore()});
 const q=clamp(fill/1.4);if(q>0&&q<1){g.save();g.translate(360+q*430,420);rr(-70,-90,140,120,24,'#8a6a44');g.strokeStyle='#f4efe4';g.lineWidth=22;g.beginPath();g.moveTo(-40,20);g.quadraticCurveTo(-90,110,-80,330);g.stroke();g.restore()}}
function candles(t,u,n){bg('#1a0f10','#000');for(let i=0;i<n;i++){const x=90+(i%12)*82,y=1000+Math.floor(i/12)*85,a=sm((u-i*.012)/.3);if(a<=0)continue;g.globalAlpha=a;rr(x-9,y,18,40,4,'#e8e0cc');g.fillStyle='#ffd27a';g.beginPath();g.ellipse(x+Math.sin(t*9+i)*2,y-16,7,16,0,0,TAU);g.fill();g.globalAlpha=1}}
function third(t,u){bg('#2a2030','#050408');const q=sm(u/.8);g.save();g.translate(540,760);g.beginPath();g.ellipse(0,0,420,300,-.15,0,TAU);g.fillStyle='#d9a066';g.fill();g.save();g.clip();g.fillStyle='#6b5c52';g.beginPath();g.moveTo(0,0);g.arc(0,0,600,-.9,-.9+TAU/3*q);g.fill();g.strokeStyle='rgba(60,30,10,.55)';g.lineWidth=6;for(let i=-7;i<8;i++){g.beginPath();g.moveTo(i*65,-320);g.lineTo(i*65+90,320);g.moveTo(-440,i*55);g.lineTo(440,i*55-70);g.stroke()}g.restore();g.strokeStyle='#ffe9a8';g.lineWidth=16;g.beginPath();g.ellipse(0,0,420,300,-.15,0,TAU);g.stroke();g.restore();big(u-.3,'1/3 ENSEVELI',300,140,'#ffd23f')}
function redZone(t,u){const P=mapBay(u,lerp(1500,1900,clamp(u/4)),{c:[14.42,40.8]}),[x,y]=P(VES),q=sm(u/.9),r=300*q;g.fillStyle='rgba(230,40,30,.38)';g.beginPath();g.ellipse(x,y,r,r*.9,0,0,TAU);g.fill();g.strokeStyle='#ff4438';g.lineWidth=10;g.stroke();for(let i=0;i<420;i++){const a=hash(i)*TAU,d=Math.sqrt(hash(i+1))*r;disc(x+Math.cos(a)*d,y+Math.sin(a)*d*.9,4,`rgba(255,240,170,${.5+.5*Math.sin(t*4+i)})`)}pin(P,VES,'VÉSUVE',u,'#fff')}
const CUT={hook:['Et','acheter'],intro:['en','Une','près'],life:['des#1','un','et'],mount:['La','ignorent'],quake:['un','Certains'],boom:['la'],cloud:['monte','De','un','Il'],dark:['Des','sur'],choice:['Fuir','ou','attendre'],stay:['Mais','Des','Sous'],night:['On','Tu'],surge:['une','dévale','Personne'],bury:['sous','Et'],dig:['on','des','des#1','Comme'],cast:["d'étranges",'on','Des','Des#1'],count:['victimes','Et','dort'],today:["n'est",'Sa','Et','dans'],end:['quand','tu#1','ou']};
const cuts=[],shots=[];for(const m of meta){const starts=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const t=at(m.id,w,+(n||0));if(t-starts[starts.length-1]>.55&&m.b-t>.55)starts.push(t-.06)}
 const all=[];starts.forEach((s,i)=>{const e=starts[i+1]??m.b,n=Math.max(1,Math.round((e-s)/2.3));for(let k=0;k<n;k++)all.push(s+(e-s)*k/n)});
 all.forEach((s,k)=>{cuts.push(s);shots.push({id:m.id,a:s,b:all[k+1]??m.b,k,m})})}
/* sound events, on words */
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
export const info={cuts,end:meta[meta.length-1].b,events:E};
ev(.02,'slam',1);ev(at('hook','heures'),'boom',.8);ev(at('hook','heures')+.2,'tick',1);ev(at('hook','pain'),'door',.8);
ev(at('intro','Pompéi'),'ping',.8);ev(at('intro','79'),'flip',.8);ev(S.intro.a,'birds',1);ev(at('life','boutiques'),'crowd',.5);ev(at('mount','montagne'),'birds',.7);ev(at('mount','volcan'),'low',1);
ev(at('quake','séisme'),'rumble',1);ev(at('quake','ravagé'),'boom',.7);ev(S.boom.a,'riser',1);ev(at('boom','explose'),'explo',1);ev(at('boom','explose'),'boom',1);ev(at('boom','explose')+.3,'rumble',1);
ev(at('cloud','colonne'),'rumble',1);ev(at('cloud','Pline'),'ping',.6);ev(at('cloud','pin'),'slam',.7);ev(at('dark','nuit'),'low',1);ev(at('dark','pierres'),'rain',1);ev(at('dark','tête'),'slam',.6);
ev(at('choice','choix'),'heart',1);ev(at('choice','Fuir'),'slice',.8);ev(at('choice',"t'enfermer"),'door',1);ev(at('stay','pierres'),'rain',1);ev(at('stay','toits'),'explo',.7);ev(at('stay',"s'effondrent"),'slam',1);
ev(at('night','nuit'),'heart',1);ev(at('night','pire'),'heart',1);ev(at('surge','matin')-.5,'riser',1);ev(at('surge','avalanche'),'boom',1);ev(at('surge','dévale'),'rumble',1);ev(at('surge','dévale'),'wind',1);ev(at('surge','courir'),'heart',1);
ev(at('silence','Pompéi'),'low',1);ev(at('bury','disparaît'),'rumble',.7);ev(at('bury','siècles'),'flip',.7);ev(at('dig','1748'),'slam',.8);for(let i=0;i<8;i++)ev(at('dig','creuser')-.2+i*.22,'scratch',.6);ev(at('dig','rues'),'ping',.6);ev(at('dig','fresques'),'ping',.6);ev(at('dig','graffitis'),'ping',.6);
ev(at('cast','vides'),'low',.8);ev(at('cast','plâtre'),'spray',.5);ev(at('cast','silhouettes'),'heart',1);ev(at('count','millier'),'slam',.8);ev(at('count','tiers'),'ping',1);
ev(at('today','Vésuve'),'boom',.7);ev(at('today','1944'),'flip',.8);ev(at('today','centaines'),'riser',.8);ev(at('today','rouge'),'slam',1);
ev(at('end','explose'),'explo',.8);ev(at('end','fuis'),'ping',1);ev(at('end','restes'),'ping',1);ev(at('end','maison')+.3,'boom',1);
function draw(t,sh){const {id,k,m}=sh,u=t-sh.a,d=sh.b-sh.a,su=t-m.a;const T=(w,n)=>t-at(id,w,n||0),after=(w,n)=>t>=at(id,w,n)-.06;
 const Tw=(o,p0,p1,l0,l1)=>{town(t,o);path(u,d,p0,p1,l0,l1);r3(tw)},Vo=(o,p0,p1,l0,l1)=>{volcano(t,o);path(u,d,p0,p1,l0,l1);r3(vo)};
 switch(id){
 case 'hook': if(!after('Et'))phone(t,su+.25);else if(!after('acheter'))Tw({shop:true},V(2.5,3,11),V(1,2.6,9),V(-2.6,1.4,4));else Tw({shop:true},V(.6,2.2,7),V(-.4,1.9,5.6),V(-3.6,1.2,4));break;
 case 'intro': if(!after('en'))Tw({},V(0,9,26),V(0,6,20),V(0,2,-10));else if(!after('Une')){Tw({},V(0,3,16),V(0,2.6,12),V(0,3,-30));big(T('79'),'AN 79',350,230,'#fff')}else if(!after('près'))Tw({},V(-1.5,2,8),V(1.5,2,2),V(1,1.5,-12));else{const P=mapBay(su,lerp(520,1150,sm(T('près')/1.8)));pin(P,NAP,'NAPLES',T('près'),'#7cc4ff');pin(P,POM,'POMPÉI',T('près')-.3,'#ffd23f',64)}break;
 case 'life': if(!after('des',1))Tw({shop:true},V(1.5,2.6,10),V(0,2.2,8),V(-3,1.4,3));else if(!after('un')){town(t,{});path(u,d,V(3,1.8,0),V(1,2,-6),V(-3,2,-14));r3(tw)}else if(!after('et')){g.fillStyle='#c9a96e';g.fillRect(-100,-100,1300,2200);g.save();g.translate(540,800);g.rotate(su*.04);for(let i=7;i>0;i--){g.beginPath();g.ellipse(0,0,110+i*52,160+i*62,0,0,TAU);g.fillStyle=i%2?'#d9c8a0':'#a88a5a';g.fill()}g.beginPath();g.ellipse(0,0,140,200,0,0,TAU);g.fillStyle='#e8c87a';g.fill();for(let i=0;i<520;i++){const a=hash(i)*TAU,r=1.45+hash(i+1)*1.9;disc(Math.cos(a)*(110+r*105),Math.sin(a)*(160+r*125),7,['#8a2f22','#f4efe4','#2f5f8f'][i%3])}g.restore();big(T('un'),'AMPHITHÉÂTRE',290,130,'#fff')}else{Tw({},V(0,16,28),V(0,12,20),V(0,0,-12));big(T('dix'),'10 000+',330,230,'#ffd23f');big(T('dix')-.2,'HABITANTS',500,110,'#fff')}break;
 case 'mount': if(!after('La'))Tw({},V(0,2.2,6),V(0,4,2),V(0,4,-40),V(0,22,-130));else if(!after('ignorent'))Vo({},V(-50,20,95),V(-30,18,85),V(0,14,-20));else{Vo({},V(10,8,75),V(4,12,55),V(0,20,-20));big(T('volcan'),'UN VOLCAN',330,180,'#ff4438')}break;
 case 'quake': {const sx=Math.sin(t*47)*(1-clamp(su/3))*14;g.save();g.translate(sx,sx*.5);if(!after('un'))cracks(t,su);else if(!after('Certains')){Tw({collapse:.35+u*.05},V(2,3,13),V(1,2.5,9),V(-3,2,-4));big(T('un'),'17 ANS PLUS TÔT',310,110,'#fff')}else Tw({collapse:.55},V(-2,3.4,6),V(-.5,3,4),V(7,2,-3));g.restore()}break;
 case 'boom': if(!after('la'))Tw({shop:true},V(0,3,10),V(0,3.5,8),V(0,8,-40),V(0,14,-80));else{const v=T('la');Vo({erupt:sm((t-at(id,'explose'))/1.2)},V(0,14,100),V(0,18,125),V(0,30,-20));if(t>=at(id,'explose')&&t<at(id,'explose')+.35){g.fillStyle=`rgba(255,200,120,${1-T('explose')/.35})`;g.fillRect(0,0,W,H)}}break;
 case 'cloud': if(!after('monte'))Vo({erupt:1},V(30,6,70),V(22,8,62),V(0,34,-20));else if(!after('De'))Vo({erupt:1},V(0,20,135),V(0,32,150),V(0,30,-20),V(0,55,-20));else if(!after('un')){const P=mapBay(su,1500,{c:[14.29,40.8]});pin(P,VES,'VÉSUVE',u+.5,'#ff4438');pin(P,MIS,'PLINE',T('De')-.2,'#7cc4ff');const [x0,y0]=P(MIS),[x1,y1]=P(VES),q=sm(T('De')/1.2);g.strokeStyle='#fff';g.lineWidth=8;g.setLineDash([22,18]);g.beginPath();g.moveTo(x0,y0);g.lineTo(lerp(x0,x1,q),lerp(y0,y1,q));g.stroke();g.setLineDash([])}else if(!after('Il')){Vo({erupt:1},V(-95,14,150),V(-80,14,140),V(0,38,-20));big(T('dix-sept'),'17 ANS',300,190,'#fff')}else{Vo({erupt:1},V(0,30,170),V(0,32,155),V(0,46,-20));g.save();g.globalAlpha=sm(T('pin')/.3);g.fillStyle='#0d1a10';g.fillRect(112,900,26,380);g.beginPath();g.ellipse(125,900,110,46,0,0,TAU);g.ellipse(80,925,70,34,0,0,TAU);g.ellipse(185,922,70,34,0,0,TAU);g.fill();g.restore();big(T('pin'),'PIN PARASOL',290,140,'#ffd23f')}break;
 case 'dark': if(!after('Des'))Tw({dark:sm(su/1.6)},V(0,2.5,12),V(0,2.2,10),V(0,4,-20));else if(!after('sur'))Tw({dark:.8,fall:true,run:true,pile:.15},V(1.5,2,9),V(.8,1.8,7),V(-.5,2,-6));else Tw({dark:.75,fall:true,run:true,pile:.2},V(0,1.4,5),V(0,1.4,4),V(0,6,-4));break;
 case 'choice': if(!after('Fuir'))Tw({dark:.7,fall:true,pile:.2},V(0,3,9),V(0,2.6,7),V(0,2,-5));else if(!after('ou')){Tw({dark:.6,fall:true,run:true,pile:.2},V(3,3,-6),V(2,2.6,-4),V(0,1.5,8));big(T('Fuir'),'FUIR ?',330,210,'#ffd23f')}else if(!after('attendre')){Tw({dark:.6,fall:true,pile:.25,empty:true},V(1,2.2,4),V(3.4,1.9,3.6),V(8,1.4,3.6));big(T('ou'),'RESTER ?',330,200,'#7cc4ff')}else{g.fillStyle='#120b07';g.fillRect(0,0,W,H);rr(250,330,580,940,20,'#4a2c16');for(let i=0;i<4;i++){g.strokeStyle='#2a170b';g.lineWidth=8;g.strokeRect(300+(i%2)*250,400+Math.floor(i/2)*420,230,380)}disc(760,820,24,'#caa04a');const a=.5+.3*Math.sin(t*13);g.fillStyle=`rgba(255,190,90,${a*.5})`;g.fillRect(250,1270,580,26)}break;
 case 'stay': if(!after('Mais'))Tw({dark:.65,fall:true,pile:.3,empty:true},V(-2,2.6,8),V(-1,2.4,6),V(6,1.8,-2));else if(!after('Des'))Tw({dark:.6,fall:true,pile:.3+T('Mais')*.3,empty:true},V(0,4,11),V(0,3.6,8),V(0,.5,-4));else if(!after('Sous'))Tw({dark:.55,fall:true,pile:.7+T('Des')*.5,empty:true},V(3,4.5,12),V(2,4,9),V(-3,1,-4));else Tw({dark:.5,fall:true,pile:1.2,collapse:sm(T('Sous')/1.3),empty:true},V(0,9,16),V(0,7,11),V(0,2,-6));break;
 case 'night': if(!after('On')){stars(t);disc(760,420,90,'#d8d4c8')}else if(!after('Tu'))Tw({dark:1,fall:true,pile:1.2,collapse:1,empty:true},V(0,4,12),V(0,3.6,9),V(0,2,-6));else{Vo({erupt:.55,dark:.85},V(-30,10,85),V(-20,10,75),V(0,24,-20))}break;
 case 'surge': if(!after('une'))Vo({erupt:.8,dark:.35},V(0,16,90),V(0,16,80),V(0,26,-20));else if(!after('dévale'))Vo({erupt:.7,surge:.08+T('une')*.12,dark:.3},V(18,26,48),V(12,26,44),V(0,24,-20));else if(!after('Personne'))Vo({erupt:.6,surge:.2+T('dévale')*.28,dark:.3},V(0,14,100),V(0,12,88),V(0,14,-10));else{Vo({erupt:.5,surge:.6+T('Personne')*.22,dark:.35},V(0,7,72),V(0,6,66),V(0,10,0));if(k>0){g.fillStyle=`rgba(70,58,52,${sm(u/d)*.9})`;g.fillRect(0,0,W,H)}}break;
 case 'silence': {g.fillStyle='#4a423e';g.fillRect(0,0,W,H);for(let i=0;i<350;i++)disc(wrap(hash(i)*W+Math.sin(t+i)*30,0,W),wrap(hash(i+1)*H+su*90,0,H),2+hash(i+2)*4,'rgba(220,212,204,.55)')}break;
 case 'bury': if(!after('Et'))strata(t,su);else{strata(t,3+su);big(T('Et'),'OUBLIÉE',330,200,'#fff')}break;
 case 'dig': if(!after('on')){calendar(u,'1748')}else if(!after('des')){dig(t);path(u,d,V(6,6,14),V(4,4,11),V(0,1,-2));r3(dg)}else if(!after('des',1)){dig(t);path(u,d,V(0,2,14),V(0,2,7),V(0,1.6,-10));r3(dg)}else if(!after('Comme'))fresco(t,u);else{dig(t);path(u,d,V(-9,10,16),V(-6,8,12),V(1,0,-6));r3(dg)}break;
 case 'cast': if(!after("d'étranges")){dig(t);path(u,d,V(1,9,8),V(.5,6,5),V(0,0,-3));r3(dg)}else if(!after('on'))plaster(t,u,0);else if(!after('Des'))plaster(t,u,T('on'));else if(!after('Des',1))plaster(t,u,T('on'));else{candles(t,T('Des',1),24);big(T('Des',1),'FIGÉS',560,210,'#fff')}break;
 case 'count': if(!after('Et')){candles(t,su,96);big(T('millier'),'+ 1 000',420,260,'#fff');big(T('victimes'),'VICTIMES',620,120,'#ffb35a')}else third(t,T('Et'));break;
 case 'today': if(!after("n'est"))Vo({},V(0,8,95),V(0,10,80),V(0,20,-20));else if(!after('Sa')){Vo({erupt:.25},V(20,42,30),V(10,44,18),V(0,30,-20));big(T("n'est"),'PAS ÉTEINT',320,160,'#ff4438')}else if(!after('Et'))calendar(T('Sa'),'1944');else if(!after('dans')){Vo({},V(-10,30,85),V(8,26,75),V(0,4,20))}else redZone(t,T('dans'));break;
 case 'end': if(!after('quand'))Tw({shop:true},V(1.5,3,11),V(.5,2.6,9),V(-2,2,-4));else if(!after('tu',1))Vo({erupt:sm(T('quand')/.8)},V(0,12,105),V(0,14,115),V(0,34,-20));else if(!after('ou')){Tw({dark:.5,fall:true,run:true},V(2,3,-8),V(1,2.6,-6),V(0,1.5,8));big(T('tu',1),'FUIR ?',420,220,'#ffd23f')}else{const v=T('ou');town(t,{dark:.55,fall:true,run:true});look(V(2,3,-8),V(0,1.5,8));r3(tw);g.save();g.beginPath();g.moveTo(0,1000);g.lineTo(W,820);g.lineTo(W,H);g.lineTo(0,H);g.clip();town(t,{dark:.5,fall:true,empty:true,shop:false});look(V(1,3,8),V(7,2,0));r3(tw);g.restore();g.strokeStyle='#fff';g.lineWidth=16;g.beginPath();g.moveTo(0,1000);g.lineTo(W,820);g.stroke();big(v+.5,'FUIR',300,200,'#ffd23f');big(v-.1,'OU RESTER ?',1150,150,'#7cc4ff')}break;
 }}
function stars(t){bg('#1a1426','#030208');for(let i=0;i<220;i++)disc(hash(i)*W,hash(i+1)*H,1+hash(i+2)*2.5,`rgba(255,235,220,${.25+.35*Math.abs(Math.sin(t+i))})`)}
function calendar(u,year){bg('#2a2030','#050408');rays(u,'rgba(255,190,80,.08)');const k=sm(u/.2);g.save();g.translate(540,780);g.scale(lerp(2.4,1,k),lerp(2.4,1,k));g.rotate(lerp(-.5,-.04,k));rr(-380,-280,760,560,36,'#f5efe0');rr(-380,-280,760,150,36,'#8a2f22');for(const x of [-220,220]){disc(x,-290,28,'#2a2a2a');disc(x,-290,12,'#999')}txt(year,0,80,250,'#17171c',false);g.restore()}
const grain=[0,1,2,3].map(n=>canvas(270,480,x=>{const im=x.createImageData(270,480);for(let i=0;i<im.data.length;i+=4){const v=hash(i*.017+n*7919)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=26}x.putImageData(im,0,0)}));
const vig=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,600,W/2,H/2,1250);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const words=meta.flatMap(m=>m.words.map(w=>({...w,end:m.a+m.d})));const groups=[];{let cur=[];words.forEach((w,i)=>{cur.push(w);const n=words[i+1];if(cur.length===3||/[.?!:]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>12||!n||n.end!==w.end){groups.push(cur);cur=[]}})}
function captions(t){let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i][0].t<=t+.03)gi=i;if(gi<0)return;const G=groups[gi];if(t>G[G.length-1].end+.3)return;const W_=G.map(c=>c.w.replace(/(\d\d)(?=\d{3}$)/,'$1 ').toUpperCase());let size=96;g.font=`900 ${size}px Mont`;const gap=26;let tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1);if(tw>930){size*=930/tw;g.font=`900 ${size}px Mont`;tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1)}
 const k=sm((t-G[0].t)/.09);g.save();g.translate(W/2,1390);g.scale(lerp(.75,1,k),lerp(.75,1,k));let x=-tw/2,on=0;G.forEach((c,i)=>{if(t+.03>=c.t)on=i});G.forEach((c,i)=>{g.font=`900 ${size}px Mont`;const w=g.measureText(W_[i]).width;if(i===on)rr(x-14,-size*.66,w+28,size*1.3,18,'#ff2d55');txt(W_[i],x+w/2,0,size,i===on?'#fff':'#ffe45c');x+=w+gap});g.restore()}
const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const tg=tmp.getContext('2d');
const impacts=E.filter(e=>e[1]==='boom'||e[1]==='slam'||e[1]==='explo'||e[1]==='shot').map(e=>[e[0],e[2]]);
function frame(t){let i=0;for(let j=0;j<shots.length;j++)if(t>=shots[j].a-1e-4)i=j;const sh=shots[i],since=t-sh.a,hit=Math.exp(-since*13),style=i===0?0:[0,1,0,2,1,3][i%6];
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
