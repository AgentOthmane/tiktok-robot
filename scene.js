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
const allR=feats.flatMap(polys),VN=byName('Vietnam'),LA=byName('Laos'),KH=byName('Cambodia'),US=byName('United States of America');
const load=u=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=u});
const relief=await load('shadedrelief.jpg'),topo=await load('etopo1.jpg');
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
function tex(c){const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
/* ===== MAP DATA ===== */
const R={lo0:94,lo1:118,la0:2,la1:28},RS=80; // region px/deg
const RP=([lo,la])=>[(lo-R.lo0)*RS,(R.la1-la)*RS];
function pathR(x,rings,P){x.beginPath();for(const r of rings){r.forEach((p,i)=>{const [a,b]=P(p);i&&Math.abs(p[0]-r[i-1][0])<180?x.lineTo(a,b):x.moveTo(a,b)})}}
const NORTH='rgba(214,48,40,.62)',SOUTH='rgba(36,120,220,.6)',L17=17;
function regionCanvas(mode){return canvas((R.lo1-R.lo0)*RS,(R.la1-R.la0)*RS,(x,w,h)=>{x.imageSmoothingQuality='high';x.filter='saturate(1.35) brightness(.72) contrast(1.15)';
 const s=relief.width/360;x.filter='none';x.fillStyle='#0b2a45';x.fillRect(0,0,w,h);x.save();pathR(x,allR,RP);x.strokeStyle='rgba(90,190,230,.28)';x.lineWidth=40;x.stroke();x.clip();x.filter='saturate(1.45) brightness(.66) contrast(1.2)';x.drawImage(relief,(R.lo0+180)*s,(90-R.la1)*s,(R.lo1-R.lo0)*s,(R.la1-R.la0)*s,0,0,w,h);x.restore();x.filter='none';
 x.lineJoin='round';pathR(x,allR,RP);x.strokeStyle='rgba(255,240,210,.55)';x.lineWidth=3;x.stroke();
 if(mode){const y=RP([100,L17])[1];x.save();x.beginPath();x.rect(0,0,w,y);x.clip();pathR(x,VN,RP);x.fillStyle=NORTH;x.fill();x.restore();x.save();x.beginPath();x.rect(0,y,w,h);x.clip();pathR(x,VN,RP);x.fillStyle=SOUTH;x.fill();x.restore()}
 else{pathR(x,VN,RP);x.fillStyle='rgba(255,190,60,.42)';x.fill()}
 pathR(x,VN,RP);x.strokeStyle='#ffe9a8';x.lineWidth=7;x.stroke()})}
const regA=regionCanvas(false),regB=regionCanvas(true);
const world=canvas(4096,2048,x=>{x.filter='saturate(1.3) brightness(.85) contrast(1.12)';x.drawImage(relief,0,0,4096,2048);x.filter='none';const P=([lo,la])=>[(lo+180)/360*4096,(90-la)/180*2048];
 pathR(x,allR,P);x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=1.5;x.stroke();pathR(x,US,P);x.fillStyle='rgba(60,140,255,.45)';x.fill();pathR(x,VN,P);x.fillStyle='rgba(255,70,50,.9)';x.fill();x.strokeStyle='#ffe9a8';x.lineWidth=3;x.stroke()});
const topoD=canvas(topo.width,topo.height,x=>x.drawImage(topo,0,0)).getContext('2d').getImageData(0,0,topo.width,topo.height).data;
function elev(lo,la){const w=topo.width,h=topo.height,fx=(lo+180)/360*w,fy=(90-la)/180*h,x=Math.floor(fx),y=Math.floor(fy),a=fx-x,b=fy-y,p=(i,j)=>topoD[(j*w+i)*4]/255;
 return lerp(lerp(p(x,y),p(x+1,y),a),lerp(p(x,y+1),p(x+1,y+1),a),b)}
/* ===== THREE ===== */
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
/* ---- 3D terrain ---- */
const hgtS=(lo,la)=>{let h=0;for(const a of [-.13,0,.13])for(const b of [-.13,0,.13])h+=elev(lo+a,la+b);return h/9*2.6};
const terr=scene('#02060f','#0a1b30','#10243a',0,0,1.7,0xffe6c0,1.7);const TK=1.6;
const T3=([lo,la],lift=0)=>V((lo-106)*TK,hgtS(lo,la)+lift,-(la-16)*TK);
function isLand(lo,la){return elev(lo,la)>.004}
let terrMat;{const nx=300,ny=330,q=new THREE.PlaneGeometry((R.lo1-R.lo0)*TK,(R.la1-R.la0)*TK,nx,ny);q.rotateX(-Math.PI/2);const a=q.attributes.position,cx=((R.lo0+R.lo1)/2-106)*TK,cz=-((R.la0+R.la1)/2-16)*TK;q.translate(cx,0,cz);
 for(let i=0;i<a.count;i++){const lo=a.getX(i)/TK+106,la=16-a.getZ(i)/TK;a.setY(i,hgtS(lo,la))}q.computeVertexNormals();terrMat=new THREE.MeshLambertMaterial({map:tex(regA)});mesh(terr,q,terrMat)}
const texA=terrMat.map,texB=tex(regB);
function labelSprite(s,text,color){const c=canvas(512,128,x=>{x.font='900 78px Mont';x.textAlign='center';x.textBaseline='middle';x.lineWidth=16;x.lineJoin='round';x.strokeStyle='#07080d';x.strokeText(text,256,66);x.fillStyle=color;x.fillText(text,256,66)});const o=new THREE.Sprite(new THREE.SpriteMaterial({map:tex(c),depthTest:false,transparent:true}));o.scale.set(5,1.25,1);s.add(o);return o}
const pins={};for(const [k,n,lo,la] of [['han','HANOÏ',105.85,21.03],['sai','SAIGON',106.66,10.78],['cu','CU CHI',106.45,11.05]]){const gr=new THREE.Group();terr.add(gr);gr.position.copy(T3([lo,la]));mesh(gr,cone(.22,1.1,10),bas(0xffd23f),0,.75,0).rotation.x=Math.PI;mesh(gr,sph(.24,12),bas(0xffd23f),0,1.45,0);const l=labelSprite(gr,n,'#fff');l.position.y=2.5;gr.ring=mesh(gr,new THREE.TorusGeometry(.6,.07,6,30),bas(0xffd23f,{transparent:true}),0,.2,0);gr.ring.rotation.x=Math.PI/2;pins[k]=gr}
function tube(pts,color,rad){const c=new THREE.CatmullRomCurve3(pts),geo=new THREE.TubeGeometry(c,240,rad,8,false),m=mesh(terr,geo,bas(color));return {m,c,set(p){geo.setDrawRange(0,Math.floor(240*clamp(p))*8*6)}}}
const trailLL=[[106,19.9],[105.5,18.6],[105.7,17.7],[106.1,16.8],[106.7,15.9],[107,15],[107.15,14],[106.9,13],[106.7,12.1],[106.45,11.4]];
const trail=tube(trailLL.map(p=>T3(p,.7)),0xff4a2a,.13);const par=tube([104,105,106,106.6,107.3,109].map(lo=>T3([lo,17],.45)),0xffffff,.1);
const trucks=[];for(let i=0;i<9;i++){const t_=new THREE.Group();terr.add(t_);mesh(t_,box(.34,.3,.6),bas(0xffe066));mesh(t_,box(.34,.24,.22),bas(0xffffff),0,-.03,.42);trucks.push(t_)}
function terrain(t,o){terrMat.map=o.split?texB:texA;pins.han.visible=!!o.han;pins.sai.visible=!!o.sai;pins.cu.visible=!!o.cu;for(const p of Object.values(pins))p.ring.scale.setScalar(1+((t*1.5)%1)*1.6),p.ring.material.opacity=1-(t*1.5)%1;
 trail.m.visible=o.trail!=null;if(o.trail!=null)trail.set(o.trail);par.m.visible=false;if(o.par!=null)par.set(o.par);trucks.forEach((k,i)=>{const u=(t*.12+i/9)%1;k.visible=o.trail!=null&&u<o.trail;if(k.visible){k.position.copy(trail.c.getPointAt(u)).y+=.25;k.lookAt(k.position.clone().add(trail.c.getTangentAt(u)))}})}
/* ---- globe ---- */
const sp=new THREE.Scene();sp.background=new THREE.Color('#02030a');sp.add(new THREE.AmbientLight(0x8899bb,1.5));{const l=new THREE.DirectionalLight(0xfff2dd,1.8);l.position.set(-10,8,14);sp.add(l)}
{const p=[];for(let i=0;i<2500;i++){const u=hash(i)*2-1,a=hash(i+1)*TAU,q=Math.sqrt(1-u*u);p.push(300*q*Math.cos(a),300*u,300*q*Math.sin(a))}const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.Float32BufferAttribute(p,3));sp.add(new THREE.Points(b,new THREE.PointsMaterial({size:2.2,color:0xcfd8ff,sizeAttenuation:false})))}
mesh(sp,new THREE.SphereGeometry(5,128,80),new THREE.MeshLambertMaterial({map:tex(world)}));sprite(sp,0x2f7dff,15.2,0,0,0,.5).material.depthTest=true;
const ll=(lo,la,r=5.03)=>{const ph=(lo+180)*Math.PI/180,th=(90-la)*Math.PI/180;return V(-r*Math.cos(ph)*Math.sin(th),r*Math.cos(th),r*Math.sin(ph)*Math.sin(th))};
const arcPts=[];{const a=ll(-118,34,1),b=ll(106.7,10.8,1),om=a.angleTo(b);for(let i=0;i<=100;i++){const u=i/100,p=a.clone().multiplyScalar(Math.sin((1-u)*om)/Math.sin(om)).addScaledVector(b,Math.sin(u*om)/Math.sin(om));arcPts.push(p.multiplyScalar(5.08+Math.sin(u*Math.PI)*1.1))}}
const arcC=new THREE.CatmullRomCurve3(arcPts),arcG=new THREE.TubeGeometry(arcC,200,.05,8,false);mesh(sp,arcG,bas(0xffd23f));const jet=plane(sp,.14,0xffffff),jetG=sprite(sp,0xffd23f,1.1);
function globe(u){const k=clamp(u);arcG.setDrawRange(0,Math.floor(200*k)*48);const p=arcC.getPointAt(k);jet.position.copy(p);jet.up.copy(p).normalize();jet.lookAt(p.clone().add(arcC.getTangentAt(k)));jetG.position.copy(p);return p}
/* ---- jungle ---- */
const jg=scene('#2c4a3a','#5d7d62','#27351f',9,55,1.9,0xfff0c0,2);ground(jg,0x35502a,300,0,.3);
{const m=ground(jg,0x6e5535,1,0,0);m.geometry=new THREE.PlaneGeometry(2.6,120,4,60).rotateX(-Math.PI/2);m.position.y=.33}
palms(jg,190,i=>{const sd=i%2?1:-1;return [sd*(2.6+Math.pow(hash(i),1.4)*22),(hash(i+2)-.5)*80]},0x2f7d3b);bushes(jg,520,i=>[(i%2?1:-1)*(1.9+hash(i+3)*16),(hash(i+4)-.5)*70]);bushes(jg,160,i=>[(i%2?1:-1)*(2.2+hash(i+13)*10),(hash(i+14)-.5)*50],0x4f8a33);
const squad=[];for(let i=0;i<6;i++)squad.push(soldier(jg,(i%2?.5:-.5),-i*3,{rifle:true}));const jrain=rain(jg,1300);const jh=heli(jg,0,9,-18,.9);
function jungle(t,o){const d=o.dark?1:0;jg.hemi.intensity=d?.8:1.9;jg.sun.intensity=d?.7:2;jg.fog.color.set(d?0x0b1a14:0x5d7d62);squad.forEach((s,i)=>{s.visible=!o.empty;s.position.z=4-i*2.7;s.position.y=.3+Math.abs(Math.sin(t*5+i))*.05;s.walk(t+i*.3,o.stop?0:5,o.stop?0:.45);s.rotation.y=o.stop?Math.sin(t*1.6+i*2)*.9:0});jrain.visible=o.rain!==false;jrain.fall(t);jh.visible=!!o.heli;jh.position.set(wrap(t*7,-25,25),11,-14);jh.rotation.y=Math.PI/2;jh.spin(t)}
/* ---- village ---- */
const vl=scene('#3b6fb0','#f2b877','#7a5a34',28,110,1.7,0xffc98a,2.8);ground(vl,0x87743f,300,0,.18);
const water=new THREE.MeshPhongMaterial({color:0x4f8fa0,shininess:120,transparent:true,opacity:.92});
for(let ix=0;ix<4;ix++)for(let iz=0;iz<7;iz++)for(const sd of [-1,1]){const x=sd*(13+ix*6),z=-30+iz*7;mesh(vl,box(5.4,.1,6.4),water,x,.22,z);const r=new THREE.InstancedMesh(cone(.07,.55,4),lam(0x8fbf3f),60),d=new THREE.Object3D();for(let i=0;i<60;i++){d.position.set(x-2.3+(i%6)*.9,.45,z-2.8+Math.floor(i/6)*.6);d.updateMatrix();r.setMatrixAt(i,d.matrix)}vl.add(r);mesh(vl,box(.5,.4,7),lam(0x6b5530),x+3,.2,z)}
for(const [x,z,a] of [[-6,-3,.4],[6.5,-6,-.5],[-7,-13,.2],[7,-16,-.2],[0,-22,0],[-9,5,.7],[9,3,-.7]]){const h=new THREE.Group();vl.add(h);h.position.set(x,0,z);h.rotation.y=a;for(const i of [-1.5,1.5])for(const k of [-1.2,1.2])mesh(h,cyl(.1,.1,1.1),lam(0x4d3620),i,.55,k);mesh(h,box(3.6,.2,3),lam(0x7a5a33),0,1.15,0);mesh(h,box(3.1,1.7,2.5),lam(0xb08850),0,2.1,0);mesh(h,box(.7,1.2,.1),lam(0x2b1c0f),0,1.85,1.27);mesh(h,box(.6,.5,.1),bas(0xffb45a),.95,2.25,1.27);const rf=mesh(h,cone(3,1.7,4),lam(0xc59a4a),0,3.8,0);rf.rotation.y=Math.PI/4;rf.scale.set(1.05,1,.92)}
palms(vl,90,i=>{const x=(hash(i+31)-.5)*70,z=-26-hash(i+32)*30;return [x,z]});palms(vl,16,i=>[(i%2?1:-1)*(9+hash(i+41)*2),-18+i*2]);bushes(vl,140,i=>[(i%2?1:-1)*(3.5+hash(i+43)*7),(hash(i+44)-.5)*40]);
const folk=[person(vl,-3,-3,0x5b4a6e,.95,true),person(vl,3.4,-5,0x3f5f50,.95,true),person(vl,-4,-9,0x6e4a3a,.9,true),person(vl,2,-12,0x35465e,.92,true)];
const child=person(vl,0,1.5,0xc94f3d,.62,false);
const vheli=[heli(vl,-4,10,-20,.8),heli(vl,5,13,-30,.8),heli(vl,0,16,-42,.8)];const vsold=[soldier(vl,-.9,11,{rifle:true}),soldier(vl,.9,12,{rifle:true})];
const smoke=[];for(let i=0;i<60;i++)smoke.push(sprite(vl,0xd8cdbb,1,0,0,0,.25,false));
function village(t,o){folk.forEach((f,i)=>{f.position.x+=0;f.rotation.y=o.look?0:Math.sin(t*.6+i*2)*1.5;f.walk(t+i,o.look?0:2.5,o.look?0:.25)});
 vheli.forEach((h,i)=>{h.visible=o.heli!=null;if(h.visible){const k=o.heli;h.position.set([-4,5,0][i]+Math.sin(t+i)*.4,[9,12,15][i]-k*2,-45+k*34+i*-6);h.rotation.x=.12;h.spin(t+i)}});
 vsold.forEach((s,i)=>{s.visible=!!o.sold;s.position.z=11-(o.soldz||0)-i;s.rotation.y=Math.PI;s.walk(t*.8+i,o.sold==='walk'?4:0,o.sold==='walk'?.4:0)});child.arms[0].rotation.x=o.hide?-1.9:0;child.arms[1].rotation.x=o.hide?-1.9:0;
 smoke.forEach((s,i)=>{const u=(t*.25+hash(i))%1,src=[[-6,-3],[7,-16],[0,-22]][i%3];s.position.set(src[0]+u*2+Math.sin(i)*.3,4.4+u*5,src[1]);s.scale.setScalar(.6+u*2.4);s.material.opacity=.3*(1-u)})}
/* ---- jar ---- */
const jr=scene('#05070c','#141a2a','#05070c',0,0,.8,0xfff4e0,2.2);{const sp1=new THREE.PointLight(0x6fa8ff,60);sp1.position.set(-6,4,5);jr.add(sp1);const sp2=new THREE.PointLight(0xffb060,50);sp2.position.set(6,6,3);jr.add(sp2)}
mesh(jr,cyl(7,7,.5,48),lam(0x5a3520),0,-.3,0);const glass=new THREE.MeshPhongMaterial({color:0xbfe4ff,transparent:true,opacity:.14,shininess:200,side:THREE.DoubleSide,depthWrite:false});
mesh(jr,new THREE.CylinderGeometry(3,2.5,5.4,48,1,true),glass,0,2.7,0);mesh(jr,new THREE.TorusGeometry(3,.12,8,64),lam(0xd8eeff),0,5.4,0).rotation.x=Math.PI/2;
const capG=new THREE.CapsuleGeometry(.17,.42,4,10),NC=366,caps=new THREE.InstancedMesh(capG,new THREE.MeshPhongMaterial({color:0x1f6fd6,shininess:90}),NC),cd=new THREE.Object3D();jr.add(caps);caps.frustumCulled=false;
const hand=new THREE.Group();jr.add(hand);{const sk=lam(0xd9a57a);mesh(hand,box(.9,.35,1),sk);for(let i=0;i<4;i++)mesh(hand,new THREE.CapsuleGeometry(.11,.7,3,6),sk,-.33+i*.22,-.35,.55).rotation.x=2.4;mesh(hand,new THREE.CapsuleGeometry(.13,.5,3,6),sk,.55,-.25,.2).rotation.set(2,0,.6);mesh(hand,cyl(.34,.42,1.4),sk,0,.6,-.7).rotation.x=-.75;mesh(hand,cyl(.5,.55,3),lam(0x1d2433),0,2,-2.1).rotation.x=-.75}
const hero=mesh(jr,capG,new THREE.MeshPhongMaterial({color:0x2f8cff,shininess:120,emissive:0x0b3a88}));const heroG=sprite(jr,0x7fc0ff,3,0,0,0,.8);
function jar(t,o){const stir=o.stir||0;for(let i=0;i<NC;i++){const lv=Math.floor(i/52),a=hash(i)*TAU+stir*Math.sin(t*3+lv),r=Math.sqrt(hash(i+1))*(2.25+lv*.06);cd.position.set(Math.cos(a)*r,.2+lv*.42+hash(i+2)*.3+stir*Math.abs(Math.sin(t*7+i))*.25,Math.sin(a)*r);cd.rotation.set(hash(i+3)*3+stir*t*2,hash(i+4)*3,hash(i+5)*3);cd.updateMatrix();caps.setMatrixAt(i,cd.matrix)}caps.instanceMatrix.needsUpdate=true;
 hand.position.set(.3,o.hy??8,.2);hero.visible=heroG.visible=o.cap!=null;if(o.cap!=null){hero.position.set(.3,o.cap,.7);hero.rotation.set(0,0,Math.PI/2+t*2);heroG.position.copy(hero.position)}}
/* ---- home street (USA) ---- */
const hm=scene('#141a33','#39406b','#141522',20,80,1.3,0x9fb6ff,1.5);ground(hm,0x2e4030,200,0,.05);mesh(hm,box(7,.06,120),lam(0x25262c),0,.08,0);for(let i=0;i<30;i++)mesh(hm,box(.18,.02,1.6),lam(0xd8c86a),0,.13,-40+i*3);
for(let i=0;i<8;i++)for(const sd of [-1,1]){const x=sd*10.5,z=8-i*8,h=new THREE.Group();hm.add(h);h.position.set(x,0,z);h.rotation.y=-sd*Math.PI/2;mesh(h,box(5,3,4),lam([0x8a93a8,0xa8988a,0x7f9a94,0x9a8aa0][(i+(sd>0))%4]),0,1.5,0);const rf=mesh(h,cone(4,2,4),lam(0x4a3038),0,4,0);rf.rotation.y=Math.PI/4;for(const k of [-1.4,1.4])mesh(h,box(1,1,.1),bas(hash(i*3+k+sd)<.6?0xffc869:0x1a2030),k,1.7,2.05);mesh(h,box(.9,1.8,.1),lam(0x3a2418),0,.9,2.05)}
for(let i=0;i<9;i++){const z=10-i*8;mesh(hm,cyl(.09,.12,4.6),lam(0x222228),4.3,2.3,z);sprite(hm,0xffd28a,2.4,4.3,4.7,z,.9)}
const vet=soldier(hm,0,2,{helmet:false});mesh(vet,cyl(.3,.3,1.3,10),lam(0x5a5f34),.62,1.35,0).rotation.x=.35;
const nbr=[person(hm,-4.6,-1,0x7a3a4a),person(hm,4.6,-3.5,0x3a5a7a),person(hm,-4.8,-7,0x6a6a3a),person(hm,4.8,1.5,0x5a3a6a)];const hrain=rain(hm,700);
function home(t,o){vet.position.z=4-(o.walk||0)*1.5;vet.rotation.y=Math.PI;vet.walk(t,o.stop?0:4,o.stop?0:.4);nbr.forEach((n,i)=>{const face=Math.atan2(vet.position.x-n.position.x,vet.position.z-n.position.z);n.rotation.y=face+Math.PI*sm((o.turn||0)*1.6-i*.2)});hrain.visible=!!o.rain;hrain.fall(t)}
/* ---- protest ---- */
const pr=scene('#6a86a8','#c3c9cf','#4a4a4a',25,90,1.8,0xfff0dd,2);ground(pr,0x6d6f72,200,0,.05);
function sign(txt_,bg,fg){return tex(canvas(256,192,x=>{x.fillStyle=bg;x.fillRect(0,0,256,192);x.fillStyle=x.strokeStyle=fg;x.textAlign='center';x.textBaseline='middle';if(txt_==='☮'){x.lineWidth=16;x.beginPath();x.arc(128,96,70,0,TAU);x.moveTo(128,26);x.lineTo(128,166);x.moveTo(128,96);x.lineTo(78,146);x.moveTo(128,96);x.lineTo(178,146);x.stroke()}else{x.font='900 68px Mont';x.fillText(txt_,128,100)}}))}
const signs=[sign('PEACE','#f4f0e4','#c0262c'),sign('☮','#f7d441','#1a1a1a'),sign('NO WAR','#ffffff','#111'),sign('☮','#2f6fd0','#fff')];const crowd=[];
for(let i=0;i<90;i++){const p=person(pr,(i%9-4)*1.6+(hash(i)-.5),-Math.floor(i/9)*1.7+(hash(i+1)-.5),[0x7a3a4a,0x3a5a7a,0x6a6a3a,0x5a3a6a,0x2f6f5f,0xb0763a][i%6],.95);if(i%3===0){mesh(p,box(.07,1.6,.07),lam(0x6b4a2b),.45,2.3,0);mesh(p,box(1.3,.95,.06),new THREE.MeshLambertMaterial({map:signs[(i/3|0)%4]}),.45,3.4,0);p.arms[1].rotation.x=-2.6}else p.arms[0].rotation.x=-2.7;crowd.push(p)}
mesh(pr,box(34,11,4),lam(0xa9583f),0,5.5,-24);for(let i=0;i<10;i++)for(let k=0;k<3;k++)mesh(pr,box(1.4,1.8,.1),lam(0x26344a),-14+i*3.1,2+k*3.1,-21.9);
function protest(t){crowd.forEach((p,i)=>{p.position.y=Math.abs(Math.sin(t*5+i*1.7))*.16;if(i%3)p.arms[0].rotation.x=-2.6+Math.sin(t*9+i)*.35})}
/* ---- bombing / spraying seen from the air ---- */
const air=scene('#27384f','#8a7f6a','#1c2a18',40,150,1.7,0xffd9a0,2.4);ground(air,0x2f4d27,400,0,1.2);{const r=ground(air,0x3c7186,1,0,0);r.geometry=new THREE.PlaneGeometry(7,400,1,80).rotateX(-Math.PI/2);const a=r.geometry.attributes.position;for(let i=0;i<a.count;i++)a.setX(i,a.getX(i)+Math.sin(a.getZ(i)*.07)*9);r.position.set(6,1.35,0)}
const acan=bushes(air,2600,i=>[(hash(i+71)-.5)*120,(hash(i+72)-.5)*170],0x2e6b31);acan.position.y=.9;const apal=palms(air,160,i=>[(hash(i+81)-.5)*90,(hash(i+82)-.5)*130,1],0x3c8a3a);
const bombers=[plane(air,1.1),plane(air,1.1),plane(air,1.1)];const NB=54,bombs=new THREE.InstancedMesh(new THREE.CapsuleGeometry(.12,.55,3,6),lam(0x14161a),NB);bombs.frustumCulled=false;air.add(bombs);
const fl=[],sk_=[];for(let i=0;i<26;i++){fl.push(sprite(air,i%2?0xffa040:0xffd080,1,0,0,0,0));sk_.push(sprite(air,0x3b3530,1,0,0,0,0,false))}
const mist=[];for(let i=0;i<150;i++)mist.push(sprite(air,0xff8a1c,1,0,0,0,0,false));
const green=new THREE.Color(0x2e6b31),dead=new THREE.Color(0x8a6a35);
function airwar(t,o){acan.material.color.copy(green).lerp(dead,o.dead||0);apal.material.color.set(0x3c8a3a).lerp(dead,o.dead||0);
 bombers.forEach((b,i)=>{b.visible=!!(o.bomb||(o.spray&&i===0));const z=wrap(22-t*11-i*5,-35,25);b.position.set([0,-6,6][i],o.spray?8:13,o.spray?14-(o.u||0)*9:z);b.rotation.y=Math.PI});
 for(let i=0;i<NB;i++){const b=bombers[i%3],u=(t*.9+hash(i))%1;cd.position.set(b.position.x+(hash(i+3)-.5),b.position.y-u*u*12,b.position.z+u*5);cd.rotation.set(Math.PI/2*u,0,0);cd.scale.setScalar(o.bomb?1:0);cd.updateMatrix();bombs.setMatrixAt(i,cd.matrix)}bombs.instanceMatrix.needsUpdate=true;cd.scale.setScalar(1);
 fl.forEach((f,i)=>{const per=1.5,u=(t+hash(i)*per)%per,c=Math.floor((t+hash(i)*per)/per),x=(hash(i*13+c)-.5)*30,z=(hash(i*17+c)-.5)*46-6;f.position.set(x,2.5,z);f.scale.setScalar(2+u*16);f.material.opacity=o.bomb?Math.max(0,1-u*3.2):0;sk_[i].position.set(x,2+u*4,z);sk_[i].scale.setScalar(1.5+u*5);sk_[i].material.opacity=o.bomb?clamp(u*3)*(1-u/per)*.7:0});
 mist.forEach((m,i)=>{const b=bombers[0],u=i/150*9+hash(i)*.5;m.position.set(b.position.x+(hash(i+9)-.5)*(2+u*1.3),b.position.y-u*.75,b.position.z-u*1.2+Math.sin(t*3+i));m.scale.setScalar(1.5+u*.6);m.material.opacity=o.spray?.42*(1-u/11):0})}
/* ---- bedroom: fan -> rotor ---- */
const bd=scene('#05070f','#0b1024','#05070f',0,0,1.5,0x8fa8ff,2);mesh(bd,box(30,.5,30),lam(0x8d97b5),0,9,0);
const fan=new THREE.Group();bd.add(fan);fan.position.set(0,7.6,0);mesh(fan,cyl(.12,.12,1.4),lam(0x777c8c),0,.7,0);mesh(fan,cyl(.6,.6,.5,16),lam(0x8a8f9f));for(let i=0;i<4;i++){const b=new THREE.Group();fan.add(b);b.rotation.y=i*Math.PI/2;mesh(b,box(3.4,.08,.8),lam(0x2a1c14),2.2,0,0)}
{const pl=new THREE.PointLight(0xffa860,30);pl.position.set(5,3,2);bd.add(pl)}
/* ---- Saigon rooftop ---- */
const sg=scene('#5a3550','#f08a54','#3a2230',30,120,1.5,0xffb070,2.4);ground(sg,0x55413a,400,-14,.1);
for(let i=0;i<260;i++){const x=(hash(i+101)-.5)*110,z=-hash(i+102)*100+25;if(Math.abs(x)<8&&z>-12&&z<14)continue;const h=3+hash(i+103)*10,w=2+hash(i+104)*3;mesh(sg,box(w,h,w),lam([0xc9a58a,0x9d7a76,0xb89478,0x86707a][i%4]),x,-14+h/2,z);mesh(sg,box(w*1.05,.2,w*1.05),lam(0x6a3c34),x,-14+h,z)}
mesh(sg,box(12,13,10),lam(0xb09a8a),0,-6.6,0);mesh(sg,box(12.4,.3,10.4),lam(0x6e625c),0,0,0);const shed=mesh(sg,box(3,1.8,3),lam(0xd0bfae),-1.5,1,-1.5);
const roofH=heli(sg,-1.5,3.3,-1.5,.95);const queue=[];for(let i=0;i<18;i++){const p=person(sg,0,0,[0x444a66,0x6e4a3a,0x40604a,0x777777,0x8a3f46][i%5],.62);queue.push(p)}
mesh(sg,box(1.6,.12,4),lam(0x777777),.9,1,0.4).rotation.set(.45,.2,0);const far=[heli(sg,14,9,-30,.8),heli(sg,-18,13,-45,.8)];
function saigon(t,o){const lift=o.lift||0;roofH.position.set(-1.5-lift*3,3.3+lift*lift*9,-1.5-lift*6);roofH.spin(t);queue.forEach((p,i)=>{const u=i/18;p.position.set(.2+u*4.2+Math.sin(u*9)*.3,Math.max(0,1.7-u*5),-.9+u*3.4);p.position.y+=.15;p.rotation.y=-2.2;p.arms[0].rotation.x=i%4===0?-2.6+Math.sin(t*7+i)*.3:0});far.forEach((h,i)=>{h.position.x=(i?-18:14)+Math.sin(t*.3+i)*4+(i?t%20*.3:-t%20*.3);h.spin(t+i)})}
/* ===== 2D ===== */
function txt(s,x,y,size,color='#fff',stroke=true,a='center'){g.font=`900 ${size}px Mont`;g.textAlign=a;g.textBaseline='middle';if(stroke){g.lineJoin='round';g.lineWidth=size*.17;g.strokeStyle='#07080d';g.strokeText(s,x,y)}g.fillStyle=color;g.fillText(s,x,y)}
function big(u,s,y,size,color='#ffd23f'){if(u<0)return;const k=sm(u/.14);g.save();g.translate(W/2,y);g.scale(lerp(2.6,1,k),lerp(2.6,1,k));g.rotate((1-k)*-.14);g.globalAlpha=k;g.font=`900 ${size}px Mont`;const m=g.measureText(s).width;if(m>980)g.scale(980/m,980/m);txt(s,0,0,size,color);g.restore()}
function disc(x,y,r,fill){g.beginPath();g.arc(x,y,r,0,TAU);g.fillStyle=fill;g.fill()}
function rr(x,y,w,h,r,fill){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=fill;g.fill()}
function bg(c0,c1){const gr=g.createRadialGradient(W/2,H*.42,60,W/2,H*.42,1250);gr.addColorStop(0,c0);gr.addColorStop(1,c1);g.fillStyle=gr;g.fillRect(0,0,W,H)}
function rays(t,c){g.save();g.translate(W/2,820);g.rotate(t*.25);g.fillStyle=c;for(let i=0;i<18;i++){g.rotate(TAU/18);g.beginPath();g.moveTo(0,0);g.lineTo(1500,-90);g.lineTo(1500,90);g.fill()}g.restore()}
function calPage(u,day,month,year,y=760){const k=sm(u/.18);g.save();g.translate(W/2,y);g.scale(lerp(3,1,k),lerp(3,1,k));g.rotate(lerp(-.6,-.045,k));g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=50;g.shadowOffsetY=30;rr(-360,-430,720,820,36,'#f5efe0');g.shadowColor='transparent';
 rr(-360,-430,720,190,36,'#c8262c');g.fillStyle='#c8262c';g.fillRect(-360,-290,720,50);for(const x of [-220,220]){disc(x,-440,30,'#2a2a2a');disc(x,-440,13,'#999')}txt(month,0,-335,104,'#fff',false);txt(day,0,20,390,'#17171c',false);txt(year,0,285,100,'#8a8272',false);g.restore()}
function mapTopView(lo,la,s,split,line){const c=split?regB:regA,k=s/RS;g.fillStyle='#061523';g.fillRect(0,0,W,H);const [cx,cy]=RP([lo,la]);g.drawImage(c,W/2-cx*k,H*.43-cy*k,c.width*k,c.height*k);const P=p=>{const [x,y]=RP(p);return [W/2+(x-cx)*k,H*.43+(y-cy)*k]};
 if(line!=null){const [x0,y0]=P([101,17]),[x1]=P([111.5,17]);g.strokeStyle='#fff';g.lineWidth=12;g.setLineDash([34,22]);g.beginPath();g.moveTo(x0,y0);g.lineTo(lerp(x0,x1,sm(line)),y0);g.stroke();g.setLineDash([])}return P}
function pin(P,p,name,u,color='#ffd23f'){if(u<0)return;const [x,y]=P(p),k=sm(u/.2);g.save();g.translate(x,y);g.scale(k,k);disc(0,0,15,color);g.strokeStyle=color;g.lineWidth=6;g.globalAlpha=1-(u*1.3)%1;g.beginPath();g.arc(0,0,20+((u*1.3)%1)*55,0,TAU);g.stroke();g.globalAlpha=1;txt(name,0,-52,52,'#fff');g.restore()}
function tvFrame(t){g.save();g.fillStyle='rgba(0,0,0,.14)';for(let y=(t*120)%8;y<H;y+=8)g.fillRect(0,y,W,3);g.fillStyle='#140d08';g.beginPath();g.rect(0,0,W,H);g.roundRect(34,150,W-68,H-430,90);g.fill('evenodd');g.strokeStyle='#8a6a44';g.lineWidth=14;g.beginPath();g.roundRect(34,150,W-68,H-430,90);g.stroke();disc(W-170,H-160,56,'#8a6a44');disc(W-330,H-160,56,'#8a6a44');g.restore()}
function tunnels(t,u){const sc=1+u*.025;g.save();g.translate(W/2,900);g.scale(sc,sc);g.translate(-W/2,-900-u*30);g.fillStyle='#8fb7c9';g.fillRect(-100,-200,1300,640);g.fillStyle='#2c5a2e';for(let i=0;i<60;i++){disc(i*20-60,430-hash(i)*60,34+hash(i+1)*30,i%2?'#2c5a2e':'#3b7236')}
 const gr=g.createLinearGradient(0,430,0,2000);gr.addColorStop(0,'#8a5a30');gr.addColorStop(1,'#2a170b');g.fillStyle=gr;g.fillRect(-100,430,1300,1700);for(let i=0;i<500;i++)disc(hash(i+200)*1180-50,450+hash(i+201)*1500,3+hash(i+202)*9,'rgba(0,0,0,.18)');
 const P=[[540,420],[540,620],[240,660],[240,900],[560,900],[860,860],[860,1120],[520,1180],[220,1220],[220,1480],[640,1470],[900,1520]];g.lineCap=g.lineJoin='round';const draw=(w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.moveTo(560,900);g.lineTo(520,1180);g.moveTo(540,620);g.lineTo(860,640);g.lineTo(860,860);g.stroke()};draw(96,'#c99a63');draw(70,'#1c0f07');
 const room=(x,y,w,h)=>{rr(x-w/2-10,y-h/2-10,w+20,h+20,70,'#c99a63');rr(x-w/2,y-h/2,w,h,62,'#2a170b');const l=g.createRadialGradient(x,y,10,x,y,w*.6);l.addColorStop(0,'rgba(255,170,70,.55)');l.addColorStop(1,'rgba(255,170,70,0)');g.fillStyle=l;g.fillRect(x-w/2,y-h/2,w,h)};
 const man=(x,y,c='#6b7a44',s=1)=>{disc(x,y-48*s,17*s,'#d9a57a');rr(x-18*s,y-30*s,36*s,52*s,12,c);g.fillStyle='#222';g.fillRect(x-15*s,y+20*s,11*s,30*s);g.fillRect(x+4*s,y+20*s,11*s,30*s);g.fillStyle='#d9bd7a';g.beginPath();g.moveTo(x-34*s,y-55*s);g.lineTo(x,y-84*s);g.lineTo(x+34*s,y-55*s);g.fill()};
 room(250,900,330,200);rr(150,930,150,26,8,'#eee');disc(165,922,18,'#d9a57a');g.fillStyle='#e33';g.fillRect(300,838,22,68);g.fillRect(277,861,68,22);man(345,945,'#e8e8e8',.9);
 room(850,1120,330,210);for(let i=0;i<9;i++)disc(800+hash(i)*40,1190-((t*60+i*23)%60),14-((t*60+i*23)%60)*.2,i%2?'#ffb52e':'#ff5a2a');rr(770,1195,100,20,6,'#555');man(930,1165,'#7a4a3a',.9);man(720,1170,'#4a5a6a',.85);
 room(420,1480,360,190);for(let i=0;i<4;i++)man(300+i*80,1525,'#566b3a',.85);for(let i=0;i<7;i++){const k=(t*.12+i/7)%1,seg=Math.floor(k*(P.length-1)),f=k*(P.length-1)-seg;man(lerp(P[seg][0],P[seg+1][0],f),lerp(P[seg][1],P[seg+1][1],f)+8,'#6b7a44',.55)}
 for(let i=0;i<3;i++)man(120+((u*70+i*180)%900),375,'#55632f',1.1);g.restore()}
function dayGrid(t,u,d){bg('#2a2418','#0b0906');const cols=20,n=365,done=Math.floor(clamp(u/d)**1.4*230);for(let i=0;i<n;i++){const x=110+(i%cols)*44,y=520+Math.floor(i/cols)*40;rr(x,y,36,32,6,i<done?'#3a342a':'#e9e1cc');if(i<done){g.strokeStyle='#ff3b30';g.lineWidth=6;g.beginPath();g.moveTo(x+4,y+4);g.lineTo(x+32,y+28);g.moveTo(x+32,y+4);g.lineTo(x+4,y+28);g.stroke()}}big(u,String(n-done),330,220,'#ffd23f')}
function stopwatch(t,u){bg('#3a1020','#08040a');rays(t,'rgba(255,60,90,.08)');const k=sm(u/.2);g.save();g.translate(540,780);g.scale(lerp(.4,1,k),lerp(.4,1,k));disc(0,0,370,'#d8d8e0');disc(0,0,330,'#111218');rr(-60,-455,120,90,20,'#d8d8e0');for(let i=0;i<60;i++){const a=i/60*TAU;g.strokeStyle=i%5?'#777':'#fff';g.lineWidth=i%5?5:12;g.beginPath();g.moveTo(Math.sin(a)*(i%5?290:265),-Math.cos(a)*(i%5?290:265));g.lineTo(Math.sin(a)*315,-Math.cos(a)*315);g.stroke()}
 const a=clamp((u-.25)/1)*TAU/60*1+Math.min(u,.25)*0;g.rotate(sm((u-.5)/.25)*TAU/6);g.strokeStyle='#ff3b30';g.lineWidth=18;g.lineCap='round';g.beginPath();g.moveTo(0,50);g.lineTo(0,-285);g.stroke();disc(0,0,28,'#ff3b30');g.restore()}
function counters(t,u){bg('#1a1014','#000');const a=sm((u-.2)/1.3);for(let i=0;i<1100;i++){const x=hash(i)*W,y=hash(i+1)*H;if(i<a*1100)disc(x,y,3+hash(i+2)*4,`rgba(255,${190+hash(i+3)*60},120,${.25+.45*Math.abs(Math.sin(t*2+i))})`)}}
/* ===== helpers ===== */
function look(p,l){cam.position.copy(p);cam.lookAt(l)}
function path(u,d,p0,p1,l0,l1=l0){const q=sm(u/d)*.5+clamp(u/d)*.5;look(p0.clone().lerp(p1,q),l0.clone().lerp(l1,q))}
function r3(s){ren.render(s,cam);g.drawImage(ren.domElement,0,0)}
/* ===== TIMING: cuts fall on word starts ===== */
const S={};meta.forEach(m=>S[m.id]=m);
const clean=s=>s.toLowerCase().replace(/[.,?!: ]/g,'');
const at=(id,w,n=0)=>{const l=S[id].words.filter(x=>clean(x.w).startsWith(clean(w)));return (l[n]||S[id].words[0]).t};
const CUT={hook:['Et','guerre'],hook2:['Juste'],tease:["c'est"],date:['1er'],jar:['un','bocal','Une'],draw:['ton'],flight:['débarques','13000','Tu'],split:['Au','Au#1','que'],count:['survivre','chaque'],
 jungle:['La#1','Et'],ambush:['feuilles'],tunnels:['Dans','250','des'],trail:['par','à'],village:['un#1','Et','enfant'],child:['monstre','bruit',"c'est"],bombs:['ton','7','Bien'],orange:['comme','Des#1'],protest:['des','En','la','Quatre'],home:['Pas','Pas#1','Certains'],night:['au','tu'],saigon:['Saigon','Des','depuis'],toll:['Plus','Et'],end:['Si','est-ce','ou']};
const cuts=[],shots=[];for(const m of meta){const starts=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const t=at(m.id,w,+(n||0));if(t-starts[starts.length-1]>.55&&m.b-t>.55)starts.push(t-.06)}
 const all=[];starts.forEach((s,i)=>{const e=starts[i+1]??m.b,n=Math.max(1,Math.round((e-s)/2.3));for(let k=0;k<n;k++)all.push(s+(e-s)*k/n)});
 all.forEach((s,k)=>{cuts.push(s);shots.push({id:m.id,a:s,b:all[k+1]??m.b,k,m})})}
/* sound events, on words */
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
ev(0.02,'slam',1);ev(at('hook','anniversaire'),'slam',.8);ev(at('hook','guerre'),'boom',1);ev(at('hook','guerre')-.1,'heli',.9);
ev(at('hook2','Pas'),'tick',1);ev(at('hook2','capsule'),'slam',.9);ev(at('tease','pire'),'heart',1);ev(S.date.a-.7,'riser',.6);
ev(at('date','1er'),'flip',1);ev(at('date','1969'),'flip',.8);ev(at('jar','télévision'),'tv',.7);ev(at('jar','plonge'),'rattle',1);ev(at('jar','capsules'),'rattle',.8);ev(S.draw.a,'riser',1);ev(at('draw','anniversaire'),'boom',1);ev(at('draw','anniversaire'),'slam',1);
ev(at('flight','mois'),'jet',.9);ev(at('flight','13000'),'ping',.8);ev(at('flight','vingt'),'slam',.7);ev(at('split','coupé'),'slice',1);ev(at('split','nord'),'ping',.8);ev(at('split','sud'),'ping',.8);
ev(at('count','survivre'),'slam',.8);for(let i=0;i<9;i++)ev(at('count','chaque')-.2+i*.17,'scratch',.55);ev(S.jungle.a,'rain',1);ev(at('jungle','chaleur'),'jungle',1);ev(at('jungle','invisible'),'low',1);
ev(at('ambush','bruit'),'leaves',1);ev(at('ambush','dernier')-.1,'heart',1);ev(at('ambush','dernier')+.45,'boom',.7);ev(at('tunnels','pieds'),'low',.9);ev(at('tunnels','250'),'ping',1);ev(at('tunnels','250'),'slam',.6);
ev(at('trail','armes'),'truck',.8);ev(at('trail','Laos'),'ping',.7);ev(at('trail','Cambodge'),'ping',.7);ev(S.village.a,'birds',1);ev(at('village','enfant'),'low',.8);ev(at('village','regarde'),'heart',1);
ev(at('child','monstre')-.3,'heli',1);ev(at('child','assourdissant'),'heli',1);ev(at('child',"c'est"),'boom',.9);
ev(at('bombs','Sur'),'jet',1);ev(at('bombs','larguer'),'whistle',1);ev(at('bombs','7'),'explo',1);ev(at('bombs','7'),'slam',.8);ev(at('bombs','bombes'),'explo',.9);ev(at('bombs','Guerre'),'explo',.6);
ev(at('orange','avions'),'jet',.8);ev(at('orange','produits'),'spray',1);ev(at('orange','souffrent'),'low',.9);
ev(at('protest','jeunes'),'crowd',1);ev(at('protest','1970'),'flip',.8);ev(at('protest','tire'),'shot',.9);ev(at('protest','Quatre'),'low',1);
ev(at('home','rentres'),'door',.7);ev(S.home.a,'rain',.6);ev(at('home','Pas'),'slam',.55);ev(at('home','Pas',1),'slam',.55);ev(at('night','nuit'),'fan',1);ev(at('night',"d'hélicoptère"),'heli',1);ev(at('night','là-bas'),'boom',.8);
ev(at('saigon','1975'),'flip',.8);ev(at('saigon','tombe'),'boom',.8);ev(at('saigon','hélicoptères'),'heli',1);ev(at('toll','58000'),'slam',1);ev(at('toll','trois'),'slam',1);ev(at('end','réponds')-.6,'riser',.8);ev(at('end','anniversaire'),'flip',.9);ev(at('end','parti'),'ping',1);ev(at('end','fui'),'ping',1);ev(at('end','fui')+.4,'boom',1);
export const info={cuts,end:meta[meta.length-1].b,events:E};
/* ===== SHOTS ===== */
function draw(t,sh){const {id,k,m}=sh,u=t-sh.a,d=sh.b-sh.a,su=t-m.a,O=V(0,0,0);let p;
 const T=(w,n)=>t-at(id,w,n||0);
 switch(id){
 case 'hook': if(k===0){bg('#3a0d10','#050204');rays(t,'rgba(255,190,80,.09)');calPage(u,'14','SEPTEMBRE','1950')}
   else if(k===1){jungle(t,{heli:false});jh.visible=true;jh.position.set(wrap(u*9,-8,30)-5,6,-6);path(u,d,V(2.5,2,11),V(1,3,8),V(0,4,-6));r3(jg)}
   else{village(t,{heli:.5+u*.35});path(u,d,V(7,2,5),V(3,2.5,3),V(0,8,-18),V(0,9,-15));r3(vl)} break;
 case 'hook2': if(k===0){stopwatch(t,su)}else{jar(t,{stir:1,hy:6.4-u*2});path(u,d,V(0,9,9),V(0,8,7),V(0,3,0));r3(jr)} break;
 case 'tease': if(k===0){home(t,{walk:u,rain:true});path(u,d,V(.6,3,12),V(.2,2.4,8.5),V(0,1.6,0));r3(hm)}else{home(t,{walk:2,turn:u/d,rain:true,stop:true});path(u,d,V(-2.5,2.2,4),V(-1,2.2,3),V(0,1.8,-1));r3(hm)} break;
 case 'date': calPage(0+1,'1','DÉCEMBRE','1969');if(k===0){bg('#2a2030','#050408');rays(t,'rgba(120,160,255,.07)');calPage(u,'1','DÉCEMBRE','1969')}else{jar(t,{});path(u,d,V(14,7,14),V(8,6,11),V(0,2.6,0));r3(jr)} break;
 case 'jar': {const hy=id==='jar'?lerp(9,4.6,sm((t-at('jar','plonge'))/.7)):8;const st=t>at('jar','plonge')+.4?1:0;jar(t,{hy,stir:st});
   const c=k%3;if(c===0)path(u,d,V(0,4,17),V(2,5,13),V(0,3,0));else if(c===1)path(u,d,V(-5,9,7),V(-2,8,6),V(0,3,0));else path(u,d,V(3,2,7.5),V(-1,2.5,7),V(0,2,0));r3(jr);tvFrame(t);
   if(T('366')>0)big(T('366'),'366',420,240,'#fff')}break;
 case 'draw': {const lift=sm(su/1.3);jar(t,{hy:lerp(4.6,8.6,lift),cap:lerp(3.4,7.2,lift),stir:.2});if(t<at('draw','anniversaire')-.06){path(su,2.4,V(4,6,13),V(.5,7.4,6),V(.3,4.5,.5),V(.3,6.8,.6));r3(jr);tvFrame(t)}else{const v=T('anniversaire')+.06;bg('#0d2a55','#02060f');rays(t,'rgba(120,190,255,.1)');calPage(v,'14','SEPTEMBRE','Nº 001',720)}}break;
 case 'flight': if(t<at('flight','13000')-.06){const q=sm(su/2.6)*.92;const p_=globe(q);if(k===0){p=ll(-150,28,17);look(p,O)}else{look(p_.clone().normalize().multiplyScalar(14),O)}r3(sp)}
   else if(T('13000')<1.7){const v=T('13000');globe(.92+v*.05);look(ll(140,22,17-v*3),O);r3(sp);big(v,'13 000 km',430,170)}
   else{terrain(t,{sai:true});path(u,d,V(2,44,34),V(-2,17,19),V(0,0,-1),V(0,1,3));r3(terr);if(T('vingt')>0)big(T('vingt'),'19 ANS',330,190,'#fff')} break;
 case 'split': {const nord=t>at('split','Au'),sud=t>at('split','Au',1);
   if(k===0){const P=mapTopView(107,16,lerp(62,92,u/d),t>at('split','deux')-.15,clamp((t-at('split','coupé'))/.7))}
   else if(sud&&t<at('split','que')){terrain(t,{split:true,sai:true,par:1});path(u,d,V(9,16,21),V(4,12,17),V(0,0,6));r3(terr);big(T('Au',1),'SUD',360,210,'#4aa3ff')}
   else if(nord&&!sud){terrain(t,{split:true,han:true,par:1});path(u,d,V(-9,18,7),V(-5,13,4),V(-1,0,-7));r3(terr);big(T('Au'),'NORD',360,210,'#ff4438')}
   else{const P=mapTopView(106.5,15.5,lerp(105,88,u/d),true,1);pin(P,[105.85,21.03],'HANOÏ',u,'#ff6a5a');pin(P,[106.66,10.78],'SAIGON',u-.2,'#7cc4ff')}}break;
 case 'count': dayGrid(t,su,m.d);break;
 case 'jungle': {const c=k%3;jungle(t,{stop:false,heli:c===2});if(c===0)path(u,d,V(0,2.4,11),V(0,2.2,7),V(0,2,-4));else if(c===1)path(u,d,V(1.9,1.2,6),V(1.4,1.5,2),V(0,1.5,-1),V(0,1.5,-4));else path(u,d,V(-3,9,9),V(2,11,6),V(0,1,-5));r3(jg)}break;
 case 'ambush': {jungle(t,{stop:true,dark:true});if(k===0)path(u,d,V(2.6,2.6,5),V(1.2,2.2,3),V(-.4,1.8,1));else path(u,d,V(-6,1.6,-2),V(-3.6,1.7,-1.2),V(1,1.6,-1));r3(jg);
   for(let i=0;i<7;i++){const a=hash(i+k*9),x=(i%2?W+60:-60)+Math.sin(t*7+i)*30,y=300+a*1400;g.save();g.translate(x,y);g.rotate((i%2?Math.PI:0)+Math.sin(t*5+i)*.15);g.fillStyle='rgba(3,14,7,.93)';for(let j=-2;j<=2;j++){g.beginPath();g.ellipse(150,j*70,190,34,j*.22,0,TAU);g.fill()}g.restore()}
   if(t>at('ambush','dernier')+.4){const f=Math.max(0,1-(t-at('ambush','dernier')-.4)*5);g.fillStyle=`rgba(255,200,120,${f})`;g.fillRect(0,0,W,H)}}break;
 case 'tunnels': {const t250=at('tunnels','250');if(t<at('tunnels','Dans')){jungle(t,{stop:true,dark:true,rain:false});path(u,d,V(1,3,8),V(.4,.9,5),V(0,1.6,0),V(0,0,2));r3(jg)}
   else if(t<t250-.06){terrain(t,{cu:true});path(u,d,V(8,30,30),V(1,8,15),V(0,0,6),V(.6,0,8));r3(terr)}
   else{tunnels(t,t-t250);if(t<at('tunnels','des'))big(t-t250,'250 km',250,200)}}break;
 case 'trail': {const q=clamp(su/(m.d*.85));terrain(t,{split:true,trail:q,par:1,han:k===0});const head=trail.c.getPointAt(Math.min(1,q));
   if(k===0)path(u,d,V(-12,19,9),V(-9,14,6),V(-1,0,-4),V(0,0,-2));else if(k===1)look(head.clone().add(V(-6,8,8)),head);else path(u,d,V(10,22,20),V(6,26,24),V(0,0,1));r3(terr)}break;
 case 'village': {const c=k%4;village(t,{sold:t>at('village','tu')?'walk':false,soldz:su*1.2,look:t>at('village','enfant')});
   if(t>=at('village','enfant')-.06){path(u,d,V(.6,1.7,5.2),V(.15,1.5,3.6),V(0,1.25,1.5));}else if(c===0)path(u,d,V(10,13,18),V(5,7,13),V(0,1,-7));else if(c===1)path(u,d,V(-1,2,15),V(-.6,2.2,12),V(0,1.8,0));else path(u,d,V(-7,3,2),V(-4,2.6,4),V(1,1.5,-4));r3(vl)}break;
 case 'child': {if(t<at('child','monstre')){village(t,{look:true,sold:true,soldz:5});path(u,d,V(.2,1.45,4),V(0,1.4,3),V(0,1.3,1.5));r3(vl)}
   else if(t<at('child',"c'est")-.06){const v=t-at('child','monstre');village(t,{look:true,heli:.45+v*.3,hide:true});if(k%2)path(u,d,V(1.6,1,7),V(.9,.9,5),V(0,5,-12),V(0,7,-10));else path(u,d,V(0,1.1,6),V(0,1,4.5),V(0,3,-10),V(0,6,-10));r3(vl);
     for(let i=0;i<26;i++){const x=wrap(hash(i)*W+t*1500*(.5+hash(i+1)),-200,W+200);g.strokeStyle='rgba(240,220,180,.35)';g.lineWidth=3+hash(i+2)*5;g.beginPath();g.moveTo(x,900+hash(i+3)*900);g.lineTo(x-120,915+hash(i+3)*900);g.stroke()}}
   else{village(t,{look:true,sold:true,soldz:7});path(u,d,V(-.35,1.5,-.6),V(-.3,1.55,0),V(.1,1.7,5));r3(vl)}}break;
 case 'bombs': {const t7=at('bombs','7');if(t<at('bombs','ton')){const P=mapTopView(105.5,16,lerp(80,62,u/d),false,null);pin(P,[103,19],'LAOS',u);pin(P,[104.8,12.5],'CAMBODGE',T('Cambodge'))}
   else if(t<t7-.06){airwar(t,{bomb:true});path(u,d,V(14,20,16),V(9,17,8),V(0,11,-4),V(0,9,-8));r3(air)}
   else if(t<at('bombs','Bien')-.06){airwar(t,{bomb:true});path(u,d,V(0,34,22),V(0,28,8),V(0,0,-8));r3(air);big(t-t7,'7 000 000',300,200);big(t-t7-.15,'DE TONNES',480,100,'#fff')}
   else{airwar(t,{bomb:true});path(u,d,V(-18,9,14),V(-12,8,4),V(0,4,-8));r3(air);const v=T('Bien'),q=sm(v/.8);g.fillStyle='rgba(0,0,0,.55)';g.fillRect(0,0,W,H);rr(170,1150-760*q,300,760*q,20,'#ff4438');rr(610,1150-230*q,300,230*q,20,'#bbb');txt('VIETNAM',320,1215,58);txt('1939-1945',760,1215,58)}}break;
 case 'orange': {const dq=sm((t-at('orange','produits'))/3);airwar(t,{spray:t<at('orange','Des',1),u:su*.5,dead:dq});if(k===0)path(u,d,V(10,12,26),V(8,10,20),V(0,6,6));else if(k===1)path(u,d,V(-14,7,6),V(-9,6,2),V(0,5,3));else path(u,d,V(0,26,26),V(0,18,14),V(0,0,-6));r3(air);
   g.fillStyle=`rgba(255,120,0,${.14*dq})`;g.fillRect(0,0,W,H)}break;
 case 'protest': {if(t<at('protest','En')){protest(t);if(k===0)path(u,d,V(7,3,11),V(3,3.4,8),V(0,2.4,-3));else path(u,d,V(-4,8,12),V(2,10,9),V(0,1,-6));r3(pr)}
   else if(t<at('protest','la')-.06){const gr_=g;gr_.fillStyle='#0a1830';gr_.fillRect(0,0,W,H);const P=([lo,la])=>[540+(lo+86)*lerp(17,52,sm(T('En')/1.3))*.78,800-(la-39.5)*lerp(17,52,sm(T('En')/1.3))];pathR(g,allR,P);g.fillStyle='#d8caa6';g.fill('evenodd');g.strokeStyle='#4a3f2a';g.lineWidth=3;g.stroke();pathR(g,US,P);g.strokeStyle='#2f6fd0';g.lineWidth=8;g.stroke();pin(P,[-81.34,41.15],'KENT STATE',T('En')-.3,'#c8262c');big(T('1970'),'MAI 1970',340,150,'#fff')}
   else if(t<at('protest','Quatre')-.06){protest(t*.25);path(u,d,V(0,2.6,9),V(0,2.3,6),V(0,2.2,-4));r3(pr);g.fillStyle='rgba(30,30,40,.45)';g.fillRect(0,0,W,H);const f=Math.max(0,1-(t-at('protest','tire'))*6);if(t>at('protest','tire')){g.fillStyle=`rgba(255,255,255,${f})`;g.fillRect(0,0,W,H)}}
   else{g.fillStyle='#050406';g.fillRect(0,0,W,H);for(let i=0;i<4;i++){const x=190+i*235,a=sm((T('Quatre')-i*.12)/.3);g.globalAlpha=a;rr(x-45,900,90,330,14,'#e8e0cc');const gr=g.createRadialGradient(x,830,5,x,830,190);gr.addColorStop(0,'rgba(255,190,80,.8)');gr.addColorStop(1,'rgba(255,150,40,0)');g.fillStyle=gr;g.fillRect(x-200,630,400,400);g.fillStyle='#ffd27a';g.beginPath();g.ellipse(x+Math.sin(t*9+i)*4,850,22,52,0,0,TAU);g.fill();g.globalAlpha=1}}}break;
 case 'home': {const c=k%4;home(t,{walk:su*.8,turn:clamp((t-at('home','Certains'))/1.4),rain:true});const z=vet.position.z;
   if(c===0)path(u,d,V(0,9,z+16),V(0,6,z+11),V(0,1,z-6));else if(c===1)path(u,d,V(3.4,1.3,z+.5),V(2.8,1.8,z-1),V(0,1.6,z));else if(c===2)path(u,d,V(.3,2,z-5),V(.2,2,z-3.6),V(0,1.9,z));else path(u,d,V(-1.5,3,z+5),V(-1,2.6,z+4),V(0,1.6,z-3));r3(hm)}break;
 case 'night': {const th=at('night',"d'hélicoptère");if(t<th){fan.rotation.y=su*lerp(3,9,su/2);look(V(0,1.2+u*.2,1.6),V(0,7.6,0));r3(bd)}else if(k%2===0||t<th+.9){fan.rotation.y=t*14;jungle(t,{stop:true,rain:false,empty:true});jh.visible=true;jh.position.set(0,9,-2);jh.rotation.y=0;look(V(0,1.5,2.5),V(0,9,-2));r3(jg);if((t-th)<.5&&Math.floor(t*14)%2){fan.rotation.y=t*14;look(V(0,1.6,1.6),V(0,7.6,0));r3(bd)}}else{jungle(t,{stop:false,heli:true});path(u,d,V(0,2,9),V(0,1.8,6),V(0,3,-6));r3(jg)}}break;
 case 'saigon': {if(t<at('saigon','Des')){if(k===0&&t<at('saigon','Saigon')){calPage(u,'30','AVRIL','1975')}else{const P=mapTopView(106.7,13,lerp(75,150,clamp(T('Saigon')/1.4)),false,null);pin(P,[106.66,10.78],'SAIGON',T('Saigon'),'#ff4438')}}
   else{saigon(t,{lift:clamp((t-at('saigon','depuis')-.2)/2.2)});const c=k%3;if(t>=at('saigon','depuis')-.06)path(u,d,V(9,3,15),V(12,6,19),V(-2,3,-2),V(-3,6,-5));else if(c%2)path(u,d,V(12,8,12),V(8,7,10),V(0,1.5,0));else path(u,d,V(7,3.5,7),V(5,3,5.5),V(0,1.8,-.5));r3(sg)}}break;
 case 'toll': {counters(t,su);if(t<at('toll','Et')-.06){big(T('58000'),'58 000',720,300,'#fff');big(T('58000')-.25,'AMÉRICAINS',950,100,'#7cc4ff')}else{big(T('Et'),'1 à 3 MILLIONS',720,150,'#ffd23f');big(T('Et')-.25,'VIETNAMIENS',920,100,'#fff')}}break;
 case 'end': {const tp=at('end','est-ce'),tf=at('end','ou');if(t<tp-.06){if(k===0&&t<at('end','Si')){home(t,{walk:0,stop:true});path(u,d,V(0,2.4,-4),V(0,2.2,-1.5),V(0,2,3));r3(hm)}else{bg('#3a0d10','#050204');rays(t,'rgba(255,190,80,.09)');calPage(t-at('end','Si'),'14','SEPTEMBRE','Nº 001')}}
   else if(t<tf-.06){jungle(t,{});path(u,d,V(1.6,3.4,10),V(1,2.8,7.5),V(0,1.8,-3));r3(jg);big(t-tp-.3,'PARTIR ?',420,190,'#ffd23f')}
   else{const v=t-tf;home(t,{walk:v*1.6,rain:false});path(v,3,V(0,3,-7),V(0,4,-10),V(0,1.6,2));r3(hm);g.save();g.beginPath();g.moveTo(0,0);g.lineTo(W,0);g.lineTo(W,760);g.lineTo(0,1000);g.clip();jungle(t,{});look(V(0,2,8),V(0,2.6,-3));r3(jg);g.restore();g.strokeStyle='#fff';g.lineWidth=16;g.beginPath();g.moveTo(0,1000);g.lineTo(W,760);g.stroke();big(v-.1,'PARTIR',300,170,'#ffd23f');big(v-.35,'OU FUIR ?',1120,170,'#ff4438')}}break;
 }}
/* ===== grade, transitions, captions ===== */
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
 /* old-film grade for the 1969-1975 scenes */
 g.globalCompositeOperation='soft-light';g.fillStyle='rgba(255,170,80,.28)';g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';
 g.drawImage(grain[Math.floor(t*15)%4],0,0,W,H);if(hash(Math.floor(t*12))<.12){g.fillStyle='rgba(255,255,255,.22)';g.fillRect(hash(Math.floor(t*12)+3)*W,0,2,H)}g.drawImage(vig,0,0);captions(t)}
window.info=info;window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.9)};window.ready=true;
