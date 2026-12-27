import * as THREE from 'three';
// The five family members, built as smooth implicit surfaces and skinned to one shared skeleton.
// Units are metres, y is up, characters face +z. "L" is the character's own left (+x).
const V=(x,y,z)=>new THREE.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k);
const ell=(x,y,z,a,b,c,p,q,r)=>{x-=a;y-=b;z-=c;const u=x/p,v=y/q,w=z/r,k=Math.sqrt(u*u+v*v+w*w);if(k<1e-6)return-Math.min(p,q,r);const X=u/p,Y=v/q,Z=w/r;return k*(k-1)/Math.sqrt(X*X+Y*Y+Z*Z)};
const kap=(x,y,z,A,B,ra,rb=ra)=>{const bx=B[0]-A[0],by=B[1]-A[1],bz=B[2]-A[2],t=cl(((x-A[0])*bx+(y-A[1])*by+(z-A[2])*bz)/(bx*bx+by*by+bz*bz));return Math.hypot(x-A[0]-bx*t,y-A[1]-by*t,z-A[2]-bz*t)-ra-(rb-ra)*t};
// rows: [y, rx, rz, cz]; smooth interpolation of an elliptical cross-section along y
const profil=rows=>{const n=rows.length,f=(y,j)=>{let i=0;while(i<n-2&&y>rows[i+1][0])i++;const a=rows[i],b=rows[i+1],t=cl((y-a[0])/(b[0]-a[0])),p=rows[Math.max(0,i-1)],q=rows[Math.min(n-1,i+2)],h=b[0]-a[0],m0=i?(b[j]-p[j])/(b[0]-p[0])*h:(b[j]-a[j]),m1=i<n-2?(q[j]-a[j])/(q[0]-a[0])*h:(b[j]-a[j]),t2=t*t,t3=t2*t;return(2*t3-3*t2+1)*a[j]+(t3-2*t2+t)*m0+(3*t2-2*t3)*b[j]+(t3-t2)*m1};
 return(x,y,z)=>{const rx=f(y,1),rz=f(y,2),c=f(y,3);return ell(x,0,z,0,0,c,rx,9,rz)}};
// Naive surface nets, then Newton projection and gradient normals
function kulitSdf(f,lo,hi,h){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/h)+2),[nx,ny,nz]=n,g=new Float32Array(nx*ny*nz),id=new Int32Array(nx*ny*nz).fill(-1),P=[],I=[];
 let q=0;for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)g[q++]=f(lo[0]+i*h,lo[1]+j*h,lo[2]+k*h);
 const at=(i,j,k)=>i+nx*(j+ny*k);
 for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){let m=0;const c=[];for(let b=0;b<8;b++){const v=g[at(i+(b&1),j+(b>>1&1),k+(b>>2))];c.push(v);if(v<0)m|=1<<b}if(!m||m===255)continue;let x=0,y=0,z=0,s=0;
  for(let a=0;a<8;a++)for(const e of[1,2,4])if(!(a&e)){const b=a|e;if((c[a]<0)!==(c[b]<0)){const t=c[a]/(c[a]-c[b]);x+=(a&1)+(e===1?t:0);y+=(a>>1&1)+(e===2?t:0);z+=(a>>2)+(e===4?t:0);s++}}
  id[at(i,j,k)]=P.length/3;P.push(lo[0]+(i+x/s)*h,lo[1]+(j+y/s)*h,lo[2]+(k+z/s)*h)}
 for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const a=g[at(i,j,k)]<0;const F=(b,p,q,r,s)=>{if(a===b)return;const w=[id[p],id[q],id[r],id[s]];if(w.some(v=>v<0))return;a?I.push(w[0],w[1],w[2],w[0],w[2],w[3]):I.push(w[0],w[2],w[1],w[0],w[3],w[2])};
  F(g[at(i+1,j,k)]<0,at(i,j-1,k-1),at(i,j,k-1),at(i,j,k),at(i,j-1,k));F(g[at(i,j+1,k)]<0,at(i-1,j,k-1),at(i-1,j,k),at(i,j,k),at(i,j,k-1));F(g[at(i,j,k+1)]<0,at(i-1,j-1,k),at(i,j-1,k),at(i,j,k),at(i-1,j,k))}
 const N=new Float32Array(P.length),e=h*.25;for(let i=0;i<P.length;i+=3){let gx,gy,gz;for(let r=0;r<3;r++){const[x,y,z]=[P[i],P[i+1],P[i+2]];gx=f(x+e,y,z)-f(x-e,y,z);gy=f(x,y+e,z)-f(x,y-e,z);gz=f(x,y,z+e)-f(x,y,z-e);const l=Math.hypot(gx,gy,gz)||1,d=r<2?cl(f(x,y,z)/(l/(2*e)),-h*.5,h*.5):0;gx/=l;gy/=l;gz/=l;P[i]-=gx*d;P[i+1]-=gy*d;P[i+2]-=gz*d}N.set([gx,gy,gz],i)}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('normal',new THREE.BufferAttribute(N,3));G.setIndex(I);return G}
// ---------- materials ----------
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
const hex=c=>{const k=new THREE.Color(c);return`vec3(${k.r.toFixed(4)},${k.g.toFixed(4)},${k.b.toFixed(4)})`};
const garis=(v,p,w)=>`(1.-smoothstep(${w}*.5,${w}*.5+max(fwidth(${v}),.0004),abs(${v}-(${p}))))`;
export const POLA={
 sarung:`float R=.25,a=atan(r.x,r.z)*R,y=r.y;vec3 A=${hex('#2f6b47')},B=${hex('#7d2438')};float ca=smoothstep(-.02,.02,sin(a*6.2832/.098)*.3),cy=smoothstep(-.02,.02,sin(y*6.2832/.098)*.3);c=mix(mix(B,A,ca),mix(B,A,cy),.5);c*=.86+.2*step(.5,abs(ca-cy))*0.+.14*n3(r*vec3(700.,90.,700.));c*=1.-.45*${garis('a','-.07','.004')};`,
 bunga:`float R=.22,a=atan(r.x,r.z)*R;vec2 q=vec2(a,r.y)/vec2(.0987,.092);float ro=floor(q.y);q.x+=mod(ro,2.)*.5;vec2 i=floor(q),f=(fract(q)-.5)*vec2(.0987,.092);float an=atan(f.y,f.x)+i.x*1.7+ro,l=length(f),e=max(fwidth(a),.0006),p=.0195*(.62+.38*abs(cos(an*2.5)));c=mix(c,${hex('#f2dcb8')},1.-smoothstep(p-e,p+e,l));c=mix(c,${hex('#d98836')},1.-smoothstep(.005-e,.005+e,l));`,
 garis:`float s=smoothstep(-.06,.06,sin(r.y*6.2832/.046));c=mix(${hex('#fff3da')},${hex('#f0c04e')},s);`,
 rajut:`c*=.9+.12*sin(atan(r.x,r.z)*150.)*(1.-smoothstep(.3,1.2,fwidth(atan(r.x,r.z)*150.)));`,
 denim:`c*=.8+.34*n3(r*vec3(900.,160.,900.));float fz=step(0.,r.z);c=mix(c,${hex('#d9a964')},fz*.75*(${garis('r.y','.487','.0025')}+(1.-smoothstep(.0012,.0024,abs(length(vec2(abs(r.x)-.135,r.y-.485))-.05)))*step(r.y,.485)));`};
POLA.bungaLengan=POLA.bunga.replace('R=.22','R=.0628').replace(/i\.x\*1\.7/,'mod(i.x,4.)*1.7');
export function bahan(color,o={}){const m=new THREE.MeshPhysicalMaterial({color,roughness:o.kasar??.85,sheen:o.kilau??.6,sheenRoughness:.55,sheenColor:new THREE.Color(o.kilauWarna??color).lerp(new THREE.Color('#fff'),.45),vertexColors:!!o.warnaTitik,side:o.dua?2:0});
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 aRest;varying vec3 vR;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=aRest;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vR;${NOISE}`).replace('#include <color_fragment>',`#include <color_fragment>\n{vec3 r=vR,c=diffuseColor.rgb;${POLA[o.pola]??''}${o.kulit?'':`c*=.985+.03*n3(r*31.);`}diffuseColor.rgb=c;}`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>\n{float F=${(o.serat??420).toFixed(1)},k=${(o.kulit?.03:o.tekstur??.16).toFixed(3)}*(1.-smoothstep(.12,.55,length(fwidth(vR))*F));vec3 q=vR*F;normal=normalize(normal+k*(vec3(n3(q),n3(q+31.7),n3(q+71.3))-.5)*2.);}`)
   .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.4);totalEmissiveRadiance+=diffuseColor.rgb*${o.kulit?'vec3(1.,.42,.28)*.20':'vec3(.09)'}*fr;}`)};
 m.customProgramCacheKey=()=>JSON.stringify([o.pola,o.kulit,o.serat,o.tekstur]);return m}
const polos=(c,r=.4)=>new THREE.MeshStandardMaterial({color:c,roughness:r});
// ---------- hair strands: tapered three-sided tubes along guide curves ----------
function helai(list,color){const P=[],N=[],I=[],C=[],k=new THREE.Color(color),S=5;for(const{pts,r,t}of list){const b=P.length/3;for(let i=0;i<=S;i++){const u=i/S*(pts.length-1),j=Math.min(pts.length-2,Math.floor(u)),p=pts[j].clone().lerp(pts[j+1],u-j),d=pts[j+1].clone().sub(pts[j]).normalize(),x=V(d.y,-d.x,.31).cross(d).normalize(),y=d.clone().cross(x),R=r*(1-Math.pow(i/S,2.2)*.93);for(let a=0;a<3;a++){const n=x.clone().multiplyScalar(Math.cos(a*2.094)).addScaledVector(y,Math.sin(a*2.094));P.push(p.x+n.x*R,p.y+n.y*R,p.z+n.z*R);N.push(n.x,n.y,n.z);const q=(.62+.38*i/S)*(t??1);C.push(k.r*q,k.g*q,k.b*q)}if(i)for(let a=0;a<3;a++){const e=b+(i-1)*3+a,f=b+(i-1)*3+(a+1)%3;I.push(e,f,f+3,e,f+3,e+3)}}}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));G.setAttribute('color',new THREE.Float32BufferAttribute(C,3));G.setIndex(I);return new THREE.Mesh(G,new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.48,sheen:.22,sheenRoughness:.4,sheenColor:new THREE.Color('#6b5a52')}))}
const acak=s=>()=>{s=Math.imul(s^s>>>15,s|1);s^=s+Math.imul(s^s>>>7,s|61);return((s^s>>>14)>>>0)/4294967296};

const KULIT='#efae7f';
// ---------- one description per person ----------
export const KELUARGA={
 darto:{nama:'Pak Darto',h:1.68,kepala:{y:1.452,w:.172,t:.205,d:.178,rahang:.99,ry:-.072},mata:{x:.071,y:.006,r:[.0225,.0290]},alis:{y:.084,p:.038,r:.0105,m:.012},mulut:{y:-.118,w:.036},hidung:{y:-.05,r:.031},telinga:1.12,
  bahu:[.196,1.128],lengan:[.205,.205,.066,.052],tangan:1.08,pinggul:.74,kaki:.078},
 yati:{nama:'Bu Yati',h:1.55,kepala:{y:1.32,w:.150,t:.170,d:.155,rahang:.98,ry:-.05},mata:{x:.064,y:.012,r:[.0225,.0305]},alis:{y:.083,p:.034,r:.0075,m:.010},mulut:{y:-.092,w:.050},hidung:{y:-.05,r:.021},
  bahu:[.150,1.045],lengan:[.180,.175,.062,.060],tangan:.95,pinggul:.70,kaki:.062},
 rini:{nama:'Mbak Rini',h:1.60,kepala:{y:1.385,w:.134,t:.152,d:.142,rahang:.93,ry:-.045},mata:{x:.059,y:.010,r:[.0205,.0275]},alis:{y:.074,p:.030,r:.0068,m:.009},mulut:{y:-.078,w:.043},hidung:{y:-.042,r:.018},
  bahu:[.130,1.105],lengan:[.195,.185,.052,.045],tangan:.9,pinggul:.74,kaki:.066},
 bimo:{nama:'Bimo',h:1.65,kepala:{y:1.365,w:.146,t:.172,d:.152,rahang:.93,ry:-.05},mata:{x:.065,y:.004,r:[.0225,.0300]},alis:{y:.078,p:.036,r:.0095,m:.010},mulut:{y:-.092,w:.050},hidung:{y:-.048,r:.021},telinga:1,
  bahu:[.145,1.062],lengan:[.200,.190,.062,.052],tangan:.98,pinggul:.70,kaki:.078},
 cici:{nama:'Cici',h:1.15,kepala:{y:.955,w:.134,t:.148,d:.138,rahang:.97,ry:-.045},mata:{x:.059,y:.006,r:[.0220,.0280]},alis:{y:.073,p:.029,r:.0066,m:.009},mulut:{y:-.082,w:.043},hidung:{y:-.045,r:.0185},
  bahu:[.100,.700],lengan:[.122,.115,.045,.040],tangan:.80,pinggul:.47,kaki:.067}};

export function tokoh(id,opt={}){
 const o=KELUARGA[id],G=new THREE.Group();G.name=o.nama;const K=o.kepala,Hc=K.y,[bx,by]=o.bahu,[la,lb,ra,rb]=o.lengan,hip=o.pinggul,dagu=Hc-K.t*.94;
 // ----- skeleton -----
 const B={},tl=(n,p,x,y,z)=>{const b=new THREE.Bone();b.name=n;B[n]=b;b.rest=V(x,y,z);b.position.copy(b.rest);if(p){b.position.sub(B[p].rest);B[p].add(b)}else G.add(b);return b};
 const ang=.22,dx=Math.sin(ang),dy=-Math.cos(ang);
 tl('pinggul',0,0,hip,0);tl('perut','pinggul',0,hip+(by-hip)*.35,0);tl('dada','perut',0,hip+(by-hip)*.7,0);tl('leher','dada',0,by+.02,0);tl('kepala','leher',0,dagu+.035,0);
 for(const[s,q]of[['L',1],['R',-1]]){tl('lengan'+s,'dada',q*bx,by,0);tl('siku'+s,'lengan'+s,q*(bx+dx*la),by+dy*la,0);tl('tangan'+s,'siku'+s,q*(bx+dx*(la+lb)),by+dy*(la+lb),0);tl('paha'+s,'pinggul',q*o.kaki,hip-.02,0);tl('lutut'+s,'paha'+s,q*o.kaki,hip*.52,0);tl('kaki'+s,'lutut'+s,q*o.kaki,.075,0)}
 const names=Object.keys(B),ix=Object.fromEntries(names.map((n,i)=>[n,i]));G.updateMatrixWorld(true);const sk=new THREE.Skeleton(names.map(n=>B[n]));
 const pasang=(geo,m,w,rest)=>{const p=geo.attributes.position,n=p.count,si=new Uint16Array(n*4),sw=new Float32Array(n*4),R=new Float32Array(n*3);for(let i=0;i<n;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);let W=Object.entries(w(x,y,z)).filter(e=>e[1]>.002).sort((a,b)=>b[1]-a[1]).slice(0,4),t=W.reduce((a,e)=>a+e[1],0);W.forEach(([k,v],j)=>{si[i*4+j]=ix[k];sw[i*4+j]=v/t});const r=rest?rest(x,y,z):[x,y,z];R.set(r,i*3)}
  geo.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));geo.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));geo.setAttribute('aRest',new THREE.BufferAttribute(R,3));const M=new THREE.SkinnedMesh(geo,m);M.castShadow=M.receiveShadow=true;M.frustumCulled=false;G.add(M);M.bind(sk,new THREE.Matrix4());return M};
 const wBadan=(x,y)=>{const a=ss(hip,hip+(by-hip)*.45,y),b=ss(hip+(by-hip)*.45,hip+(by-hip)*.85,y);return{pinggul:1-a,perut:a*(1-b),dada:a*b}};
 const wRok=(x,y)=>{if(y>hip)return wBadan(x,y);const t=ss(hip,hip*.45,y)*.8,s=ss(-.12,.12,x);return{pinggul:1-t,pahaL:t*s,pahaR:t*(1-s)}};
 const wLeher=(x,y,z)=>{const a=ss(dagu-.02,dagu+.05,y);return{kepala:a,dada:1-a}};
 const arm=q=>{const s=q>0?'L':'R';return{s,lok:(x,y,z)=>{const X=x*q-bx,Y=y-by;return[X*-dy+Y*dx,X*dx+Y*dy,z]},w:(x,y)=>{const t=(x*q-bx)*dx+(y-by)*dy,a=ss(-.045,.035,t),b=ss(la-.045,la+.045,t),c=ss(la+lb-.02,la+lb+.012,t);return{dada:1-a,['lengan'+s]:a*(1-b),['siku'+s]:a*b*(1-c),['tangan'+s]:a*b*c}}}};
 const mk=(f,lo,hi,h,m,w,r)=>pasang(kulitSdf(f,lo,hi,h),m,w,r);
 const mKulit=bahan(KULIT,{kulit:1,kasar:.52,kilau:.35,kilauWarna:'#ffb48a'}),mKulitW=bahan('#ffffff',{kulit:1,kasar:.52,kilau:.35,kilauWarna:'#ffb48a',warnaTitik:1});

 // ----- head -----
 const kep=new THREE.Group();kep.position.set(0,Hc,0).sub(B.kepala.rest);B.kepala.add(kep);
 const berjilbab=id==='yati'||id==='rini'||id==='cici';
 const dasar=(x,y,z)=>{let d=ell(x,y,z,0,.012,-.008,K.w*.985,K.t*.965,K.d);d=smin(d,ell(x,y,z,0,K.ry,.012,K.w*K.rahang,K.t*.66,K.d*.88),.07);const X=Math.sqrt(x*x+.0009);return smin(d,ell(X,y,z,K.w*(berjilbab?.40:.48),K.ry*1.05,K.d*.56,.060,.052,.05),.06)};
 const zAt=(f,x,y)=>{let z=.32;while(z>0&&f(x,y,z)>0)z-=.004;let a=z,b=z+.004;for(let i=0;i<12;i++){const m=(a+b)/2;f(x,y,m)>0?b=m:a=m}return a};
 const zh=zAt(dasar,0,o.hidung.y),hr=o.hidung.r,tr=o.telinga;
 const fk=(x,y,z)=>{let d=dasar(x,y,z);d=smin(d,ell(x,y,z,0,o.hidung.y,zh+hr*.10,hr*.92,hr*.76,hr*.80),.016);if(id==='darto')d=smin(d,ell(Math.abs(x),y,z,hr*.85,o.hidung.y-.006,zh-.002,.014,.012,.014),.014);
  if(tr){const X=Math.abs(x),ex=K.w+.022*tr;let e=ell(X,y,z,ex,-.018,-.016,.036*tr,.050*tr,.021);e=smax(e,-ell(X,y,z,ex+.003,-.016,.008,.021*tr,.033*tr,.0125),.012);d=smin(d,e,.018)}return d};
 const gk=kulitSdf(fk,[-.25,-.235,-.21],[.25,.235,.26],.0052);
 {const p=gk.attributes.position,C=new Float32Array(p.count*3),b=new THREE.Color(KULIT),pip=new THREE.Color('#e5795a'),gel=new THREE.Color('#d98a58'),t=new THREE.Color(),cip=new THREE.Color({yati:'#a8781f',rini:'#4c6a55',cici:'#b0586b'}[id]??KULIT);
  for(let i=0;i<p.count;i++){const x=Math.abs(p.getX(i)),y=p.getY(i),z=p.getZ(i),g=(a,b,s)=>Math.exp(-((x-a)**2+(y-b)**2)/(s*s));t.copy(b);if(z>0){t.lerp(pip,.42*g(o.mata.x*1.32,o.hidung.y-.012,.034));t.lerp(pip,.30*g(0,o.hidung.y,hr*.9));t.lerp(gel,.30*g(o.mata.x,o.mata.y+.004,.036))}if(tr&&x>K.w*1.0)t.lerp(pip,.28*ss(K.w,K.w+.03,x));if(berjilbab){const u=y-(K.t*.70-.35*x);if(u>0)t.lerp(cip,ss(0,.004,u))}C.set([t.r,t.g,t.b],i*3)}gk.setAttribute('color',new THREE.BufferAttribute(C,3));gk.setAttribute('aRest',p.clone())}
 const T=(g,m,p=kep)=>{const a=new THREE.Mesh(g,m);a.castShadow=a.receiveShadow=true;p.add(a);return a};T(gk,mKulitW);
 // face depth table for anything drawn on the skin
 const ZN=61,ZT=new Float32Array(ZN*ZN),zx=.13,zy0=-.18,zy1=.15;for(let j=0;j<ZN;j++)for(let i=0;i<ZN;i++)ZT[j*ZN+i]=zAt(fk,(i/(ZN-1)*2-1)*zx,zy0+(zy1-zy0)*j/(ZN-1));
 const Z=(x,y)=>{const u=cl((x/zx+1)/2)*(ZN-1),v=cl((y-zy0)/(zy1-zy0))*(ZN-1),i=Math.min(ZN-2,u|0),j=Math.min(ZN-2,v|0),a=u-i,b=v-j,q=j*ZN+i;return(ZT[q]*(1-a)+ZT[q+1]*a)*(1-b)+(ZT[q+ZN]*(1-a)+ZT[q+ZN+1]*a)*b};
 // eyes with rotating lids
 const wajah={mata:[],alis:[]},bola=new THREE.SphereGeometry(1,40,28),[ex,ey]=o.mata.r;
 for(const q of[-1,1]){const x=q*o.mata.x,y=o.mata.y,g=new THREE.Group();g.position.set(x,y,Z(x,y)-.0035);const nx=(Z(x+.012,y)-Z(x-.012,y))/.024,ny=(Z(x,y+.012)-Z(x,y-.012))/.024;g.rotation.set(Math.atan(ny)*.7,-Math.atan(nx)*.8,0,'YXZ');kep.add(g);
  const s=T(bola,polos('#fffdf8',.25),g);s.scale.set(ex,ey,.0095);const ir=new THREE.Group();g.add(ir);const p=T(bola,new THREE.MeshBasicMaterial({color:'#0d0807'}),ir);p.scale.set(ex*.90,ey*.96,.0092);p.position.z=.0022;
  const kl=(a,b,r,k)=>{const c=T(bola,new THREE.MeshBasicMaterial({color:new THREE.Color(k,k,k)}),ir);c.castShadow=false;c.scale.set(ex*r,ey*r*1.05,.0012);c.position.set(ex*a,ey*b,.0104);return c};const kilau=[kl(.26,.42,.20,1),kl(-.24,-.40,.10,.55)];
  const kg=new THREE.Group();kg.scale.set(ex*1.09,ey*1.07,.0150);g.add(kg);const kt=(k)=>{const c=T(new THREE.SphereGeometry(1,40,20,0,Math.PI*2,0,Math.PI/2),new THREE.MeshStandardMaterial({color:'#e39a66',roughness:.55,side:2}),kg);return c},a=kt(),b=kt();
  wajah.mata.push({g,ir,kilau,atas:a,bawah:b,q})}
 // eyebrows made of short hairs
 {const R=acak(7);for(const q of[-1,1]){const g=new THREE.Group();kep.add(g);const cx=q*o.mata.x*1.03,cy=o.alis.y+o.mata.y*.3,L=[],{p,r,m}=o.alis,W=id==='darto'?'#1a1412':'#231a18',cz=Z(cx,cy);g.position.set(cx,cy,cz);
  const kv=[];for(let i=0;i<=8;i++){const u=i/4-1,x=u*p,y=m*(1-u*u)-(u*q>0?.006*u*u:.001);kv.push(V(x,y,Z(cx+x,cy+y)-cz+.002))}
  const c=new THREE.CatmullRomCurve3(kv),tg=new THREE.TubeGeometry(c,28,1,10),P=tg.attributes.position;for(let i=0;i<=28;i++){const pc=c.getPointAt(i/28),u=i/14-1,k=r*Math.pow(Math.max(.02,1-Math.pow(Math.abs(u),3.2)),.5);for(let j=0;j<=10;j++){const n=i*11+j;P.setXYZ(n,pc.x+(P.getX(n)-pc.x)*k,pc.y+(P.getY(n)-pc.y)*k,pc.z+(P.getZ(n)-pc.z)*k*.55)}}tg.computeVertexNormals();T(tg,polos(W,.8),g);
  for(let i=0;i<260;i++){const u=R()*2-1,pc=c.getPointAt((u+1)/2),k=r*Math.sqrt(Math.max(0,1-Math.abs(u)**3)),v=(R()*2-1),a=V(pc.x,pc.y+v*k*.9,pc.z+Math.sqrt(1-v*v)*k*.5),d=V(q*.010,v*.003+.002,.0008);L.push({pts:[a,a.clone().addScaledVector(d,.5),a.clone().add(d).add(V(0,-.0008,-.0008))],r:.0008,t:.8+R()*.5})}g.add(helai(L,W));wajah.alis.push({g,q,y:cy})}}
 // mouth, redrawn on the skin from {buka, lebar, senyum, bulat}
 {const nu=29,nv=9,g=new THREE.BufferGeometry(),P=new Float32Array(nu*nv*3),C=new Float32Array(nu*nv*3),I=[],col=['#a34a3a','#f7f0e6','#fffaf2','#6d2320','#4c1715','#5b1b18','#c9594f','#d0665a','#a84f3e'].map(c=>new THREE.Color(c));for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const k=col[j];C.set([k.r,k.g,k.b],(j*nu+i)*3);if(i<nu-1&&j<nv-1){const a=j*nu+i;I.push(a,a+nu,a+1,a+1,a+nu,a+nu+1)}}
  g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setIndex(I);const M=T(g,new THREE.MeshBasicMaterial({vertexColors:true,side:2}));M.material=new THREE.MeshStandardMaterial({vertexColors:true,side:2,roughness:.6});M.castShadow=false;M.frustumCulled=false;
  const lp=[],bib=new THREE.MeshStandardMaterial({color:'#8f4030',roughness:.6});const S=10,nt=nu*2,lg=new THREE.BufferGeometry(),LP=new Float32Array(nt*S*3),LI=[];for(let i=0;i<nt;i++)for(let j=0;j<S;j++){const a=i*S+j,b=i*S+(j+1)%S,c=((i+1)%nt)*S+j,d=((i+1)%nt)*S+(j+1)%S;LI.push(a,c,b,b,c,d)}lg.setAttribute('position',new THREE.BufferAttribute(LP,3));lg.setIndex(LI);const LM=T(lg,bib);LM.frustumCulled=false;LM.castShadow=false;
  wajah.mulut=({buka=0,lebar=1,senyum=1,bulat=0,geser=0}={})=>{const w=o.mulut.w*lebar*(1-bulat*.45),y0=o.mulut.y,up=[],lo=[];for(let i=0;i<nu;i++){const u=i/(nu-1)*2-1,x=u*w+geser,e=Math.pow(Math.max(0,1-u*u),bulat>.4?.5:.75),b=y0+senyum*o.mulut.w*.27*(u*u-.35)*(1-bulat*.6);up.push([x,b+buka*.010*e*(1+bulat)]);lo.push([x,b-buka*o.mulut.w*.88*e])}
   for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const t=[0,.05,.26,.30,.45,.62,.66,.92,1][j],x=up[i][0],y=up[i][1]*(1-t)+lo[i][1]*t;P.set([x,y,Z(x,y)+.0010],(j*nu+i)*3)}g.attributes.position.needsUpdate=true;M.visible=buka>.03;g.computeVertexNormals();
   for(let i=0;i<nt;i++){const top=i<nu,k=top?i:nt-1-i,[x,y]=top?up[k]:lo[k],u=k/(nu-1)*2-1,th=(.0021+.0006*(1-u*u));for(let j=0;j<S;j++){const a=j/S*6.2832;LP.set([x,y+Math.cos(a)*th,Z(x,y)+.0006+Math.sin(a)*th*.8],(i*S+j)*3)}}lg.attributes.position.needsUpdate=true;lg.computeVertexNormals()}}
 // blink and gaze: tutup 0..1, x/y -1..1
 wajah.tatap=(x=0,y=0)=>wajah.mata.forEach(m=>m.ir.position.set(x*ex*.15-m.q*ex*.10,y*ey*.10,0));
 wajah.kedip=(a=0,b=0)=>wajah.mata.forEach(m=>{m.atas.rotation.x=-1.72+a*2.62;m.bawah.rotation.x=Math.PI+1.72-(a*a*.45+b*.75);m.kilau[0].visible=a<.3;m.kilau[1].visible=a<.7&&b<.3});
 wajah.alisAtur=(naik=0,miring=0)=>wajah.alis.forEach(a=>{a.g.position.y=a.y+naik*.016;a.g.rotation.z=-a.q*miring*.45});
 wajah.kedip(0);wajah.tatap(0,0);wajah.mulut({});wajah.alisAtur(0,.12);

 // ----- neck and hands -----
 const nr=id==='darto'?.078:id==='cici'?.05:.056;mk((x,y,z)=>smax(kap(x,y,z,[0,by-.04,-.012],[0,Hc-K.t*.5,-.004],nr*1.12,nr*.95),-1,.01),[-.13,by-.13,-.13],[.13,Hc,.12],.009,mKulit,wLeher);
 const tgn=o.tangan,hx=.94*tgn;
 // finger sets in palm space: -y along the fingers, +z palm side, +x thumb side (mirrored later)
 const jari={santai:[[.034,.40,.35],[.012,.45,.45],[-.010,.5,.5],[-.030,.6,.55]],genggam:[[.032,1.5,1.55],[.011,1.55,1.6],[-.010,1.55,1.6],[-.030,1.6,1.6]],tunjuk:[[.032,.05,.08],[.011,1.5,1.6],[-.010,1.55,1.6],[-.030,1.6,1.6]],buka:[[.036,.05,.1],[.013,.05,.1],[-.011,.05,.12],[-.033,.1,.12]]},jl=[.040,.044,.041,.033];
 const buatTangan=(q,pose)=>{const s=q>0?'L':'R',a=arm(q),c=la+lb,seg=[];jari[pose].forEach(([x,b1,b2],i)=>{const L=jl[i],sp=pose==='buka'?x*4.2:x*.9,A=[x,-.062,0],Bq=[x+Math.sin(sp)*L*.55,-.062-Math.cos(b1)*L*.62,Math.sin(b1)*L*.62],D=[Bq[0]+Math.sin(sp)*L*.4,Bq[1]-Math.cos(b1+b2)*L*.55,Bq[2]+Math.sin(b1+b2)*L*.55];seg.push([A,Bq,i===3?.0098:.0112],[Bq,D,i===3?.0092:.0104])});
  const tb=pose==='genggam'||pose==='tunjuk'?[[.030,-.022,.010],[.040,-.046,.028],[.012,-.060,.042]]:pose==='buka'?[[.030,-.02,.004],[.056,-.038,.008],[.070,-.058,.008]]:[[.030,-.020,.006],[.046,-.044,.016],[.044,-.068,.024]];seg.push([tb[0],tb[1],.0145],[tb[1],tb[2],.0122]);
  // the palm faces the body at rest: palm-space (x,y,z) -> arm-local
  const f=(x,y,z)=>{const p=a.lok(x,y,z),X=p[2]/tgn,yy=-(p[1]-c)/tgn,Zz=-p[0]/tgn;let d=ell(X,yy,Zz,.001,-.036,0,.043,.042,.021);d=smin(d,kap(X,yy,Zz,[0,.05,0],[0,-.01,0],rb/tgn*.62,.027),.03);for(const[A,Bb,r]of seg)d=smin(d,kap(X,yy,Zz,A,Bb,r*1.05,r*.96),.0075);return d*tgn};
  const e=B['tangan'+s].rest,R=.135*tgn,m=mk(f,[e.x-R,e.y-R*1.05,-R*.75],[e.x+R,e.y+R*.55,R*.75],.0042,mKulit,a.w,a.lok);m.visible=pose==='santai';return m};
 const tangan={L:{},R:{}};for(const q of[1,-1])for(const p of opt.pose??['santai','genggam','tunjuk','buka'])tangan[q>0?'L':'R'][p]=buatTangan(q,p);
 const aturTangan=(s,p)=>{for(const k in tangan[s])tangan[s][k].visible=k===p};

 // ----- clothes helpers -----
 const lenganBaju=(m,r1,r2,uj,ext={})=>{for(const q of[1,-1]){const a=arm(q),c=la+lb-uj,sB=[0,-.01,0],f=(x,y,z)=>{const[X,Y,Zz]=a.lok(x,y,z),t=-Y*-1;let d=kap(X,t,Zz,[0,-.0,0],[0,la,0],r1,(r1+r2)*.5);d=smin(d,kap(X,t,Zz,[0,la,0],[0,c,0],(r1+r2)*.5,r2),.03);const lip=.0035*Math.sin(t*95+X*30)*Math.exp(-(((t-la)/.05)**2))+.0028*Math.sin(t*120+Zz*25)*Math.exp(-(((t-c+.03)/.03)**2));d+=lip;d=smax(d,t-c,.008);if(ext.manset){d=smin(d,smax(Math.hypot(X,Zz)-r2*.86,Math.abs(t-c-.004)-.019,.008),.007)}return d};
   const e=B['tangan'+a.s].rest,S=[q*bx,by,0],R=r1+.03;mk(f,[Math.min(S[0],e.x)-R,e.y-.02,-R],[Math.max(S[0],e.x)+R,by+R,R],.0075,m,a.w,(x,y,z)=>{const p=a.lok(x,y,z);return[p[0],p[1],p[2]]})}};
 const celana=(m,rt,rb2,yb,lip,wz=1)=>{const kk=o.kaki,f=(x,y,z)=>{const X=Math.abs(x),t=cl((hip-y)/(hip-yb)),r=rt+(rb2-rt)*t;let d=ell(X-kk,0,z,0,0,0,r,9,r*wz);d+=.0026*Math.sin(y*70+x*40)*Math.exp(-(((y-yb-.05)/.05)**2));const pg=ell(x,y,z,0,hip+.0,0,kk+rt*.96,.13,rt*1.12*wz);d=smin(smax(d,y-hip-.02,.02),pg,.035);d=smax(d,yb-y,.006);if(lip)d=smin(d,smax(ell(X-kk,0,z,0,0,0,rb2+.0055,9,rb2*wz+.0055),Math.abs(y-yb-.022)-.021,.006),.002);return d};
  const L=kk+rt+.04;return mk(f,[-L,yb-.02,-rt*1.3-.04],[L,hip+.16,rt*1.3+.04],.0085,m,(x,y)=>{const a=ss(hip+.03,hip-.09,y),s=ss(-.022,.022,x),b=ss(hip*.52+.05,hip*.52-.05,y);return{pinggul:1-a,pahaL:a*s*(1-b),pahaR:a*(1-s)*(1-b),lututL:a*s*b,lututR:a*(1-s)*b}})};
 const wKaki=q=>()=>({['kaki'+(q>0?'L':'R')]:1});
 const kakiTelanjang=(sk1,tipe,wSol)=>{const u=o.h>1.3?1:.76;for(const q of[1,-1]){const x0=q*o.kaki,w=wKaki(q),loc=(x,y,z)=>[(x-x0)*q/u,y/u,z/u];
   mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z);let d=smin(ell(X,Y,Zz,0,.045,.022,.040,.034,.082),kap(X,Y,Zz,[0,.06,-.02],[0,.24,-.012],.036,.044),.04);d=smax(d,.022-Y,.006);[[-.026,.104,.0165],[-.006,.113,.0125],[.010,.109,.0118],[.024,.101,.011],[.036,.090,.0102]].forEach(([a,b,r])=>{d=smin(d,ell(X,Y,Zz,a,.033,b,r,r*.92,r*1.5),.008)});return d*u},[x0-.075*u,.012,-.095*u],[x0+.075*u,.26*u,.145*u],.0052,mKulit,w);
   mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z),wd=.049+.008*ss(-.02,.07,Zz)-.0;return smax(Math.max(ell(X,0,Zz,.004,0,.022,wd,9,.118)),Math.abs(Y-.0125)-.0115,.006)*u},[x0-.075*u,-.004,-.12*u],[x0+.075*u,.035*u,.16*u],.005,bahan(wSol,{kasar:.7,kilau:.1,tekstur:.05}),w);
   if(tipe==='slide')mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z);let d=ell(X,Y,Zz,.003,.012,.045,.058,.068,.30);d=smax(d,Math.abs(Zz-.050+Y*.25)-.034,.006);return smax(d,.012-Y,.004)*u},[x0-.075*u,.0,-.02],[x0+.075*u,.10*u,.13*u],.0042,bahan(sk1,{kasar:.65,kilau:.15,tekstur:.05}),w);
   else for(const e of[-1,1]){const c=new THREE.CatmullRomCurve3([[-.016,.052,.088],[-.012+e*.020,.068,.062],[.002+e*.040,.058,.030],[.004+e*.048,.022,.004]].map(p=>V(x0+p[0]*q*u,p[1]*u,p[2]*u))),g=new THREE.TubeGeometry(c,18,.0068*u,10);pasang(g,polos(sk1,.6),w)}}};
 const sepatu=(tipe)=>{const u=o.h>1.3?.98:.80;for(const q of[1,-1]){const x0=q*o.kaki,w=wKaki(q),loc=(x,y,z)=>[(x-x0)*q/u,y/u,z/u],bb=[[x0-.08*u,-.006,-.12*u],[x0+.08*u,.16*u,.16*u]];
   const sp=(X,Y,Zz)=>{let d=smin(ell(X,Y,Zz,0,.034,.058,.050,.040,.076),ell(X,Y,Zz,0,.045,-.030,.043,.052,.060),.05);return d};
   if(tipe==='loafer'){mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z);let d=smax(sp(X,Y,Zz),.012-Y,.006);d=smax(d,-ell(X,Y,Zz,0,.092,-.012,.032,.036,.052),.006);const l=smax(Math.abs(sp(X,Y,Zz)-.002)-.003,Math.abs(Zz-.045)-.016,.004);return Math.min(d,smax(l,.045-Y,.004))*u},...bb,.005,bahan('#f6efe3',{kasar:.55,kilau:.2,tekstur:.04}),w);mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z);return smax(sp(X,.034,Zz)-.004,Math.abs(Y-.009)-.008,.004)*u},...bb,.005,bahan('#a88a68',{kilau:.1}),w);mk((x,y,z)=>kap(x,y,z,[x0,.05,-.018],[x0,.2,-.012],.034),[x0-.05,.03,-.07],[x0+.05,.25,.05],.008,mKulit,w)}
   else{mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z);return smin(smax(sp(X,Y,Zz),.02-Y,.004),smax(ell(X,0,Zz,0,0,-.030,.041,9,.054),Math.abs(Y-.075)-.03,.01),.01)*u},...bb,.0048,bahan('#cc3b35',{kasar:.8}),w);mk((x,y,z)=>{const[X,Y,Zz]=loc(x,y,z),t=smax(sp(X,Y,Zz)-.0035,.088-Zz+Y*.35,.006);return Math.min(smax(sp(X,.036,Zz)-.005,Math.abs(Y-.0135)-.013,.005),t)*u},...bb,.0048,bahan('#fbf6ec',{kasar:.6,kilau:.2,tekstur:.04}),w);
    for(let i=0;i<3;i++){const zz=.066-i*.022,yy=.070+i*.010,c=new THREE.QuadraticBezierCurve3(V(x0-.024*u,(yy-.008)*u,zz*u),V(x0,(yy+.012)*u,(zz+.002)*u),V(x0+.024*u,(yy-.008)*u,zz*u));pasang(new THREE.TubeGeometry(c,12,.0042*u,8),polos('#fffaf0',.7),w)}}}};
 // headscarf: solid shell around the head with a carved face opening and a draped collar
 const jilbab=(m,c)=>{const fw=K.w*c.fw,fh=K.t*c.fh,fc=Hc+c.fc,col=profil(c.kerah),ya=c.bawah,f=(x,y,z)=>{const hy=y-Hc;let d=ell(x,hy,z,0,.016,-.020,K.w+c.tebal,K.t*.965+c.tebal,K.d+c.tebal+.002);let k=col(x,y,z);k=smax(k,y-(dagu+.055),.05);const bw=ya+c.naik*Math.pow(Math.abs(x)/.2,1.5)+(z<0?c.belakang*ss(0,-.1,z):0);k=smax(k,bw-y,.012);
   const pl=Math.hypot(x*.82,y-(dagu+.085)),ms=ss(dagu+.05,dagu-.02,y)*ss(-.03,.05,z),lipat=Math.sin(pl*c.lipat+x*9)*.0060*ms+Math.sin(pl*c.lipat*.53+1.3-x*14)*.0045*ms;d=smin(d,k,.055)+lipat;d+=.0022*Math.sin(Math.atan2(x,hy+.02)*7+z*26)*ss(.02,-.06,z);
   const o2=Math.hypot(x/fw,(y-fc)/fh),lb=(o2-1)*Math.min(fw,fh);d-=.0075*Math.exp(-(((lb-.010)/.012)**2))*ss(0,.03,z);const cv=smax(lb,-.012-z,.02);return smax(d,-cv,.010)};
  const R=c.lebar;mk(f,[-R,ya-.03,-.24],[R,Hc+K.t+.07,.27],.0068,m,(x,y,z)=>{const a=ss(dagu-.045,dagu+.045,y);return{kepala:a,dada:1-a}})};

 const badan=(rows,lo,hi,m,w,ext,h=.0085)=>{const p=profil(rows),mx=Math.max(...rows.map(r=>r[1]))+.035,mz=Math.max(...rows.map(r=>r[2]+Math.abs(r[3])))+.05,f=(x,y,z)=>{let d=smax(p(x,y,z),smax(lo-y,y-hi,.02),.030);return ext?ext(d,x,y,z):d};mk(f,[-mx,lo-.02,-mz],[mx,hi+.03,mz],h,m,w);return p};

 // ----- outfits -----
 if(id==='darto'){
  const T0=[[.66,.205,.165,.010],[.755,.228,.196,.022],[.86,.246,.215,.030],[.96,.236,.200,.022],[1.06,.218,.162,.004],[1.14,.196,.132,-.004],[1.20,.138,.105,-.008],[1.26,.080,.080,-.008]],p=profil(T0);
  mk((x,y,z)=>smax(p(x,y,z),smax(.92-y,y-1.27,.02),.02),[-.26,.88,-.2],[.26,1.29,.21],.0085,mKulit,wBadan);
  for(const q of[1,-1]){const a=arm(q),f=(x,y,z)=>{const[X,Y,Zz]=a.lok(x,y,z);let d=ell(X,Y,Zz,0,.016,0,.066,.078,.066);d=smin(d,kap(X,Y,Zz,[0,0,0],[0,la,0],ra,ra*.84),.03);d=smin(d,kap(X,Y,Zz,[0,la,0],[0,la+.07,0],ra*.86,ra*.82),.03);return smin(d,kap(X,Y,Zz,[0,la+.05,0],[0,la+lb-.004,0],ra*.82,rb*.72),.03)},e=B['tangan'+a.s].rest;mk(f,[Math.min(q*bx,e.x)-.1,e.y-.06,-.1],[Math.max(q*bx,e.x)+.1,by+.1,.1],.0075,mKulit,a.w)}
  badan(T0,.70,1.262,bahan('#f7f2e8',{serat:520,tekstur:.12}),wBadan,(d,x,y,z)=>{d-=.0065;d+=.0022*Math.sin(y*42+x*16+z*9)*ss(1.02,.8,y);const X=Math.abs(x);d=smax(d,-ell(x,y,z,0,1.262,.11,.094,.118,.17),.006);d=smax(d,-ell(x,y,z,0,1.275,-.12,.10,.12,.15),.006);const e=Math.hypot((X-.250)/.090,(y-1.135)/.145);return smax(d,-(e-1)*.09,.006)},.0075);
  badan([[.10,.236,.190,.010],[.30,.240,.196,.012],[.55,.246,.205,.016],[.70,.247,.207,.020],[.80,.250,.216,.026]],.115,.790,bahan('#ffffff',{pola:'sarung',serat:600,tekstur:.14}),wRok,(d,x,y,z)=>{const a=Math.atan2(x,z);d+=.0016*Math.sin(a*9)*ss(.6,.12,y);d-=.0085*ss(.712,.722,y);d-=.006*ss(-.34,-.28,a)*ss(.0,-.28,a)*(z>0?1:0);return d});
  kakiTelanjang('#4c2f22','jepit','#6b4630');
 }
 if(id==='yati'){
  badan([[.08,.246,.200,0],[.25,.236,.190,0],[.50,.216,.172,.004],[.75,.202,.162,.008],[.92,.196,.156,.006],[1.03,.184,.138,0],[1.12,.120,.095,-.005]],.095,1.12,bahan('#8c587a',{pola:'bunga',serat:480}),wRok,(d,x,y,z)=>{const a=Math.atan2(x,z);d+=.0042*Math.sin(a*10+.6)*ss(.62,.1,y);return d});
  lenganBaju(bahan('#8c587a',{pola:'bungaLengan',serat:480}),.067,.061,.030);
  jilbab(bahan('#d9a83a',{serat:560,tekstur:.10}),{fw:.93,fh:.90,fc:-.018,tebal:.031,lebar:.27,lipat:88,bawah:.965,naik:.12,belakang:.03,kerah:[[.90,.205,.200,.012],[1.00,.212,.192,.010],[1.08,.205,.165,.004],[1.15,.165,.135,0],[1.22,.140,.135,0],[1.32,.150,.140,0]]});
  kakiTelanjang('#5a3524','slide','#6b4630');
 }
 if(id==='rini'){
  badan([[.66,.140,.105,0],[.85,.136,.104,.004],[1.0,.140,.106,.002],[1.10,.136,.092,-.002],[1.18,.085,.070,-.006]],.70,1.18,bahan('#fbf7ee',{serat:520}),wBadan);
  const mc=bahan('#8aa57d',{pola:'rajut',serat:300,tekstur:.26});
  badan([[.66,.168,.128,0],[.80,.160,.124,.002],[.95,.156,.122,.004],[1.08,.154,.110,0],[1.15,.112,.088,-.004],[1.20,.07,.07,-.006]],.690,1.17,mc,wBadan,(d,x,y,z)=>{d-=.0045*ss(.738,.732,y);d+=.0022*Math.sin(y*50+x*20);const bk=.040+.030*ss(.95,.72,y)*.4+.0*x;if(z>0){const e=Math.abs(x)-bk;d-=.0045*Math.exp(-(((e-.013)/.011)**2));d=smax(d,-e,.007)}return d},.007);
  lenganBaju(mc,.057,.050,.022,{manset:1});for(let i=0;i<4;i++){const y=.735+i*.075,x=.064;const g=new THREE.SphereGeometry(.0085,18,12);g.scale(1,1,.5);g.translate(x,y,.1255-(i>2?.002:0));pasang(g,polos('#6d5138',.5),wBadan)}
  celana(bahan('#dccbb0',{serat:560,tekstur:.10}),.088,.083,.115,0,.98);
  jilbab(bahan('#6f9579',{serat:560,tekstur:.10}),{fw:.93,fh:.90,fc:-.016,tebal:.024,lebar:.23,lipat:96,bawah:1.085,naik:.05,belakang:-.01,kerah:[[1.02,.165,.150,.008],[1.10,.166,.148,.006],[1.16,.152,.132,.002],[1.22,.122,.115,0],[1.28,.120,.118,0],[1.38,.13,.12,0]]});
  sepatu('loafer');
  // round glasses
  const kc=new THREE.Group();kep.add(kc);const mg=polos('#3a2a22',.35),R=.0475,yy=o.mata.y-.004,zz=Z(.03,yy)+.012;for(const q of[-1,1]){const t=T(new THREE.TorusGeometry(R,.0019,10,56),mg,kc);t.position.set(q*.0595,yy,zz-.006);t.rotation.y=q*.22;T(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(q*.106,yy+.008,zz-.016),V(q*.140,yy+.012,zz-.045),V(q*.150,yy+.012,zz-.10)]),12,.0018,8),mg,kc);}T(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(-.0135,yy+.006,zz),V(0,yy+.014,zz+.003),V(.0135,yy+.006,zz)),10,.0018,8),mg,kc);
 }
 if(id==='bimo'){
  const mh=bahan('#e8761f',{serat:430,tekstur:.20});
  badan([[.60,.158,.122,.0],[.66,.172,.134,.002],[.80,.174,.138,.006],[.95,.172,.134,.004],[1.06,.166,.116,0],[1.13,.118,.092,-.004],[1.18,.080,.075,-.006]],.628,1.165,mh,wBadan,(d,x,y,z)=>{d+=.0030*Math.sin(y*46+x*22+z*8)*ss(1.0,.66,y);if(z>0){const X=Math.abs(x),yy=y-.705,wd=.112-Math.max(0,yy-.035)*.62,s=Math.max(X-wd,Math.max(-yy-.02,yy-.105));d-=.0072*ss(.0035,-.0035,s)}const rb1=smax(ell(x,0,z,0,0,.001,.1535,9,.120)+.0009*Math.sin(Math.atan2(x,z)*44),Math.abs(y-.645)-.021,.008);return smin(d,rb1,.006)},.0068);
  lenganBaju(mh,.066,.057,.026,{manset:1});
  // hood: a thick folded collar, open at the front
  mk((x,y,z)=>{const c=1.158-.30*Math.max(0,z)+.10*Math.max(0,-z),rx=.104,rz=.092,q=Math.hypot(x/rx,(z+.006)/rz),r=(q-1)*.097,th=.030+.026*ss(.02,-.10,z);let d=Math.hypot(r*.95,(y-c)*.80)-th;d+=.0024*Math.sin(Math.atan2(x,z)*8+y*40);if(z>0)d=smax(d,-(Math.abs(x)-.004-Math.max(0,y-1.105)*.55),.012);d=smin(d,smax(ell(x,y,z,0,1.12,-.118,.115,.075,.050),y-1.2,.02),.03);return d*.95},[-.19,1.03,-.20],[.19,1.26,.16],.0066,mh,wBadan);
  for(const q of[-1,1]){const c=new THREE.CatmullRomCurve3([V(q*.030,1.105,.123),V(q*.034,1.06,.136),V(q*.035,1.0,.1435),V(q*.036,.955,.1455)]);pasang(new THREE.TubeGeometry(c,20,.0042,10),bahan('#ee8a3c',{serat:700}),wBadan);const g=new THREE.SphereGeometry(.0078,16,12);g.scale(1,1.5,1);g.translate(q*.036,.948,.1455);pasang(g,bahan('#d9691a',{}),wBadan)}
  celana(bahan('#36405c',{serat:560,tekstur:.12}),.090,.082,.115,1,1);kakiTelanjang('#3f6b45','slide','#355c3b');
 }
 if(id==='cici'){
  const mg=bahan('#fff3da',{pola:'garis',serat:560});
  badan([[.44,.122,.100,0],[.56,.120,.102,.004],[.66,.116,.096,.002],[.73,.098,.078,0],[.79,.05,.05,0]],.46,.775,mg,wBadan);lenganBaju(mg,.047,.043,.018);
  const md=bahan('#3f6c9c',{pola:'denim',serat:620,tekstur:.16});
  badan([[.42,.140,.118,.002],[.50,.133,.113,.004],[.60,.127,.109,.006],[.68,.122,.102,.004],[.75,.10,.085,0]],.44,.74,md,wBadan,(d,x,y,z)=>{const X=Math.abs(x),bib=z>0?.668-.0*X:.60,w=.080+.16*ss(.60,.50,y);const top=smax(d,smax(y-bib,X-w,.012),.006),tali=smax(d-.001,smax(Math.abs(X-.064)-.0135,.6-y,.004),.004);return smin(Math.min(top,tali),smax(d-.0045,Math.abs(y-.502)-.013,.004),.004)},.0058);
  for(const q of[-1,1]){const g=new THREE.SphereGeometry(.0125,20,14);g.scale(1,1,.45);g.translate(q*.064,.645,.108);pasang(g,polos('#c98a4a',.4),wBadan)}
  celana(bahan('#3f6c9c',{pola:'denim',serat:620,tekstur:.16}),.079,.075,.092,1,1);sepatu('kets');
  jilbab(bahan('#df8194',{serat:560,tekstur:.10}),{fw:.93,fh:.90,fc:-.018,tebal:.027,lebar:.23,lipat:100,bawah:.690,naik:.07,belakang:.0,kerah:[[.63,.148,.140,.010],[.70,.150,.138,.008],[.75,.142,.124,.004],[.80,.122,.118,0],[.86,.125,.120,0],[.95,.13,.12,0]]});
 }
 // ----- hair -----
 const garisRambut=(x,y,z)=>dasar(x,y,z);
 if(id==='darto'){const f=(x,y,z)=>{let d=dasar(x,y,z)-.013-.006*ss(.10,-.05,z);const X=Math.abs(x);let g=z-(.030+.62*(y-.075)-.10*ss(.03,.13,X)*0-.35*Math.max(0,X-.10));g=smax(g,-(y+.075+.5*Math.max(0,z*-1)*.55),.01);if(true)g=smax(g,-(Math.hypot((z+.010)/.040,(y+.02)/.060)-1)*.04*(X>K.w*.7?1:0)-(X>K.w*.7?0:1),.004);return smax(d,g,.012)};
  const g=kulitSdf(f,[-.21,-.14,-.22],[.21,.245,.16],.006);g.setAttribute('aRest',g.attributes.position.clone());T(g,polos('#1d1716',.75));
  const R=acak(3),L=[],p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<6500;i++){const j=Math.floor(R()*p.count),N=V().fromBufferAttribute(n,j),a=V().fromBufferAttribute(p,j);if(dasar(a.x,a.y,a.z)<.004||a.y<-.035)continue;const fl=V(a.x*2.2+(R()-.5)*.25,-.35-(a.y<.1?.8:0),-1).addScaledVector(N,0);fl.addScaledVector(N,-fl.dot(N)).normalize();const le=.026+R()*.016,b=a.clone().addScaledVector(fl,le*.5).addScaledVector(N,.0045),c=a.clone().addScaledVector(fl,le).addScaledVector(N,.0035);L.push({pts:[a.addScaledVector(N,-.001),b,c],r:.0011,t:.75+R()*.7})}T(helai(L,'#1a1312').geometry,helai([], '#000').material);
  // moustache
  const mg=new THREE.Group();kep.add(mg);const LK=[],y0=o.hidung.y-.040,R2=acak(9);for(const q of[-1,1]){const kv=[[-.004,.000],[.022,.005],[.048,-.004],[.070,-.013],[.088,-.012]].map(([a,b])=>V(q*a,y0+b,Z(q*a,y0+b)+.006)),c=new THREE.CatmullRomCurve3(kv),tg=new THREE.TubeGeometry(c,30,1,12),P=tg.attributes.position;for(let i=0;i<=30;i++){const pc=c.getPointAt(i/30),u=i/30,k=.0205*Math.pow(1-u**2.6,.7)+.001;for(let j=0;j<=12;j++){const m=i*13+j;P.setXYZ(m,pc.x+(P.getX(m)-pc.x)*k,pc.y+(P.getY(m)-pc.y)*k,pc.z+(P.getZ(m)-pc.z)*k*.72)}}tg.computeVertexNormals();T(tg,polos('#1d1716',.8),mg);
   for(let i=0;i<900;i++){const u=R2()*.92,pc=c.getPointAt(u),tn=c.getTangentAt(u),k=.0205*Math.pow(1-u**2.6,.7),an=R2()*3.1416,a=V(pc.x,pc.y+Math.cos(an)*k,pc.z+Math.sin(an)*k*.72),le=.018+R2()*.010,d=tn.clone().multiplyScalar(le).add(V(0,-.0065-(1-u)*.002,0));LK.push({pts:[a,a.clone().addScaledVector(d,.5).add(V(0,0,.002)),a.clone().add(d)],r:.0010,t:.7+R2()*.8})}}mg.add(helai(LK,'#1a1312'));wajah.kumis=mg}
 if(id==='bimo'){const f=(x,y,z)=>{let d=dasar(x,y,z)-.024-.020*ss(.0,.14,y);const X=Math.abs(x);let g=z-(.075+.70*(y-.105)-.55*Math.max(0,X-.095));g=smax(g,-(y+.060+.35*Math.max(0,-z)),.01);return smax(d,g,.014)};
  const g=kulitSdf(f,[-.20,-.14,-.21],[.20,.235,.19],.006);g.setAttribute('aRest',g.attributes.position.clone());T(g,polos('#1b1516',.8));
  const R=acak(21),P=[],N0=[],C=[],I=[],S=14,A=16,gr=p=>{const e=.002,n=V(dasar(p.x+e,p.y,p.z)-dasar(p.x-e,p.y,p.z),dasar(p.x,p.y+e,p.z)-dasar(p.x,p.y-e,p.z),dasar(p.x,p.y,p.z+e)-dasar(p.x,p.y,p.z-e));return n.normalize()};
  const lk=(p0,arah,pj,lb,tb,{angkat=.006,dasarR=.018,belok=0,turun=0}={})=>{const pt=[],nm=[];let p=p0.clone(),d=arah.clone().normalize();for(let i=0;i<=S;i++){const u=i/S,n=gr(p),tj=dasarR*1.35+.006+tb*.35*Math.sin(u*2.4)+angkat*u*u;p.addScaledVector(n,(tj-dasar(p.x,p.y,p.z))*.9);pt.push(p.clone());nm.push(n);d.addScaledVector(n,-d.dot(n)*.9);d.y-=turun/S;d.applyAxisAngle(n,belok/S).normalize();p.addScaledVector(d,pj/S)}
   const b=P.length/3,rid=Array.from({length:A},()=>.86+R()*.28),ton=.75+R()*.5;for(let i=0;i<=S;i++){const u=i/S,t=pt[Math.min(S,i+1)].clone().sub(pt[Math.max(0,i-1)]).normalize(),n=nm[i].clone().addScaledVector(t,-nm[i].dot(t)).normalize(),k=t.clone().cross(n),pr=Math.pow(Math.max(0,1-Math.pow(u,2.3)),.8)*(.62+.38*Math.min(1,u*4))+.012;for(let j=0;j<A;j++){const a=j/A*6.2832,q=rid[j]*(j%2?.93:1.05),X=Math.cos(a)*lb*pr*q,Y=Math.sin(a)*tb*pr*q;P.push(pt[i].x+k.x*X+n.x*Y,pt[i].y+k.y*X+n.y*Y,pt[i].z+k.z*X+n.z*Y);const c=(.021+.018*(rid[j]-.86)/.28+.016*u)*ton*(j%2?.7:1.1);C.push(c*1.06,c*.86,c*.84);if(i<S){const e=b+i*A+j,f=b+i*A+(j+1)%A;I.push(e,f,e+A,f,f+A,e+A)}}}};
  const kul=(az,el)=>{const d=V(Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az));let r=.05;while(dasar(d.x*r,d.y*r,d.z*r)<0)r+=.003;return d.multiplyScalar(r)},M=V(.035,.185,-.03);
  // back and sides, lowest rows first
  for(const[el,n,pj]of[[-.28,15,.062],[.02,18,.075],[.32,20,.085],[.62,18,.090],[.92,14,.090],[1.2,8,.085]])for(let i=0;i<n;i++){const az=(i+R()*.5)/n*6.2832,dp=Math.cos(az);if(dp>(el>.8?.75:el>.5?.35:el>.2?.22:-.05))continue;const p=kul(az,el),o2=p.clone().sub(M).normalize();lk(p,o2.add(V((R()-.5)*.5,-.25,(R()-.5)*.4)),pj*(.95+R()*.4),.023+R()*.008,.0125,{angkat:el<.1?.016:.024+R()*.018,belok:(R()-.5)*.9,dasarR:.015+el*.008,turun:.3})}
  // fringe, swept to one side in two layers
  for(const[y,n,pj,ds]of[[.128,11,.070,.013],[.152,10,.088,.024],[.170,7,.100,.032]])for(let i=0;i<n;i++){const u=i/(n-1)*2-1,x=u*.118*(y>.16?.75:1),p=V(x,y-.030*u*u,.02);p.z=zAt(dasar,p.x,p.y);lk(p,V(-.62-.25*u+(R()-.5)*.25,-.62,.2),pj*(.85+R()*.3)*(1-.12*u*u),.021+R()*.005,.0105,{angkat:.006+R()*.006,dasarR:ds,belok:-.25+R()*.3,turun:.25})}
  // sideburns
  for(const q of[-1,1])for(let i=0;i<4;i++){const p=V(q*K.w*.93,.060-i*.004,.052-i*.026);lk(p,V(q*.05,-1,.10),.070-.006*i,.015,.009,{angkat:.004,dasarR:.012})}
  // crown tuft
  {const tegak=(x,z,dx,dy,dz,pj,lb)=>{const p=V(x,.19,z),b=P.length/3;const ar=V(dx,dy,dz).normalize(),n=V(0,0,1);let q=p.clone(),d=ar.clone();for(let i=0;i<=S;i++){const u=i/S,k=d.clone().cross(n).normalize(),m=k.clone().cross(d),pr=Math.pow(Math.max(0,1-u*u),.8)+.012;for(let j=0;j<A;j++){const a=j/A*6.2832,X=Math.cos(a)*lb*pr*(j%2?.93:1.05),Y=Math.sin(a)*lb*.55*pr;P.push(q.x+k.x*X+m.x*Y,q.y+k.y*X+m.y*Y,q.z+k.z*X+m.z*Y);const c=.026*(j%2?.7:1.1);C.push(c*1.06,c*.86,c*.84);if(i<S){const e=b+i*A+j,f=b+i*A+(j+1)%A;I.push(e,e+A,f,f,e+A,f+A)}}d.add(V(-.05,-.012,0)).normalize();q.addScaledVector(d,pj/S)}};tegak(.040,-.02,.28,1,0,.092,.011);tegak(.018,-.02,-.45,1,.1,.070,.012);tegak(.060,-.03,.8,.8,0,.060,.012)}
  const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(P,3));hg.setAttribute('color',new THREE.Float32BufferAttribute(C,3));hg.setIndex(I);hg.computeVertexNormals();T(hg,new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.5,sheen:.25,sheenRoughness:.4,sheenColor:new THREE.Color('#6b5a52'),side:2}))}

 // two-bone arm reach: target and pole in character space
 const lenganKe=(s,t,pole)=>{const q=s==='L'?1:-1,S=B['lengan'+s],E=B['siku'+s],inv=new THREE.Matrix4();G.updateMatrixWorld(true);const P=S.parent;inv.copy(P.matrixWorld).invert();const tg=t.clone().applyMatrix4(G.matrixWorld).applyMatrix4(inv).sub(S.position),pl=(pole??V(q*.6,-.5,-.6)).clone().transformDirection(G.matrixWorld).transformDirection(inv),d=cl(tg.length(),.06,(la+lb)*.998),n=tg.clone().normalize(),ca=cl((la*la+d*d-lb*lb)/(2*la*d),-1,1),sa=Math.sqrt(1-ca*ca),v=pl.addScaledVector(n,-pl.dot(n)).normalize(),el=n.clone().multiplyScalar(ca*la).addScaledVector(v,sa*la),hd=n.clone().multiplyScalar(d);
  const r0=V(q*dx,dy,0),basis=(dir,ref)=>{const y=dir.clone().normalize(),z=ref.clone().addScaledVector(y,-ref.dot(y)).normalize();return new THREE.Matrix4().makeBasis(y.clone().cross(z),y,z)},ben=V().crossVectors(el,hd.clone().sub(el));if(ben.lengthSq()<1e-9)ben.set(0,0,1);ben.multiplyScalar(-1);
  const R0=basis(r0,V(-q*dy*-1,0,0).set(0,0,1)),ref=v.clone().multiplyScalar(-1);const Q1=new THREE.Quaternion().setFromRotationMatrix(basis(el,ref).multiply(R0.clone().transpose()));S.quaternion.copy(Q1);const f2=hd.clone().sub(el),Q2=new THREE.Quaternion().setFromUnitVectors(el.clone().normalize(),f2.clone().normalize());E.quaternion.copy(Q1.clone().invert().multiply(Q2).multiply(Q1))};
 const istirahat=()=>{for(const[s,q]of[['L',1],['R',-1]]){const jw={darto:.16,yati:.17,rini:.17,bimo:.15,cici:.2}[id];B['lengan'+s].rotation.set(-.05,0,-q*(ang-jw));B['siku'+s].rotation.set(-.22,0,0);B['tangan'+s].rotation.set(-.05,0,0)}};istirahat();
 G.traverse(m=>{if(m.isMesh&&m.geometry.attributes.aRest===undefined&&m.material.isMeshPhysicalMaterial&&m.material.onBeforeCompile.toString().length>60)m.geometry.setAttribute('aRest',m.geometry.attributes.position.clone())});
 return{id,o,G,B,wajah,aturTangan,lenganKe,istirahat,Z,kep,ukur:{la,lb,dagu,Hc,hip,by,bx}}}
