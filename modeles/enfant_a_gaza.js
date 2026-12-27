// MODELE (style valide par le proprietaire le 28/12/2026) : extrait « enfant a Gaza ».
// Contrat attendu par render.py / cues.py / mix.py : window.info {cuts,end,events}, window.render(t), window.ready,
// miniature pendant les 0,2 dernieres secondes. Reprendre les techniques, inventer de nouveaux decors pour chaque sujet.
import * as THREE from 'three';
import {EffectComposer} from './node_modules/three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from './node_modules/three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from './node_modules/three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from './node_modules/three/examples/jsm/postprocessing/OutputPass.js';
const W=1080,H=1920,out=document.getElementById('c'),g=out.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const meta=await (await fetch('./meta.json')).json();const S={};meta.forEach(m=>S[m.id]=m);
const ren=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});ren.setSize(W,H,false);ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.45;ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFSoftShadowMap;
const cam=new THREE.PerspectiveCamera(45,W/H,.1,2000);
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
function noiseTex(base,spread,n,cracks,rep=1){const t=new THREE.CanvasTexture(canvas(512,512,x=>{x.fillStyle=base;x.fillRect(0,0,512,512);for(let i=0;i<n;i++){const v=hash(i+.3)>.5?255:0;x.fillStyle=`rgba(${v},${v},${v},${hash(i+.6)*spread})`;x.beginPath();x.arc(hash(i)*512,hash(i+.1)*512,1+hash(i+.2)**4*40,0,TAU);x.fill()}
 x.strokeStyle='rgba(20,14,10,.55)';for(let c=0;c<cracks;c++){let px=hash(c+50)*512,py=hash(c+51)*512;x.lineWidth=1.5;x.beginPath();x.moveTo(px,py);for(let k=0;k<14;k++){px+=(hash(c*20+k)-.45)*34;py+=hash(c*30+k)*22;x.lineTo(px,py)}x.stroke()}}));t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=8;return t}
const glowT=new THREE.CanvasTexture(canvas(128,128,x=>{const gr=x.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.3,'rgba(255,255,255,.4)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,128,128)}));
function sprite(s,color,size,op=1,add=true,k=1){const m=new THREE.SpriteMaterial({map:glowT,color,transparent:true,opacity:op,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,depthWrite:false});m.color.multiplyScalar(k);const o=new THREE.Sprite(m);o.scale.setScalar(size);s.add(o);return o}
const std=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.85,...o});
function mesh(s,geo,m,x=0,y=0,z=0,cast=true){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=cast;o.receiveShadow=true;s.add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),sph=(r,n=20)=>new THREE.SphereGeometry(r,n,n),cap=(r,l)=>new THREE.CapsuleGeometry(r,l,8,16);
/* tube between two points: smooth limbs */
function limb(s,a,b,r,m){const d=b.clone().sub(a),o=mesh(s,cap(r,d.length()),m);o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o}
function shadow(l,size,res=2048){l.castShadow=true;l.shadow.mapSize.set(res,res);l.shadow.bias=-.0004;l.shadow.normalBias=.03;l.shadow.radius=4;const c=l.shadow.camera;if(c.isOrthographicCamera){c.left=c.bottom=-size;c.right=c.top=size;c.far=200;c.updateProjectionMatrix()}}
function points(s,n,place,color,size,op=1){const p=new Float32Array(n*3);for(let i=0;i<n;i++)p.set(place(i),i*3);const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(p,3));const m=new THREE.Points(b,new THREE.PointsMaterial({color,size,map:glowT,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false}));m.frustumCulled=false;s.add(m);return m}
function skyDome(s,top,mid,bot,r=700){const u={top:{value:new THREE.Color(top)},mid:{value:new THREE.Color(mid)},bot:{value:new THREE.Color(bot)},flash:{value:0},fd:{value:V(0,.05,-1).normalize()},t:{value:0},cloud:{value:1}};
 mesh(s,new THREE.SphereGeometry(r,48,32),new THREE.ShaderMaterial({uniforms:u,side:THREE.BackSide,depthWrite:false,vertexShader:`varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`
 uniform vec3 top,mid,bot,fd;uniform float flash,t,cloud;varying vec3 vP;
 float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
 float fbm(vec2 p){float s=0.,a=.5;for(int k=0;k<5;k++){s+=a*n(p);p*=2.1;a*=.5;}return s;}
 void main(){vec3 d=normalize(vP);float y=max(d.y,0.);vec3 col=mix(bot,mid,smoothstep(0.,.16,y));col=mix(col,top,smoothstep(.12,.7,y));
 vec2 q=d.xz/(d.y+.18);float c=smoothstep(.42,.85,fbm(q*1.7+vec2(t*.02,0.)));col=mix(col,col*.45+bot*.18,c*cloud*smoothstep(0.,.1,y));
 float a=max(dot(d,fd),0.);col+=vec3(1.,.46,.14)*flash*(pow(a,40.)*2.2+pow(a,6.)*.6)*(1.+c*.8);
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}),0,0,0,false);return u}
function starField(s,n){const p=new Float32Array(n*3),c=new Float32Array(n*3);for(let i=0;i<n;i++){const a=hash(i)*TAU,y=.04+hash(i+.3)*.96,q=Math.sqrt(1-y*y);p.set([Math.cos(a)*q*600,y*600,Math.sin(a)*q*600],i*3);const k=.2+hash(i+.7)**5*3;c.set([k,k,k*1.2],i*3)}const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(p,3));b.setAttribute('color',new THREE.BufferAttribute(c,3));s.add(new THREE.Points(b,new THREE.PointsMaterial({size:3,sizeAttenuation:false,vertexColors:true,fog:false})))}
/* ---------- child (no face: stays anonymous) ---------- */
const skin=std(0xb9835f,{roughness:.7}),hair=std(0x1c120c,{roughness:.6}),sweat=std(0x8e3b32,{map:noiseTex('#d9c9c4',.12,2500,0,2)}),jeans=std(0x2c3a55),sole=std(0xd8d2c4),shoeM=std(0x9a3b2c,{roughness:.6});
function shoe(s,x,y,z,ry){const q=new THREE.Group();q.position.set(x,y,z);q.rotation.y=ry;s.add(q);mesh(q,cap(.15,.3),sole,0,.06,0).rotation.x=Math.PI/2;q.children[0].scale.set(1.05,1,.45);const top=mesh(q,cap(.14,.26),shoeM,0,.15,-.01);top.rotation.x=Math.PI/2;top.scale.set(1,1,.75);const col=mesh(q,new THREE.TorusGeometry(.09,.04,10,20),shoeM,0,.27,-.12);col.rotation.x=Math.PI/2;for(let i=0;i<3;i++)mesh(q,cap(.014,.14),sole,0,.262-i*.012,.02+i*.08).rotation.z=Math.PI/2;return q}
function standing(s,x,z,sc=1){const k=new THREE.Group();s.add(k);k.position.set(x,0,z);k.scale.setScalar(sc);for(const d of [-.17,.17]){limb(k,V(d,1.05,0),V(d*1.1,.16,0),.13,jeans);shoe(k,d*1.1,0,.04,0)}
 const tr=mesh(k,cap(.3,.55),sweat,0,1.48,0);tr.scale.z=.72;for(const d of [-1,1]){limb(k,V(d*.34,1.75,0),V(d*.48,1.32,.04),.1,sweat);limb(k,V(d*.48,1.32,.04),V(d*.5,.98,.12),.075,skin)}mesh(k,sph(.27),skin,0,2.18,0);mesh(k,new THREE.SphereGeometry(.295,24,16,0,TAU,0,Math.PI*.62),hair,0,2.21,-.015).rotation.x=-.45;return k}
/* ---------- 1. bedroom ---------- */
const room=new THREE.Scene();room.background=new THREE.Color(0x05070d);room.fog=new THREE.FogExp2(0x070a14,.028);
{const wall=std(0x8d8577,{map:noiseTex('#c9c2b4',.035,2500,5,2),roughness:.95}),floor=std(0x6b5646,{map:noiseTex('#a99482',.14,3500,2,4),roughness:.8});
 mesh(room,new THREE.PlaneGeometry(30,30).rotateX(-Math.PI/2),floor);
 for(const [w,h,x,y] of [[8,9,-3.1,4.5],[6,9,6.6,4.5],[2.7,2.6,2.25,1.3],[2.7,3.6,2.25,7.2]])mesh(room,box(w,h,.4),wall,x,y,-4);
 const wood=std(0x3b2b20);for(const [w,h,x,y] of [[2.9,.16,2.25,2.62],[2.9,.16,2.25,5.4],[.14,2.8,.9,4],[.14,2.8,3.6,4],[.1,2.8,2.25,4],[2.7,.1,2.25,4.2]])mesh(room,box(w,h,.2),wood,x,y,-3.9);
 mesh(room,box(.4,9,12),wall,-5.4,4.5,0);mesh(room,box(.4,9,12),wall,6.4,4.5,0)}
const rsky=skyDome(room,0x060c22,0x14264a,0x2a3a5c,80);starField(room,0);
const moon=new THREE.SpotLight(0x8fb4ff,520,40,.42,.35,2);moon.position.set(6,9.5,-11);moon.target.position.set(-.4,.2,.6);room.add(moon,moon.target);shadow(moon,8);
const lampL=new THREE.PointLight(0xff9a45,9,12,2);lampL.position.set(-2.9,1.15,-1.9);room.add(lampL);lampL.castShadow=true;lampL.shadow.mapSize.set(512,512);lampL.shadow.bias=-.003;
room.add(new THREE.HemisphereLight(0x6a80b8,0x3a2a20,1.5));const fill=new THREE.DirectionalLight(0x9ab0e0,.8);fill.position.set(3,6,6);room.add(fill);
mesh(room,new THREE.CylinderGeometry(.16,.22,.55,20),std(0x6b5a34,{metalness:.6,roughness:.4}),-2.9,.28,-1.9);mesh(room,sph(.13),new THREE.MeshBasicMaterial({color:new THREE.Color(8,4,1.4)}),-2.9,.72,-1.9,false);sprite(room,0xff9a45,2.2,.5).position.set(-2.9,.72,-1.9);
const bedM=std(0x8d8a7c,{map:noiseTex('#d8d4c6',.1,3000,0,2)}),blanket=std(0x3a4a63,{map:noiseTex('#c8cbd6',.16,3000,0,3)});
function soft(s,w,h,d,m,x,y,z,r){const geo=new THREE.BoxGeometry(w,h,d,40,6,60),p=geo.attributes.position,v=V(0,0,0);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const ex=1-Math.pow(Math.abs(v.x)/(w/2),6)*.55,ez=1-Math.pow(Math.abs(v.z)/(d/2),10)*.55;v.y*=ex*ez;if(v.y>0)v.y+=Math.sin(v.x*7+v.z*3)*Math.sin(v.z*5.3)*r;p.setXYZ(i,v.x,v.y,v.z)}geo.computeVertexNormals();return mesh(s,geo,m,x,y,z)}
soft(room,2.7,.5,4.6,bedM,-.4,.25,-.2,.015);soft(room,1.8,.35,.95,std(0xb8b2a2),-.4,.6,-2.05,.02);
const kidBed=new THREE.Group();room.add(kidBed);kidBed.position.set(-.45,.52,-.1);
{const k=kidBed;const hd=mesh(k,sph(.34,28),skin,.06,.42,-1.72);mesh(k,new THREE.SphereGeometry(.372,28,20,0,TAU,0,Math.PI*.52),hair,.06,.42,-1.75).rotation.set(-1.85,0,0);const eye=std(0x2a150c);for(const d of [-.12,.12]){const e=mesh(k,new THREE.TorusGeometry(.055,.012,8,16,Math.PI),eye,.06+d,.755,-1.69,false);e.rotation.x=-Math.PI/2}const mo=mesh(k,new THREE.TorusGeometry(.045,.01,8,12,Math.PI),eye,.06,.73,-1.52,false);mo.rotation.x=Math.PI/2;mesh(k,sph(.035),skin,.06,.77,-1.61);
 const tr=mesh(k,cap(.34,.7),sweat,0,.34,-.78);tr.rotation.x=Math.PI/2;tr.scale.set(1.05,1,.75);
 limb(k,V(-.36,.4,-1.12),V(-.62,.18,-.55),.11,sweat);limb(k,V(-.62,.18,-.55),V(-.2,.2,-.35),.085,skin);limb(k,V(.36,.45,-1.1),V(.62,.3,-.55),.11,sweat);limb(k,V(.62,.3,-.55),V(.3,.3,-.95),.085,skin);
 limb(k,V(-.18,.26,-.2),V(-.34,.22,.62),.17,jeans);limb(k,V(-.34,.22,.62),V(-.16,.16,1.35),.13,jeans);limb(k,V(.2,.3,-.2),V(.34,.3,.55),.17,jeans);limb(k,V(.34,.3,.55),V(.24,.2,1.32),.13,jeans);
 for(const [x,y] of [[-.16,.16],[.24,.2]])mesh(k,sph(.12),std(0xdcd6c8),x,y,1.47)}
const bl=soft(room,2.3,.2,1.5,blanket,-.35,.55,1.75,.09);
shoe(room,1.45,.02,.55,-.25);shoe(room,1.85,.02,.7,.15);
mesh(room,box(.8,.9,.55),std(0x4b5a3a),2.9,.45,-2.6);mesh(room,cap(.16,.36),std(0x5a7f9a,{roughness:.3}),-2.1,.36,1.3);
const curtain=mesh(room,new THREE.PlaneGeometry(1.1,3.3,24,30),std(0x7a3b3b,{side:THREE.DoubleSide,roughness:1}),3.6,3.7,-3.62);
const dust=points(room,520,i=>[(hash(i)-.5)*7,hash(i+1)*5,(hash(i+2)-.5)*7],0x9fbfff,.035,.55);
const shaftT=new THREE.CanvasTexture(canvas(64,256,x=>{const gr=x.createLinearGradient(0,0,0,256);gr.addColorStop(0,'rgba(255,255,255,.9)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,64,256);x.globalCompositeOperation='destination-in';const h=x.createLinearGradient(0,0,64,0);h.addColorStop(0,'rgba(0,0,0,0)');h.addColorStop(.5,'#000');h.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=h;x.fillRect(0,0,64,256)}));
for(const k of [-.62,.62]){const a=V(2.25+k,4,-3.8),b=V(-1+k*1.6,0,.9),d=b.clone().sub(a);const m=mesh(room,new THREE.PlaneGeometry(1.25,d.length()),new THREE.MeshBasicMaterial({map:shaftT,color:0x6f95e0,transparent:true,opacity:.1,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),0,0,0,false);m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V(0,-1,0),d.normalize())}
/* ---------- shared city buildings ---------- */
const concT=[noiseTex('#c4b8a6',.13,3500,4),noiseTex('#a89c8c',.15,3500,7),noiseTex('#b7ab9e',.12,3000,3)];
const concM=concT.map((t,i)=>std([0x9c8f7c,0x827868,0x948a80][i],{map:t,roughness:.95}));const darkW=std(0x0c0e14,{roughness:.3,metalness:.3}),litW=new THREE.MeshBasicMaterial({color:new THREE.Color(2.6,1.55,.6)}),frameM=std(0x4a3d30),tankM=std(0x1c1f26,{roughness:.5,metalness:.4}),railM=std(0x2a2a2e);
function building(s,x,z,w,d,fl,i,face){const b=new THREE.Group();s.add(b);b.position.set(x,0,z);b.rotation.y=face;const h=fl*1.5+.5,m=concM[i%3];mesh(b,box(w,h,d),m,0,h/2,0);
 for(let f=0;f<fl;f++){mesh(b,box(w+.14,.12,d+.14),m,0,f*1.5+1.55,0);for(let c=0;c<Math.floor(w/1.25);c++){const xx=-w/2+.75+c*1.25,y=f*1.5+.82,q=hash(i*97+f*13+c);mesh(b,box(.72,.86,.08),frameM,xx,y,d/2+.02,false);mesh(b,box(.58,.72,.04),q<.07?litW:darkW,xx,y,d/2+.07,false);mesh(b,box(.035,.72,.03),frameM,xx,y,d/2+.1,false);
   if(q>.82){mesh(b,box(1,.1,.6),m,xx,y-.52,d/2+.3);mesh(b,box(1,.06,.06),railM,xx,y-.02,d/2+.58);for(let r=0;r<5;r++)mesh(b,box(.04,.5,.04),railM,xx-.46+r*.23,y-.27,d/2+.58,false)}}}
 for(let k=0;k<1+i%3;k++){const tx=(hash(i+k)-.5)*(w-1),tz=(hash(i+k+5)-.5)*(d-1);mesh(b,new THREE.CylinderGeometry(.34,.34,.7,14),tankM,tx,h+.6,tz);for(const q of [-.22,.22])mesh(b,box(.06,.35,.06),railM,tx+q,h+.15,tz,false)}
 for(let k=0;k<4;k++)mesh(b,box(.05,.6+hash(i+k)*.6,.05),railM,(hash(i+k*3)-.5)*w,h+.3,(hash(i+k*3+1)-.5)*d,false);return b}
/* ---------- 2. street at night ---------- */
const city=new THREE.Scene();city.fog=new THREE.FogExp2(0x131a30,.016);const csky=skyDome(city,0x03071a,0x101c3c,0x35304a,500);starField(city,1400);
const cm=new THREE.DirectionalLight(0x9fb8f0,2.4);cm.position.set(14,26,12);city.add(cm);shadow(cm,45);city.add(new THREE.HemisphereLight(0x6a7cb8,0x4a3828,2.0));
const boomL=new THREE.DirectionalLight(0xff7a30,0);boomL.position.set(-6,8,-40);city.add(boomL);
mesh(city,new THREE.PlaneGeometry(400,400).rotateX(-Math.PI/2),std(0x50473c,{map:noiseTex('#a09684',.16,4000,8,40)}));
for(let i=0;i<9;i++)for(const k of [-1,1]){const n=i*2+(k+1)/2,w=3.6+hash(n)*2.4;building(city,k*(6+hash(n+.2)*1.4),6-i*7,w,4.5,2+Math.floor(hash(n+.4)*4),n,-k*Math.PI/2)}
for(let i=0;i<34;i++)building(city,(i%17-8)*7+hash(i)*3,-64-Math.floor(i/17)*12-hash(i+2)*6,4+hash(i+3)*2,4,3+Math.floor(hash(i+4)*6),i+40,0);
for(const z of [0,-12,-26]){mesh(city,new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-6,6.2,z),V(0,5.2,z-1),V(6,6.6,z)]),24,.025,5),railM,0,0,0,false)}
for(let i=0;i<260;i++){const x=(hash(i)-.5)*9,z=6-hash(i+1)*44,k=.08+hash(i+2)**3*.55;if(Math.abs(x)<1.4&&hash(i+3)<.8)continue;const o=mesh(city,new THREE.DodecahedronGeometry(k,0),concM[i%3],x,k*.4,z);o.rotation.set(hash(i)*3,hash(i+1)*3,0)}
const smokeC=[];for(let i=0;i<110;i++)smokeC.push(sprite(city,0x2e2a30,1,0,false));
const far=[];for(let i=0;i<3;i++)far.push(sprite(city,0xff8a3a,30,0,true,2));
const fall=points(city,700,i=>[0,0,0],0xc8b89a,.07,.7);
const standC=standing(city,.7,2.4,.78);
/* ---------- 3. camp at dusk in the rain ---------- */
const camp=new THREE.Scene();camp.fog=new THREE.FogExp2(0x4a5266,.011);const ksky=skyDome(camp,0x1c2740,0x46506e,0x9a7a66,600);
const km=new THREE.DirectionalLight(0xffc8a0,1.3);km.position.set(-20,14,-25);camp.add(km);shadow(km,40);camp.add(new THREE.HemisphereLight(0x8ea2cc,0x3a2c20,1.25));
mesh(camp,new THREE.PlaneGeometry(400,150).rotateX(-Math.PI/2),std(0x5a4a38,{map:noiseTex('#b4a48c',.18,4500,0,30),roughness:.75}),0,0,-20);
mesh(camp,new THREE.PlaneGeometry(900,500).rotateX(-Math.PI/2),std(0x2a4052,{roughness:.18,metalness:.6}),0,.06,-340);
{const pm=std(0x3c3c48,{roughness:.06,metalness:.85,transparent:true,opacity:.8});for(let i=0;i<60;i++){const p=mesh(camp,new THREE.CircleGeometry(1,24).rotateX(-Math.PI/2),pm,(hash(i)-.5)*30,.015+hash(i+4)*.004,8-hash(i+1)*45,false);p.scale.set(.3+hash(i+2)*1.5,1,.2+hash(i+3)*.8)}}
function tentGeo(){const geo=new THREE.PlaneGeometry(2,3,24,18),p=geo.attributes.position,a=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const u=p.getX(i),v=p.getY(i),s=Math.abs(u);const y=(1-s)*1.75+.03-Math.sin(s*Math.PI)*.14-Math.cos(v*2.1)**2*.06*Math.sin(s*Math.PI)+Math.sin(v*9+u*4)*.018;a.set([u*1.45,y,v],i*3)}geo.setAttribute('position',new THREE.BufferAttribute(a,3));geo.computeVertexNormals();return geo}
const TG=tentGeo(),endG=(()=>{const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1.45,0,0,1.45,0,0,0,1.75,0]),3));b.computeVertexNormals();return b})();
const weave=noiseTex('#d6d2c8',.14,3500,6,1);
const tm=[0xb9b09a,0x6e82a0,0x9a8a6c,0x8d94a0,0x586c8c].map(c=>std(c,{map:weave,side:THREE.DoubleSide,roughness:.6}));
const glowM=[0,1].map(i=>std(0xc9a878,{map:weave,side:THREE.DoubleSide,emissive:new THREE.Color(i?0xff8a30:0xffa04a),emissiveMap:weave,emissiveIntensity:i?.55:.85}));
const doorM=new THREE.MeshBasicMaterial({color:new THREE.Color(1.8,.9,.32)}),doorD=std(0x0e0c0c);
function tent(s,x,z,i,sc){const t_=new THREE.Group();s.add(t_);t_.position.set(x,0,z);t_.rotation.y=(hash(i)-.5)*.7;t_.scale.setScalar(sc);const lit=hash(i+.5)<.2,m=lit?glowM[i%2]:tm[i%5];mesh(t_,TG,m);mesh(t_,endG,tm[(i+2)%5],0,0,-1.5);mesh(t_,endG,m,0,0,1.49);const door=mesh(t_,endG,lit?doorM:doorD,0,.01,1.51,false);door.scale.set(.34,.7,1);
 for(const k of [-1.5,1.5])mesh(t_,new THREE.CylinderGeometry(.03,.03,1.9,8),frameM,0,.92,k);for(const k of [-1,1]){const r=mesh(t_,new THREE.CylinderGeometry(.008,.008,1.5,4),railM,k*.75,.62,1.95,false);r.rotation.set(-.55,0,k*.75)}return t_}
{let n=0;for(let r=0;r<17;r++)for(let c=-7;c<=7;c++){const i=n++,x=c*3.9+(hash(i+1)-.5)*1.4+(r%2)*1.2,z=4-r*4.4+(hash(i+2)-.5)*1.4;if(Math.abs(x)<2.4&&z>-22)continue;tent(camp,x,z,i,.9+hash(i+3)*.3)}}
const campKid=standing(camp,.25,2.2,.8);
const lant=new THREE.PointLight(0xff9a40,6,9,2);camp.add(lant);const lantB=mesh(campKid,sph(.1),new THREE.MeshBasicMaterial({color:new THREE.Color(3.2,1.7,.6)}),.6,.82,.16,false);mesh(campKid,new THREE.TorusGeometry(.1,.015,8,16),railM,.6,.96,.16,false);const lantS=sprite(camp,0xff9a40,.9,.35);
for(let i=0;i<9;i++){const p=standing(camp,(hash(i+300)-.5)*3.2,-6-hash(i+301)*16,.62+hash(i+302)*.35);p.rotation.y=hash(i+303)*TAU}
const NR=2600,rp_=new Float32Array(NR*6),rg=new THREE.BufferGeometry();rg.setAttribute('position',new THREE.BufferAttribute(rp_,3));const rainL=new THREE.LineSegments(rg,new THREE.LineBasicMaterial({color:0xaec4dc,transparent:true,opacity:.34,depthWrite:false}));rainL.frustumCulled=false;camp.add(rainL);
/* ---------- 4. tent opening, shoes, sky ---------- */
const nt=new THREE.Scene();nt.fog=new THREE.FogExp2(0x0d1226,.012);const nsky=skyDome(nt,0x02051a,0x0e1a40,0x2a2f52,700);nsky.cloud.value=.55;starField(nt,4200);
for(let i=0;i<900;i++){}const milky=points(nt,2600,i=>{const u=(hash(i)-.5)*2.2,v=(hash(i+1)-.5)*(hash(i+2))*.3,a=u*1.2;const d=V(Math.sin(a)*.8,.55+u*.35+v,-Math.cos(a)*.7).normalize();return [d.x*550,d.y*550,d.z*550]},0x6f7fc8,5,.28);milky.material.fog=false;
const nm=new THREE.DirectionalLight(0x8fabe8,1.1);nm.position.set(6,12,-6);nt.add(nm);shadow(nm,10);nt.add(new THREE.HemisphereLight(0x46588c,0x241a14,.8));
mesh(nt,new THREE.PlaneGeometry(400,400).rotateX(-Math.PI/2),std(0x4a3e30,{map:noiseTex('#a89878',.2,4500,0,60)}));
soft(nt,2.2,.3,3,bedM,-.9,.15,3.2,.02);soft(nt,2.2,.14,1.6,blanket,-.9,.34,3.5,.08);shoe(nt,.55,0,2.7,-.2);shoe(nt,.92,0,2.82,.12);
const nl=new THREE.PointLight(0xff9a45,7,8,2);nl.position.set(1.8,.7,2.2);nt.add(nl);mesh(nt,sph(.11),new THREE.MeshBasicMaterial({color:new THREE.Color(8,4,1.4)}),1.8,.45,2.2,false);mesh(nt,new THREE.CylinderGeometry(.14,.18,.35,16),railM,1.8,.18,2.2);
for(let i=0;i<60;i++){const x=(i%2?1:-1)*(4+hash(i)*24),z=-2-hash(i+1)*48;tent(nt,x,z,i+11,1)}
/* ---------- captions ---------- */
function txt(s,x,y,size,color){g.font=`900 ${size}px Mont`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=size*.17;g.strokeStyle='#07080d';g.strokeText(s,x,y);g.fillStyle=color;g.fillText(s,x,y)}
const words=meta.flatMap(m=>m.words.map(w=>({...w,end:m.a+m.d})));const groups=[];{let cur=[];words.forEach((w,i)=>{cur.push(w);const n=words[i+1];if(cur.length===3||/[.?!:]$/.test(w.w)||cur.map(c=>c.w).join(' ').length>12||!n||n.end!==w.end){groups.push(cur);cur=[]}})}
function captions(t){let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i][0].t<=t+.03)gi=i;if(gi<0)return;const G=groups[gi];if(t>G[G.length-1].end+.3)return;const Ws=G.map(c=>c.w.toUpperCase());let size=88;g.font=`900 ${size}px Mont`;const gap=24;const tot=()=>Ws.reduce((s,w)=>s+g.measureText(w).width,0)+gap*(Ws.length-1);let tw=tot();if(tw>920){size*=920/tw;g.font=`900 ${size}px Mont`;tw=tot()}
 const k=sm((t-G[0].t)/.09);g.save();g.translate(W/2,1420);g.scale(lerp(.8,1,k),lerp(.8,1,k));let x=-tw/2,on=0;G.forEach((c,i)=>{if(t+.03>=c.t)on=i});G.forEach((c,i)=>{g.font=`900 ${size}px Mont`;const w=g.measureText(Ws[i]).width;if(i===on){g.fillStyle='#ff2d55';g.beginPath();g.roundRect(x-13,-size*.66,w+26,size*1.3,18);g.fill()}txt(Ws[i],x+w/2,0,size,i===on?'#fff':'#ffe45c');x+=w+gap});g.restore()}
/* ---------- render ---------- */
const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
const comp=new EffectComposer(ren,rt),pass=new RenderPass(room,cam),bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.55,.5,.85);comp.addPass(pass);comp.addPass(bloom);comp.addPass(new OutputPass());
const vign=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,480,W/2,H/2,1220);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,4,.75)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const grain=canvas(540,960,x=>{const d=x.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=hash(i*.013)*255;d.data.set([v,v,v,255],i)}x.putImageData(d,0,0)});
const at=(id,w)=>S[id].words.find(x=>x.w.toLowerCase().startsWith(w.toLowerCase())).t;
const look=(p,l,fov)=>{cam.position.copy(p);cam.fov=fov;cam.lookAt(l);cam.updateProjectionMatrix()};
const mix3=(a,b,u)=>a.clone().lerp(b,sm(u)*.5+clamp(u)*.5);
const T={hook2:at('hook','Et'),bang:S.bang.a,sol:at('bang','Le')-.05,tent:S.tent.a,env:at('tent','Environ')-.05,night:S.night2.a,sky:at('night2','Et')-.1,end:meta[meta.length-1].b};
const flashAt=[at('bang','Le'),at('bang','Tu'),at('bang','tomber')];
const cutsAll=[0,T.hook2,T.bang,T.sol,T.tent,T.env,T.night,T.sky];
/* bruitages cales sur les mots : [instant, type de mix.py, volume] */
const END=T.end,COVER=END-.2;const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
ev(.3,'heart',1);ev(T.bang,'wind',.6);flashAt.forEach(a=>ev(a+.2,'boom',.6));ev(T.tent,'rain',1);ev(T.night,'low',.8);
window.info={cuts:cutsAll,end:END,events:E};
/* miniature : visuel le plus fort + sujet en tres gros, au centre */
function cover(){pass.scene=camp;ksky.t.value=3;bloom.strength=.5;campKid.rotation.y=Math.PI;rainL.visible=false;look(V(.2,9,10),V(.2,1,-12),50);comp.render();
 g.globalAlpha=1;g.drawImage(ren.domElement,0,0);g.drawImage(vign,0,0);g.fillStyle='rgba(3,5,14,.4)';g.fillRect(0,0,W,H);txt('UN ENFANT',540,860,150,'#fff');txt('À GAZA',540,1040,190,'#ffd23f');rainL.visible=true}
function frame(t){if(t>=COVER){cover();return}const u=(a,b)=>clamp((t-a)/(b-a));let shakeA=0;
 dust.position.y=(t*.07)%.6;dust.position.x=Math.sin(t*.3)*.15;{const p=curtain.geometry.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);p.setZ(i,Math.sin(x*11)*.08+Math.sin(t*1.7+y*2)*.11*(1.65-y)/3.3)}p.needsUpdate=true;curtain.geometry.computeVertexNormals()}
 lampL.intensity=9+Math.sin(t*11)*.7+Math.sin(t*23)*.4;
 if(t<T.bang){pass.scene=room;kidBed.scale.y=1+Math.sin(t*2.1)*.012;bloom.strength=.5;
  if(t<T.hook2){const q=u(0,T.hook2);look(mix3(V(1.8,4.6,5.2),V(1.2,4.2,3.8),q),V(-.4,.6,-.7),44)}
  else{const q=u(T.hook2,T.bang);look(mix3(V(3.9,2,3),V(2.3,3.1,.6),q),mix3(V(.6,.4,.3),V(-.4,.9,-1.6),q),44)}}
 else if(t<T.tent){pass.scene=city;csky.t.value=t;let f=0;flashAt.forEach((a,i)=>{const d=t-a;if(d>=0){f=Math.max(f,Math.exp(-d*3.2)*Math.min(1,d*25)*(i===1?.7:1));shakeA=Math.max(shakeA,d>.25?.09*Math.exp(-(d-.25)*4):0)}});
  csky.flash.value=f*1.3;csky.fd.value.set(-.16,.16,-1).normalize();boomL.intensity=f*5;far.forEach((o,i)=>{o.position.set(-12+i*4,9+i*3,-95);o.material.opacity=f*(.7-i*.18)});
  smokeC.forEach((o,i)=>{const c=i%2,a=(t*.045+hash(i))%1;o.position.set([-13,17][c]+(hash(i+1)-.5)*5+a*9,5+a*34,-88+(hash(i+2)-.5)*5);o.scale.setScalar(4+a*17);o.material.opacity=.6*(1-a)*Math.min(1,a*8);o.material.color.setRGB(.03+f*.25,.028+f*.09,.035+f*.03)});
  {const p=fall.geometry.attributes.position;const k=clamp((t-flashAt[0]-.2)*2);for(let i=0;i<p.count;i++){const y=9-((hash(i+2)*9+t*(1.4+hash(i+3)))%9);p.setXYZ(i,(hash(i)-.5)*10+Math.sin(t+i)*.1,y,6-hash(i+1)*16)}p.needsUpdate=true;fall.material.opacity=.15+.6*k}
  standC.visible=true;standC.rotation.y=Math.PI;bloom.strength=.55+f*.4;
  if(t<T.sol){const q=u(T.bang,T.sol);look(mix3(V(-.9,1.5,7.4),V(-.6,1.5,6.2),q),mix3(V(.2,3.2,-10),V(0,8.5,-12),q),52)}
  else{const q=u(T.sol,T.tent);look(mix3(V(1.9,2.5,6.4),V(2.3,3.6,8),q),mix3(V(-.6,3.4,-9),V(-1,6,-18),q),50)}}
 else if(t<T.night){pass.scene=camp;ksky.t.value=t;bloom.strength=.5;const l=t-T.tent;
  for(let i=0;i<NR;i++){const x=(hash(i)-.5)*30,z=12-hash(i+1)*30,y=15-((hash(i+2)*15+t*19)%15);rp_.set([x,y,z,x+.06,y+.55,z],i*6)}rg.attributes.position.needsUpdate=true;
  campKid.rotation.y=Math.PI;campKid.updateMatrixWorld();const lp=lantB.getWorldPosition(V(0,0,0));lant.position.copy(lp).add(V(0,.1,.2));lantS.position.copy(lp);lant.intensity=6+Math.sin(t*13)*.7;
  if(t<T.env){const q=u(T.tent,T.env);look(mix3(V(-2.2,1.5,7.2),V(-1.3,1.7,6.2),q),V(.5,1.35,-1),46)}
  else{const q=u(T.env,T.night);look(mix3(V(.2,2.6,7),V(0,17,13),q),mix3(V(.2,1.6,-4),V(0,0,-26),q),lerp(46,54,q))}}
 else{pass.scene=nt;nsky.t.value=t;bloom.strength=.6;nl.intensity=7+Math.sin(t*12)*.6;
  if(t<T.sky){const q=u(T.night,T.sky);look(mix3(V(2.6,1.7,5),V(1.9,1.05,4.2),q),V(.55,.25,2.4),40)}
  else{const q=u(T.sky,T.end-.3);look(mix3(V(.2,1.1,6),V(.2,1.3,6.6),q),mix3(V(0,.9,0),V(0,7.2,-6),Math.min(1,q*1.35)),58)}}
 cam.position.x+=Math.sin(t*67)*shakeA;cam.position.y+=Math.sin(t*79+1)*shakeA;cam.position.x+=Math.sin(t*1.3)*.015;cam.position.y+=Math.sin(t*1.7)*.012;
 comp.render();g.globalAlpha=1;g.drawImage(ren.domElement,0,0);g.drawImage(vign,0,0);
 g.globalAlpha=.04;g.globalCompositeOperation='overlay';g.drawImage(grain,-Math.floor(hash(Math.floor(t*30))*40),-Math.floor(hash(Math.floor(t*30)+1)*40),1120,1990);g.globalCompositeOperation='source-over';
 let dark=Math.max(0,1-t*3.5,sm((t-(T.end-.6))/.6));for(const c of [T.bang,T.tent,T.night])dark=Math.max(dark,Math.exp(-Math.pow((t-c)*11,2)));if(dark>.01){g.globalAlpha=Math.min(1,dark);g.fillStyle='#000';g.fillRect(0,0,W,H)}g.globalAlpha=1;captions(t)}
window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.93)};
window.ready=true;
