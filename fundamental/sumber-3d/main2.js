import * as THREE from 'three';
import {build,ROOMS,WALLS} from './house2.js';
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
const V={ // same model for every view; plan and interior are cut at 1.6 m
 denah:{w:1800,h:2160,H:1.6,roof:false},isi:{w:1800,h:1800,H:1.6,roof:false},depan:{w:2560,h:1440,H:2.8,roof:true}};
window.render=async(name,N=64)=>{const v=V[name],{w,h}=v;document.body.innerHTML='';document.body.style.cssText='margin:0;background:#fbf4e6';
 const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(w,h);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;document.body.append(R.domElement);R.domElement.style.display='block';
 const S=new THREE.Scene(),front=name==='depan';const hs=build(v);hs.getObjectByName('Pagar').visible=false;S.add(hs);const lw=new THREE.Mesh(new THREE.PlaneGeometry(90,60),new THREE.MeshStandardMaterial({color:'#a9bd7c',roughness:.85}));lw.rotation.x=-Math.PI/2;lw.position.set(4.5,-.296,-8);lw.receiveShadow=true;S.add(lw);const jl=(y,w,d,z,c)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(w,.04,d),new THREE.MeshStandardMaterial({color:c,roughness:.85}));o.position.set(1.65,z,-y);o.receiveShadow=true;S.add(o)};jl(-8.4,1.2,7.9,-.29,'#d8bd8f');for(let i=0;i<8;i++)jl(-4.76-i*.86,.9,.6,-.26,'#c9b9a0');
 if(front){const c=document.createElement('canvas');c.width=16;c.height=512;const g=c.getContext('2d'),q=g.createLinearGradient(0,0,0,512);q.addColorStop(0,'#8fc0dc');q.addColorStop(.45,'#f6dcae');q.addColorStop(.62,'#f9c98d');g.fillStyle=q;g.fillRect(0,0,16,512);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;S.background=t;
  const gr=new THREE.Mesh(new THREE.CircleGeometry(90,48),new THREE.MeshStandardMaterial({color:'#a3b878',roughness:1}));gr.rotation.x=-Math.PI/2;gr.position.set(4.5,-.36,-20);gr.receiveShadow=true;S.add(gr);
  for(let i=0;i<26;i++){const m=new THREE.Mesh(new THREE.SphereGeometry(1.6+(i*37%10)/7,20,14),new THREE.MeshStandardMaterial({color:['#86a566','#94b072','#7b9c60'][i%3],roughness:1}));m.position.set(-22+i*2.1,.7+(i*13%7)/8,-19-(i*29%6));S.add(m)}
  const L=new THREE.PointLight('#ffc575',9,6,1.6);L.position.set(2.4,2.1,-4);S.add(L);const L2=new THREE.PointLight('#ffc575',2.5,4,1.6);L2.position.set(4,2.2,-.95);S.add(L2)}
 else S.background=new THREE.Color('#fbf4e6');
 let cam;if(name==='denah'){const cx=4.5,cy=4.35,hh=9.6,ww=hh*w/h;cam=new THREE.OrthographicCamera(-ww,ww,hh,-hh,.1,60);cam.position.set(cx,30,-cy);cam.up.set(0,0,-1);cam.lookAt(cx,0,-cy)}
 else if(front){cam=new THREE.PerspectiveCamera(23.9,w/h,.1,200);cam.position.set(4.5,1.5,16.5);cam.lookAt(4.5,.44,0)}
 else{cam=new THREE.PerspectiveCamera(27.5,w/h,.1,200);cam.position.set(4.5,25,16.5);cam.lookAt(4.5,0,-4.6)}
 cam.updateMatrixWorld();cam.updateProjectionMatrix();
 const mk=(c,i)=>{const l=new THREE.DirectionalLight(c,i);l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-13,right:13,top:13,bottom:-13,near:1,far:70});l.shadow.bias=-.0004;l.shadow.normalBias=.025;l.target.position.set(4.5,0,-4.5);S.add(l,l.target);return l};
 const sun=mk(front?'#ffd09a':'#ffe9c8',front?2.6:1.5),sky=mk(front?'#e6e6f2':'#fff6ea',front?2.3:2.4);S.add(new THREE.AmbientLight('#fff0dc',front?.5:.55));
 const o={type:THREE.HalfFloatType,samples:4},A=new THREE.WebGLRenderTarget(w,h,o),B=new THREE.WebGLRenderTarget(w,h,{type:THREE.FloatType});
 const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const acc=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{t:{value:A.texture},k:{value:1/N}},vertexShader:vs,fragmentShader:'varying vec2 u;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(texture2D(t,u).rgb*k,1.);}',blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,depthTest:false,depthWrite:false}));
 const out=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{t:{value:B.texture}},vertexShader:vs,fragmentShader:'varying vec2 u;uniform sampler2D t;void main(){vec3 c=texture2D(t,u).rgb*'+(front?'1.0':'.95')+';c=mix(c,1.-exp(-c*1.6),.75);c=mix(12.92*c,1.055*pow(max(c,0.),vec3(.41667))-.055,step(.0031,c));float l=dot(c,vec3(.3,.6,.1));gl_FragColor=vec4(mix(vec3(l),c,1.14),1.);}',depthTest:false}));
 const hal=(i,b)=>{let f=1,r=0;for(i++;i;i=Math.floor(i/b)){f/=b;r+=f*(i%b)}return r};
 R.autoClear=false;R.setRenderTarget(B);R.setClearColor(0,1);R.clear();const tc=new THREE.Vector3(4.5,0,-4.5),sd=front?new THREE.Vector3(-.75,.8,1):new THREE.Vector3(-.55,1.5,.45);
 for(let i=0;i<N;i++){const a=hal(i,2),b=hal(i,3),t=a*6.2832,r=Math.sqrt(b);sky.position.set(r*Math.cos(t),Math.sqrt(1-b)+.05,r*Math.sin(t)).multiplyScalar(35).add(tc);const d=sd.clone().normalize().add(new THREE.Vector3((hal(i,5)-.5)*.13,(hal(i,7)-.5)*.13,(hal(i,11)-.5)*.13));sun.position.copy(d).multiplyScalar(35).add(tc);
  cam.setViewOffset(w,h,hal(i,2)-.5,hal(i,3)-.5,w,h);R.setRenderTarget(A);R.clear();R.render(S,cam);R.setRenderTarget(B);acc.render(R);if(i%8==7)await new Promise(r=>setTimeout(r))}
 R.setRenderTarget(null);out.render(R);
 if(name==='denah'){const k=h/19.2,X=x=>w/2+(x-4.5)*k,Y=y=>h/2-(y-4.35)*k,C='#46362c';let s='';
  const T=(x,y,t,z,e='')=>s+=`<text x="${x}" y="${y}" font-size="${z}" text-anchor="middle" ${e}>${t.replace('&','&amp;')}</text>`;
  for(const[n,d,x,y]of ROOMS){const z=n.length>12?20:22,W=Math.max(n.length*z*.68,92)+18;s+=`<rect x="${X(x)-W/2}" y="${Y(y)-27}" width="${W}" height="54" rx="12" fill="#fffaf0" fill-opacity=".88"/>`;T(X(x),Y(y)-4,n,z,'font-weight="700"');T(X(x),Y(y)+19,d,18)}
  for(const q of WALLS)for(const o of q.op)if(o.k==='door'){const L=(o.l-.1)*k;s+=q.ax==='x'?`<path d="M${X(o.s+.05)} ${Y(q.c)-L} A${L} ${L} 0 0 1 ${X(o.s+.05)+L} ${Y(q.c)}" />`:`<path d="M${X(q.c)+L} ${Y(o.s+.05)} A${L} ${L} 0 0 0 ${X(q.c)} ${Y(o.s+.05)-L}"/>`}
  const dim=(a,b,c,d)=>s+=`<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" marker-start="url(#m)" marker-end="url(#m)"/>`;dim(X(0),Y(12.42),X(9),Y(12.42));dim(X(-.55),Y(0),X(-.55),Y(12));
  const pill=(x,y,t,rot='')=>{s+=`<g transform="translate(${x} ${y}) ${rot}"><rect x="-44" y="-18" width="88" height="36" rx="10" fill="#fffaf0"/><text y="8" font-size="24" font-weight="700" text-anchor="middle">${t}</text></g>`};pill(X(4.5),Y(12.42),'9 m');pill(X(-.55),Y(6),'12 m','rotate(-90)');
  const el=document.createElement('div');el.style.cssText='position:absolute;left:0;top:0';el.innerHTML=`<svg width="${w}" height="${h}" font-family="Segoe UI,Arial" fill="${C}"><defs><marker id="m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${C}" stroke="none"/></marker></defs><style>svg>path{fill:none;stroke:#8a4f27;stroke-width:3;stroke-dasharray:8 6}line{stroke:${C};stroke-width:3}</style>${s}</svg>`;document.body.append(el)}
 const g=R.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''};
window.glb=async()=>{const b=await new GLTFExporter().parseAsync(build(),{binary:true});let s='';const u=new Uint8Array(b);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)};
