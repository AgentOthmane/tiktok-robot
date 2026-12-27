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
/* ===== ET SI LA TERRE S'ARRÊTAIT ===== */
const P4=([lo,la])=>[(lo+180)/360*4096,(90-la)/180*2048];
const worldC=canvas(4096,2048,x=>{x.filter='saturate(1.35) brightness(.95) contrast(1.1)';x.drawImage(relief,0,0,4096,2048);x.filter='none';pathR(x,allR,P4);x.strokeStyle='rgba(255,255,255,.4)';x.lineWidth=1.5;x.stroke()});
/* oceans pushed to the poles (illustration of the Esri model): water north of ~38°N and south of ~35°S */
const stopC=canvas(4096,2048,x=>{x.drawImage(worldC,0,0);const band=(edge,end)=>{x.beginPath();x.moveTo(0,P4([0,end])[1]);for(let lo=-180;lo<=180;lo+=4){const [a,b]=P4([lo,edge+Math.sign(edge)*-3*Math.sin(lo/23)+2*Math.sin(lo/9)]);x.lineTo(a,b)}x.lineTo(4096,P4([0,end])[1]);x.closePath();x.fillStyle='rgba(16,86,170,.94)';x.fill();x.strokeStyle='#9fe3ff';x.lineWidth=7;x.stroke()};band(38,90);band(-36,-90);
 x.fillStyle='rgba(200,150,70,.5)';x.fillRect(0,P4([0,30])[1],4096,P4([0,-30])[1]-P4([0,30])[1])});
const space=new THREE.Scene();space.background=new THREE.Color('#02030a');space.add(new THREE.AmbientLight(0x8899bb,1.4));const sunL=new THREE.DirectionalLight(0xfff2dd,2);sunL.position.set(-10,8,14);space.add(sunL);
{const p=[];for(let i=0;i<3000;i++){const u=hash(i)*2-1,a=hash(i+1)*TAU,q=Math.sqrt(1-u*u);p.push(300*q*Math.cos(a),300*u,300*q*Math.sin(a))}const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.Float32BufferAttribute(p,3));space.add(new THREE.Points(b,new THREE.PointsMaterial({size:2.4,color:0xcfd8ff,sizeAttenuation:false})))}
const earthG=new THREE.Group();space.add(earthG);const eMat=new THREE.MeshLambertMaterial({map:tex(worldC)}),eStop=tex(stopC),eDay=eMat.map;
const earth=mesh(earthG,new THREE.SphereGeometry(5,128,80),eMat);const halo=sprite(space,0x2f7dff,15.2,0,0,0,.5);
const ll=(lo,la,r=5.03)=>{const ph=(lo+180)*Math.PI/180,th=(90-la)*Math.PI/180;return V(-r*Math.cos(ph)*Math.sin(th),r*Math.cos(th),r*Math.sin(ph)*Math.sin(th))};
/* rotation arrows */
const arrows=new THREE.Group();space.add(arrows);for(let i=0;i<3;i++){const g_=new THREE.Group();arrows.add(g_);g_.rotation.y=i*TAU/3;const a=mesh(g_,new THREE.TorusGeometry(6,.09,8,60,1.5),bas(0xffd23f));a.rotation.x=Math.PI/2;const h=mesh(g_,cone(.34,.8,10),bas(0xffd23f),6*Math.cos(1.5),0,6*Math.sin(1.5));h.rotation.set(Math.PI/2,0,1.5,'ZXY');h.lookAt(V(6*Math.cos(1.7),0,6*Math.sin(1.7)));h.rotateX(Math.PI/2)}
/* space station */
const iss=new THREE.Group();space.add(iss);{const m=lam(0xd8dde6),pm=lam(0x2a4fa8);mesh(iss,cyl(.28,.28,1.9,12),m).rotation.z=Math.PI/2;mesh(iss,cyl(.22,.22,1.1,10),m,0,0,.5).rotation.x=Math.PI/2;mesh(iss,box(.1,.1,4.6),m);for(const k of [-2,-1.3,1.3,2])for(const s of [-1,1])mesh(iss,box(.55,.04,1.5),pm,0,0,0).position.set(s*.62,0,k)}
/* magnetic field */
const field=new THREE.Group();space.add(field);for(let i=0;i<8;i++)for(const R_ of [8,11]){const pts=[];for(let j=0;j<=60;j++){const th=.02+j/60*(Math.PI-.04),r=R_*Math.sin(th)**2;pts.push(V(r*Math.sin(th),r*Math.cos(th),0))}const t_=mesh(field,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),80,.04,6),bas(0x54f0c8,{transparent:true,opacity:.6}));t_.rotation.y=i*TAU/8}
const wind_=[];for(let i=0;i<90;i++)wind_.push(sprite(space,0xfff0c8,.5,0,0,0,.8));
const moonO=mesh(space,new THREE.SphereGeometry(1.35,48,32),new THREE.MeshLambertMaterial({color:0xbfbcb6,flatShading:true}));
const orbit=mesh(space,new THREE.TorusGeometry(9,.025,6,120),bas(0x8899cc));orbit.rotation.x=Math.PI/2;
function globe(o){eMat.map=o.stopped?eStop:eDay;earth.rotation.y=o.rot||0;arrows.visible=!!o.arrows;arrows.rotation.y=(o.rot||0)*1.4;iss.visible=!!o.iss;field.visible=!!o.field;moonO.visible=orbit.visible=!!o.moon;
 if(o.iss){const a=o.t*.45;iss.position.set(Math.sin(a)*7,1.6+Math.cos(a)*1.2,Math.cos(a)*7);iss.rotation.set(.2,a,.15)}
 if(o.field){field.rotation.y=o.t*.25;field.children.forEach((c,i)=>c.material.opacity=Math.max(.06,.75*(1-(o.fade||0))*(.7+.3*Math.sin(o.t*5+i))))}
 if(o.moon){const a=o.t*.5+1;moonO.position.set(Math.sin(a)*9,0,Math.cos(a)*9)}
 wind_.forEach((w,i)=>{w.visible=!!o.wind;const lat=(hash(i)-.5)*130,lo=hash(i+1)*360-180+o.t*(90+hash(i+2)*80);w.position.copy(ll(wrap(lo,-180,180),lat,5.15+hash(i+3)*.5))});
 sunL.position.set(...(o.sun||[-10,8,14]))}
/* ---- city street ---- */
const ct=scene('#4f8fd0','#cfe2f2','#777d80',40,140,1.7,0xfff0d8,2.4);ground(ct,0x6f7a58,400,0,.05);mesh(ct,box(10,.06,200),lam(0x33343a),0,.08,0);for(let i=0;i<40;i++)mesh(ct,box(.2,.02,1.8),lam(0xe8d870),0,.13,-80+i*4);for(const s of [-6,6])mesh(ct,box(2,.2,200),lam(0xb9b6ae),s,.1,0);
const loose=[];const addL=o=>{loose.push({o,p:o.position.clone(),r:o.rotation.clone(),k:loose.length});return o};
for(let i=0;i<12;i++)for(const sd of [-1,1]){const n=i*2+(sd>0),h=4+hash(n)*9,z=14-i*8,x=sd*11;const b=new THREE.Group();ct.add(b);b.position.set(x,0,z);mesh(b,box(5.5,h,6),lam([0xd9b48f,0xc47c62,0xe4d6bd,0x9fb0bd,0xc9a0a0][n%5]),0,h/2,0);mesh(b,box(5.8,.3,6.3),lam(0x5a4038),0,h,0);for(let f=1.2;f<h-.8;f+=1.7)for(const k of [-1.9,0,1.9])mesh(b,box(.08,.9,.9),bas(0x2b3d57),-sd*2.77,f,k);if(n%3===0)addL(b)}
function car(s,color){const c=new THREE.Group();s.add(c);mesh(c,box(1.6,.55,3.1),lam(color),0,.7,0);mesh(c,box(1.45,.55,1.6),lam(0xbfd8ee),0,1.2,-.2);for(const x of [-.8,.8])for(const z of [-1,1])mesh(c,cyl(.34,.34,.25,12),lam(0x15151a),x,.34,z).rotation.z=Math.PI/2;return c}
for(let i=0;i<16;i++){const c=addL(car(ct,[0xc8262c,0x2f6fd0,0xf2c230,0xeeeeee,0x2f8f5f,0x333844][i%6]));c.position.set(i%2?2.4:-2.4,0,16-i*5.2);loose[loose.length-1].p.copy(c.position)}
for(let i=0;i<22;i++){const t_=new THREE.Group();ct.add(t_);t_.position.set((i%2?1:-1)*6.3,0,15-i*3.8);mesh(t_,cyl(.14,.2,2.2),lam(0x6b4a2b),0,1.1,0);mesh(t_,new THREE.IcosahedronGeometry(1.2,0),lam(0x3f8a3a),0,2.9,0);addL(t_)}
const walkers=[];for(let i=0;i<14;i++){const p=person(ct,(i%2?1:-1)*(5.4+hash(i)*1.2),12-i*3.4,[0x7a3a4a,0x3a5a7a,0x6a6a3a,0x5a3a6a,0x2f6f5f,0xb0763a][i%6],.9);walkers.push(p)}
const papers=new THREE.InstancedMesh(box(.3,.05,.4),lam(0xeeeadd,{}),500),dd=new THREE.Object3D();papers.frustumCulled=false;ct.add(papers);
/* f: 0 calm, then seconds since the stop: loose things are flung east (screen right) */
function city(t,o){const f=o.fling;walkers.forEach((p,i)=>{p.visible=f==null;p.rotation.y=i%2?0:Math.PI;p.position.z=wrap(12-i*3.4+(i%2?1:-1)*t*.8,-35,18);p.walk(t+i,4,.4)});
 loose.forEach(l=>{if(f==null){l.o.position.copy(l.p);l.o.rotation.copy(l.r);return}const v=Math.max(0,f-hash(l.k)*.7),sp=9+hash(l.k+1)*16;l.o.position.set(l.p.x+v*v*sp*.7+v*3,l.p.y+Math.max(0,v*(5+hash(l.k+2)*8)-v*v*2.4),l.p.z+(hash(l.k+3)-.5)*v*5);l.o.rotation.set(l.r.x+v*(hash(l.k+4)-.5)*5,l.r.y+v*(hash(l.k+5)-.5)*4,l.r.z-v*(2+hash(l.k+6)*4))});
 for(let i=0;i<500;i++){const k=f==null?0:1;dd.position.set(wrap(hash(i)*60+(f||0)*(18+hash(i+1)*30),-30,30),.4+hash(i+2)*11,(hash(i+3)-.5)*70);dd.rotation.set(t*7+i,t*5+i*2,i);dd.scale.setScalar(k*(.5+hash(i+4)*1.5));dd.updateMatrix();papers.setMatrixAt(i,dd.matrix)}papers.instanceMatrix.needsUpdate=true}
/* ---- coast and giant wave ---- */
const cs=scene('#31506e','#9db4c2','#2a3e4a',45,170,1.6,0xffe6c8,2.2);ground(cs,0x7d8a4a,300,0,.1).position.x=152;
const seaG=new THREE.PlaneGeometry(160,200,120,100).rotateX(-Math.PI/2);const sea_=mesh(cs,seaG,new THREE.MeshPhongMaterial({color:0x1b5f86,shininess:90,flatShading:true}),-80,.3,0);const sx0=Float32Array.from(seaG.attributes.position.array);
const foam=[];for(let i=0;i<170;i++)foam.push(sprite(cs,0xffffff,1,0,0,0,.7,false));
for(let i=0;i<110;i++){const x=4+hash(i)*30,z=(hash(i+1)-.5)*70,h=new THREE.Group();cs.add(h);h.position.set(x,0,z);mesh(h,box(1.7,1.3,1.7),lam([0xeee4d0,0xe3b98f,0xd9d9e2][i%3]),0,.65,0);mesh(h,cone(1.4,.9,4),lam(0xb0452f),0,1.75,0).rotation.y=Math.PI/4}
palms(cs,45,i=>[1+hash(i+61)*4,(hash(i+62)-.5)*80]);
function coast(t,o){const c=lerp(-46,o.to??6,clamp(o.q)),a=seaG.attributes.position;for(let i=0;i<a.count;i++){const x=sx0[i*3]-80,z=sx0[i*3+2],d=x-c-Math.sin(z*.12)*2.5,h=(d<0?Math.exp(-d*d/140):Math.exp(-d*d/5))*11*(.9+.1*Math.sin(z*.3+t*3));a.setY(i,h+Math.sin(x*.5+t*3)*.25+Math.cos(z*.7+t*2)*.2)}a.needsUpdate=true;seaG.computeVertexNormals();
 foam.forEach((f,i)=>{const z=(hash(i)-.5)*90;f.position.set(c+Math.sin(z*.12)*2.5+(hash(i+1)-.3)*2.5,10+Math.sin(t*6+i)*1.2+hash(i+2)*1.5,z);f.scale.setScalar(1+hash(i+3)*2.6)})}
/* ---- 2D ---- */
function stars(t){bg('#101a3a','#02030a');for(let i=0;i<260;i++)disc(hash(i)*W,hash(i+1)*H,1+hash(i+2)*2.5,`rgba(255,255,255,${.35+.4*Math.abs(Math.sin(t+i))})`)}
function arrow(x0,y0,x1,y1,c,w=28){const a=Math.atan2(y1-y0,x1-x0);g.strokeStyle=g.fillStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(x0,y0);g.lineTo(x1-Math.cos(a)*w,y1-Math.sin(a)*w);g.stroke();g.beginPath();g.moveTo(x1+Math.cos(a)*w,y1+Math.sin(a)*w);g.lineTo(x1+Math.cos(a+2.5)*w*2,y1+Math.sin(a+2.5)*w*2);g.lineTo(x1+Math.cos(a-2.5)*w*2,y1+Math.sin(a-2.5)*w*2);g.fill()}
function speedo(t,u,val,unit){bg('#3a1020','#08040a');rays(t,'rgba(255,60,90,.08)');const q=sm(u/1.2);g.save();g.translate(540,800);disc(0,0,400,'#d8d8e0');disc(0,0,370,'#111218');for(let i=0;i<=40;i++){const a=Math.PI*.75+i/40*Math.PI*1.5,big_=i%5===0;g.strokeStyle=i>28?'#ff4438':'#fff';g.lineWidth=big_?13:5;g.beginPath();g.moveTo(Math.cos(a)*(big_?280:305),Math.sin(a)*(big_?280:305));g.lineTo(Math.cos(a)*345,Math.sin(a)*345);g.stroke()}const a=Math.PI*.75+q*(val/2000)*Math.PI*1.5+Math.sin(t*30)*.012;g.strokeStyle='#ff3b30';g.lineWidth=20;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(a)*300,Math.sin(a)*300);g.stroke();disc(0,0,34,'#ff3b30');txt(String(Math.round(val*q/10)*10),0,185,150,'#ffd23f');txt(unit,0,285,62,'#fff',false);g.restore()}
function noon(t,u,frozen){const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#3f7fd0');gr.addColorStop(1,'#bfe0ff');g.fillStyle=gr;g.fillRect(0,0,W,H);disc(W/2,330,110,'#fff1a8');g.save();g.translate(W/2,850);disc(0,0,350,'#1d1f28');disc(0,0,315,'#f5f2e8');for(let i=0;i<12;i++){const a=i/12*TAU;txt(String(i||12),Math.sin(a)*255,-Math.cos(a)*255,62,'#1d1f28',false)}const s=frozen?0:u*TAU*1.3;for(const [a,l,w,c] of [[0,170,26,'#1d1f28'],[0,250,16,'#1d1f28'],[s,270,7,'#e02a2a']]){g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.lineTo(Math.sin(a)*l,-Math.cos(a)*l);g.stroke()}disc(0,0,22,'#e02a2a');g.restore();if(frozen){g.strokeStyle='rgba(20,20,30,.85)';g.lineWidth=7;for(let i=0;i<11;i++){let x=W/2,y=850,a=i/11*TAU+.2;g.beginPath();g.moveTo(x,y);for(let k=0;k<6;k++){a+=(hash(i*7+k)-.5)*.8;x+=Math.cos(a)*130;y+=Math.sin(a)*130;g.lineTo(x,y)}g.stroke()}}}
function crash(t,u){bg('#2b3340','#07090d');const stop=.55,v=Math.max(0,u-stop),x=Math.min(u/stop,1)*300;g.fillStyle='#4a4d56';g.fillRect(0,1150,W,500);rr(900,620,200,530,8,'#a8543c');for(let r=0;r<13;r++)for(let c=0;c<3;c++){g.strokeStyle='#5a2c20';g.lineWidth=4;g.strokeRect(900+c*70-(r%2)*35,620+r*41,70,41)}
 const X=210+x;rr(X,940,390,140,50,'#2f6fd0');rr(X+80,850,200,120,40,'#bfd8ee');disc(X+80,1090,62,'#15151a');disc(X+310,1090,62,'#15151a');const hx=X+210+v*520,hy=900-Math.sin(Math.min(v,1.2)*2.2)*230;disc(hx,hy,42,'#e0ae83');g.save();g.translate(hx,hy);g.rotate(v*5);rr(-30,30,60,120,24,'#c8262c');g.restore();if(v>0){arrow(330,720,330+Math.min(v*3,1)*420,720,'#ffd23f');for(let i=0;i<14;i++){const a=i/14*TAU;disc(900+Math.cos(a)*v*240,940+Math.sin(a)*v*240,9,'rgba(255,230,160,.9)')}}else for(let i=0;i<8;i++){g.fillStyle='rgba(255,255,255,.35)';g.fillRect(X-260+hash(i)*60,880+i*30,190,8)}}
function gauges(t,u){bg('#141a2e','#04060c');const rows=[['TORNADE (RECORD)',.29,'#9fb6ff',0],['AVION DE LIGNE',.54,'#ffffff',.12],['VENT À L\'ÉQUATEUR',1,'#ff4438',.25]];rows.forEach(([n,v,c,dl],i)=>{const q=sm((u-dl)/.35),y=520+i*270;txt(n,90,y,58,'#fff',true,'left');rr(90,y+55,900,90,45,'rgba(255,255,255,.12)');rr(90,y+55,Math.max(90,900*v*q),90,45,c)})}
function dayNight(t,u,night){bg(night?'#08102a':'#ff8a1c',night?'#01020a':'#8a1c08');if(night){for(let i=0;i<300;i++)disc(hash(i)*W,hash(i+1)*H,1+hash(i+2)*3,'#dfe8ff');disc(770,420,100,'#e8ecff');disc(720,390,95,'#0b1433')}else{rays(t,'rgba(255,230,120,.16)');for(let i=4;i>0;i--)disc(540,620,190+i*55+Math.sin(t*3+i)*12,'rgba(255,220,90,.14)');disc(540,620,200,'#fff3b0')}
 const gy=1160;g.fillStyle=night?'#8fa6c8':'#7a3f1c';g.beginPath();g.moveTo(0,gy);for(let x=0;x<=W;x+=90)g.lineTo(x,gy-40*hash(x+3));g.lineTo(W,H);g.lineTo(0,H);g.fill();g.strokeStyle=night?'#e6f1ff':'#3a1a0a';g.lineWidth=6;for(let i=0;i<22;i++){let x=hash(i)*W,y=gy+40+hash(i+1)*600;g.beginPath();g.moveTo(x,y);for(let k=0;k<4;k++){x+=(hash(i+k)-.5)*180;y+=hash(i+k+7)*60;g.lineTo(x,y)}g.stroke()}
 for(const [x,h] of [[160,210],[330,130],[780,260],[920,150]]){g.fillStyle=night?'#2b3a5a':'#2a140a';g.fillRect(x,gy-h,110,h+10)}}
function calendar12(t,u){bg('#2a2030','#050408');rays(t,'rgba(120,160,255,.07)');const n=['JAN','FÉV','MAR','AVR','MAI','JUIN','JUIL','AOÛT','SEP','OCT','NOV','DÉC'];n.forEach((m,i)=>{const x=130+(i%3)*290,y=260+Math.floor(i/3)*245,k=sm((u-i*.04)/.15);if(k<=0)return;g.save();g.translate(x+120,y+110);g.scale(k,k);rr(-120,-110,240,220,26,i<6?'#ffd23f':'#1c2a55');txt(m,0,0,70,i<6?'#2a1a00':'#dfe8ff',false);g.restore()});txt('1 SEUL JOUR',540,1540,100,'#fff')}
function bulge(t,u,drop){stars(t);const q=drop?1-sm(u/2.2):sm(u/.8),rx=390+q*60,ry=400-q*20;g.save();g.translate(540,820);const ell=(a,b)=>{g.beginPath();g.ellipse(0,0,a,b,0,0,TAU)};ell(rx+38,ry+8);g.fillStyle='#1d8fe0';g.fill();ell(390,390);g.save();g.clip();g.drawImage(worldC,1750,0,2048,2048,-390-((t*30)%80),-390,860,790);g.restore();ell(390,390);g.strokeStyle='#bfe6ff';g.lineWidth=5;g.stroke();g.setLineDash([22,18]);g.beginPath();g.moveTo(-rx-60,0);g.lineTo(rx+60,0);g.strokeStyle='#ffd23f';g.lineWidth=7;g.stroke();g.setLineDash([]);g.restore();
 if(drop){for(const s of [-1,1])for(const x of [200,880]){const p=((u*.8+hash(x))%1);arrow(x,820+s*(60+p*200),x,820+s*(150+p*200),'#7fe0ff',18)}}else{arrow(940,820,1040,820,'#ffd23f',22);arrow(140,820,40,820,'#ffd23f',22);big(u-.4,'+ 21 km',330,170)}}
function mapWorld(u,split){g.fillStyle='#061523';g.fillRect(0,0,W,H);const s=lerp(1.02,1.14,clamp(u/4)),h=1150*s,w=h*2,x=540-w*.52,y=780-h/2;g.drawImage(worldC,x,y,w,h);if(split){g.save();g.globalAlpha=sm(u/1);g.drawImage(stopC,x,y,w,h);g.restore()}}
function france(t,u){const c=[2.5,46.5],s=lerp(34,52,sm(u/2.5)),P=([lo,la])=>[540+(lo-c[0])*s*.7,850-(la-c[1])*s];g.fillStyle='#0b2a45';g.fillRect(0,0,W,H);pathR(g,allR,P);g.fillStyle='#c9b98c';g.fill('evenodd');g.strokeStyle='#4a3f2a';g.lineWidth=3;g.stroke();pathR(g,byName('France'),P);g.fillStyle='#ffd23f';g.fill();g.strokeStyle='#fff';g.lineWidth=7;g.stroke();
 const q=sm((u-.45)/1.1),lvl=lerp(-80,1750,q);g.save();g.beginPath();g.moveTo(0,0);for(let x=0;x<=W;x+=30)g.lineTo(x,lvl+Math.sin(x*.02+t*5)*22);g.lineTo(W,0);g.closePath();g.fillStyle='rgba(16,100,190,.82)';g.fill();g.restore();if(q<.6)txt('FRANCE',...P([2.3,46.6]),80,'#fff')}
const CUT={hook:["Toi", "planète", "mais"],spin:['parce','Ta',"l'air","l'équateur"],stop:['Il','Et','Net'],fly:['Mais','Comme','tout'],city:['les','les#1','tout'],wind:['Un','balaie','Aucune'],sea:['Des','déferlent'],pole:["C'est",'Pour'],space:['les','La','alors'],day:['Un','une'],sun:['qui','Puis','nuit'],bulge:['la','environ'],slide:['plus','Les','vers'],map:['deux','et'],france:['Sous','Comme'],shield:['nous','pourrait'],relief:['Aucune','stopper'],moon:['À','la','milliseconde'],end:["tu", "à"]};
const cuts=[],shots=[];for(const m of meta){const starts=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const t=at(m.id,w,+(n||0));if(t-starts[starts.length-1]>(t<5?1.5:2.8)&&m.b-t>1.2)starts.push(t-.06)}
 const all=[];starts.forEach((s,i)=>{const e=starts[i+1]??m.b,n=Math.max(1,Math.round((e-s)/(s<5?2:3.5)));for(let k=0;k<n;k++)all.push(s+(e-s)*k/n)});
 all.forEach((s,k)=>{cuts.push(s);shots.push({id:m.id,a:s,b:all[k+1]??m.b,k,m})})}
/* sound events, on words */
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
const DOC=await makeDoc(g,meta,[{"id": "spin", "word": "l'équateur", "type": "bars", "shift": 0.2, "title": "VITESSE DE ROTATION", "items": [["Équateur", 1670, "1 670 km/h"], ["Paris", 1100, "1 100 km/h"], ["Pôle", 40, "≈ 0 km/h"]]}, {"id": "day", "word": "année", "type": "stat", "value": 365, "unit": "JOURS", "label": "La durée d’un seul « jour »", "title": "1 JOUR = 1 AN"}, {"id": "sun", "word": "six", "type": "donut", "pct": 50, "shown": "6 MOIS", "label": "de soleil, puis 6 mois de nuit", "dur": 2.4}, {"id": "bulge", "word": "21", "type": "stat", "value": 21, "unit": "KM", "label": "de plus à l’équateur qu’aux pôles", "title": "LA TERRE EST GONFLÉE"}, {"id": "france", "word": "La", "type": "map", "title": "LA FRANCE", "center": [10, 48], "zoom": 34, "focus": ["France"], "pins": [[[2.35, 48.85], "PARIS"]], "dur": 2.2}, {"id": "moon", "word": "milliseconde", "type": "stat", "value": "+1,7", "unit": "ms", "label": "par siècle : la durée du jour s’allonge", "title": "ELLE RALENTIT VRAIMENT"}],{"particles": "dust", "accent": "#ff2d55", "reframe": false});
E.push(...DOC.events);
export const info={cuts:DOC.cuts(cuts),end:meta[meta.length-1].b,events:E};
ev(.02,'slam',1);ev(at('hook','1100'),'boom',.8);ev(at('hook',"s'arrête"),'slam',.8);ev(at('hook','continues'),'jet',1);
ev(at('spin','rien'),'ping',.6);ev(at('spin','1670'),'slam',.8);ev(at('stop','imagine'),'riser',1);ev(at('stop','midi'),'tick',1);ev(at('stop','bloque'),'boom',1);ev(at('stop','Net'),'slice',1);
ev(at('fly','sol'),'rumble',1);ev(at('fly','voiture'),'truck',.8);ev(at('fly','percute'),'slam',1);ev(at('fly',"l'est"),'jet',.8);
ev(at('city','voitures'),'wind',1);ev(at('city','maisons'),'slam',.7);ev(at('city','arraché'),'boom',1);ev(at('wind','vent'),'wind',1);ev(at('wind','avion'),'jet',1);ev(at('wind','tornade'),'wind',1);
ev(at('sea','océans'),'wave',1);ev(at('sea','tsunamis'),'rumble',1);ev(at('sea','déferlent'),'wave',1);ev(at('sea','déferlent')+.6,'boom',.8);
ev(at('pole','pôles'),'ping',.8);ev(at('pole',"l'instant"),'low',1);ev(S.space.a,'tv',.5);ev(at('space','orbite'),'ping',.8);
ev(at('day','cauchemar'),'heart',1);ev(at('day','année'),'slam',.9);for(let i=0;i<8;i++)ev(at('day','année')+i*.12,'flip',.4);ev(at('sun','soleil'),'riser',.8);ev(at('sun','nuit'),'low',1);ev(at('sun','glaciale'),'wind',.6);
ev(at('bulge','mer'),'wave',.7);ev(at('bulge','21'),'slam',.8);ev(at('slide','rotation'),'slice',.8);ev(at('slide','océans'),'wave',1);ev(at('map','océans'),'ping',.8);ev(at('map','continent'),'slam',.7);
ev(at('france','France'),'ping',1);ev(at('france','Sous'),'wave',1);ev(at('france','Sous'),'boom',1);ev(at('shield','champ'),'riser',.6);ev(at('shield',"s'affaiblir"),'low',1);
ev(at('relief','Respire'),'door',.6);ev(at('relief','Aucune'),'ping',.7);ev(at('moon','ralentit'),'low',.8);for(let i=0;i<5;i++)ev(at('moon','journée')+i*.3,'scratch',.6);ev(at('moon','milliseconde'),'ping',.8);
ev(S.end.a,'riser',.8);ev(at('end','dix'),'tick',1);ev(at('end','pôle'),'ping',1);ev(at('end',"l'espace"),'ping',1);ev(at('end',"l'espace")+.4,'boom',1);
function draw(t,sh){const {id,k,m}=sh,u=t-sh.a,d=sh.b-sh.a,su=t-m.a,O=V(0,0,0);const T=(w,n)=>t-at(id,w,n||0),after=(w,n)=>t>=at(id,w,n)-.06;
 const G=(o,p0,p1,l=O)=>{globe({t,rot:t*.35,...o});path(u,d,p0,p1,l);r3(space)};
 switch(id){
 case 'hook': if(!after('Toi')){G({arrows:true,rot:t*1.1},V(0,6,26),V(0,4,19));big(su-.1,'STOP ?',360,230,'#ff4438')}else if(!after('planète'))speedo(t,T('Toi')+.3,1100,'km/h');else if(!after('mais')){const v=T('planète');G({rot:v*2*Math.max(0,1-v/1.4),arrows:true},V(0,7,24),V(0,6,20));big(v,'STOP',360,250,'#ff4438')}else{city(t,{fling:T('mais')+.5});path(u,d,V(-3,5,20),V(-1,4,16),V(3,2,0));r3(ct)}break;
 case 'spin': if(!after('parce')){G({arrows:true,rot:t*.9},V(0,10,22),V(0,6,19))}else if(!after('Ta')){city(t,{});path(u,d,V(3,4,18),V(2,3,12),V(0,1.5,0));r3(ct)}else if(!after("l'air")){city(t,{});path(u,d,V(-4,2,6),V(-3,2,2),V(1,1.5,-8));r3(ct)}else if(!after("l'équateur")){coast(t,{q:0});path(u,d,V(16,10,26),V(12,9,22),V(-4,0,0));r3(cs)}else{G({arrows:true,rot:t*1.2},V(0,0,23),V(0,0,19));big(T('1670'),'1 670 km/h',350,170)}break;
 case 'stop': if(!after('Il')){G({rot:t*.6,arrows:true},V(8,3,18),V(5,2,15))}else if(!after('Et'))noon(t,u,false);else if(!after('Net')){noon(t,u,true)}else{G({rot:1.2},V(0,0,19),V(0,0,17));big(T('Net'),'NET.',380,280,'#ff4438')}break;
 case 'fly': if(!after('Mais')){city(t,{});path(u,d,V(0,2,14),V(0,1.2,11),V(0,.5,0));r3(ct)}else if(!after('Comme')){city(t,{fling:T('Mais')});path(u,d,V(-4,4,18),V(-2,4,15),V(2,2,0));r3(ct)}else if(!after('tout'))crash(t,T('Comme'));else{city(t,{fling:1.2+T('tout')*.6});path(u,d,V(-10,8,8),V(-8,6,4),V(8,4,-8));r3(ct);arrow(140,420,640+u*200,420,'#ffd23f',34);txt('EST',870,310,90,'#fff')}break;
 case 'city': {const c=k%3;city(t,{fling:.2+su*.55});if(c===0)path(u,d,V(-5,3,8),V(-4,3,5),V(2,2,-6));else if(c===1)path(u,d,V(0,16,26),V(0,12,20),V(3,0,-6));else path(u,d,V(2,8,24),V(1,7,19),V(3,2,-4));r3(ct)}break;
 case 'wind': if(!after('Un')){G({wind:true,rot:1},V(0,4,21),V(0,3,17))}else if(!after('balaie')){city(t,{fling:1+T('Un')*.5});path(u,d,V(-9,5,12),V(-6,4,8),V(4,3,-6));r3(ct);for(let i=0;i<45;i++){const x=wrap(hash(i)*W+t*2600*(.5+hash(i+1)),-300,W+300);g.strokeStyle='rgba(255,250,230,.5)';g.lineWidth=3+hash(i+2)*7;g.beginPath();g.moveTo(x,hash(i+3)*H);g.lineTo(x-230,hash(i+3)*H+14);g.stroke()}}else if(!after('Aucune')){G({wind:true,rot:1},V(10,6,12),V(8,4,10))}else gauges(t,T('Aucune'));break;
 case 'sea': {const q=clamp(su/(m.d*.98));coast(t,{q,to:12});if(k===0)path(u,d,V(30,14,34),V(26,11,28),V(-12,4,0));else if(k===1)path(u,d,V(20,4,8),V(17,3,6),V(-10,7,0));else path(u,d,V(8,34,30),V(6,28,24),V(2,0,-2));r3(cs)}break;
 case 'pole': if(!after("C'est")){G({rot:0},V(0,21,9),V(0,18,6),V(0,3,0));big(T('pôles'),'PÔLE NORD',330,150,'#7fe0ff')}else if(!after('Pour')){G({rot:0},V(0,15,4),V(0,11,2),V(0,4,0))}else{G({rot:0,stopped:true},V(0,18,10),V(0,14,8),V(0,3,0))}break;
 case 'space': {globe({t,rot:1.4,iss:true});const p=iss.position;if(k===0)path(u,d,p.clone().multiplyScalar(1.9).add(V(2,1,0)),p.clone().multiplyScalar(1.6).add(V(1,1,0)),p);else if(k===1)path(u,d,V(0,6,24),V(0,4,20),O);else path(u,d,p.clone().multiplyScalar(1.85).add(V(-2.5,1,0)),p.clone().multiplyScalar(1.75).add(V(2,1,0)),p);r3(space)}break;
 case 'day': if(!after('Un')){coast(t,{q:0});path(u,d,V(22,6,14),V(18,6,10),V(0,2,0));r3(cs)}else if(!after('une')){G({rot:.3,sun:[-20,0,3]},V(0,6,21),V(0,3,18))}else calendar12(t,T('une'));break;
 case 'sun': if(!after('Puis')){dayNight(t,u,false);if(!after('qui'))big(su,'6 MOIS',320,190,'#fff')}else{dayNight(t,u,true);big(T('Puis'),'6 MOIS',760,190,'#7fe0ff')}break;
 case 'bulge': if(!after('la')){coast(t,{q:0});path(u,d,V(10,7,24),V(8,6,18),V(-8,0,0));r3(cs)}else if(!after('environ')){G({arrows:true,rot:t*1.1},V(0,0,24),V(0,0,21))}else bulge(t,T('environ'),false);break;
 case 'slide': if(!after('Les'))bulge(t,su*.35,true);else if(!after('vers')){G({rot:.5},V(6,0,19),V(3,0,16))}else bulge(t,T('Les'),true);break;
 case 'map': mapWorld(su,true);if(T('deux')>0&&!after('et'))big(T('deux'),'2 OCÉANS',300,170,'#7fe0ff');if(after('et'))big(T('et'),'1 CONTINENT',300,160);break;
 case 'france': france(t,su);break;
 case 'shield': if(!after('pourrait')){G({field:true},V(0,6,34),V(0,3,27))}else{G({field:true,fade:sm(T('pourrait')/1.4),sun:[-20,2,4]},V(12,5,26),V(9,3,23));for(let i=0;i<60;i++){const x=wrap(hash(i)*W+t*900,-100,W+100);disc(x,hash(i+1)*H,5,'rgba(255,190,80,.8)')}}break;
 case 'relief': if(!after('Aucune')){city(t,{});path(u,d,V(2,3,16),V(1,2.6,13),V(0,2,0));r3(ct)}else{G({rot:t*.5,arrows:true},V(0,6,24),V(0,4,20))}break;
 case 'moon': if(!after('la')){G({moon:true,rot:t*.4},V(0,12,27),V(0,8,23))}else if(!after('milliseconde')){G({moon:true,rot:t*.2},V(16,4,14),V(12,3,13))}else{stars(t);big(T('milliseconde'),'+ 1,7',620,330);big(T('milliseconde')-.15,'MILLISECONDE',900,120,'#fff');big(T('milliseconde')-.3,'PAR SIÈCLE',1060,120,'#7fe0ff')}break;
 case 'end': if(!after('tu')){city(t,{});path(u,d,V(0,2.5,14),V(0,2,9),V(0,3,-6));r3(ct)}else if(!after('à')){G({arrows:true,rot:t*.9},V(0,9,22),V(0,6,18))}else{globe({t,rot:t*.5});look(V(0,6,30-u*2),V(0,1,0));r3(space)}break;
 }}
const grain=[0,1,2,3].map(n=>canvas(270,480,x=>{const im=x.createImageData(270,480);for(let i=0;i<im.data.length;i+=4){const v=hash(i*.017+n*7919)*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=26}x.putImageData(im,0,0)}));
const vig=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,600,W/2,H/2,1250);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const words=meta.flatMap(m=>m.words.map(w=>({...w,end:m.a+m.d})));const groups=[];{let cur=[];words.forEach((w,i)=>{cur.push(w);const n=words[i+1];if(cur.length===3||/[.?!:]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>12||!n||n.end!==w.end){groups.push(cur);cur=[]}})}
function captions(t){let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i][0].t<=t+.03)gi=i;if(gi<0)return;const G=groups[gi];if(t>G[G.length-1].end+.3)return;const W_=G.map(c=>c.w.replace(/(\d\d)(?=\d{3}$)/,'$1 ').toUpperCase());let size=96;g.font=`900 ${size}px Mont`;const gap=26;let tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1);if(tw>930){size*=930/tw;g.font=`900 ${size}px Mont`;tw=W_.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(W_.length-1)}
 const k=sm((t-G[0].t)/.09);g.save();g.translate(W/2,1390);g.scale(lerp(.75,1,k),lerp(.75,1,k));let x=-tw/2,on=0;G.forEach((c,i)=>{if(t+.03>=c.t)on=i});G.forEach((c,i)=>{g.font=`900 ${size}px Mont`;const w=g.measureText(W_[i]).width;if(i===on)rr(x-14,-size*.66,w+28,size*1.3,18,'#ff2d55');txt(W_[i],x+w/2,0,size,i===on?'#fff':'#ffe45c');x+=w+gap});g.restore()}
const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const tg=tmp.getContext('2d');
const impacts=E.filter(e=>e[1]==='boom'||e[1]==='slam'||e[1]==='explo'||e[1]==='shot').map(e=>[e[0],e[2]]);
function frame(t){if(t>=meta[meta.length-1].b-.2){const tc=at('end','sans');const sh=shots.filter(s=>s.a<=tc).pop();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';draw(tc,sh);DOC.cover([["ET SI LA TERRE", 110, "#fff"], ["S’ARRÊTAIT", 180, "#ffd23f"], ["DE TOURNER ?", 120, "#fff"]]);return}let i=0;for(let j=0;j<shots.length;j++)if(t>=shots[j].a-1e-4)i=j;const sh=shots[i],since=t-sh.a,hit=Math.exp(-since*13),style=i===0?0:[0,1,0,2,1,3][i%6];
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
