import * as THREE from './node_modules/three/build/three.module.js';
import {feature} from './node_modules/topojson-client/src/index.js';
const W=1080,H=1920,out=document.getElementById('c'),g=out.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const meta=await (await fetch('./meta.json')).json();
const S={};meta.forEach(m=>S[m.id]=m);
const norm=s=>s.toLowerCase().replace(/[.,?!: ]/g,'');
const at=(id,w)=>{if(!w)return S[id].a;const x=S[id].words.find(o=>norm(o.w).startsWith(norm(w)));return x?x.t:S[id].a};
const atlas=await (await fetch('./node_modules/world-atlas/countries-10m.json')).json();
const feats=feature(atlas,atlas.objects.countries).features;
const polys=f=>f.geometry?(f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).map(p=>p[0]):[];
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
function tex(c,rx=1,ry=1){const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rx!==1||ry!==1){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry)}return t}
function noise(x,w,h,n,cols,a=2,b=6){for(let i=0;i<n;i++){x.fillStyle=cols[i%cols.length];const r=a+hash(i+w)*(b-a);x.fillRect(hash(i*3+1)*w,hash(i*3+2)*h,r,r)}}
/* ===== 3D ===== */
const ren=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});ren.setSize(720,1280,false);ren.toneMapping=THREE.ACESFilmicToneMapping;ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFSoftShadowMap;
const cam=new THREE.PerspectiveCamera(55,9/16,.08,900);
const sc=new THREE.Scene();sc.fog=new THREE.Fog(0xe8d3b0,45,240);
const skyU={top:{value:new THREE.Color(0x4f8fd0)},bot:{value:new THREE.Color(0xf0dcb8)}};
const skyM=new THREE.Mesh(new THREE.SphereGeometry(500,24,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:skyU,vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 top;uniform vec3 bot;varying vec3 p;void main(){float h=clamp(normalize(p).y*2.2,0.,1.);gl_FragColor=vec4(mix(bot,top,h),1.);\n#include <colorspace_fragment>\n}'}));sc.add(skyM);
const hemi=new THREE.HemisphereLight(0xcfe0ff,0x7a5c3c,1.25);sc.add(hemi);
const sun=new THREE.DirectionalLight(0xffe2b0,2.8);sun.position.set(18,26,12);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-30,right:30,top:40,bottom:-40,near:1,far:110});sun.shadow.bias=-.0005;sun.shadow.normalBias=.04;sc.add(sun,sun.target);
const MC={};const std=(c,o)=>o?new THREE.MeshStandardMaterial({color:c,roughness:.92,...o}):(MC[c]||=new THREE.MeshStandardMaterial({color:c,roughness:.9}));
function mesh(p,geo,m,x=0,y=0,z=0,cast=true){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=cast;o.receiveShadow=true;p.add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,n),sph=(r,n=18)=>new THREE.SphereGeometry(r,n,n-4),cap=(r,l)=>new THREE.CapsuleGeometry(r,l,6,14);
/* textures */
const cobble=canvas(512,512,x=>{x.fillStyle='#4e463d';x.fillRect(0,0,512,512);for(let j=0;j<9;j++)for(let i=0;i<8;i++){const ox=(j%2)*32,v=Math.floor(105+hash(i*11+j*7)*55);x.fillStyle=`rgb(${v+14},${v+4},${v-8})`;x.beginPath();x.roundRect(i*64+ox+3+hash(i+j)*5,j*57+3+hash(i*3+j)*5,55,48,18);x.fill()}noise(x,512,512,2600,['rgba(0,0,0,.18)','rgba(255,240,210,.12)'],1,4)});
const plaster=(col,band)=>canvas(512,512,x=>{x.fillStyle=col;x.fillRect(0,0,512,512);noise(x,512,512,2200,['rgba(90,60,30,.09)','rgba(255,250,230,.10)'],3,14);x.fillStyle=band;x.fillRect(0,350,512,162);noise(x,512,160,200,['rgba(0,0,0,.08)'],4,10);x.fillStyle='rgba(40,25,10,.35)';x.fillRect(0,344,512,7);
 for(const wx of [70,330]){x.fillStyle='#7a5a3a';x.fillRect(wx-9,86,110,128);x.fillStyle='#241810';x.fillRect(wx,95,92,110);x.fillStyle='#6b4a2a';x.fillRect(wx+43,95,6,110);x.fillRect(wx,146,92,6)}
 x.fillStyle='#6b4a2a';x.fillRect(196,330,120,182);x.fillStyle='#2a1a0e';x.fillRect(208,344,96,168);x.strokeStyle='rgba(60,30,10,.5)';x.lineWidth=3;x.beginPath();x.moveTo(30,0);x.lineTo(55,60);x.lineTo(40,120);x.stroke()});
const tiles=canvas(256,256,x=>{x.fillStyle='#8a3a22';x.fillRect(0,0,256,256);for(let i=0;i<8;i++){const gr=x.createLinearGradient(i*32,0,i*32+32,0);gr.addColorStop(0,'#7c2f1a');gr.addColorStop(.5,'#c5663c');gr.addColorStop(1,'#7c2f1a');x.fillStyle=gr;x.fillRect(i*32,0,30,256)}x.fillStyle='rgba(40,10,0,.45)';for(let j=0;j<6;j++)x.fillRect(0,j*44,256,5)});
const facades=[['#d8b98a','#8e3226'],['#e6d3ac','#a4571f'],['#c98f66','#6e2a22'],['#e3c58c','#7a3b28'],['#d9cdb4','#93402c']].map(([a,b])=>std(0xffffff,{map:tex(plaster(a,b))}));
const ground=mesh(sc,new THREE.PlaneGeometry(9,150),std(0xffffff,{map:tex(cobble,3,50)}),0,0,-55,false);ground.rotation.x=-Math.PI/2;
const earth=mesh(sc,new THREE.PlaneGeometry(600,600),std(0x8d7a52),0,-.06,-150,false);earth.rotation.x=-Math.PI/2;
for(const k of [-1,1]){mesh(sc,box(1.1,.24,150),std(0x9a8d7a),k*4,.12,-55);
 let z=12,i=0;while(z>-110){const d=4.5+hash(i*3+k)*4,h=3.6+hash(i*7+k*2)*3,zc=z-d/2;const fm=facades[(i*2+(k>0?1:3))%5];const inner=std(0xd8c098);
  mesh(sc,box(4,h,d),k<0?[fm,inner,inner,inner,inner,inner]:[inner,fm,inner,inner,inner,inner],k*6.6,h/2,zc);
  const roof=mesh(sc,box(4.7,.2,d+.3),std(0xffffff,{map:tex(tiles,Math.max(2,Math.round(d/1.4)),2)}),k*6.5,h+.45,zc);roof.rotation.z=k*.2;
  if(i%3===1){const aw=mesh(sc,box(1.4,.06,d*.6),std([0xa8322a,0xd8a23c,0x3c6a8a][i%3===1?(i%2?0:1):2]),k*4.05,2.55,zc);aw.rotation.z=k*.28;for(const s of [-.3,.3])mesh(sc,cyl(.05,.05,2.4),std(0x5a3d22),k*3.45,1.2,zc+d*s)}
  if(i%4===2)for(let c=0;c<3;c++){const cx=k*4.25,cz=zc+(c-1)*d*.33;mesh(sc,cyl(.17,.21,2.9),std(0xe6dcc4),cx,1.55,cz);mesh(sc,box(.55,.16,.55),std(0xd6c9ac),cx,3.05,cz);mesh(sc,box(.5,.14,.5),std(0xd6c9ac),cx,.3,cz)}
  for(let a=0;a<2;a++){if(hash(i*13+a+k)<.55){const az=zc+(hash(i+a*5+k)-.5)*d,pts=[[0,0],[.16,.02],[.27,.3],[.24,.55],[.09,.7],[.08,.85],[.13,.9]].map(p=>new THREE.Vector2(p[0],p[1]));mesh(sc,new THREE.LatheGeometry(pts,16),std(0xa85a34),k*(3.85+a*.3),.24,az)}}
  z-=d+.12;i++}}
/* bread stall */
const stall=new THREE.Group();stall.position.set(-2.7,0,-9);sc.add(stall);
mesh(stall,box(1.5,.12,2.4),std(0x8a5f36),0,1,0);for(const [a,b] of [[-.65,-1.1],[.65,-1.1],[-.65,1.1],[.65,1.1]])mesh(stall,box(.1,1,.1),std(0x5a3d22),a,.5,b);
for(let i=0;i<14;i++){const x=(i%3-1)*.42,z=(Math.floor(i/3)-2)*.4;const b=mesh(stall,sph(.19),std([0xb9772f,0xa9642a,0xc98a3e][i%3]),x,1.12,z);b.scale.set(1,.42,1);for(let k=0;k<4;k++){const l=mesh(stall,box(.3,.012,.018),std(0x7a4418),x,1.19,z);l.rotation.y=k*Math.PI/4}}
mesh(stall,box(1.9,.06,2.8),std(0xb8452f),-.2,2.7,0).rotation.z=-.16;for(const b of [-1.3,1.3])mesh(stall,cyl(.05,.05,2.7),std(0x5a3d22),.6,1.35,b);
/* people */
const skin=[0xc98d65,0xb87a52,0xd9a578],tunic=[0xe4dac4,0x9a3d2c,0x46688a,0xb08a3e,0x6c7446,0x7a5080,0xc9b79a];
function human(i,o={}){const p=new THREE.Group();sc.add(p);const body=new THREE.Group();p.add(body);const sk=std(o.skin||skin[i%3]),tu=std(o.tunic||tunic[i%7]);
 const pts=[[.02,.72],[.27,.74],[.21,1.02],[.19,1.14],[.24,1.38],[.19,1.5],[.07,1.55]].map(a=>new THREE.Vector2(a[0],a[1]));const t=mesh(body,new THREE.LatheGeometry(pts,18),tu);t.scale.z=.68;
 mesh(body,new THREE.TorusGeometry(.19,.028,8,20),std(0x5a3a1e),0,1.09,0).rotation.x=Math.PI/2;
 mesh(body,cyl(.055,.065,.1),sk,0,1.58,0);const hd=mesh(body,sph(.13),sk,0,1.72,0);hd.scale.set(.92,1.08,.95);
 const hair=mesh(body,sph(.138),std([0x2a1a0e,0x46301a,0x161210,0x8a8078][i%4]),0,1.755,-.022);hair.scale.set(1,.95,1);
 mesh(body,sph(.022,8),sk,0,1.7,.125,false);for(const k of [-.045,.045])mesh(body,sph(.014,8),std(0x1a100a),k,1.735,.118,false);
 const limb=(x,y,r1,l1,r2,l2,m1,m2,end)=>{const a=new THREE.Group();a.position.set(x,y,0);body.add(a);mesh(a,cap(r1,l1),m1,0,-l1/2,0);const b=new THREE.Group();b.position.y=-l1;a.add(b);mesh(b,cap(r2,l2),m2,0,-l2/2,0);end(b,-l2);return [a,b]};
 const legs=[-.1,.1].map(x=>limb(x,.86,.075,.4,.055,.4,sk,sk,(b,y)=>mesh(b,box(.11,.07,.24),std(0x4a2e18),0,y-.02,.05)));
 const arms=[-.26,.26].map(x=>limb(x,1.42,.062,.28,.045,.27,tu,sk,(b,y)=>mesh(b,sph(.052,10),sk,0,y-.04,0)));arms[0][0].rotation.z=-.1;arms[1][0].rotation.z=.1;
 p.pose=(ph,am=1,run=0)=>{legs.forEach(([a,b],k)=>{const f=ph+k*Math.PI;a.rotation.x=Math.sin(f)*(.5+run*.4)*am;b.rotation.x=Math.max(0,Math.cos(f))*(.8+run*.6)*am});arms.forEach(([a,b],k)=>{const f=ph+(1-k)*Math.PI;a.rotation.x=Math.sin(f)*(.4+run*.3)*am;b.rotation.x=-(.25+run*1.1)-Math.max(0,-Math.sin(f))*.25*am});body.position.y=Math.abs(Math.sin(ph))*(.035+run*.05)*am;body.rotation.x=run*.22};
 p.arms=arms;p.pose(0,0);return p}
const crowd=[];for(let i=0;i<34;i++){const p=human(i);const dir=i%2?1:-1;p.userData={x:dir*(.6+hash(i+4)*2.2),z:10-i*2.3-hash(i)*2,sp:.75+hash(i+9)*.6,dir,ph:hash(i+2)*TAU};if(i%5===0){mesh(p,new THREE.LatheGeometry([[0,0],[.14,.04],[.17,.22],[.06,.34],[.07,.4]].map(a=>new THREE.Vector2(a[0],a[1])),12),std(0xa85a34),.28,1.45,0)}crowd.push(p)}
const baker=human(3,{tunic:0xe8dfc8});baker.position.set(-3.6,0,-9);baker.rotation.y=Math.PI/2;
/* wall being repaired */
const site=new THREE.Group();site.position.set(3.35,0,-17);sc.add(site);
for(const z of [-1.6,0,1.6])mesh(site,cyl(.06,.06,3.4),std(0x6a4a28),-.55,1.7,z);for(const y of [1.3,2.6])mesh(site,box(.8,.08,3.5),std(0x8a6a40),-.25,y,0);
const crackM=mesh(sc,new THREE.PlaneGeometry(2.6,3),new THREE.MeshBasicMaterial({transparent:true,map:tex(canvas(256,300,x=>{x.strokeStyle='#2a160a';x.lineWidth=9;x.beginPath();x.moveTo(120,0);for(const [a,b] of [[150,50],[105,100],[160,160],[120,210],[150,300]])x.lineTo(a,b);x.stroke();x.lineWidth=4;x.beginPath();x.moveTo(105,100);x.lineTo(40,140);x.moveTo(160,160);x.lineTo(230,175);x.stroke()}))}),4.55,2,-17,false);crackM.rotation.y=-Math.PI/2;
const mason=human(1,{tunic:0x8a6a48});mason.position.set(3.1,1.34,-17.4);mason.rotation.y=Math.PI/2;
for(let i=0;i<9;i++)mesh(sc,box(.3,.16,.2),std(0xc7a878),2.6+hash(i)*.5,.08+(i%3)*.16,-15.2-(i%4)*.22);
/* Vesuvius */
const vprof=[[105,0],[74,7],[50,17],[31,30],[18,42],[10,48],[7,46.5],[0,44]].map(a=>new THREE.Vector2(a[0],a[1]));
const vg=new THREE.LatheGeometry(vprof,64);{const a=vg.attributes.position,col=[];for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i),r=1+.11*Math.sin(Math.atan2(z,x)*17+y*.3)*clamp(y/30)+(hash(i)-.5)*.05;a.setXYZ(i,x*r,y+(hash(i+7)-.5)*1.2,z*r);const c=new THREE.Color(0x4f6a34).lerp(new THREE.Color(0x8a7462),clamp((y-14)/26)).multiplyScalar(.85+hash(i+3)*.3);col.push(c.r,c.g,c.b)}vg.setAttribute('color',new THREE.BufferAttribute(new Float32Array(col),3));vg.computeVertexNormals()}
const ves=mesh(sc,vg,new THREE.MeshStandardMaterial({vertexColors:true,roughness:1}),4,-2,-205,false);
/* smoke, ash, fire */
const puff=tex(canvas(256,256,x=>{for(let i=0;i<70;i++){const a=hash(i)*TAU,r=hash(i+1)*70,px=128+Math.cos(a)*r,py=128+Math.sin(a)*r,s=26+hash(i+2)*34,v=Math.floor(160+hash(i+3)*95+(128-py)*.5);const gr=x.createRadialGradient(px,py,0,px,py,s);gr.addColorStop(0,`rgba(${v},${v},${v},.55)`);gr.addColorStop(1,`rgba(${v},${v},${v},0)`);x.fillStyle=gr;x.fillRect(px-s,py-s,s*2,s*2)}}));
const spr=(c,add)=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:puff,color:c,transparent:true,depthWrite:false,fog:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending}));sc.add(s);s.visible=false;return s};
const smoke=[];for(let i=0;i<260;i++)smoke.push(spr([0x6d625c,0x8d8078,0x4c4442,0xa3968a][i%4]));
const fire=[];for(let i=0;i<50;i++)fire.push(spr([0xff7a20,0xffb040,0xd83a10][i%3],true));
const ashG=new THREE.BufferGeometry(),ashN=900,ashP=new Float32Array(ashN*3);ashG.setAttribute('position',new THREE.BufferAttribute(ashP,3));const ash=new THREE.Points(ashG,new THREE.PointsMaterial({color:0x2e2a28,size:.07}));ash.frustumCulled=false;sc.add(ash);
/* POV arms */
const hands=new THREE.Group();cam.add(hands);sc.add(cam);
function povArm(k){const a=new THREE.Group();hands.add(a);const s=std(0xc08660),t=std(0xe0d4ba);const u=mesh(a,cap(.07,.22),t,0,0,.22,false);u.rotation.x=Math.PI/2;const f=mesh(a,cap(.042,.26),s,0,0,-.08,false);f.rotation.x=Math.PI/2;const h=mesh(a,sph(.055),s,0,0,-.29,false);h.scale.set(1,.55,1.35);for(let i=0;i<4;i++){const d=mesh(a,cap(.012,.07),s,(i-1.5)*.027,0,-.37,false);d.rotation.x=Math.PI/2}const th=mesh(a,cap(.014,.05),s,-k*.062,0,-.3,false);th.rotation.set(Math.PI/2,0,k*.6);a.position.set(k*.27,-.42,-.45);a.rotation.set(.18,k*.16,0);a.userData.k=k;return a}
const povL=povArm(-1),povR=povArm(1);
const loaf=new THREE.Group();hands.add(loaf);{const b=mesh(loaf,sph(.12),std(0xb9772f),0,0,0,false);b.scale.set(1,.45,1);for(let k=0;k<4;k++)mesh(loaf,box(.2,.008,.012),std(0x7a4418),0,.055,0,false).rotation.y=k*Math.PI/4}
function world(t,o={}){
 const dk=o.dark||0,er=o.erupt??-1;
 skyU.top.value.set(0x4f8fd0).lerp(new THREE.Color(0x17100f),dk);skyU.bot.value.set(0xf0dcb8).lerp(new THREE.Color(0x4a2c1e),dk);sc.fog.color.copy(skyU.bot.value);sc.fog.near=lerp(45,8,dk);sc.fog.far=lerp(330,70,dk);ves.material.fog=true;
 hemi.intensity=1.25-dk*.75;sun.intensity=2.8-dk*2.5;ren.toneMappingExposure=1.05;
 const run=o.run||0;crowd.forEach((p,i)=>{const u=p.userData,sp=u.sp*(run?3.2:1),dir=run?1:u.dir;let z=u.z+dir*sp*t;z=((z+70)%82+82)%82-70;p.position.set(u.x,0,z);p.rotation.y=dir>0?0:Math.PI;p.pose(t*sp*(run?3:4.2)+u.ph,1,run?1:0)});
 baker.arms[1][0].rotation.x=-.9+Math.sin(t*2)*.25;baker.arms[1][1].rotation.x=-.8;
 mason.arms[1][0].rotation.x=-1.5+Math.sin(t*5)*.5;mason.arms[1][1].rotation.x=-.6-Math.abs(Math.sin(t*5))*.7;mason.arms[0][0].rotation.x=-1.1;
 smoke.forEach((s,i)=>{if(er<0){s.visible=false;return}s.visible=true;const u=(hash(i)*.999+er*.05+t*.035)%1,grow=clamp(er/2.6),h=u*150*grow,a=hash(i+1)*TAU+t*.15,wid=4+u*u*55*grow,top=u>.72?(u-.72)*190*grow:0;
  s.position.set(4+Math.cos(a)*(wid*hash(i+2)+top*hash(i+4)),44+h-top*.35,-205+Math.sin(a)*(wid*hash(i+3)+top*hash(i+5)));s.scale.setScalar((9+u*34)*(.4+.6*grow));s.material.opacity=clamp(u*14)*.96;s.material.color.setHex([0x6d625c,0x8d8078,0x4c4442,0xa3968a][i%4]).multiplyScalar(1-dk*.6)});
 fire.forEach((s,i)=>{if(er<0){s.visible=false;return}s.visible=true;const u=(t*.8+hash(i))%1,a=hash(i+1)*TAU;s.position.set(4+Math.cos(a)*u*30,44+u*60-u*u*55,-198+Math.sin(a)*u*12);s.scale.setScalar(3+(1-u)*10);s.material.opacity=(1-u)*clamp(er*3)});
 ash.visible=dk>.3;if(ash.visible){for(let i=0;i<ashN;i++){ashP[i*3]=cam.position.x+(hash(i)-.5)*14;ashP[i*3+1]=8-((hash(i+1)*8+t*(3+hash(i+2)*3))%8);ashP[i*3+2]=cam.position.z-hash(i+3)*16+3}ashG.attributes.position.needsUpdate=true}}
function view(p,l,fov=55){cam.position.copy(p);cam.fov=fov;cam.updateProjectionMatrix();cam.lookAt(l);sun.target.position.set(0,0,p.z-12);sun.position.set(18,26,p.z)}
function render(){ren.render(sc,cam);g.drawImage(ren.domElement,0,0,W,H)}
const bob=(t,f=7,a=.045)=>Math.abs(Math.sin(t*f*.5))*a;
/* ===== 2D documentaire ===== */
const paper=canvas(W,H,x=>{x.fillStyle='#e7d6ae';x.fillRect(0,0,W,H);noise(x,W,H,9000,['rgba(120,85,40,.07)','rgba(255,250,230,.12)'],2,9);for(let i=0;i<40;i++){const px=hash(i)*W,py=hash(i+1)*H,r=40+hash(i+2)*180,gr=x.createRadialGradient(px,py,0,px,py,r);gr.addColorStop(0,'rgba(150,105,50,.10)');gr.addColorStop(1,'rgba(150,105,50,0)');x.fillStyle=gr;x.fillRect(px-r,py-r,r*2,r*2)}const v=x.createRadialGradient(W/2,H/2,500,W/2,H/2,1300);v.addColorStop(0,'rgba(60,35,10,0)');v.addColorStop(1,'rgba(60,35,10,.55)');x.fillStyle=v;x.fillRect(0,0,W,H)});
const INK='#2b1c0e',RED='#a92a1c';
function type(s,x,y,size,col=INK,al='center',halo){g.font=`900 ${size}px Mont`;g.textAlign=al;g.textBaseline='middle';if(halo){g.lineJoin='round';g.lineWidth=size*.2;g.strokeStyle=halo;g.strokeText(s,x,y)}g.fillStyle=col;g.fillText(s,x,y)}
function ink(pts,q,col=INK,w=7){const n=pts.length-1,k=clamp(q)*n;g.strokeStyle=col;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(...pts[0]);for(let i=1;i<=n;i++){if(i<=k)g.lineTo(...pts[i]);else if(i-1<k){const f=k-i+1;g.lineTo(lerp(pts[i-1][0],pts[i][0],f),lerp(pts[i-1][1],pts[i][1],f))}}g.stroke()}
function frame2(title,u){g.drawImage(paper,0,0);g.globalAlpha=sm(u/.3);type(title,540,230,62);ink([[260,290],[820,290]],u/.5,RED,6);g.globalAlpha=1}
const italy=feats.filter(f=>f.properties.name==='Italy').flatMap(polys),allR=feats.filter(f=>['Italy','France','Switzerland','Austria','Slovenia','Croatia','Bosnia and Herz.','Montenegro','Albania','Greece','Tunisia','Algeria','Libya','Spain','Germany','Hungary','Serbia','Malta','Macedonia','Bulgaria','Turkey','Morocco'].includes(f.properties.name)).flatMap(polys);
function mapShot(u,dur){const z=sm(clamp((u-.4)/(dur*.75)));const s=Math.exp(lerp(Math.log(62),Math.log(2100),z)),c=[lerp(13,14.32,z),lerp(42,40.76,z)];const P=([lo,la])=>[540+(lo-c[0])*s*.76,860-(la-c[1])*s];
 g.drawImage(paper,0,0);g.fillStyle='rgba(72,112,124,.55)';g.fillRect(0,0,W,H);
 const draw=(rings,fill,w)=>{g.beginPath();for(const r of rings){r.forEach((p,i)=>{const [a,b]=P(p);i?g.lineTo(a,b):g.moveTo(a,b)});g.closePath()}g.fillStyle=fill;g.fill('evenodd');g.strokeStyle='rgba(43,28,14,.85)';g.lineWidth=w;g.stroke()};
 draw(allR,'#cdb88a',2.5);draw(italy,'#e9d29a',4);
 g.strokeStyle='rgba(43,28,14,.14)';g.lineWidth=2;for(let i=0;i<14;i++){g.beginPath();g.moveTo(0,i*160);g.lineTo(W,i*160);g.moveTo(i*120,0);g.lineTo(i*120,H);g.stroke()}
 if(z<.45){g.globalAlpha=1-sm((z-.25)/.2);type('ITALIE',...P([12.3,43.2]),80,INK,'center','#e9d29a');g.globalAlpha=1}
 if(z>.6){const a=sm((z-.6)/.25);g.globalAlpha=a;type('BAIE DE NAPLES',...P([14.2,40.69]),50,'#14343f','center','rgba(225,215,185,.8)');
  const [vx,vy]=P([14.426,40.821]);g.fillStyle='#6b4a32';g.beginPath();g.moveTo(vx-70,vy+40);g.lineTo(vx-14,vy-45);g.lineTo(vx+14,vy-45);g.lineTo(vx+70,vy+40);g.fill();type('VÉSUVE',vx+40,vy-90,44,INK,'center','#e9d29a');g.globalAlpha=1}
 if(z>.82){const [px,py]=P([14.487,40.749]),k=sm((z-.82)/.14);g.strokeStyle=RED;g.lineWidth=9;g.beginPath();g.arc(px,py,62,-1.2,-1.2+TAU*k);g.stroke();g.fillStyle=RED;g.beginPath();g.arc(px,py,17,0,TAU);g.fill();type('POMPÉI',px,py+120,82,RED,'center','#f2e3bd')}
 g.globalAlpha=1;g.fillStyle='rgba(43,28,14,.9)';g.beginPath();g.roundRect(360,200,360,120,20);g.fill();type('AN 79',540,262,76,'#f2e3bd')}
function hourglass(u){frame2('IL TE RESTE',u);const q=clamp(u/2.6);ink([[340,520],[740,520]],u/.3,INK,22);ink([[340,1150],[740,1150]],u/.3,INK,22);
 ink([[380,520],[390,660],[525,830],[390,1000],[380,1150]],u/.6);ink([[700,520],[690,660],[555,830],[690,1000],[700,1150]],u/.6);
 g.fillStyle='#b9822f';g.beginPath();g.moveTo(420+q*95,665+q*140);g.lineTo(660-q*95,665+q*140);g.lineTo(548,820);g.lineTo(532,820);g.fill();g.fillRect(536,820,8,320);g.beginPath();g.moveTo(400,1138);g.quadraticCurveTo(540,1138-260*q,680,1138);g.fill();
 type('- 24 H',540,1260,130,RED)}
function crowdStat(u){frame2('LES HABITANTS',u);const n=Math.floor(100*clamp((u-.15)/1.2));for(let i=0;i<100;i++){const x=205+(i%10)*74,y=420+Math.floor(i/10)*68;g.fillStyle=i<n?(i%3?INK:RED):'rgba(43,28,14,.14)';g.beginPath();g.arc(x,y,11,0,TAU);g.fill();g.beginPath();g.moveTo(x-17,y+44);g.quadraticCurveTo(x,y-2,x+17,y+44);g.fill()}
 type('+ '+(n*100).toLocaleString('fr-FR'),540,1190,150,RED);type('1 figure = 100 personnes',540,1290,40)}
const hill=[[0,1000],[150,930],[300,800],[420,650],[480,610],[540,640],[600,608],[660,650],[790,810],[930,930],[1080,1000]];
function section(u,reveal,col){const gr=g.createLinearGradient(0,1000,0,1700);gr.addColorStop(0,'#9a7248');gr.addColorStop(1,'#4a2c1c');
 g.fillStyle='#8c9a5c';g.beginPath();g.moveTo(0,1000);hill.forEach(p=>g.lineTo(...p));g.lineTo(1080,1000);g.fill();g.fillStyle=gr;g.fillRect(0,1000,1080,330);ink(hill,u/.6);ink([[0,1000],[1080,1000]],u/.6,INK,4);
 for(let i=0;i<46;i++){const x=40+hash(i)*1000,yy=x<480?1000-Math.max(0,(x-150))*1.1:x>600?1000-Math.max(0,(930-x))*1.15:999;const y=clamp(yy,720,995)+10+hash(i+3)*(995-clamp(yy,720,995));g.strokeStyle='#3f5226';g.lineWidth=5;g.beginPath();g.moveTo(x,y);g.lineTo(x,y-22);g.stroke();g.fillStyle='#566b32';g.beginPath();g.arc(x,y-26,11,0,TAU);g.fill()}
 if(reveal>0){g.globalAlpha=reveal;const m=g.createRadialGradient(540,1230,20,540,1230,260);m.addColorStop(0,'#ffd24a');m.addColorStop(.6,'#e2561c');m.addColorStop(1,'#8a1c0c');g.fillStyle=m;g.beginPath();g.ellipse(540,1225,270,95,0,0,TAU);g.fill();g.beginPath();g.moveTo(515,1150);g.lineTo(530,640);g.lineTo(550,640);g.lineTo(568,1150);g.fill();
  for(let i=0;i<14;i++){const q=(u*.5+hash(i))%1;g.fillStyle='#ffd24a';g.beginPath();g.arc(540+(hash(i+2)-.5)*18,1180-q*520,7,0,TAU);g.fill()}g.globalAlpha=1}
 if(col>0){for(let i=0;i<110;i++){const q=(hash(i)+u*.18)%1;if(q>col)continue;const top=q>.7?(q-.7)*3:0,x=540+(hash(i+1)-.5)*(50+q*120+top*620),y=610-q*260+top*40*hash(i+4),r=22+q*44+hash(i+2)*24;g.fillStyle=['#5d524c','#7d7068','#453d3a'][i%3];g.beginPath();g.arc(x,y,r,0,TAU);g.fill();g.strokeStyle='rgba(43,28,14,.5)';g.lineWidth=3;g.stroke()}}}
function mountain(u,rev){frame2(rev>.5?'UN VOLCAN':'UNE MONTAGNE ?',u);section(u,rev,0);if(rev>.6){ink([[850,1150],[700,1215]],(rev-.6)/.4,INK,6);type('MAGMA',890,1120,48,RED,'center','#e7d6ae')}}
function columnDiag(u){frame2('LA COLONNE',u);const q=clamp(u/1.6);section(u,1,q);ink([[930,600],[930,600-250*q]],1,RED,10);g.fillStyle=RED;g.beginPath();g.moveTo(905,600-250*q);g.lineTo(955,600-250*q);g.lineTo(930,555-250*q);g.fill();type('DES KM',915,660,46,RED,'center','#e7d6ae')}
function timeline(u){frame2('IL Y A 17 ANS',u);const x=260;ink([[x,420],[x,1180]],u/.8,INK,10);
 const node=(y,year,label,col,t)=>{if(u<t)return;const k=sm((u-t)/.2);g.fillStyle=col;g.beginPath();g.arc(x,y,26*k,0,TAU);g.fill();g.globalAlpha=k;type(year,330,y-18,88,col,'left');type(label,330,y+52,44,INK,'left');g.globalAlpha=1};
 node(520,'62','Un séisme frappe la ville',RED,.3);node(1080,'79','Le jour de l’éruption','#2b1c0e',.9);
 const sh=u>.3&&u<1.1?Math.sin(u*70)*8*(1.1-u):0;g.save();g.translate(sh,0);g.fillStyle='#c9a676';g.fillRect(420,660,470,300);g.strokeStyle=INK;g.lineWidth=4;for(let j=0;j<6;j++)for(let i=0;i<6;i++){g.strokeRect(420+i*94-(j%2)*47,660+j*50,94,50)}ink([[650,655],[690,720],[620,780],[700,860],[655,965]],(u-.35)/.7,'#1a0d05',13);g.restore()}
/* ===== plans ===== */
const L=[];const shot=(t,fn,kind)=>L.push({a:t,fn,kind});
shot(0,(u,t)=>{world(t+3);const z=9-u*1.35;view(V(.3+Math.sin(u*1.3)*.12,1.66+bob(u,8),z),V(Math.sin(u*.9)*.5,1.55,z-10),62);povL.visible=povR.visible=true;povL.position.set(-.27,-.46+Math.sin(u*4)*.025,-.45+Math.sin(u*4)*.05);povR.position.set(.27,-.46-Math.sin(u*4)*.025,-.45-Math.sin(u*4)*.05);render()},'pov');
shot(at('hook','Vésuve')-.45,(u,t)=>{world(t+3);view(V(1.5,9+u*1.2,6-u*3),V(.5,13+u*5,-80),50);render()});
shot(at('hook','il'),u=>hourglass(u),'2d');
shot(at('map'),u=>mapShot(u,S.map.b-S.map.a),'2d');
shot(at('city'),(u,t)=>{world(t*1.1);view(V(-2+u*.7,7.5-u*.5,8-u*2.2),V(0,1,-12),52);render()});
shot(at('city','au'),u=>crowdStat(u),'2d');
shot(at('bread'),(u,t)=>{world(t);const k=sm(u/1.1);view(V(-.75-k*.45,1.68,-8.2-k*.5),V(-3,.95,-9.1),60);povL.visible=povR.visible=true;povL.position.set(-.25,-.5,-.45);povR.position.set(lerp(.3,.08,k),lerp(-.55,-.3,k),lerp(-.4,-.66,k));if(k>.75){loaf.visible=true;loaf.position.set(.05,-.29+(k-.75)*.3,-1.06+(k-.75)*.5)}render()},'pov');
shot(at('mount'),(u,t)=>{world(t);const z=-20-u*2.2;const q=sm((u-.3)/1.4);view(V(.2,1.66+bob(u,8),z),V(lerp(1.5,3.5,q),lerp(1.4,19,q),z-lerp(14,120,q)),lerp(62,52,q));render()},'pov');
shot(at('mount','plupart')-.25,u=>mountain(u,sm((u-1)/.8)),'2d');
shot(at('quake'),u=>timeline(u),'2d');
shot(at('quake','certains'),(u,t)=>{world(t);hemi.intensity=2.6;ren.toneMappingExposure=1.25;view(V(-1.3+u*.3,2.7,-14.3-u*.3),V(3.4,2,-17.3),46);render()});
shot(at('boom'),(u,t)=>{const b=at('boom','montagne')-at('boom');world(t,{erupt:u<b?-1:(u-b)*1.6+.05});const q=sm(u/.6);view(V(.4,1.68,-24),V(3.5,lerp(5,26,q),-110),lerp(58,50,q));render();const f=u-b;if(f>0&&f<.3){g.fillStyle=`rgba(255,235,200,${.75*(1-f/.3)})`;g.fillRect(0,0,W,H)}},'pov');
shot(at('column'),(u,t)=>{world(t,{erupt:1.6+u});view(V(-1,13+u*.6,-8),V(3,44+u*7,-170),62);render()});
shot(at('column','kilomètres'),u=>columnDiag(u),'2d');
shot(at('dark'),(u,t)=>{const d=S.dark.b-S.dark.a;world(t,{erupt:5+u,dark:.4+.4*sm(u/1.4),run:1});const z=-14+u*1.5;view(V(.2,1.66+bob(u,13,.09),z),V(Math.sin(u*3)*.5,1.6,z+10),66);povL.visible=povR.visible=true;povL.position.set(-.2,lerp(-.5,-.08,sm(u/.7)),-.5);povR.position.set(.24,-.44+Math.sin(u*13)*.07,-.5);render()},'pov');
L.sort((a,b)=>a.a-b.a);
function captions(t,dark){const m=meta.find(m=>t>=m.a&&t<m.b)||meta[meta.length-1];const groups=[];let cur=[];for(const w of m.words){cur.push(w);if(cur.length>=3||/[.,?!]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>14){groups.push(cur);cur=[]}}if(cur.length)groups.push(cur);
 let G=groups[0];for(const x of groups)if(t+.02>=x[0].t)G=x;if(t>m.a+m.d+.25)return;const ws=G.map(c=>c.w.toUpperCase());let size=78;g.font=`900 ${size}px Mont`;const gap=24;let tw=ws.reduce((a,w)=>a+g.measureText(w).width,0)+gap*(ws.length-1);if(tw>940){size*=940/tw;g.font=`900 ${size}px Mont`;tw=940}
 let on=0;G.forEach((c,i)=>{if(t+.02>=c.t)on=i});let x=540-tw/2;ws.forEach((w,i)=>{g.font=`900 ${size}px Mont`;const wd=g.measureText(w).width;type(w,x+wd/2,1450,size,i===on?'#ffd23f':'#fff','center','#140c06');x+=wd+gap})}
const vig=canvas(W,H,x=>{const v=x.createRadialGradient(W/2,H/2,600,W/2,H/2,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.5)');x.fillStyle=v;x.fillRect(0,0,W,H)});
function frame(t){let i=0;for(let j=0;j<L.length;j++)if(t>=L[j].a-1e-4)i=j;const s=L[i];povL.visible=povR.visible=loaf.visible=false;g.globalAlpha=1;s.fn(t-s.a,t);if(s.kind!=='2d')g.drawImage(vig,0,0);captions(t)}
const events=[[0,'crowd',1],[at('hook','il'),'flip',1],[at('map'),'flip',1],[at('city'),'crowd',.8],[at('city','au'),'flip',1],[at('mount','plupart')-.25,'flip',1],[at('quake'),'rumble',.7],[at('quake','certains'),'crowd',.5],[at('boom','montagne'),'boom',1],[at('boom','montagne'),'explo',1],[at('column'),'rumble',1],[at('dark'),'wind',1],[at('dark'),'rumble',.8]];
window.info={cuts:L.map(s=>s.a),end:meta[meta.length-1].b,events};
window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.9)};window.ready=true;
