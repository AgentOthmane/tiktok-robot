import {makeDoc} from './doc.js';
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
/* ---------- shared city buildings ---------- */
const concT=[noiseTex('#c4b8a6',.13,3500,4),noiseTex('#a89c8c',.15,3500,7),noiseTex('#b7ab9e',.12,3000,3)];
const concM=concT.map((t,i)=>std([0x9c8f7c,0x827868,0x948a80][i],{map:t,roughness:.95}));const darkW=std(0x0c0e14,{roughness:.3,metalness:.3}),litW=new THREE.MeshBasicMaterial({color:new THREE.Color(2.6,1.55,.6)}),frameM=std(0x4a3d30),tankM=std(0x1c1f26,{roughness:.5,metalness:.4}),railM=std(0x2a2a2e);
function building(s,x,z,w,d,fl,i,face){const b=new THREE.Group();s.add(b);b.position.set(x,0,z);b.rotation.y=face;const h=fl*1.5+.5,m=concM[i%3];mesh(b,box(w,h,d),m,0,h/2,0);
 for(let f=0;f<fl;f++){mesh(b,box(w+.14,.12,d+.14),m,0,f*1.5+1.55,0);for(let c=0;c<Math.floor(w/1.25);c++){const xx=-w/2+.75+c*1.25,y=f*1.5+.82,q=hash(i*97+f*13+c);mesh(b,box(.72,.86,.08),frameM,xx,y,d/2+.02,false);mesh(b,box(.58,.72,.04),q<.07?litW:darkW,xx,y,d/2+.07,false);mesh(b,box(.035,.72,.03),frameM,xx,y,d/2+.1,false);
   if(q>.82){mesh(b,box(1,.1,.6),m,xx,y-.52,d/2+.3);mesh(b,box(1,.06,.06),railM,xx,y-.02,d/2+.58);for(let r=0;r<5;r++)mesh(b,box(.04,.5,.04),railM,xx-.46+r*.23,y-.27,d/2+.58,false)}}}
 for(let k=0;k<1+i%3;k++){const tx=(hash(i+k)-.5)*(w-1),tz=(hash(i+k+5)-.5)*(d-1);mesh(b,new THREE.CylinderGeometry(.34,.34,.7,14),tankM,tx,h+.6,tz);for(const q of [-.22,.22])mesh(b,box(.06,.35,.06),railM,tx+q,h+.15,tz,false)}
 for(let k=0;k<4;k++)mesh(b,box(.05,.6+hash(i+k)*.6,.05),railM,(hash(i+k*3)-.5)*w,h+.3,(hash(i+k*3+1)-.5)*d,false);return b}
const day=await new Promise(ok=>new THREE.TextureLoader().load('day.jpg',x=>{x.colorSpace=THREE.SRGBColorSpace;ok(x)}));
import {feature} from './node_modules/topojson-client/src/index.js';
const atlas=await (await fetch('./node_modules/world-atlas/countries-50m.json')).json();
const feats=feature(atlas,atlas.objects.countries).features;
const polys=n=>feats.filter(f=>f.properties.name===n).flatMap(f=>(f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).map(p=>p[0]));
const bas=(c,k=1)=>{const m=new THREE.MeshBasicMaterial({color:c});m.color.multiplyScalar(k);return m};
function hemi(s,a,b,i){s.add(new THREE.HemisphereLight(a,b,i))}
function dlight(s,c,i,x,y,z,sh=30){const l=new THREE.DirectionalLight(c,i);l.position.set(x,y,z);s.add(l);shadow(l,sh);return l}
function world(fog,den){const s=new THREE.Scene();s.background=new THREE.Color(fog);s.fog=new THREE.FogExp2(fog,den);return s}
function floorPlane(s,m,size=400){return mesh(s,new THREE.PlaneGeometry(size,size).rotateX(-Math.PI/2),m)}
/* adult / child figurine with a chosen colour, smooth and faceless */
const cloth={};const CL=c=>cloth[c]||=std(c,{roughness:.8});
function fig(s,x,z,c=0x46516a,sc=1,y=0){const k=new THREE.Group();s.add(k);k.position.set(x,y,z);k.scale.setScalar(sc);const legs=[],arms=[];
 for(const d of [-.17,.17]){const l=new THREE.Group();l.position.set(d,1.05,0);k.add(l);limb(l,V(0,0,0),V(0,-.9,0),.13,CL(0x22242c));mesh(l,box(.2,.14,.36),CL(0x121214),0,-.97,.06);legs.push(l)}
 mesh(k,cap(.3,.55),CL(c),0,1.48,0).scale.z=.72;for(const d of [-1,1]){const a=new THREE.Group();a.position.set(d*.36,1.76,0);k.add(a);limb(a,V(0,0,0),V(d*.12,-.72,.04),.095,CL(c));mesh(a,sph(.09),skin,d*.13,-.86,.05);arms.push(a)}
 mesh(k,sph(.27),skin,0,2.18,0);mesh(k,new THREE.SphereGeometry(.295,20,12,0,TAU,0,Math.PI*.6),hair,0,2.21,-.015).rotation.x=-.45;k.legs=legs;k.arms=arms;
 k.sit=()=>{for(const l of legs)l.rotation.x=-1.45;return k};return k}
/* ---------- A. night map of Korea in relief ---------- */
const P=(lo,la)=>V((lo-127)*2.2,0,-(la-38)*2.75);
const map=world(0x030611,.004);hemi(map,0x7a9ad8,0x222838,2.4);dlight(map,0xb8ccff,2.6,-20,30,14,45);
floorPlane(map,std(0x0c2448,{roughness:.35,metalness:.55,map:noiseTex('#6a86b0',.12,3500,0,8)}),600).position.y=-.2;
function extrude(name,color,h){const g_=new THREE.Group();map.add(g_);for(const r of polys(name)){if(!r.some(p=>p[0]>105&&p[0]<150&&p[1]>20&&p[1]<55))continue;const sh=new THREE.Shape(r.map(([lo,la])=>{const v=P(lo,la);return new THREE.Vector2(v.x,-v.z)}));const geo=new THREE.ExtrudeGeometry(sh,{depth:h,bevelEnabled:true,bevelSize:.06,bevelThickness:.06,bevelSegments:1});geo.rotateX(-Math.PI/2);mesh(g_,geo,std(color,{roughness:.9}))}return g_}
extrude('China',0x33486a,.35);extrude('North Korea',0x55606e,.7);extrude('South Korea',0x4c6448,.55);extrude('Japan',0x1f2b35,.35);extrude('Russia',0x17222f,.3);
const inPoly=(n)=>{const R=polys(n);return (lo,la)=>R.some(r=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const [a,b]=r[i],[d,e]=r[j];if((b>la)!==(e>la)&&lo<(d-a)*(la-b)/(e-b)+a)c=!c}return c})};
function towns(name,list,h){const inside=inPoly(name),pts=[];let n=0;for(const [lo,la,s,cnt] of list){for(let i=0;i<cnt;i++){n++;const r=Math.pow(hash(n*1.37),1.6)*s,a=hash(n*2.11)*TAU,x=lo+Math.cos(a)*r,y=la+Math.sin(a)*r*.8;if(inside(x,y)){const v=P(x,y);pts.push([v.x,h+.12,v.z])}}}
 points(map,pts.length,i=>pts[i],0xffb758,.3,1)}
towns('South Korea',[[126.98,37.55,.9,900],[129.05,35.15,.6,320],[128.6,35.87,.5,200],[126.9,35.15,.5,150],[127.4,36.35,.5,180],[127.6,36.4,2.2,900],[129.3,35.55,.3,90],[126.5,33.4,.3,40]],.55);
towns('China',[[123.4,41.8,1.4,500],[121.6,38.95,.9,300],[125.3,43.85,1,260],[126.6,45.7,1,240],[117.2,39.1,1.6,600],[116.4,39.9,1.4,700],[120.4,36.1,1.2,350],[124.4,40.15,.3,70],[122,40.6,3,900],[119,36,3.5,900]],.35);
towns('North Korea',[[125.75,39.03,.22,45],[127.5,39.9,.12,5],[129.8,41.8,.12,4]],.7);
function ribbon(pts,color){const c=new THREE.CatmullRomCurve3(pts.map(([lo,la])=>{const v=P(lo,la);v.y=.95;return v}));return mesh(map,new THREE.TubeGeometry(c,120,.07,8),bas(color,3),0,0,0,false)}
const dmzL=ribbon([[126.1,37.75],[126.7,37.9],[127.1,38.28],[127.8,38.32],[128.35,38.6]],0xff3040);
const riverL=ribbon([[124.35,40.05],[125.3,40.6],[126.3,41.15],[126.9,41.75],[128.1,41.45],[128.3,42],[129.2,42.3],[129.9,42.95],[130.6,42.4]],0x35b8ff);
/* ---------- B. the flat at night ---------- */
const room=world(0x070a14,.02);
{const wall=std(0x7d8474,{map:noiseTex('#c4c8ba',.04,2500,3,2),roughness:.95});floorPlane(room,std(0x6b5646,{map:noiseTex('#a99482',.13,3500,2,4)}),30);
 for(const [w,h,x,y] of [[8,9,-3.1,4.5],[6,9,6.6,4.5],[2.7,2.6,2.25,1.3],[2.7,3.6,2.25,7.2]])mesh(room,box(w,h,.4),wall,x,y,-4);
 const wd=std(0x3b2b20);for(const [w,h,x,y] of [[2.9,.16,2.25,2.62],[2.9,.16,2.25,5.4],[.14,2.8,.9,4],[.14,2.8,3.6,4],[.1,2.8,2.25,4],[2.7,.1,2.25,4.2]])mesh(room,box(w,h,.2),wd,x,y,-3.9);mesh(room,box(.4,9,12),wall,-5.4,4.5,0);mesh(room,box(.4,9,12),wall,6.4,4.5,0)}
const rsky=skyDome(room,0x060c22,0x14264a,0x2a3a5c,80);
const moon=new THREE.SpotLight(0x8fb4ff,420,40,.42,.35,2);moon.position.set(6,9.5,-11);moon.target.position.set(-.4,.2,.6);room.add(moon,moon.target);shadow(moon,8);
hemi(room,0x6a80b8,0x3a2a20,1.5);dlight(room,0x9ab0e0,.7,3,6,6,10);
const lampL=new THREE.PointLight(0xffa050,14,14,2);lampL.position.set(-3.2,3.1,-1.6);room.add(lampL);mesh(room,sph(.17),bas(0xffb060,4),-3.2,3.1,-1.6,false);mesh(room,new THREE.ConeGeometry(.55,.45,24,1,true),std(0x33402c,{side:THREE.DoubleSide}),-3.2,3.3,-1.6);mesh(room,box(.04,5,.04),CL(0x111111),-3.2,5.9,-1.6);
const wood=std(0x4a3424,{map:noiseTex('#c0a890',.14,2500,4)});
mesh(room,box(3.4,.16,1.7),wood,-1.3,1.35,-2.6);for(const x of [-2.8,.2])for(const z of [-3.3,-1.9])mesh(room,box(.14,1.3,.14),wood,x,.66,z);
/* radio: wooden case, dial glowing, one needle stuck */
const radio=new THREE.Group();room.add(radio);radio.position.set(-2.1,1.43,-2.4);mesh(radio,box(1.25,.72,.45),std(0x6b4326,{roughness:.5}),0,.36,0);mesh(radio,box(.55,.5,.03),std(0x2a2420),-.28,.36,.23);for(let i=0;i<7;i++)mesh(radio,box(.5,.018,.02),std(0xb8a888,{metalness:.7}),-.28,.17+i*.065,.25);mesh(radio,box(.45,.24,.03),bas(0xffcf7a,1.6),.32,.46,.23,false);mesh(radio,box(.015,.2,.02),bas(0xd02020,2),.36,.46,.26,false);for(const x of [.2,.45])mesh(radio,new THREE.CylinderGeometry(.07,.07,.08,16),std(0xd8d0c0),x,.19,.25).rotation.x=Math.PI/2;mesh(radio,new THREE.CylinderGeometry(.012,.012,1,8),std(0xaaaaaa,{metalness:.9}),.45,1.15,-.1).rotation.z=-.4;
/* television showing a changing picture */
const tvC=canvas(256,192,()=>{}),tvT=new THREE.CanvasTexture(tvC);tvT.colorSpace=THREE.SRGBColorSpace;
function tvDraw(t,mode){const x=tvC.getContext('2d');if(mode==='state'){x.fillStyle='#8a1f1f';x.fillRect(0,0,256,192);x.save();x.translate(128,96);x.rotate(t*.2);x.fillStyle='rgba(255,200,90,.35)';for(let i=0;i<14;i++){x.rotate(TAU/14);x.beginPath();x.moveTo(0,0);x.lineTo(200,-18);x.lineTo(200,18);x.fill()}x.restore();x.fillStyle='#ffd76a';x.beginPath();x.arc(128,96,30,0,TAU);x.fill()}
 else{const gr=x.createLinearGradient(0,0,0,192);gr.addColorStop(0,'#ff9a6a');gr.addColorStop(1,'#5a3a8a');x.fillStyle=gr;x.fillRect(0,0,256,192);x.fillStyle='#ffe2b0';x.beginPath();x.arc(190+Math.sin(t)*6,70,26,0,TAU);x.fill();x.fillStyle='#1c1030';for(let i=0;i<9;i++)x.fillRect(i*30,192-30-hash(i)*50,24,90);for(const [a,s] of [[80,1],[122,.93]]){x.beginPath();x.arc(a+Math.sin(t*1.3)*4,120,16*s,0,TAU);x.fill();x.fillRect(a-14*s+Math.sin(t*1.3)*4,136,28*s,60)}}
 for(let i=0;i<60;i++){x.fillStyle=`rgba(255,255,255,${hash(i+t*9)*.08})`;x.fillRect(0,hash(i*3+Math.floor(t*30))*192,256,1)}tvT.needsUpdate=true}
const tv=new THREE.Group();room.add(tv);tv.position.set(-.55,1.43,-2.7);mesh(tv,box(1.5,1.15,.8),std(0x2b2b30,{roughness:.5}),0,.58,0);mesh(tv,new THREE.PlaneGeometry(1.14,.86),new THREE.MeshBasicMaterial({map:tvT}),-.08,.6,.41,false);for(const y of [.85,.6])mesh(tv,new THREE.CylinderGeometry(.06,.06,.08,16),std(0x999999,{metalness:.8}),.63,y,.42).rotation.x=Math.PI/2;
const tvL=new THREE.PointLight(0x9ab0ff,3,8,2);tvL.position.set(-.6,2,-1.6);room.add(tvL);
/* telephone, crossed out by the police seal */
const phone=new THREE.Group();room.add(phone);phone.position.set(.05,1.45,-1.95);phone.rotation.y=-.3;mesh(phone,box(.36,.07,.7),std(0x15181f,{roughness:.25,metalness:.5}),0,.02,0);const scr=mesh(phone,box(.3,.012,.6),bas(0x4a78c8,1.3),0,.062,0,false);
/* the usb stick, big and glowing */
const usb=new THREE.Group();room.add(usb);usb.scale.setScalar(.72);mesh(usb,box(.34,.13,.7),std(0xb8243a,{roughness:.3,metalness:.4}),0,0,0);mesh(usb,box(.24,.09,.3),std(0xd8dce4,{metalness:.95,roughness:.2}),0,0,.5);for(const x of [-.05,.05])mesh(usb,box(.05,.01,.07),CL(0x222222),x,.05,.55,false);const usbS=sprite(room,0xff5060,1.6,.4);
const you=fig(room,.9,.5,0x8e3b32,1);const insp=fig(room,4.3,-2.2,0x1c2230,1.25);mesh(insp,new THREE.CylinderGeometry(.34,.36,.2,20),CL(0x10141e),0,2.44,0);mesh(insp,new THREE.CylinderGeometry(.42,.42,.04,20),CL(0x10141e),0,2.36,.08);
const torch=new THREE.SpotLight(0xfff2d0,0,22,.3,.5,2);torch.position.set(4,2.6,-1.6);room.add(torch,torch.target);const torchS=sprite(room,0xfff2d0,.8,0);
const dust=points(room,420,i=>[(hash(i)-.5)*7,hash(i+1)*5,(hash(i+2)-.5)*7],0x9fbfff,.03,.5);
/* ---------- C. monumental avenue ---------- */
const plaza=world(0x3a2030,.008);const psky=skyDome(plaza,0x141838,0x6a3450,0xffa868,600);
hemi(plaza,0x8a8ac0,0x4a3428,1.5);dlight(plaza,0xffb880,2.4,-30,18,-20,60);
floorPlane(plaza,std(0x6a625c,{map:noiseTex('#b8b0a8',.12,3000,0,30),roughness:.6}),500);
for(let i=0;i<10;i++)for(const k of [-1,1]){const z=4-i*11,h=9+hash(i*2+k)*9,x=k*(15+hash(i+k)*2);mesh(plaza,box(7,h,8),concM[i%3],x,h/2,z);for(let f=1;f<h-1;f+=1.3)for(let c=0;c<6;c++)if(hash(i*71+f*13+c+k)>.45)mesh(plaza,box(.05,.7,.7),hash(i+f+c)>.93?litW:darkW,x-k*3.53,f,z-3+c*1.2,false);mesh(plaza,box(.12,h*.6,1.9),std(0xb01c24,{emissive:0x300406}),x-k*3.62,h*.55,z+3)}
mesh(plaza,box(5,1.6,5),concM[0],0,.8,-70);mesh(plaza,new THREE.CylinderGeometry(.9,2,30,4),std(0xc8c0b4),0,16.6,-70).rotation.y=Math.PI/4;const flame=mesh(plaza,sph(1.3),bas(0xff5a20,3),0,33,-70,false);flame.scale.y=1.7;const flameS=sprite(plaza,0xff6a30,11,.6);flameS.position.set(0,33,-70);
/* a giant anonymous bronze statue */
const bronze=std(0x9a7a42,{metalness:.85,roughness:.32});const statue=fig(plaza,-6,-26,0x9a7a42,5,3);statue.traverse(o=>{if(o.isMesh)o.material=bronze});statue.arms[1].rotation.z=2.2;mesh(plaza,box(6,3,5),concM[1],-6,1.5,-26);
const crowd=[];for(let r=0;r<9;r++)for(let c=-6;c<=6;c++){const i=crowd.length,p=fig(plaza,c*1.15,-2-r*1.6,[0x2c3348,0x3a3f50,0x2a2f3c][i%3],.72);p.rotation.y=Math.PI;crowd.push(p)}
const flags=[];for(let i=0;i<10;i++){const k=i%2?1:-1,z=-4-Math.floor(i/2)*9;mesh(plaza,new THREE.CylinderGeometry(.06,.06,7,8),std(0xbbbbbb,{metalness:.8}),k*9,3.5,z);const f=mesh(plaza,new THREE.PlaneGeometry(2.4,1.3,20,4),std(0xc0202a,{side:THREE.DoubleSide}),k*9+1.25,6.2,z);flags.push(f)}
/* ---------- D. weekly meeting hall ---------- */
const hall=world(0x0c0a0a,.025);hemi(hall,0x8a7a68,0x201410,1.1);
floorPlane(hall,std(0x5a4030,{map:noiseTex('#b09880',.14,3000,2,8)}),80);mesh(hall,box(26,12,.4),std(0x8a8270,{map:noiseTex('#c8c0b0',.05,2000,2,2)}),0,6,-9);for(const x of [-6.5,6.5])mesh(hall,box(2.6,6,.1),std(0xa01c22),x,6,-8.7);mesh(hall,box(5,2.2,.12),std(0x23342c),0,5,-8.7);
const spot=new THREE.SpotLight(0xffe8c0,320,30,.34,.5,2);spot.position.set(0,10,0);spot.target.position.set(0,0,-4.5);hall.add(spot,spot.target);shadow(spot,10);dlight(hall,0x8a90b0,.8,6,8,8,14);
const seated=[];for(let r=0;r<4;r++)for(let c=-4;c<=4;c++){if(c===0)continue;const i=seated.length,x=c*1.25,z=-2+r*1.9;mesh(hall,box(1,.14,.6),CL(0x4a3020),x,.55,z);const p=fig(hall,x,z,[0x39425a,0x4a4038,0x34483c][i%3],.7,-.08).sit();p.rotation.y=Math.PI+(hash(i)-.5)*.3;seated.push(p)}
const speaker=fig(hall,0,-4.6,0x8e3b32,.95);const chief=fig(hall,3.2,-6.6,0x1c2230,1.05);mesh(hall,box(2.4,1,.9),CL(0x4a2c1c),3.2,.5,-5.7);
const hallCone=mesh(hall,new THREE.ConeGeometry(3.4,10,40,1,true),new THREE.MeshBasicMaterial({color:0xffd9a0,transparent:true,opacity:.05,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),0,5,-4.5,false);
/* ---------- E. the three classes, three generations ---------- */
const rank=world(0x080914,.012);hemi(rank,0x7080b0,0x201818,1.2);dlight(rank,0xfff0d8,1.6,10,20,14,22);
floorPlane(rank,std(0x141826,{roughness:.25,metalness:.6}),300);
const tiers=[[7.6,0x7a1c24,1.4,11],[5,0x8a6a2c,3.6,8],[2.6,0xd9b04a,5.8,5]];
for(const [r,c,h,n] of tiers){mesh(rank,new THREE.CylinderGeometry(r,r,2.2,64),std(c,{roughness:.35,metalness:.55,emissive:c,emissiveIntensity:.12}),0,h-1.1,0);mesh(rank,new THREE.TorusGeometry(r,.06,8,96),bas(c,3.2),0,h,0,false).rotation.x=Math.PI/2;
 for(let i=0;i<n*(r>6?2:1);i++){const a=i/(n*(r>6?2:1))*TAU,p=fig(rank,Math.cos(a)*(r-1.1),Math.sin(a)*(r-1.1),[0x2c3348,0x46414e,0x3a4a48][i%3],.6,h);p.rotation.y=Math.atan2(Math.cos(a),Math.sin(a))}}
points(rank,900,i=>[(hash(i)-.5)*60,hash(i+1)*25,(hash(i+2)-.5)*60],0x8fa0ff,.09,.7);
const gen=world(0x0a0508,.03);hemi(gen,0x8a6a80,0x180808,1);dlight(gen,0xffd8c0,1.4,5,10,8,12);floorPlane(gen,std(0x1c1418,{roughness:.3,metalness:.5}),100);
const trio=[fig(gen,-2.3,-.6,0x6a6560,1),fig(gen,0,0,0x8e3b32,1.05),fig(gen,2.2,.5,0x3f6f8f,.68)];const rings=trio.map(p=>{const r=mesh(gen,new THREE.TorusGeometry(.95,.06,10,64),bas(0xff2030,3),p.position.x,.08,p.position.z,false);r.rotation.x=Math.PI/2;return r});
const chain=[];for(let i=0;i<22;i++){const t_=mesh(gen,new THREE.TorusGeometry(.14,.035,8,20),std(0x8a2a30,{metalness:.9,roughness:.3,emissive:0x400008}),-2.3+i*.215,1.15+Math.sin(i/21*Math.PI)*-.2,-.1+i*.03,false);if(i%2)t_.rotation.x=Math.PI/2;chain.push(t_)}
/* ---------- F. famine: dead fields ---------- */
const field=world(0x8a7a68,.022);const fsky=skyDome(field,0x3a4050,0x8a8078,0xc0a488,600);hemi(field,0xc8c0b0,0x40302a,1.4);dlight(field,0xffd8a8,1.8,-20,10,-10,35);
floorPlane(field,std(0x8a6a4a,{map:noiseTex('#c0a080',.18,4000,60,18),roughness:1}),500);
for(let r=-14;r<=14;r++)mesh(field,box(.55,.18,70),std(0x6a5038),r*1.5,.04,-30);
for(let i=0;i<1100;i++){const x=(Math.floor(hash(i)*29)-14)*1.5+(hash(i+1)-.5)*.3,z=4-hash(i+2)*60,o=mesh(field,new THREE.CylinderGeometry(.008,.015,.2+hash(i+3)*.45,4),CL(0x9a8450),x,.3,z,false);o.rotation.set((hash(i+4)-.5)*1.4,0,(hash(i+5)-.5)*1.4)}
for(let i=0;i<9;i++){const x=(hash(i+40)-.5)*34,z=-8-hash(i+41)*40;const tr=(a,d,len,r)=>{const b=a.clone().addScaledVector(d,len);limb(field,a,b,r,CL(0x3a2c22));if(r>.05)for(let k=0;k<2;k++)tr(b,d.clone().add(V((hash(i*31+len*97+k)-.5)*1.7,.2,(hash(i*17+r*91+k)-.5)*1.7)).normalize(),len*.68,r*.6)};tr(V(x,0,z),V(0,1,0),1.8,.16)}
for(let i=0;i<3;i++){const b=mesh(field,new THREE.SphereGeometry(.34,24,12,0,TAU,Math.PI/2,Math.PI/2),std(0xd8d0c4,{side:THREE.DoubleSide,roughness:.3}),-.9+i*.95,.38,2.2+(i%2)*.4)}
const lone=fig(field,.6,-1.5,0x5a5048,.95);lone.rotation.y=Math.PI;
/* ---------- G. the militarised border ---------- */
const dmz=world(0x0b1022,.02);const dsky=skyDome(dmz,0x03071a,0x0e1a38,0x25304a,600);starField(dmz,1500);hemi(dmz,0x6a7cb8,0x202418,1.5);dlight(dmz,0x9fb8f0,1.8,14,24,12,40);
floorPlane(dmz,std(0x26301f,{map:noiseTex('#a0a888',.2,4500,0,40)}),400);
for(const z of [0,-13]){for(let i=-22;i<=22;i++){mesh(dmz,box(.14,3,.14),std(0x777c86,{metalness:.7}),i*1.3,1.5,z);for(let k=0;k<2;k++)mesh(dmz,box(1.9,.025,.025),std(0x8a9098,{metalness:.8}),i*1.3+.65,1.4,z,false).rotation.z=k?.86:-.86}for(const y of [.35,1.2,2.1,2.9])mesh(dmz,box(60,.04,.04),std(0xa0a6b0,{metalness:.8}),0,y,z,false);
 for(let i=0;i<330;i++)mesh(dmz,new THREE.TorusGeometry(.26,.012,4,12),std(0x9aa0aa,{metalness:.8}),-28+i*.17,3.25,z,false).rotation.y=1.25}
const beams=[];for(let i=0;i<4;i++){const x=-18+i*12,z=-7;for(const [a,b] of [[-.9,-.9],[.9,-.9],[-.9,.9],[.9,.9]])limb(dmz,V(x+a,0,z+b),V(x+a*.6,6,z+b*.6),.09,CL(0x3a3f48));mesh(dmz,box(2,1.3,2),CL(0x2a303c),x,6.6,z);mesh(dmz,box(2.6,.2,2.6),CL(0x1c2028),x,7.4,z);mesh(dmz,box(1.6,.4,.05),bas(0xffd890,2),x,6.8,z+1.01,false);
 const c=mesh(dmz,new THREE.ConeGeometry(2.2,22,32,1,true).translate(0,-11,0),new THREE.MeshBasicMaterial({color:0xcfe0ff,transparent:true,opacity:.07,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),x,7,z+1,false);beams.push(c);sprite(dmz,0xfff0d0,1.4,.9).position.set(x,7,z+1.2)}
/* ---------- H. the river to China ---------- */
const river=world(0x0c1428,.012);const vsky=skyDome(river,0x040a1e,0x14264a,0x4a3c50,600);starField(river,2200);hemi(river,0x6a80c0,0x202820,1.4);dlight(river,0xa8c0f8,1.7,-12,18,10,30);
const bank=std(0x2a3224,{map:noiseTex('#a0a888',.2,4000,0,12)});mesh(river,box(160,.8,30),bank,0,-.2,15);mesh(river,box(160,.8,60),bank,0,-.2,-50);
const waterG=new THREE.PlaneGeometry(160,22,200,50).rotateX(-Math.PI/2),water=mesh(river,waterG,std(0x14304e,{roughness:.1,metalness:.85}),0,.02,-10,false);
for(let i=0;i<900;i++){const x=(hash(i)-.5)*34,z=.5+hash(i+1)*4.5;if(Math.abs(x)<1.2)continue;const o=mesh(river,new THREE.CylinderGeometry(.01,.022,.6+hash(i+2)*1.1,4),CL(0x5a6a38),x,.6,z,false);o.rotation.z=(hash(i+3)-.5)*.5}
for(let i=0;i<50;i++){const x=(hash(i+9)-.5)*90,z=-26-hash(i+10)*25,h=1.5+hash(i+11)*5;mesh(river,box(2.4,h,2.4),concM[i%3],x,h/2,z);for(let f=.6;f<h-.3;f+=.8)for(const k of [-.6,0,.6])if(hash(i*9+f*7+k)>.35)mesh(river,box(.3,.34,.03),litW,x+k,f,z+1.22,false)}
const flee=fig(river,0,2.6,0x4a3a34,.95);flee.rotation.y=Math.PI;const kidF=fig(river,.75,2.8,0x8e3b32,.6);kidF.rotation.y=Math.PI;
/* ---------- I. the United Nations, a turning globe ---------- */
const un=world(0x050a18,.01);hemi(un,0x7a90d0,0x181420,1.2);dlight(un,0xffffff,2,-10,8,10,12);floorPlane(un,std(0x101828,{roughness:.2,metalness:.7}),200);
const globe=mesh(un,new THREE.SphereGeometry(3,96,64),std(0xffffff,{map:day,roughness:.6,emissive:0xffffff,emissiveMap:day,emissiveIntensity:.12}),0,5,0);mesh(un,new THREE.SphereGeometry(3.18,64,48),new THREE.MeshBasicMaterial({color:0x3f8fff,transparent:true,opacity:.14,blending:THREE.AdditiveBlending,side:THREE.BackSide,depthWrite:false}),0,5,0,false);
const orbit=mesh(un,new THREE.TorusGeometry(4.2,.035,8,160),bas(0x6fb0ff,3),0,5,0,false);orbit.rotation.x=1.3;
for(let r=0;r<4;r++)for(let i=0;i<14+r*4;i++){const a=Math.PI*(.05+.9*i/(13+r*4)),R=5.5+r*1.6;mesh(un,box(.9,.5,.5),CL(0x2a3a5a),Math.cos(a)*R,.25,-Math.sin(a)*R);const p=fig(un,Math.cos(a)*(R+.5),-Math.sin(a)*(R+.5),[0x2c3348,0x46414e][i%2],.5,-.1).sit();p.rotation.y=Math.atan2(-Math.cos(a),Math.sin(a))}
points(un,800,i=>[(hash(i)-.5)*50,hash(i+1)*20,(hash(i+2)-.5)*40-5],0x8fb0ff,.08,.8);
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
const at=(id,w,n=0)=>{const l=S[id].words.filter(x=>x.w.toLowerCase().replace(/[.,?!:]/g,'').startsWith(w.toLowerCase()));return (l[n]||S[id].words[0]).t};
const look=(p,l,fov)=>{cam.position.copy(p);cam.fov=fov;cam.lookAt(l);cam.updateProjectionMatrix()};
const mix3=(a,b,u)=>a.clone().lerp(b,sm(u)*.5+clamp(u)*.5);
const move=(q,p0,p1,l0,l1,fov=46)=>look(mix3(p0,p1,q),mix3(l0,l1,q),fov);
/* overlay text belonging to the video */
function label(s,p,size,color,from,t){if(t<from)return;const q=p.clone().project(cam);if(q.z>1)return;const k=sm((t-from)/.18);g.font=`900 ${size}px Mont`;const half=g.measureText(s).width/2+30;g.save();g.translate(clamp((q.x+1)*W/2,half,W-half),clamp((1-q.y)*H/2,260,1280));g.scale(lerp(1.8,1,k),lerp(1.8,1,k));g.globalAlpha=k;txt(s,0,0,size,color);g.restore()}
function title(s,y,size,color,from,t){if(t<from)return;const k=sm((t-from)/.18);g.save();g.translate(540,y);g.scale(lerp(2,1,k),lerp(2,1,k));g.globalAlpha=k;txt(s,0,0,size,color);g.restore()}
/* ===== shot list: [scene id, extra cut words] ===== */
const CUT={hook:['partager','Et'],night:['La','ton','coincé'],propaganda:['Les','statues'],net:['comme'],radio:['Ta#1','Et'],phone:['téléphone'],usb:['ami','Dedans','Rien','tu'],share:['ONU','des'],meeting:['Tu','Et'],songbun:['Loyal','Selon','certains#1'],capital:['privilège'],three:['trois'],famine:['une'],border:["C'est",'Au'],families:['sans','Des'],river:['à','S\'ils'],un:['aucune'],end:["lumière", "sachant"]};
const shots=[];for(const m of meta){const st=[m.a];for(const k of CUT[m.id]||[]){const [w,n]=k.split('#');const tw=at(m.id,w,+(n||0));if(tw-st[st.length-1]>(tw<5?1.5:2.8)&&m.b-tw>1.2)st.push(tw-.06)}st.forEach((a,i)=>shots.push({id:m.id,k:i,n:st.length,a,b:st[i+1]??m.b,m}))}
const END=meta[meta.length-1].b,COVER=END-.2;
const E=[];const ev=(t,type,v=1)=>E.push([+t.toFixed(3),type,v]);
ev(.05,'slam',.8);ev(at('hook','vie'),'heart',1);ev(at('hook','Et'),'low',.8);ev(at('night','noir'),'low',.8);ev(at('propaganda','statues'),'slam',.5);ev(at('net',"n'existe"),'tv',.8);ev(at('radio','bloquée'),'tv',1);ev(at('radio','vérifier'),'door',1);ev(at('phone','interdit'),'slam',.6);ev(at('usb','clé'),'ping',1);ev(at('usb','risques'),'heart',1);ev(at('share','exécutées'),'low',1);ev(at('meeting','avoues'),'heart',.8);ev(at('songbun','Loyal'),'ping',.6);ev(at('songbun','hésitant'),'ping',.6);ev(at('songbun','hostile'),'slam',.7);ev(at('three','trois'),'boom',.6);ev(at('famine','famine'),'wind',1);ev(at('border',"C'est"),'slam',.6);ev(at('border','militarisées'),'riser',.8);ev(at('river','fleuve'),'wave',.8);ev(at('river','prison'),'door',.8);ev(at('un','aucune'),'low',.8);ev(at('end','lumière'),'tv',.5);ev(at('end','risque'),'heart',1);
const DOC=await makeDoc(g,meta,[{"id": "hook", "word": "Corée", "type": "map", "title": "CORÉE DU NORD", "center": [127.5, 38.6], "zoom": 92, "focus": ["North Korea"], "pins": [[[125.75, 39.02], "PYONGYANG"]], "dur": 2.2}, {"id": "meeting", "word": "semaine", "type": "timeline", "title": "CHAQUE SEMAINE", "items": [["1", "Tu avoues tes fautes"], ["2", "Tu dénonces les autres"]], "on": 1, "dur": 2.4}, {"id": "songbun", "word": "Loyal", "type": "bars", "title": "LES PORTES OUVERTES", "items": [["Loyal", 100, " "], ["Hésitant", 60, " "], ["Hostile", 22, " "]], "dur": 2.6}, {"id": "three", "word": "trois", "type": "people", "total": 3, "on": 3, "value": "3", "label": "générations peuvent payer pour une faute"}, {"id": "famine", "word": "1990", "type": "timeline", "title": "REPÈRES", "items": [["1953", "La guerre s’arrête, sans paix"], ["1990s", "Famine"], ["2025", "Rapport de l’ONU"]], "on": 1}, {"id": "border", "word": "sud", "type": "map", "title": "LA FRONTIÈRE", "center": [127.5, 38.2], "zoom": 140, "focus": ["North Korea"], "pins": [[[126.68, 37.96], "ZONE MILITARISÉE", 90]], "dur": 2.4}, {"id": "river", "word": "fleuve", "type": "map", "title": "FUIR PAR LE NORD", "center": [127.5, 40.8], "zoom": 95, "focus": ["North Korea"], "route": [[128.2, 40.2], [128.3, 42.9]], "pins": [[[128.3, 42.9], "CHINE"]]}, {"id": "un", "word": "2025", "type": "stat", "value": "2025", "label": "aucune autre population ne subit de telles restrictions", "title": "SELON L’ONU"}],{"particles": "dust", "accent": "#ff2d55"});
E.push(...DOC.events);
window.info={cuts:DOC.cuts(shots.map(s=>s.a)),end:END,events:E};
function draw(t,sh){const {id,k,a,b,m}=sh,q=clamp((t-a)/(b-a)),su=t-m.a;let after=()=>{};
 dust.position.y=(t*.06)%.6;tvDraw(t,id==='end'||id==='usb'?'drama':'state');lampL.intensity=13+Math.sin(t*11)+Math.sin(t*23)*.5;
 const inRoom=()=>{pass.scene=room;bloom.strength=.5;you.visible=true;insp.visible=false;torch.intensity=0;torchS.material.opacity=0;lampL.visible=true;phone.visible=true;
  you.position.set(1.5,0,.6);you.rotation.y=Math.PI+.5;you.arms.forEach(x=>x.rotation.x=0);usb.position.set(.05,1.55,-1.3);usb.rotation.set(0,.6,0);usb.visible=false;usbS.material.opacity=0;tvL.color.set(0xff8a70);tvL.intensity=3+Math.sin(t*13)*.6};
 const showUsb=()=>{usb.visible=true;usb.position.set(.3,2.05+Math.sin(t*2)*.06,-.9);usb.rotation.set(.5,t*1.1,.2);usbS.position.copy(usb.position);usbS.material.opacity=.3+.12*Math.sin(t*6)};
 if(id==='hook'){inRoom();if(k===0){showUsb();move(q,V(.9,2.9,1.7),V(.55,2.45,.7),V(.3,2.05,-.9),V(.3,2.05,-.9),40);after=()=>title('INTERDIT',560,150,'#ff2d55',at(id,'partager'),t)}else if(k===1){showUsb();insp.visible=true;move(q,V(-2.6,2,3),V(-1.8,1.9,2.2),V(1.2,2,-1.6),V(2.4,2.1,-2),46)}else move(q,V(2.6,4.4,5),V(2.2,3.4,4),V(.2,1.2,-1.4),V(.8,1.4,-.5),44)}
 else if(id==='night'||id==='families'||(id==='border'&&k===0)){pass.scene=map;bloom.strength=.85;dmzL.visible=id!=='night'||k>=2;riverL.visible=false;
  if(id==='night'){if(k===0)move(q,V(-6,34,30),V(-2,24,20),V(0,0,0),V(-.5,0,-3),44);else if(k===1)move(q,V(3,19,12),V(-1,15,8),V(-1.5,0,-4),V(-1.5,0,-4.5),46);else if(k===2)move(q,V(-9,16,10),V(-6,14,11),V(-2,0,-3),V(0,0,-1),48);else move(q,V(5,22,21),V(2,26,25),V(0,0,-1),V(0,0,0),46);
   after=()=>{label('CORÉE DU NORD',P(127.2,40.4),84,'#fff',at(id,'Corée'),t);if(k>=2){label('CHINE',P(123,41.8),72,'#ffd23f',at(id,'Chine'),t);label('CORÉE DU SUD',P(128,36),60,'#ffd23f',at(id,'Sud'),t)}}}
  else if(id==='families'){if(k===0){move(q,V(0,13,12),V(1,9,8),V(0,0,0),V(.4,0,-.6),46);after=()=>title('1953',520,230,'#fff',at(id,'1953'),t)}else move(q,V(-7,6,7),V(-4,7,8),V(0,0,-.3),V(.5,0,-.3),48)}
  else{move(q,V(2,20,18),V(1,14,12),V(0,0,0),V(.2,0,-.5),46);after=()=>title('PARTIR ?',520,170,'#fff',at(id,'partir'),t)}}
 else if(id==='propaganda'||id==='capital'){pass.scene=plaza;bloom.strength=.55;psky.t.value=t;
  if(id==='propaganda'){if(k===0)move(q,V(1,7,13),V(.5,5,7),V(0,3,-16),V(0,6,-30),52);else if(k===1)move(q,V(6,2,-6),V(2,2.4,-10),V(-4,9,-26),V(-5.6,13,-26),50);else move(q,V(4,3,-8),V(7,9,-4),V(-6,12,-26),V(-5,13,-28),46)}
  else{if(k===0)move(q,V(-2,16,22),V(0,22,14),V(0,4,-26),V(0,8,-50),50);else move(q,V(6,9,-18),V(2,13,-30),V(0,18,-70),V(0,26,-70),48);after=()=>title('PYONGYANG',520,140,'#fff',at(id,'Pyongyang'),t)}}
 else if(id==='net'){inRoom();if(k===0){move(q,V(1.8,3.2,1.6),V(.9,2.7,.2),V(.05,1.45,-1.95),V(.05,1.45,-1.95),38);after=()=>title('INTERNET',560,150,'#fff',at(id,'Internet'),t)}else{move(q,V(3.4,2.6,2),V(2.8,2.6,1),V(0,1.6,-2),V(0,1.6,-2),44);after=()=>{title('INTERNET',560,150,'#8a8a98',a,t);title('✕',560,330,'#ff2d55',at(id,"n'existe"),t)}}}
 else if(id==='radio'){inRoom();if(k===0)move(q,V(-1.2,2.5,.3),V(-1.9,2.1,-.7),V(-2.1,1.8,-2.4),V(-1.9,1.82,-2.4),42);else if(k===1)move(q,V(.7,2.6,.5),V(0,2.2,-.6),V(-.6,2,-2.7),V(-.6,2,-2.7),40);else{insp.visible=true;const w=sm(q*1.4);insp.position.set(lerp(5.4,3.4,w),0,-1.6);insp.rotation.y=-1.1;torch.intensity=260;torch.position.set(insp.position.x-.4,2.3,-1.2);torch.target.position.set(-2+Math.sin(t*2.6)*1.6,1.2,-2.4);torchS.position.copy(torch.position);torchS.material.opacity=.8;move(q,V(-3.2,2.6,3.2),V(-2.2,2.4,2.4),V(1.4,1.8,-1.8),V(1.8,1.9,-1.9),50)}}
 else if(id==='phone'){inRoom();move(q,V(-.9,3.3,.2),V(-.3,2.6,-.8),V(.05,1.5,-1.95),V(.05,1.5,-1.95),36);after=()=>{if(k===1||t>=at(id,'interdit'))title('INTERDIT',560,170,'#ff2d55',at(id,'interdit'),t)}}
 else if(id==='usb'){inRoom();showUsb();if(k===0)move(q,V(-1,2.6,2.2),V(-.4,2.4,1),V(.6,1.9,-.3),V(.3,2.05,-.9),44);else if(k===1)move(q,V(1.3,2.7,.7),V(.9,2.3,.1),V(.3,2.05,-.9),V(.3,2.05,-.9),38);else if(k===2){usb.visible=false;usbS.material.opacity=0;you.position.set(-.5,0,.2);you.rotation.y=Math.PI;move(q,V(1.6,2.8,3.4),V(.8,2.5,2.4),V(-.5,1.9,-2),V(-.5,1.9,-2.6),44)}else if(k===3){move(q,V(-1.6,1.6,1.6),V(-1,2.2,.9),V(.3,2.05,-.9),V(.3,2.05,-.9),44)}else{usb.visible=false;usbS.material.opacity=0;insp.visible=true;insp.position.set(3.2,0,-1.4);insp.rotation.y=-.9;you.position.set(.4,0,.2);you.rotation.y=2.2;move(q,V(-2.4,3,4),V(-1.6,2.6,3),V(1.6,1.6,-.8),V(1.8,1.8,-.8),48)}}
 else if(id==='share'){inRoom();if(k===0){you.visible=false;showUsb();tvDraw(t,'drama');move(q,V(2.4,2.4,1.8),V(1.6,2.3,.8),V(0,2,-1.6),V(.1,2,-1.2),44)}else{pass.scene=un;globe.rotation.y=-3.95+(t-a)*.09;move(q,V(2,6,13),V(0,6.5,11),V(0,4,0),V(0,4.4,0),50)}after=()=>{if(k>0)title("SELON L'ONU",470,110,'#fff',a,t)}}
 else if(id==='un'){pass.scene=un;bloom.strength=.6;globe.rotation.y=-3.95+(t-a)*.09;orbit.rotation.z=t*.3;if(k===0){move(q,V(-4,7,12),V(0,7,10),V(0,4,0),V(0,4.6,0),50);after=()=>title('ONU · 2025',450,130,'#fff',at(id,'ONU'),t)}else move(q,V(5,3,9),V(3,9,14),V(0,4.6,0),V(0,3,-1),52)}
 else if(id==='meeting'){pass.scene=hall;bloom.strength=.45;speaker.arms[0].rotation.x=0;seated.forEach((p,i)=>p.arms[0].rotation.x=(k===2&&i%3===0)?-1.7*sm(q*2):0);
  if(k===0)move(q,V(4,6,10),V(2,4.4,7),V(0,1.4,-3),V(0,1.6,-4),50);else if(k===1)move(q,V(1.8,2.6,-.6),V(.8,2,-1.8),V(0,1.6,-4.6),V(0,1.7,-4.6),42);else{speaker.arms[0].rotation.x=-1.5*sm(q*2.5);move(q,V(-3.6,2.8,-7),V(-2.6,3.2,-7.4),V(0,1.4,-1),V(.4,1.4,0),56)}}
 else if(id==='songbun'){pass.scene=rank;bloom.strength=.7;const L=[at(id,'Loyal'),at(id,'hésitant'),at(id,'hostile')];
  if(k===0)move(q,V(10,12,26),V(4,11,22),V(0,3,0),V(0,3.6,0),48);else if(k===1)move(q,V(-9,9,20),V(3,7,22),V(0,4,0),V(0,3,0),50);else if(k===2)move(q,V(10,4,15),V(5,3,13),V(0,2.4,0),V(0,2,0),52);else move(q,V(0,20,18),V(0,26,8),V(0,2,0),V(0,3,0),50);
  after=()=>{if(k<=2){label('LOYAL',V(0,7.6,0),84,'#ffd23f',L[0],t);label('HÉSITANT',V(0,3.1,6),76,'#e8c890',L[1],t);label('HOSTILE',V(0,.6,9),84,'#ff5060',L[2],t)}}}
 else if(id==='three'){pass.scene=gen;bloom.strength=.75;const T3=at(id,'peut');trio.forEach((p,i)=>rings[i].visible=t>T3+i*.3||i===1);chain.forEach((c,i)=>c.visible=t>a+.3+i*.05);if(k===0)move(q,V(1,3,7),V(.4,2.6,6),V(0,1.4,0),V(0,1.4,0),48);else{move(q,V(-4,2.6,6),V(-2,3.6,8),V(0,1.2,0),V(0,1.4,0),48);after=()=>title('3 GÉNÉRATIONS',480,110,'#fff',at(id,'trois'),t)}}
 else if(id==='famine'){pass.scene=field;bloom.strength=.3;fsky.t.value=t;if(k===0){move(q,V(-4,6,11),V(-1,4,8),V(0,.8,-10),V(0,1,-10),50);after=()=>title('ANNÉES 1990',520,130,'#fff',at(id,'1990'),t)}else move(q,V(1.4,1.1,4.6),V(.5,1.3,4),V(0,.8,0),V(.2,1.2,-2),46)}
 else if(id==='border'){pass.scene=dmz;bloom.strength=.7;dsky.t.value=t;beams.forEach((c,i)=>{c.rotation.set(-.95+Math.sin(t*.7+i)*.2,0,Math.sin(t*.9+i*2)*.8)});if(k===1)move(q,V(-3,1.6,10),V(1,2,7),V(0,3.4,-6),V(0,4,-8),52);else move(q,V(14,9,14),V(6,12,18),V(-4,2,-8),V(0,2,-10),50)}
 else if(id==='river'){pass.scene=river;bloom.strength=.6;vsky.t.value=t;{const p=waterG.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setY(i,Math.sin(x*1.3+t*2.1)*.035+Math.sin(z*2.4-t*2.7+x*.4)*.05)}p.needsUpdate=true;waterG.computeVertexNormals()}
  if(k===0)move(q,V(2.4,3.4,9),V(1,2.6,7),V(0,1.4,-8),V(0,1.6,-14),50);else if(k===1)move(q,V(-3.4,1.6,4.6),V(-2,1.7,4),V(.6,1.4,0),V(.6,1.5,-6),48);else{beamsOff:move(q,V(.4,2.6,6),V(.4,7,12),V(0,1,-6),V(0,0,-10),52)}}
 else if(id==='end'){inRoom();lampL.visible=false;tvL.color.set(0xc890ff);tvL.intensity=11+Math.sin(t*9)*2.5+Math.sin(t*23)*1.5;you.position.set(-.55,-.45,-.2);you.rotation.y=Math.PI;
  if(k===0)move(q,V(2.8,3,3.4),V(2,2.8,2.6),V(-.5,1.6,-2),V(-.5,1.7,-2),46);else if(k===1)move(q,V(.9,3,2.4),V(.4,2.6,1.2),V(-.6,2,-2.7),V(-.6,2,-2.7),42);else{insp.visible=true;insp.position.set(4.2,0,-2.6);insp.rotation.y=-1.2;move(q,V(-3,3,3.6),V(-3.6,3.4,4.4),V(.8,1.8,-2),V(1.2,1.8,-2),52)}}
 comp.render();g.globalAlpha=1;g.drawImage(ren.domElement,0,0);after()}
function cover(){pass.scene=map;bloom.strength=.8;dmzL.visible=true;riverL.visible=false;look(V(1,23,20),V(-.3,0,-2.5),46);comp.render();g.globalAlpha=1;g.drawImage(ren.domElement,0,0);g.drawImage(vign,0,0);g.fillStyle='rgba(3,5,14,.35)';g.fillRect(0,0,W,H);txt('VIVRE EN',540,800,140,'#fff');txt('CORÉE',540,970,210,'#ffd23f');txt('DU NORD',540,1170,180,'#ffd23f')}
function frame(t){if(t>=COVER){cover();return}let i=0;for(let j=0;j<shots.length;j++)if(t>=shots[j].a-1e-4)i=j;const sh=shots[i],since=t-sh.a;
 draw(t,sh);g.drawImage(vign,0,0);
 g.globalAlpha=.04;g.globalCompositeOperation='overlay';g.drawImage(grain,-Math.floor(hash(Math.floor(t*30))*40),-Math.floor(hash(Math.floor(t*30)+1)*40),1120,1990);g.globalCompositeOperation='source-over';
 /* transitions: short flash on new chapters, punch-in on every cut */
 if(since<.14&&i>0){g.globalAlpha=(1-since/.14)*(sh.k===0?.85:.3);g.fillStyle=sh.k===0?'#000':'#fff';g.fillRect(0,0,W,H)}
 g.globalAlpha=1;DOC.draw(t);captions(t)}
window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.93)};
window.ready=true;
