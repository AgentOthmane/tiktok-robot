import * as THREE from 'three';
import {EffectComposer} from './node_modules/three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from './node_modules/three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from './node_modules/three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from './node_modules/three/examples/jsm/postprocessing/OutputPass.js';
const W=1080,H=1920,out=document.getElementById('c'),g=out.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2;
const hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const ren=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});ren.setSize(W,H,false);ren.toneMapping=THREE.ACESFilmicToneMapping;
const cam=new THREE.PerspectiveCamera(45,W/H,.1,3000);
const L=new THREE.TextureLoader(),load=(u,srgb)=>new Promise(ok=>L.load(u,t=>{if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=THREE.RepeatWrapping;ok(t)}));
const day=await load('day.jpg',1),lights=await load('lights.jpg'),clouds=await load('clouds.jpg');
function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
const glowT=new THREE.CanvasTexture(canvas(128,128,x=>{const gr=x.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.25,'rgba(255,255,255,.4)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,128,128)}));
function sprite(s,color,size,op=1,k=1){const m=new THREE.SpriteMaterial({map:glowT,color,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false});m.color.multiplyScalar(k);const o=new THREE.Sprite(m);o.scale.setScalar(size);s.add(o);return o}
function stars(s,n,R){const p=new Float32Array(n*3),c=new Float32Array(n*3);for(let i=0;i<n;i++){const u=hash(i)*2-1,a=hash(i+.3)*TAU,q=Math.sqrt(1-u*u);p.set([q*Math.cos(a)*R,u*R,q*Math.sin(a)*R],i*3);const k=.15+Math.pow(hash(i+.7),4)*1.6;c.set([k*(.85+hash(i+.9)*.3),k,k*(1+hash(i+.5)*.3)],i*3)}
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(p,3));geo.setAttribute('color',new THREE.BufferAttribute(c,3));s.add(new THREE.Points(geo,new THREE.PointsMaterial({size:2.6,sizeAttenuation:false,vertexColors:true})))}
/* ---------- Earth ---------- */
const sunDir=V(-.85,.25,.45).normalize();
function earth(s){
 const vs=`varying vec2 vU;varying vec3 vN,vP;void main(){vU=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
 const u={day:{value:day},night:{value:lights},cl:{value:clouds},sun:{value:sunDir},off:{value:0},hit:{value:V(0,0,1)},hr:{value:-1}};
 const e=new THREE.Mesh(new THREE.SphereGeometry(10,192,128),new THREE.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:`
 uniform sampler2D day,night,cl;uniform vec3 sun,hit;uniform float off,hr;varying vec2 vU;varying vec3 vN,vP;
 void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP);float d=dot(n,sun),dl=smoothstep(-.12,.25,d);
 vec3 a=texture2D(day,vU).rgb;float c=texture2D(cl,vU+vec2(off,0.)).r;float sh=texture2D(cl,vU+vec2(off+.004,-.003)).r;
 vec3 col=a*(max(d,0.)*1.3+.006)*(1.-.45*sh);
 float ocean=step(a.g*1.15,a.b)*step(a.r,a.g);col+=vec3(1.,.72,.45)*pow(max(dot(reflect(-sun,n),v),0.),38.)*ocean*.9*dl;
 col=mix(col,vec3(1.)*(max(d,0.)*1.25+.008),c*.92);
 float li=texture2D(night,vU).r;col+=vec3(1.,.62,.25)*li*li*2.6*(1.-dl)*(1.-c*.75);
 col+=vec3(1.,.35,.1)*exp(-abs(d-.04)*14.)*.09;
 float fr=pow(1.-max(dot(n,v),0.),3.);col+=vec3(.12,.38,1.)*fr*smoothstep(-.25,.5,d)*1.3;
 if(hr>=0.){float q=acos(clamp(dot(n,hit),-1.,1.));col+=vec3(1.,.5,.15)*(exp(-pow((q-hr)*45.,2.))*1.8+smoothstep(hr,0.,q)*exp(-q*14.)*1.6);}
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
 const at=new THREE.Mesh(new THREE.SphereGeometry(10.55,128,96),new THREE.ShaderMaterial({uniforms:{sun:{value:sunDir}},vertexShader:vs,side:THREE.BackSide,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fragmentShader:`
 uniform vec3 sun;varying vec3 vN,vP;void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP);float k=clamp(-dot(n,v)/.32,0.,1.);float d=smoothstep(-.35,.6,dot(n,sun));
 gl_FragColor=vec4(mix(vec3(.9,.35,.15),vec3(.18,.48,1.),smoothstep(0.,.5,dot(n,sun)+.15))*pow(k,2.4)*d*1.5,1.);}`}));
 s.add(e,at);return {e,u}}
/* ---------- asteroid ---------- */
function asteroid(s){const geo=new THREE.IcosahedronGeometry(1,24),p=geo.attributes.position,v=V(0,0,0);
 const nz=(x,y,z)=>Math.sin(x*2.3+Math.sin(y*3.1))*Math.sin(y*2.7+Math.sin(z*2.2))*Math.sin(z*3.3+Math.sin(x*1.9));
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);let k=1+.34*nz(v.x,v.y,v.z)+.16*nz(v.x*2.7+4,v.y*2.7,v.z*2.7)+.07*nz(v.x*7,v.y*7+2,v.z*7)+.035*nz(v.x*17,v.y*17,v.z*17+1);v.multiplyScalar(k);p.setXYZ(i,v.x,v.y*.85,v.z)}
 geo.computeVertexNormals();const rock=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:0x6b5a4c,roughness:.95,flatShading:true}));s.add(rock);
 const trail=[];for(let i=0;i<150;i++)trail.push(sprite(s,i<20?0xffd9a0:i<70?0xff8a30:0xd9431a,1,0,i<20?3:1.6));
 return {rock,place(pos,dir,size,heat,t){rock.position.copy(pos);rock.scale.setScalar(size);rock.rotation.set(t*.9,t*1.3,t*.4);
  trail.forEach((o,i)=>{const f=((i/150)+t*1.7)%1,j=hash(i)*TAU,rad=size*(.15+f*.9)*hash(i+.4);const side=V(Math.cos(j),Math.sin(j),Math.sin(j*2)).multiplyScalar(rad);
   o.position.copy(pos).addScaledVector(dir,-f*size*11+size*.75*(i<12?1:0)).add(side);o.scale.setScalar(size*(i<12?2.6:.35+2.1*(1-f)*hash(i+.8)));o.material.opacity=heat*(1-f)*(i<12?.55:.5)})}}}
/* ---------- shot A/B : space ---------- */
const space=new THREE.Scene();space.background=new THREE.Color(0x010208);stars(space,4200,1200);
const E=earth(space),A=asteroid(space);
const sl=new THREE.DirectionalLight(0xfff1e0,3.2);sl.position.copy(sunDir).multiplyScalar(50);space.add(sl,new THREE.AmbientLight(0x223355,.6));
const fireL=new THREE.PointLight(0xff6a1a,0,40,1.4);space.add(fireL);
E.e.rotation.y=-1.75;
const sparks=[];for(let i=0;i<120;i++)sparks.push(sprite(space,0xffb060,.1,0,1.8));
/* ---------- shot C : city ---------- */
const city=new THREE.Scene();city.background=new THREE.Color(0x070b18);
const cu={t:{value:0},wave:{value:-50},flash:{value:0}};const BL=V(-40,0,-420);
const COMMON=`uniform float t,wave,flash;const vec3 BL=vec3(-40.,0.,-420.);
 vec3 fogc(vec3 c,vec3 p){float d=length(p-cameraPosition);return mix(c,vec3(.035,.045,.095)+vec3(1.,.42,.12)*flash*.5,1.-exp(-d*d*.0000095));}`;
const bm=new THREE.ShaderMaterial({uniforms:cu,vertexShader:`varying vec3 vP,vN;varying float vS;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(instanceMatrix)*normal);vS=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.071);gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`${COMMON}varying vec3 vP,vN;varying float vS;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec3 n=normalize(vN);vec3 base=mix(vec3(.018,.024,.045),vec3(.05,.045,.06),vS);vec3 col=base*(.7+.9*max(dot(n,normalize(vec3(-.5,.4,.7))),0.));
 float alive=smoothstep(wave-6.,wave+2.,distance(vP.xz,BL.xz));
 if(abs(n.y)<.5){vec2 q=vec2(abs(n.x)>.5?vP.z:vP.x,vP.y)*vec2(1.5,1.15);vec2 c=floor(q),f=fract(q);float on=step(.62-vS*.2,h(c+vS*31.));float win=step(.18,f.x)*step(f.x,.82)*step(.25,f.y)*step(f.y,.78);
  vec3 lc=mix(vec3(1.,.68,.32),vec3(.62,.8,1.),step(.78,h(c*1.7+3.)));float far=smoothstep(60.,230.,length(vP-cameraPosition));
  col+=lc*mix(on*win,.12,far)*1.5*alive*(.35+.65*h(c+9.));
  col+=vec3(1.,.45,.12)*flash*max(dot(n,normalize(BL+vec3(0.,60.,0.)-vP)),0.)*.55;}
 else col+=vec3(1.,.5,.15)*flash*.12+vec3(1.,.12,.08)*step(.93,vS)*step(.5,fract(t*.9+vS*9.))*.6*alive;
 gl_FragColor=vec4(fogc(col,vP),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
const NB=2600,blds=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),bm,NB),base=[];
{const M=new THREE.Matrix4();let n=0;for(let gx=-26;gx<=26&&n<NB;gx++)for(let gz=4;gz>-60&&n<NB;gz--){const s=gx*97+gz;if(gx===0||hash(s)<.14)continue;const x=gx*7+(hash(s+.1)-.5)*1.6,z=gz*7+(hash(s+.2)-.5)*1.6;
 const core=Math.exp(-((x-18)**2+(z+120)**2)/2600);const h=2+Math.pow(hash(s+.3),2.2)*9+core*34*hash(s+.4)+(Math.abs(gx)<4&&gz>-8?3*hash(s+.5):0);
 const w=2.4+hash(s+.6)*2.4,d=2.4+hash(s+.7)*2.4;M.makeScale(w,h,d).setPosition(x,0,z);blds.setMatrixAt(n++,M);base.push(1)}blds.count=n}
city.add(blds);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(1400,1400).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:cu,vertexShader:`varying vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`${COMMON}varying vec3 vP;void main(){vec2 p=vP.xz;vec2 q=abs(fract((p-3.5)/7.)-.5)*7.;float street=max(1.-smoothstep(.5,1.1,q.x),1.-smoothstep(.5,1.1,q.y));
 float d=distance(p,BL.xz),alive=smoothstep(wave-6.,wave+2.,d);vec3 col=vec3(.008,.01,.02)+vec3(1.,.55,.2)*street*.11*alive;
 float av=1.-smoothstep(1.6,2.6,abs(p.x));col+=vec3(1.,.6,.25)*av*.12*alive;
 col+=vec3(1.,.55,.2)*(exp(-pow((d-wave)/5.,2.))*3.5+smoothstep(wave,wave-90.,d)*step(d,wave)*.35);col+=vec3(1.,.4,.1)*flash*.08;
 gl_FragColor=vec4(fogc(col,vP),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));city.add(ground);
const sky=new THREE.Mesh(new THREE.SphereGeometry(900,48,32),new THREE.ShaderMaterial({uniforms:cu,side:THREE.BackSide,depthWrite:false,vertexShader:`varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform float flash;varying vec3 vP;void main(){vec3 d=normalize(vP);float y=max(d.y,0.);vec3 col=mix(vec3(.17,.09,.14),vec3(.03,.05,.14),smoothstep(0.,.2,y));col=mix(col,vec3(.004,.008,.03),smoothstep(.2,.8,y));
 float a=max(dot(d,normalize(vec3(-40.,20.,-420.))),0.);col+=vec3(1.,.45,.12)*flash*(pow(a,30.)*1.4+pow(a,4.)*.35);
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));city.add(sky);stars(city,900,800);
const cars=[];for(let i=0;i<90;i++){const o=sprite(city,i%2?0xfff0d0:0xff3020,1.1,.9,2.2);o.userData={side:i%2?-1.1:1.1,z:hash(i)*260,v:9+hash(i+.2)*9};cars.push(o)}
const meteor=[];for(let i=0;i<60;i++)meteor.push(sprite(city,i<8?0xfff0d0:0xff7a28,1,0,i<8?4:2));
const ball=[0xffffff,0xffc060,0xff6a18,0xb0300c].map((c,i)=>sprite(city,c,1,0,[2.4,1.7,1.25,.9][i]));
const dust=[];for(let i=0;i<170;i++){const m=new THREE.SpriteMaterial({map:glowT,color:0x6a4636,transparent:true,opacity:0,depthWrite:false});const o=new THREE.Sprite(m);city.add(o);dust.push(o)}
/* ---------- render ---------- */
const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
const comp=new EffectComposer(ren,rt),rp=new RenderPass(space,cam),bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.75,.55,.82);
comp.addPass(rp);comp.addPass(bloom);comp.addPass(new OutputPass());
const vign=canvas(W,H,x=>{const gr=x.createRadialGradient(W/2,H/2,500,W/2,H/2,1250);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,6,.72)');x.fillStyle=gr;x.fillRect(0,0,W,H)});
const grain=canvas(540,960,x=>{const d=x.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=hash(i)*255;d.data.set([v,v,v,255],i)}x.putImageData(d,0,0)});
const T1=4.2,T2=7,HIT=8.5;
function shake(t,a){cam.position.x+=Math.sin(t*71)*a;cam.position.y+=Math.sin(t*83+1)*a;cam.position.z+=Math.sin(t*61+2)*a*.5}
function frame(t){
 let flash=0;
 if(t<T2){rp.scene=space;E.u.off.value=t*.0022;E.e.rotation.y=-1.75+t*.018;
  if(t<T1){const k=sm(t/T1);E.u.hr.value=-1;sparks.forEach(o=>o.material.opacity=0);
   cam.fov=42;cam.position.set(lerp(4,-2.5,k),lerp(5,2.2,k),lerp(52,34,k));cam.lookAt(lerp(2,0,k),lerp(.5,1.5,k),0);
   const from=V(7,13,14),to=V(-.8,5.2,18),p=from.clone().lerp(to,t/T1),dir=to.clone().sub(from).normalize();
   A.place(p,dir,.85,sm((t-1.2)/1.6),t);fireL.position.copy(p).addScaledVector(dir,1.6);fireL.intensity=60*sm((t-1.2)/1.6);bloom.strength=.7}
  else{const q=(t-T1)/(T2-T1),imp=V(.1,.36,.93).normalize().multiplyScalar(10);
   cam.fov=lerp(52,44,q);cam.position.set(-7.5+q*1.5,6.8-q*.6,17.5-q*2);cam.lookAt(1,4.6-q,7);
   cam.updateMatrixWorld();cam.updateProjectionMatrix();const from=V(-.55,.72,.5).unproject(cam).sub(cam.position).normalize().multiplyScalar(11).add(cam.position),dir=imp.clone().sub(from).normalize(),hitq=.72,p=from.clone().lerp(imp,Math.pow(clamp(q/hitq),1.6));
   A.place(p,dir,q<hitq?.62:.0001,q<hitq?1:Math.max(0,1-(q-hitq)*7),t);fireL.position.copy(p).addScaledVector(dir,.9);
   E.u.hit.value.copy(imp).normalize();E.u.hr.value=q<hitq?-1:(q-hitq)*1.35;
   fireL.intensity=q<hitq?80:150*Math.exp(-(q-hitq)*9);
   sparks.forEach((o,i)=>{const u=(q-hitq)*3;if(u<0){const f=(hash(i)+t*2.4)%1;o.position.copy(p).addScaledVector(dir,-f*5).add(V(hash(i+.1)-.5,hash(i+.2)-.5,hash(i+.3)-.5).multiplyScalar(f*2.2));o.scale.setScalar(.12+.2*hash(i+.6));o.material.opacity=1-f}
     else{const n=imp.clone().normalize(),d=V(hash(i+.1)-.5,hash(i+.2)-.5,hash(i+.3)-.5).normalize().add(n).normalize();o.position.copy(imp).addScaledVector(d,u*(2+6*hash(i+.4))).addScaledVector(n,-u*u*2);o.scale.setScalar(.12+.22*hash(i+.6));o.material.opacity=clamp(1.3-u)}});
   flash=q>=hitq?Math.exp(-(q-hitq)*22):0;bloom.strength=.7+flash*.6;shake(t,q<hitq?.025+q*.06:.3*Math.exp(-(q-hitq)*6))}}
 else{rp.scene=city;const u=t-T2,k=sm(u/4.4),h=t-HIT;cu.t.value=t;
  cam.fov=52;cam.position.set(lerp(1.5,0,k),lerp(9,27,k),lerp(58,40,k));cam.lookAt(-6,lerp(20,14,k),-90);
  cars.forEach(o=>{const d=o.userData,z=((d.z+(d.side<0?1:-1)*d.v*t)%260+260)%260;o.position.set(d.side,.35,30-z);o.material.opacity=Math.hypot(o.position.x+40,o.position.z+420)>cu.wave.value?.9:0});
  const m0=V(120,260,-430),mp=m0.clone().lerp(BL,clamp(u/(HIT-T2))),md=BL.clone().sub(m0).normalize();
  meteor.forEach((o,i)=>{const f=i/60;o.position.copy(mp).addScaledVector(md,-f*130).add(V(hash(i)-.5,hash(i+.1)-.5,0).multiplyScalar(f*14));o.scale.setScalar(i<8?26-i*2:14*(1-f)+2);o.material.opacity=h<0?(1-f)*.85:0});
  flash=h<0?0:Math.exp(-h*.75)*Math.min(1,h*30);cu.flash.value=flash;cu.wave.value=h<0?-50:h*225;
  ball.forEach((o,i)=>{const r=h<0?0:(1-Math.exp(-h*2.2))*[55,120,210,330][i];o.position.set(BL.x,6+r*.16*(i+1)*.45,BL.z+i*2);o.scale.setScalar(Math.max(.01,r));o.material.opacity=h<0?0:clamp(1.0-h*[.55,.34,.25,.17][i])});
  dust.forEach((o,i)=>{const a=lerp(-1.35,1.35,hash(i))+.0,R=cu.wave.value-6-hash(i+.2)*30,s=16+hash(i+.3)*34;
   o.position.set(BL.x+Math.sin(a)*R,4+hash(i+.4)*24*clamp(R/250),BL.z+Math.cos(a)*R);o.scale.setScalar(s);o.material.opacity=h<0?0:.55*clamp(R/60);o.material.color.setRGB(.16+flash*.7,.09+flash*.25,.07+flash*.07)});
  bloom.strength=.8+Math.exp(-Math.max(0,h)*4)*(h>0?.7:0);
  if(h>0)shake(t,.05+.9*Math.exp(-Math.pow((cu.wave.value-440)/90,2))+.25*Math.exp(-h*7))}
 cam.updateProjectionMatrix();comp.render();
 g.globalAlpha=1;g.drawImage(ren.domElement,0,0);g.drawImage(vign,0,0);
 g.globalAlpha=.035;g.globalCompositeOperation='overlay';g.drawImage(grain,-Math.floor(hash(t*30)*40),-Math.floor(hash(t*30+1)*40),1120,1990);g.globalCompositeOperation='source-over';
 const white=t<T2?flash*.3:(t>=HIT?Math.exp(-(t-HIT)*14):0);const cut=Math.exp(-Math.pow((t-T1)*22,2))*.8+Math.exp(-Math.pow((t-T2)*18,2));
 if(white>.01){g.globalAlpha=Math.min(1,white);g.fillStyle='#fff2d8';g.fillRect(0,0,W,H)}
 g.globalAlpha=Math.min(1,cut+Math.max(0,1-t*3)+sm((t-10.9)/.5));if(g.globalAlpha>.01){g.fillStyle='#000';g.fillRect(0,0,W,H)}g.globalAlpha=1}
window.render=t=>{frame(t);return out.toDataURL('image/jpeg',.93)};
window.ready=true;
