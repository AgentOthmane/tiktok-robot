/* MODÈLE « DOCUMENTAIRE » validé par le propriétaire le 29/12/2026 (« parfait »). Lire avant d'écrire scene.js.
   Essai : Corée du Nord, 1 min 23, 23 plans. Mélange : globe 3D, objets 3D (télé, clé, radio, porte, téléphone),
   cartes en relief avec étiquettes, graphiques animés avec source, infographies 2D, pictogrammes. Pas de figurines
   ni de diaporama de peintures. Cet exemple lit ses plans dans plan.json : dans scene.js, garder le contrat habituel
   (window.info {cuts,end,events}, window.render(t) qui dessine sur #c, window.ready, miniature à la fin). */
import {RoundedBoxGeometry} from './node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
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
const starDummy=0;const skin=std(0xb9835f);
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
function ribbon(pts,color){const c=new THREE.CatmullRomCurve3(pts.map(([lo,la])=>{const v=P(lo,la);v.y=.95;return v}));return mesh(map,new THREE.TubeGeometry(c,120,.07,8),bas(color,1.6),0,0,0,false)}
const dmzL=ribbon([[126.1,37.75],[126.7,37.9],[127.1,38.28],[127.8,38.32],[128.35,38.6]],0xff3040);
const riverL=ribbon([[124.35,40.05],[125.3,40.6],[126.3,41.15],[126.9,41.75],[128.1,41.45],[128.3,42],[129.2,42.3],[129.9,42.95],[130.6,42.4]],0x35b8ff);
/* ================= documentaire ================= */
const info=await (await fetch('./plan.json')).json(), END=info.end;
const bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.7,.5,.85);
const comp=new EffectComposer(ren);const pass=new RenderPass(map,cam);comp.addPass(pass);comp.addPass(bloom);comp.addPass(new OutputPass());
const pmrem=new THREE.PMREMGenerator(ren),envT=pmrem.fromScene(new RoomEnvironment(),.04).texture;
function look(p,t,f=45){cam.position.copy(p);cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(t)}
function gl(scene,str=.7){pass.scene=scene;bloom.strength=str;comp.render();g.drawImage(ren.domElement,0,0)}
const rb=(a,b,c,r=.08)=>new RoundedBoxGeometry(a,b,c,5,r);
const phys=(c,o={})=>new THREE.MeshPhysicalMaterial({color:c,roughness:.35,...o});
const NAVY='#0a1020',RED='#e63946',GOLD='#ffd23f',INK='#f4f1ea',GREY='#8d99ae',BLUE='#4cc9f0';
const out3=x=>1-Math.pow(1-clamp(x),3),back=x=>{x=clamp(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
/* ---- outils 2D ---- */
function txt(s,x,y,size,color=INK,align='center',weight=900,maxW=980){g.font=`${weight} ${size}px Mont`;let w=g.measureText(s).width;if(w>maxW){size*=maxW/w;g.font=`${weight} ${size}px Mont`}g.textAlign=align;g.textBaseline='middle';g.fillStyle=color;g.fillText(s,x,y)}
function rr(x,y,w,h,r,fill,stroke,lw=4){g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=lw;g.stroke()}}
function bg(t,a='#0d1630',b='#070a14'){const gr=g.createRadialGradient(540,800,100,540,900,1500);gr.addColorStop(0,a);gr.addColorStop(1,b);g.fillStyle=gr;g.fillRect(0,0,W,H);
 g.strokeStyle='rgba(120,160,230,.09)';g.lineWidth=2;const o=(t*26)%90;for(let x=-90+o;x<W+90;x+=90){g.beginPath();g.moveTo(x,0);g.lineTo(x,H);g.stroke()}for(let y=-90+o;y<H+90;y+=90){g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke()}
 for(let i=0;i<60;i++){g.fillStyle=`rgba(190,210,255,${.1+hash(i)*.3})`;g.beginPath();g.arc((hash(i+1)*W+t*12*(hash(i+2)-.5))%W,(hash(i+3)*H-t*(14+hash(i+4)*30)+H*9)%H,1+hash(i+5)*3,0,TAU);g.fill()}}
function cam2d(q,z0,z1,cx=540,cy=850,fn){const z=lerp(z0,z1,out3(q)*.5+q*.5);g.save();g.translate(cx,cy);g.scale(z,z);g.translate(-cx,-cy);fn();g.restore()}
function tag(s,k){if(k<=0)return;const e=out3(k*2.2);g.save();g.globalAlpha=e;g.font='900 38px Mont';const w=g.measureText(s).width;const x=60-(1-e)*80;rr(x,190,w+70,76,8,'rgba(8,12,26,.88)');g.fillStyle=RED;g.fillRect(x,190,14,76);txt(s,x+42,229,38,INK,'left');g.restore()}
function source(s){g.save();g.globalAlpha=.85;txt(s,60,1560,28,'#c7d0e0','left',600,820);g.restore()}
function label(s,px,py,dx,dy,k,color=GOLD){const e=out3(k*1.6);if(e<=0)return;const x=px+dx*e,y=py+dy*e;g.strokeStyle=color;g.lineWidth=5;g.beginPath();g.moveTo(px,py);g.lineTo(x,y);g.stroke();g.beginPath();g.arc(px,py,11,0,TAU);g.fillStyle=color;g.fill();
 g.font='900 42px Mont';const w=g.measureText(s).width+48,lx=clamp(x-w/2,30,W-w-30);g.globalAlpha=e;rr(lx,y-40,w,80,10,'rgba(8,12,26,.92)',color,4);txt(s,lx+w/2,y+2,42,INK);g.globalAlpha=1}
const proj=v=>{const p=v.clone().project(cam);return [(p.x+1)*W/2,(1-p.y)*H/2]};
function lock(x,y,s,color=RED){g.save();g.translate(x,y);g.scale(s,s);g.strokeStyle=color;g.lineWidth=14;g.beginPath();g.arc(0,-22,30,Math.PI,0);g.lineTo(30,0);g.moveTo(-30,-22);g.lineTo(-30,0);g.stroke();rr(-48,-6,96,76,14,color);g.fillStyle='#fff';g.beginPath();g.arc(0,26,10,0,TAU);g.fill();g.fillRect(-4,28,8,22);g.restore()}
function person(x,y,s,color){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle=color;g.beginPath();g.arc(0,-62,24,0,TAU);g.fill();g.beginPath();g.roundRect(-34,-32,68,92,[34,34,8,8]);g.fill();g.restore()}
/* ---- 1. globe ---- */
const space=new THREE.Scene();space.background=new THREE.Color(0x01030a);starField(space,2500);
const L=f=>{const t=new THREE.TextureLoader();return new Promise(ok=>t.load(f,x=>{x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;ok(x)}))};
const lights=await L('lights.jpg'),clouds=await L('clouds.jpg');
const globe=new THREE.Group();space.add(globe);
mesh(globe,new THREE.SphereGeometry(10,128,96),new THREE.MeshStandardMaterial({map:day,emissiveMap:lights,emissive:0xffc27a,emissiveIntensity:1.6,roughness:.8}),0,0,0,false);
const cl=mesh(globe,new THREE.SphereGeometry(10.08,96,64),new THREE.MeshStandardMaterial({alphaMap:clouds,color:0xffffff,transparent:true,opacity:.55,depthWrite:false}),0,0,0,false);
mesh(space,new THREE.SphereGeometry(10.45,96,64),new THREE.ShaderMaterial({transparent:true,side:THREE.BackSide,blending:THREE.AdditiveBlending,depthWrite:false,vertexShader:`varying vec3 n,v;void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);v=-p.xyz;gl_Position=projectionMatrix*p;}`,fragmentShader:`varying vec3 n,v;void main(){float f=pow(clamp(dot(normalize(n),normalize(v))*-1.8,0.,1.),2.2);gl_FragColor=vec4(.25,.55,1.,1.)*f;}`}),0,0,0,false);
hemi(space,0x8899cc,0x101428,.5);dlight(space,0xfff2e0,3,-30,12,20,20);
const ll=(lo,la,r=10)=>{const phi=(lo+180)*Math.PI/180,th=(90-la)*Math.PI/180;return V(-r*Math.cos(phi)*Math.sin(th),r*Math.cos(th),r*Math.sin(phi)*Math.sin(th))};
const kp=ll(127.3,39.5);globe.quaternion.setFromUnitVectors(kp.clone().normalize(),V(0,0,1));
globe.updateMatrixWorld();{const north=V(0,1,0).applyQuaternion(globe.quaternion);const a=Math.atan2(north.x,north.y);globe.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(V(0,0,1),a))}
const pin=new THREE.Group();space.add(pin);const ring=mesh(pin,new THREE.TorusGeometry(.55,.035,12,64),bas(0xff3040,3),0,0,10.15,false);
function sGlobe(q,t,d){const e=sm(q);look(V(lerp(9,0,e),lerp(5,0,e),lerp(46,17.2,out3(q))),V(0,0,lerp(0,9,e)),40);cl.rotation.y=t*.01;ring.scale.setScalar(.6+1.6*((t*1.1)%1));ring.visible=q>.45;gl(space,.55);
 if(q>.5){const [x,y]=proj(V(0,0,10.1));label('CORÉE DU NORD',x,y,0,-300,(q-.5)*3,RED)}}
/* ---- salle sombre : télévision, radio ---- */
function studio(c=0x05070d){const s=world(c,.035);s.environment=envT;s.environmentIntensity=.35;floorPlane(s,phys(0x16181f,{roughness:.28,metalness:.55}),60);hemi(s,0x35456e,0x0a0806,.8);const k=new THREE.SpotLight(0xffe2bd,160,30,.6,.6,2);k.position.set(-5,8,5);k.target.position.set(0,1,0);s.add(k,k.target);shadow(k,8);const r=new THREE.SpotLight(0x4c8dff,200,30,.7,.7,2);r.position.set(5,5,-5);r.target.position.set(0,1,0);s.add(r,r.target);
 const dust=points(s,260,i=>[(hash(i)-.5)*9,hash(i+1)*7,(hash(i+2)-.5)*7],0xbfd4ff,.045,.5);s.dust=dust;return s}
const tvS=studio();
const tvC2=canvas(384,288,()=>{}),tvT2=new THREE.CanvasTexture(tvC2);tvT2.colorSpace=THREE.SRGBColorSpace;
{const wd=phys(0x5a3820,{roughness:.4,clearcoat:.6});mesh(tvS,rb(2.6,.5,1.3,.06),wd,0,.85,0);for(const x of [-1.1,1.1])for(const z of [-.45,.45])mesh(tvS,new THREE.CylinderGeometry(.06,.04,.65,16),wd,x,.33,z);
 mesh(tvS,rb(2.3,1.85,1.15,.22),phys(0x23252b,{roughness:.3,clearcoat:1,metalness:.3}),0,2.05,0);mesh(tvS,rb(1.72,1.36,.1,.16),phys(0x050608),-.17,2.07,.56);
 const sc=new THREE.PlaneGeometry(1.56,1.2,32,24),p=sc.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)/.78,y=p.getY(i)/.6;p.setZ(i,.07*(1-x*x)*(1-y*y))}mesh(tvS,sc,new THREE.MeshBasicMaterial({map:tvT2,toneMapped:false}),-.17,2.07,.615,false);
 for(const y of [2.55,2.15]){mesh(tvS,new THREE.CylinderGeometry(.11,.11,.14,32),phys(0xd9d3c4,{metalness:.9,roughness:.2}),.89,y,.6).rotation.x=Math.PI/2}for(let i=0;i<6;i++)mesh(tvS,box(.26,.025,.03),phys(0x777c88,{metalness:.8}),.89,1.75-i*.07,.59);
 for(const d of [-1,1])mesh(tvS,new THREE.CylinderGeometry(.014,.014,1.4,8),phys(0xc8c8d0,{metalness:1,roughness:.15}),d*.4,3.55,-.1).rotation.z=-d*.55}
const tvGlow=new THREE.PointLight(0xff9a70,8,7,2);tvGlow.position.set(-.2,2,1.4);tvS.add(tvGlow);
function screen(t){const x=tvC2.getContext('2d');const gr=x.createLinearGradient(0,0,0,288);gr.addColorStop(0,'#ffb27a');gr.addColorStop(.6,'#8a4f9a');gr.addColorStop(1,'#241640');x.fillStyle=gr;x.fillRect(0,0,384,288);x.fillStyle='#ffe2b0';x.beginPath();x.arc(285,95,38,0,TAU);x.fill();x.fillStyle='#1c1030';for(let i=0;i<14;i++)x.fillRect(i*30,205-hash(i)*75,24,120);
 for(const [a,s] of [[125,1],[195,.92]]){x.beginPath();x.arc(a+Math.sin(t*1.6)*6,170,26*s,0,TAU);x.fill();x.beginPath();x.roundRect(a-28*s+Math.sin(t*1.6)*6,196,56*s,100,26);x.fill()}
 x.fillStyle='rgba(0,0,0,.22)';for(let y=(t*60)%6;y<288;y+=6)x.fillRect(0,y,384,2);x.fillStyle='rgba(0,0,0,.55)';x.fillRect(16,14,150,34);x.fillStyle='#fff';x.font='900 20px Mont';x.fillText('● LECTURE',28,38);tvT2.needsUpdate=true}
function sTV(q,t){screen(t);tvGlow.intensity=7+Math.sin(t*23)*1.4;tvS.dust.position.y=(t*.12)%1;const a=lerp(.55,.12,out3(q));look(V(Math.sin(a)*lerp(9,6.6,q),lerp(3.4,2.4,q),Math.cos(a)*lerp(9,6.6,q)),V(0,2.1,0),36);gl(tvS,.75);
 const k=(q-.25)*2.4;if(k>0){g.save();g.globalAlpha=out3(k);txt('UNE SÉRIE TÉLÉ',540,430,92);rr(150,505,780,150,14,RED);txt('PEUT TE COÛTER LA VIE',540,582,66,INK,'center',900,730);g.restore()}}
/* ---- clé USB ---- */
const usbS=studio(0x04060b);const usb=new THREE.Group();usbS.add(usb);
mesh(usb,rb(1.05,2.1,.42,.18),phys(0xc92a3a,{metalness:.55,roughness:.25,clearcoat:1}),0,0,0);mesh(usb,rb(.62,.9,.22,.03),phys(0xe2e5ea,{metalness:1,roughness:.18}),0,1.45,0);for(const x of [-.14,.14])mesh(usb,box(.16,.2,.01),phys(0x111216),x,1.62,.115);mesh(usb,new THREE.TorusGeometry(.2,.055,16,48),phys(0xe2e5ea,{metalness:1,roughness:.2}),0,-1.2,0);mesh(usb,rb(.6,.9,.02,.01),phys(0xf4f1ea,{roughness:.6}),0,-.1,.22);
function sUSB(q,t,d){usb.position.set(0,2.6+Math.sin(t*1.7)*.07,0);usb.rotation.set(-.18,-.9+q*1.55,.28-q*.2);look(V(0,3.1,lerp(10.5,7.6,out3(q))),V(0,2.55,0),36);gl(usbS,.5);
 tag('LE DANGER',q*4);const a=proj(usb.localToWorld(V(0,-.1,.25)));label('SÉRIE SUD-CORÉENNE',a[0],a[1],-40,470,(q-.4)*2.4);const b=proj(usb.localToWorld(V(0,1.7,0)));label('UNE CLÉ USB',b[0],b[1],60,-260,(q-.12)*2.4,BLUE)}
/* ---- infographie : ce que ça coûte ---- */
function sRisk(q,t,d,k){bg(t,'#1a1430');tag('LA PEINE',q*5+k);cam2d(q,.94,1.04,540,850,()=>{
 const card=(y,head,icon,body,color,e)=>{if(e<=0)return;const s=back(e);g.save();g.translate(540,y);g.scale(s,s);rr(-450,-175,900,350,30,'rgba(14,20,40,.96)',color,6);rr(-450,-175,900,100,[30,30,0,0],color);txt(head,0,-123,56,'#fff');icon(-290,55);txt(body[0],130,25,58,INK,'center',900,560);txt(body[1],130,105,58,color,'center',900,560);g.restore()};
 const usbI=(x,y)=>{rr(x-45,y-55,90,140,18,RED);rr(x-26,y-102,52,52,4,'#dfe3ea')};
 const share=(x,y)=>{g.strokeStyle=BLUE;g.lineWidth=12;g.beginPath();g.moveTo(x-55,y);g.lineTo(x+45,y-65);g.moveTo(x-55,y);g.lineTo(x+45,y+65);g.stroke();for(const [a,b] of [[-55,0],[45,-65],[45,65]]){g.fillStyle=BLUE;g.beginPath();g.arc(x+a,y+b,30,0,TAU);g.fill()}};
 card(k?640:830,'LA GARDER',usbI,['des années de','travaux forcés'],GOLD,k===0?q*2.6:1);
 if(k===1)card(1060,'LA PARTAGER',share,['des exécutions','selon l’ONU'],RED,q*2.6)});
 source(k===1?'Source : Nations Unies, droits de l’homme en RPDC':'')}
/* ---- radio + télé bloquées ---- */
const rdS=studio(0x070608);const needle=new THREE.Group();
{const wd=phys(0x6b4326,{roughness:.4,clearcoat:.8});mesh(rdS,rb(3.2,.3,1.6,.05),phys(0x2c2018,{roughness:.5}),0,.9,0);mesh(rdS,rb(2.5,1.5,.85,.18),wd,0,1.82,0);mesh(rdS,rb(1.05,1.05,.06,.06),phys(0x2a2420),-.58,1.82,.43);for(let i=0;i<11;i++)mesh(rdS,rb(.95,.035,.05,.012),phys(0xc9b58c,{metalness:.9,roughness:.3}),-.58,1.38+i*.088,.47);
 mesh(rdS,rb(1.0,.56,.05,.05),bas(0xffc873,1.25),.56,2.1,.44,false);for(let i=0;i<17;i++)mesh(rdS,box(.008,i%4?.07:.14,.01),bas(0x3a2410),.14+i*.052,2.0,.475,false);needle.position.set(.62,2.11,.49);rdS.add(needle);mesh(needle,box(.022,.46,.01),bas(0xd01818,2),0,0,0,false);
 for(const x of [.3,.82])mesh(rdS,new THREE.CylinderGeometry(.14,.15,.16,40),phys(0xe4ddd0,{metalness:.8,roughness:.25}),x,1.45,.48).rotation.x=Math.PI/2;mesh(rdS,new THREE.CylinderGeometry(.016,.016,2,8),phys(0xcccccc,{metalness:1}),.95,3.35,-.2).rotation.z=-.45}
function sRadio(q,t){needle.position.x=.62+Math.sin(t*9)*.02*Math.max(0,1-q*1.5);look(V(lerp(-3.4,-.9,out3(q)),lerp(3.6,2.6,q),lerp(7.6,5.6,q)),V(0,1.95,0),36);gl(rdS,.7);tag('LE CONTRÔLE',q*4);
 const a=proj(V(.62,2.3,.5));label('BLOQUÉE SUR L’ÉTAT',a[0],a[1],-80,-430,(q-.3)*2.2,RED);if(q>.55)lock(540,1190,back((q-.55)*3)*1.5)}
/* ---- porte et lampes torches ---- */
const drS=world(0x030408,.02);drS.environment=envT;drS.environmentIntensity=.12;
const door=new THREE.Group();drS.add(door);door.position.set(-1.05,0,0);
{const wall=std(0x39404c,{map:noiseTex('#c4c8ba',.06,3000,5,2)});for(const [w,h,x,y] of [[4,8,-3.1,4],[4,8,3.1,4],[2.2,3.6,0,6.2]])mesh(drS,box(w,h,.35),wall,x,y,0);floorPlane(drS,phys(0x2a2018,{roughness:.35}),40);
 const wd=phys(0x5a3b24,{roughness:.55});mesh(door,rb(2.1,4.4,.14,.02),wd,1.05,2.2,0);for(const y of [1.1,2.95])mesh(door,rb(1.5,1.4,.06,.03),phys(0x4a2f1c),1.05,y,.08);mesh(door,sph(.09),phys(0xd9b36a,{metalness:1,roughness:.2}),1.85,2.1,.16);hemi(drS,0x2a3458,0x140e0a,.7)}
const hall=new THREE.PointLight(0xffd9a0,0,14,1.6);hall.position.set(0,3,-2);drS.add(hall);
const torches=[0,1].map(i=>{const s=new THREE.SpotLight(0xeaf2ff,0,30,.2,.45,1.4);s.position.set(i?.7:-.6,2.6,-2.6);drS.add(s,s.target);const cone=mesh(drS,new THREE.ConeGeometry(1.1,6,32,1,true),new THREE.MeshBasicMaterial({color:0xbcd4ff,transparent:true,opacity:.035,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),0,0,0,false);cone.geometry.translate(0,-3,0);return {s,cone}});
function sDoor(q,t){const o=out3(q*1.7);door.rotation.y=o*1.25;hall.intensity=o*9;torches.forEach(({s,cone},i)=>{const aim=V(Math.sin(t*1.9+i*2.4)*1.8,1.1+Math.sin(t*2.7+i)*.9,4);s.target.position.copy(aim);s.intensity=o*120;cone.position.copy(s.position);cone.quaternion.setFromUnitVectors(V(0,-1,0),aim.clone().sub(s.position).normalize());cone.visible=o>.15});
 look(V(.35,2.5,lerp(10.5,7.2,out3(q))),V(0,2.2,0),40);gl(drS,.45);tag('LE CONTRÔLE',1);const a=proj(V(0,3.9,0));label('PERQUISITIONS POSSIBLES',a[0],a[1],0,-280,(q-.3)*2.2)}
/* ---- téléphone sans réseau ---- */
const phS=studio(0x04060c);const phone=new THREE.Group();phS.add(phone);const phC=canvas(512,1060,()=>{}),phT=new THREE.CanvasTexture(phC);phT.colorSpace=THREE.SRGBColorSpace;
mesh(phone,rb(1.5,3.06,.16,.075),phys(0x20232b,{metalness:.9,roughness:.22,clearcoat:1}),0,0,0);mesh(phone,new THREE.PlaneGeometry(1.36,2.82),new THREE.MeshBasicMaterial({map:phT,toneMapped:false}),0,0,.082,false);
function sPhone(q,t){const x=phC.getContext('2d');x.fillStyle='#101522';x.fillRect(0,0,512,1060);x.fillStyle='#fff';x.textAlign='center';x.font='900 44px Mont';x.fillText('INTERNET',256,170);x.strokeStyle='#8d99ae';x.lineWidth=22;x.lineCap='round';for(let i=0;i<3;i++){x.globalAlpha=(t*3%3)>i?1:.3;x.beginPath();x.arc(256,520,70+i*70,-2.36,-.78);x.stroke()}x.globalAlpha=1;x.fillStyle='#8d99ae';x.beginPath();x.arc(256,520,24,0,TAU);x.fill();
 if(q>.35){x.strokeStyle=RED;x.lineWidth=34;const e=out3((q-.35)*3);x.beginPath();x.moveTo(100,260);x.lineTo(100+312*e,260+360*e);x.stroke();x.fillStyle=RED;x.font='900 50px Mont';x.fillText('AUCUN ACCÈS',256,780);x.fillStyle='#c7d0e0';x.font='600 32px Mont';x.fillText('au réseau mondial',256,835)}phT.needsUpdate=true;
 phone.position.set(0,2.5,0);phone.rotation.set(-.06,lerp(-.6,.25,out3(q)),.06);look(V(0,2.7,lerp(8.6,7,q)),V(0,2.5,0),36);gl(phS,.45);tag('LA COUPURE',q*4)}
/* ---- carte de nuit ---- */
function sNight(q,t){dmzL.visible=false;riverL.visible=false;const e=sm(q);look(V(-6,32,30).lerp(V(1,19,13),e),V(0,0,0).lerp(V(-.8,0,-2.6),e),45);gl(map,.85);tag('VU DE L’ESPACE',q*4);
 const at=(n,lo,la,dx,dy,k,c)=>{const [x,y]=proj(P(lo,la).setY(.9));label(n,x,y,dx,dy,k,c)};at('PYONGYANG',125.75,39.03,-150,-190,(q-.15)*3,RED);at('SÉOUL',126.98,37.55,190,120,(q-.3)*3,GOLD)}
/* ---- graphique revenu ---- */
function sIncome(q,t){bg(t);tag('L’ARGENT',q*5);cam2d(q,.95,1.03,540,900,()=>{txt('REVENU PAR HABITANT',540,420,66);txt('en millions de wons, 2025',540,495,36,GREY,'center',600);
 const base=1260;g.fillStyle='rgba(255,255,255,.35)';g.fillRect(110,base,860,5);
 const bar=(x,v,name,color,k)=>{const h=Math.max(8,640*v/52.57*out3(k));rr(x,base-h,250,h,[18,18,0,0],color);txt((v*out3(k)).toFixed(v<10?2:1).replace('.',','),x+125,base-h-55,70,color);txt(name,x+125,base+65,50)};
 bar(190,1.87,'NORD',RED,q*2.2);bar(640,52.57,'SUD',BLUE,(q-.12)*2);
 if(q>.55){const s=back((q-.55)*3);g.save();g.translate(315,840);g.scale(s,s);g.rotate(-.05);rr(-170,-105,340,210,26,GOLD);txt('×28',0,-22,108,NAVY);txt('au Sud',0,62,44,NAVY);g.restore()}});source('Source : Banque de Corée (Corée du Sud), 2026')}
/* ---- autocritique ---- */
function sCrit(q,t,d,k){bg(t,'#20121c');tag('CHAQUE SEMAINE',q*5+k);cam2d(q,.93,1.04,540,880,()=>{
 if(k===0){txt('SÉANCE D’AUTOCRITIQUE',540,430,66);const days=['L','M','M','J','V','S','D'];for(let w=0;w<4;w++)for(let i=0;i<7;i++){const x=100+i*128,y=560+w*150,on=i===5&&q*5>w+.6;rr(x,y,112,126,14,on?RED:'rgba(255,255,255,.07)','rgba(255,255,255,.18)',2);txt(days[i],x+56,y+30,28,on?'#fff':GREY);if(on){g.strokeStyle='#fff';g.lineWidth=11;g.beginPath();g.moveTo(x+32,y+80);g.lineTo(x+50,y+98);g.lineTo(x+84,y+62);g.stroke()}}}
 else{for(let i=0;i<10;i++){const a=i/10*TAU+t*.12,x=540+Math.cos(a)*340,y=840+Math.sin(a)*300;const who=Math.floor(t*1.6)%10;person(x,y,1.15,i===who?GOLD:'#5b6785')}person(540,860,2,RED);
  const i=Math.floor(t*1.6)%10,a=i/10*TAU+t*.12,x=540+Math.cos(a)*340,y=840+Math.sin(a)*300;g.strokeStyle=GOLD;g.lineWidth=7;g.setLineDash([18,14]);g.lineDashOffset=-t*90;g.beginPath();g.moveTo(x,y-20);g.lineTo(540,840);g.stroke();g.setLineDash([]);txt('DÉNONCER LES AUTRES',540,430,66)}})}
/* ---- classement ---- */
function sClass(q,t,d){bg(t,'#141a34');tag('LE CLASSEMENT',q*6);cam2d(q,.95,1.05,540,900,()=>{txt('TA FAMILLE EST…',540,430,76);
 const tier=(y,w0,w1,name,color,at)=>{const e=back((t-at)*2.6);if(t<at)return;g.save();g.translate(540,y+115);g.scale(e,e);g.beginPath();g.moveTo(-w0/2,-105);g.lineTo(w0/2,-105);g.lineTo(w1/2,105);g.lineTo(-w1/2,105);g.closePath();g.fillStyle=color;g.fill();txt(name,0,4,58,NAVY);g.restore()};
 tier(530,210,450,'LOYALE','#7bd88f',info.marks.loyale);tier(755,465,705,'HÉSITANTE',GOLD,info.marks.hesitante);tier(980,720,960,'HOSTILE',RED,info.marks.hostile)});source('Système du « songbun »')}
/* ---- ce qui se ferme ---- */
function sClosed(q,t){bg(t,'#181022');tag('LE CLASSEMENT',1);const items=[['ÉTUDES',(x,y)=>{g.fillStyle=BLUE;g.beginPath();g.moveTo(x,y-55);g.lineTo(x+100,y-12);g.lineTo(x,y+30);g.lineTo(x-100,y-12);g.fill();rr(x-55,y+14,110,52,[0,0,26,26],BLUE)}],['MÉTIERS',(x,y)=>{rr(x-85,y-30,170,112,16,BLUE);rr(x-40,y-66,80,40,10,null,BLUE,14)}],['VILLES',(x,y)=>{for(const [a,h] of [[-78,95],[-22,150],[40,115]]){g.fillStyle=BLUE;g.fillRect(x+a,y+72-h,48,h)}}]];
 cam2d(q,.94,1.04,540,880,()=>items.forEach(([n,ic],i)=>{const e=back((q-i*.22)*4);if(q<i*.22)return;const y=540+i*320;g.save();g.translate(540,y);g.scale(e,e);rr(-430,-130,860,260,30,'rgba(14,20,40,.96)','rgba(255,255,255,.18)',3);ic(-260,0);txt(n,80,4,86);g.restore();const k=(q-i*.22-.28)*5;if(k>0)lock(870,y-10,back(k))}))}
/* ---- trois générations ---- */
function sFamily(q,t){bg(t,'#1c1018');tag('LA PUNITION',q*5);cam2d(q,.93,1.05,540,900,()=>{
 const n=[[540,560,1.7,0],[330,900,1.45,.28],[750,900,1.45,.33],[190,1225,1.05,.52],[460,1225,1.05,.57],[660,1225,1.05,.62],[880,1225,1.05,.66]],links=[[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]];
 for(const [a,b] of links){const e=out3((q-n[b][3]+.14)*5);g.lineWidth=10;g.strokeStyle='rgba(255,255,255,.2)';g.beginPath();g.moveTo(n[a][0],n[a][1]+95);g.lineTo(n[b][0],n[b][1]-135);g.stroke();if(e>0){g.strokeStyle=RED;g.beginPath();g.moveTo(n[a][0],n[a][1]+95);g.lineTo(lerp(n[a][0],n[b][0],e),lerp(n[a][1]+95,n[b][1]-135,e));g.stroke()}}
 n.forEach(([x,y,s,at],i)=>{const on=q>at+.04;person(x,y,s,on?RED:'#8792ad')});txt('1 FAUTE',540,390,80,GOLD);txt('3 GÉNÉRATIONS',540,1345,66,INK)})}
/* ---- frontière 3D ---- */
const dz=world(0x2a1a2e,.009);const dsky=skyDome(dz,0x060a20,0x3a1c42,0xb0543c,600);dsky.fd.value.set(0,.04,-1).normalize();dsky.flash.value=.12;
{const hf=(x,z)=>{const m=Math.sin(x*.07+z*.03)*4+Math.sin(z*.09-x*.02)*3+Math.sin((x+z)*.23)*.7;const r=clamp((Math.abs(x)-7)/26);return m*r+r*r*14*(.6+.4*Math.sin(z*.05+x*.04))};dz.hf=hf;
 const geo=new THREE.PlaneGeometry(220,320,220,320).rotateX(-Math.PI/2),p=geo.attributes.position,col=new Float32Array(p.count*3),c=new THREE.Color();for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)-100;p.setXYZ(i,x,hf(x,z),z);const n=hash(i)*.25;c.set(Math.abs(x)<7?0x6a5a40:0x2f3d24).multiplyScalar(.85+n);col.set([c.r,c.g,c.b],i*3)}geo.setAttribute('color',new THREE.BufferAttribute(col,3));geo.computeVertexNormals();mesh(dz,geo,std(0xffffff,{vertexColors:true,roughness:.95}),0,0,0,false);
 const post=std(0x20201e,{metalness:.6}),wire=std(0x6c6c70,{metalness:.8,roughness:.4});
 for(const x of [-5,5]){for(let i=0;i<120;i++){const z=14-i*2;mesh(dz,box(.12,2.4,.12),post,x,hf(x,z)+1.2,z);for(const y of [.6,1.3,2,2.35])mesh(dz,box(.03,.03,2),wire,x,hf(x,z)+y,z-1,false);const coil=mesh(dz,new THREE.TorusGeometry(.26,.018,5,14),wire,x,hf(x,z)+2.55,z-.8,false);coil.rotation.y=.5}}
 const trunk=new THREE.ConeGeometry(.9,2.6,7),pine=std(0x16281c);const im=new THREE.InstancedMesh(trunk,pine,2400),m=new THREE.Matrix4();for(let i=0;i<2400;i++){const x=(hash(i)<.5?-1:1)*(9+hash(i+1)*70),z=20-hash(i+2)*260,s=.6+hash(i+3);m.makeScale(s,s,s).setPosition(x,hf(x,z)+1.2*s,z);im.setMatrixAt(i,m)}dz.add(im)}
const towers=[[-9,-14],[9,-32],[-9,-58],[9,-86]].map(([x,z],i)=>{const k=new THREE.Group();dz.add(k);k.position.set(x,dz.hf(x,z),z);const m=std(0x34302a);for(const a of [-1,1])for(const b of [-1,1])limb(k,V(a*1.3,0,b*1.3),V(a*.8,7,b*.8),.12,m);for(const y of [2.3,4.6]){mesh(k,box(2.4,.1,.1),m,0,y,1.1);mesh(k,box(2.4,.1,.1),m,0,y,-1.1)}mesh(k,box(2.4,.2,2.4),m,0,7,0);mesh(k,box(1.9,1.5,1.9),std(0x4a453c),0,7.8,0);for(const a of [-.5,.5])mesh(k,box(.55,.5,.05),bas(0xffd08a,2),a,7.9,.97,false);mesh(k,new THREE.ConeGeometry(1.8,.9,4),m,0,9,0).rotation.y=Math.PI/4;
 const c=mesh(dz,new THREE.ConeGeometry(2.6,16,24,1,true),new THREE.MeshBasicMaterial({color:0xfff0c8,transparent:true,opacity:.07,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),x,k.position.y+8.4,z,false);c.geometry.translate(0,-8,0);return {c,i,x,z}});
hemi(dz,0x8a7ab8,0x2a2418,1.7);dlight(dz,0xffa060,2.6,-10,18,-60,60);
const mist=points(dz,900,i=>[(hash(i)-.5)*50,.4+hash(i+1)*2.5,10-hash(i+2)*130],0x8a6a80,3.2,.1);
function sDMZ(q,t){mist.position.x=Math.sin(t*.4)*2;towers.forEach(o=>{const aim=V(Math.sin(t*1.1+o.i*1.9)*5,0,o.z+Math.cos(t*.8+o.i)*7);o.c.quaternion.setFromUnitVectors(V(0,-1,0),aim.sub(o.c.position).normalize())});
 const e=out3(q*.9);look(V(lerp(2.5,-1,e),lerp(15,8.5,e),lerp(34,6,e)),V(0,3,lerp(-30,-48,e)),50);ren.toneMappingExposure=1.05;gl(dz,.35);ren.toneMappingExposure=1.45;tag('LA FRONTIÈRE',q*4)}
/* ---- la bande de 250 km ---- */
function sBand(q,t){dmzL.visible=true;riverL.visible=false;dmzL.scale.y=1;const e=sm(q);look(V(1.5,19,16).lerp(V(.4,13.5,9),e),V(-.2,0,.2),45);const n=dmzL.geometry.index.count;dmzL.geometry.setDrawRange(0,Math.floor(n*out3(q*1.8)/6)*6);gl(map,.8);tag('LA FRONTIÈRE',1);
 const [x,y]=proj(P(127.1,38.28).setY(.95));label('≈ 250 km DE LONG',x,y,0,-330,(q-.35)*2.6,RED);const [a,b]=proj(P(127.9,38.35).setY(.95));label('4 km DE LARGE',a,b,40,260,(q-.55)*2.6,GOLD);
 const at=(nm,lo,la)=>{const [u,v]=proj(P(lo,la).setY(.9));txt(nm,u,v,46,'rgba(255,255,255,.9)')};at('NORD',126.9,40.3);at('SUD',127.7,36.6);dmzL.geometry.setDrawRange(0,Infinity)}
/* ---- la fuite ---- */
const route=(pts,color)=>{const r=ribbon(pts,color);r.visible=false;return r};const r1=route([[126.6,39.9],[126.9,41.0],[126.9,41.75],[126.7,42.5],[126.0,43.1]],0xffd23f);
function sFlee(q,t,d,k){dmzL.visible=false;riverL.visible=true;const e=sm(q);look((k?V(-1,18,4):V(2,27,15)).lerp(k?V(-1.5,15,1):V(-1,19,5),e),V(-.6,0,k?-9:-7),45);const n=r1.geometry.index.count;r1.visible=true;r1.geometry.setDrawRange(0,k?Infinity:Math.floor(n*clamp((q-.25)*1.5)/6)*6);gl(map,.3);r1.visible=false;r1.geometry.setDrawRange(0,Infinity);tag('LA FUITE',1);
 const at=(nm,lo,la,c='#fff',s=50)=>{const [u,v]=proj(P(lo,la).setY(1));txt(nm,u,v,s,c)};at('CHINE',125.4,42.9);at('CORÉE DU NORD',127.7,39.7,'#fff',40);
 const [x,y]=proj(P(128.1,41.45).setY(1));if(!k)label('FLEUVES YALU ET TUMEN',x,y,-30,-300,(q-.3)*2.4,BLUE);else{const [u,v]=proj(P(126.0,43.1).setY(1));if(q>.1){const s=back((q-.1)*3);g.save();g.translate(u,v);g.scale(s,s);g.strokeStyle=RED;g.lineWidth=26;g.beginPath();g.moveTo(-55,-55);g.lineTo(55,55);g.moveTo(55,-55);g.lineTo(-55,55);g.stroke();g.restore()}label('REPRIS : LA PRISON',u,v,120,250,(q-.3)*2.4,RED)}}
/* ---- arrivées au Sud ---- */
function sChart(q,t){bg(t);tag('LA FUITE',1);const data=[['2009',2914],['2019',1047],['2023',196],['2024',236],['2025',224]];cam2d(q,.95,1.03,540,900,()=>{txt('NORD-CORÉENS ARRIVÉS AU SUD',540,420,58);const base=1270;g.fillStyle='rgba(255,255,255,.35)';g.fillRect(70,base,940,5);
 data.forEach(([y,v],i)=>{const k=out3((q-i*.1)*3.6),h=Math.max(4,690*v/2914*k),x=95+i*188,c=i?(i===4?RED:'#6c7aa6'):GOLD;rr(x,base-h,135,h,[14,14,0,0],c);if(k>0)txt(Math.round(v*k).toLocaleString('fr-FR'),x+67,base-h-45,50,i===4?RED:INK,'center',900,170);txt(y,x+67,base+55,42)});
 if(q>.62){const e=out3((q-.62)*3);g.strokeStyle=RED;g.lineWidth=10;g.beginPath();g.moveTo(250,590);g.quadraticCurveTo(560,620,lerp(250,870,e),lerp(590,1070,e));g.stroke()}});source('Source : ministère sud-coréen de l’Unification')}
/* ---- fin : écran dans le noir ---- */
function sEnd(q,t,d,k){screen(t);tvGlow.intensity=10+Math.sin(t*17)*2;if(k===0){look(V(lerp(-4.5,-2.2,q),2.9,lerp(7.5,6,q)),V(0,2.05,0),36);gl(tvS,.8)}else if(k===1){look(V(.05,2.15,lerp(6,2.7,out3(q))),V(-.17,2.07,0),34);gl(tvS,.6)}else{const e=sm(q);look(V(0,0,lerp(17,40,e)),V(0,0,lerp(9,0,e)),40);ring.visible=false;gl(space,.55)}}
const SHOT={globe:sGlobe,tv:sTV,usb:sUSB,risk:sRisk,radio:sRadio,door:sDoor,phone:sPhone,night:sNight,income:sIncome,crit:sCrit,class:sClass,closed:sClosed,family:sFamily,dmz:sDMZ,band:sBand,flee:sFlee,chart:sChart,end:sEnd};
/* ---- sous-titres ---- */
const chunks=[];for(const m of meta){let cur=[];for(const w of m.words){cur.push(w);if(cur.length===3||/[.,?!:]$/.test(w.w)||cur.map(x=>x.w).join('').length>=15){chunks.push(cur);cur=[]}}if(cur.length)chunks.push(cur)}
function captions(t){let c=null;for(const x of chunks)if(x[0].t<=t+.05)c=x;if(!c)return;g.font='900 66px Mont';g.textBaseline='middle';g.textAlign='left';const words=c.map(w=>w.w.toUpperCase());let hi=0;c.forEach((w,i)=>{if(w.t<=t+.05)hi=i});
 const lines=[[]];words.forEach((w,i)=>{const l=lines[lines.length-1];if(l.length&&g.measureText(l.concat(i).map(j=>words[j]).join(' ')).width>860)lines.push([i]);else l.push(i)});
 lines.forEach((l,n)=>{const full=l.map(j=>words[j]).join(' '),w=g.measureText(full).width;let x=540-w/2;const y=1450+n*84;rr(x-22,y-43,w+44,86,12,'rgba(6,9,20,.82)');for(const i of l){g.fillStyle=i===hi?GOLD:'#fff';g.fillText(words[i],x,y+3);x+=g.measureText(words[i]+' ').width}})}
window.render=t=>{let n=0;info.shots.forEach((s,i)=>{if(s[0]<=t+1e-4)n=i});const [a,name,k]=info.shots[n],b=n+1<info.shots.length?info.shots[n+1][0]:END,q=clamp((t-a)/(b-a));
 g.globalAlpha=1;SHOT[name](q,t,b-a,k);captions(t);return out.toDataURL('image/jpeg',.93)};
window.ready=true;
