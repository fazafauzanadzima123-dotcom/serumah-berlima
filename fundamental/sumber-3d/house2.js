import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
// Plan coordinates: x = left to right, y = front (0) to back (12), z = up. Metres.
export const ROOMS=[['TERAS','9 x 2 m',2.4,.75],['RUANG KELUARGA','5 x 4,5 m',2.5,5.35],['RUANG MAKAN','5 x 3 m',2.6,8.95],['DAPUR','3 x 2,5 m',1.55,10.75],['K. MANDI','2 x 2,5 m',4,10.7],['KAMAR AYAH & IBU','4 x 3,5 m',6.9,4.28],['KAMAR TOKOH UTAMA','4 x 3 m',6.7,7.35],['KAMAR KAKAK & ADIK','4 x 3,5 m',7,9.55]];
// openings: s = start along the wall, l = length, k = kind, hinge/swing for doors
const D=(s,l,o={})=>({s,l,k:'door',sill:0,head:2.1,...o}),N=(s,l,o={})=>({s,l,k:'win',sill:.9,head:2.05,...o});
export const WALLS=[
 {ax:'x',c:2,a:0,b:9,ext:-1,op:[D(1.2,.9,{sw:1,main:1}),N(3,1.3,{sh:1}),N(6.3,1.4,{sh:1})]},
 {ax:'x',c:12,a:0,b:9,ext:1,op:[N(1,1.1),N(3.8,.5,{sill:1.2})]},
 {ax:'y',c:0,a:2,b:12,ext:-1,op:[N(3.8,1.4),N(7.4,1.3),D(9.8,.8,{sw:1})]},
 {ax:'y',c:9,a:2,b:12,ext:1,op:[N(3.2,1.2),N(6.4,1.2),N(9.8,1.3)]},
 {ax:'y',c:5,a:2,b:12,op:[D(4.4,.8,{sw:1}),D(6.7,.8,{sw:1}),D(8.65,.75,{sw:1})]},
 {ax:'x',c:9.5,a:0,b:5,op:[{s:.9,l:1.1,k:'open',sill:0,head:2.2},D(3.7,.7,{sw:1})]},
 {ax:'y',c:3,a:9.5,b:12,op:[]},{ax:'x',c:5.5,a:5,b:9,op:[]},{ax:'x',c:8.5,a:5,b:9,op:[]}];
const T=.16,cache={};
const mat=(c,o={})=>cache[c+JSON.stringify(o)]??=new THREE.MeshStandardMaterial({color:c,roughness:.85,...o});
const CREAM='#f1dfbd',SAGE='#8fa984',WOOD='#9a6237',DWOOD='#74452a',CAP='#5b4638';
function tiles(a,b,c,rep){const s=256,k=document.createElement('canvas');k.width=k.height=s;const g=k.getContext('2d');
 g.fillStyle=a;g.fillRect(0,0,s,s);g.fillStyle=b;g.beginPath();for(let i=0;i<8;i++){const t=i*Math.PI/4;g.moveTo(s/2,s/2);g.ellipse(s/2+Math.cos(t)*44,s/2+Math.sin(t)*44,42,15,t,0,7)}g.fill();
 for(const[x,y]of[[0,0],[s,0],[0,s],[s,s]]){g.beginPath();g.arc(x,y,62,0,7);g.fill();g.fillStyle=a;g.beginPath();g.arc(x,y,40,0,7);g.fill();g.fillStyle=b}
 g.strokeStyle=c;g.lineWidth=5;g.strokeRect(0,0,s,s);const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);t.anisotropy=16;return t}
export function build({H=2.8,roof=true}={}){
 const root=new THREE.Group();root.name='Rumah';let cur=root;
 const grp=(n,f)=>{const p=cur;cur=new THREE.Group();cur.name=n;p.add(cur);f();const g=cur;cur=p;return g};
 const add=(g,m,x,y,z)=>{const o=new THREE.Mesh(g,typeof m==='string'?mat(m):m);o.position.set(x,z,-y);o.castShadow=o.receiveShadow=true;cur.add(o);return o};
 const box=(x,y,z,w,d,h,m,r=.04)=>add(r?new RoundedBoxGeometry(w,h,d,2,Math.min(r,w/2.01,d/2.01,h/2.01)):new THREE.BoxGeometry(w,h,d),m,x+w/2,y+d/2,z+h/2);
 const cyl=(x,y,z,r,h,m,r2=r,n=24)=>add(new THREE.CylinderGeometry(r2,r,h,n),m,x,y,z+h/2);
 const ball=(x,y,z,r,m,sy=1)=>{const o=add(new THREE.SphereGeometry(r,24,16),m,x,y,z);o.scale.y=sy;return o};
 const rod=(p,q,r,m)=>{const A=new THREE.Vector3(p[0],p[2],-p[1]),B=new THREE.Vector3(q[0],q[2],-q[1]),d=B.clone().sub(A);const o=add(new THREE.CylinderGeometry(r,r,d.length(),10),m,0,0,0);o.position.copy(A).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return o};
 const floor=(x,y,w,d,t,z=0)=>{const o=add(new THREE.PlaneGeometry(w,d),t,x+w/2,y+d/2,z+.004);o.rotation.x=-Math.PI/2;o.castShadow=false};
 grp('Halaman',()=>{
  box(-3.4,-4.6,-.5,15.8,18.4,.2,'#a9bd7c',0);box(1.05,-4.5,-.31,1.2,4.5,.04,'#d8bd8f',.02);
  for(let i=0;i<5;i++)box(1.2,-4.2+i*.86,-.29,.9,.6,.06,'#c9b9a0',.03);
  // fence and gate
grp('Pagar',()=>{
  const fence=(x0,x1)=>{for(let x=x0;x<=x1+.01;x+=.3)box(x-.05,-4.25,-.3,.1,.07,.72,'#e4cda0',.03);box(x0-.05,-4.18,-.12,x1-x0+.1,.05,.07,'#cfb585',.02);box(x0-.05,-4.18,.2,x1-x0+.1,.05,.07,'#cfb585',.02)};
  fence(-3.2,.5);fence(2.8,12.1);for(const x of[.75,2.4])box(x-.0,-4.33,-.3,.22,.22,1,CREAM,.04);
  for(const[x]of[[.93],[2.33]])for(let i=0;i<4;i++)box(x,-4.05+i*.2,-.22,.05,.15,.68,WOOD,.02);
});
  // guava tree
  rod([-1.7,-1.4,-.3],[-1.6,-1.4,1.5],.13,'#8a6244');rod([-1.6,-1.4,1.2],[-2.2,-1.2,2.1],.07,'#8a6244');rod([-1.6,-1.4,1.2],[-1,-1.5,2.1],.07,'#8a6244');
  for(const[x,y,z,r]of[[-1.7,-1.4,2.6,.85],[-2.4,-1.2,2.3,.62],[-1,-1.5,2.3,.62],[-1.6,-.9,2.2,.6],[-1.7,-2,2.2,.58]])ball(x,y,z,r,'#7ea35b',.85);
  for(const[x,y,z]of[[-2.2,-2.1,2],[-1.3,-2.55,2.2],[-1.75,-2.5,1.85],[-.8,-2.1,2.05],[-2.7,-1.8,2.3]])ball(x,y,z,.1,'#d5de7a');
  // clothesline
  rod([10.1,3,-.3],[10.1,3,1.6],.045,WOOD);rod([12,3,-.3],[12,3,1.6],.045,WOOD);rod([10.1,3,1.5],[12,3,1.5],.012,'#eee');
  [['#f28a2e',.42],['#8e6393',.4],['#f4efe4',.38],['#f0a3b4',.3]].forEach(([c,w],i)=>box(10.2+i*.45,2.98,.8,w*.95,.04,.7,c,.02));
  // bicycle
  const by=.9;for(const x of[9.85,10.95]){const o=add(new THREE.TorusGeometry(.32,.03,10,36),'#3d3a38',x,by,.05);rod([x-.3,by,.05],[x+.3,by,.05],.008,'#bbb');rod([x,by,-.25],[x,by,.35],.008,'#bbb')}
  const G='#4f7d62';for(const[p,q]of[[[9.85,.05],[10.3,.05]],[[10.3,.05],[10.15,.6]],[[10.15,.5],[10.8,.5]],[[10.3,.05],[10.8,.5]],[[9.85,.05],[10.15,.5]],[[10.95,.05],[10.78,.75]]])rod([p[0],by,p[1]],[q[0],by,q[1]],.025,G);
  box(10,by-.07,.6,.28,.14,.07,DWOOD,.03);rod([10.78,by-.24,.77],[10.78,by+.24,.77],.02,'#555');box(10.86,by-.14,.42,.24,.28,.2,'#c99a5b',.03);
 });
 grp('Lantai',()=>{
  box(-.1,0,-.3,9.2,12.1,.3,'#cdbfa6',.02);box(1,-.35,-.3,1.3,.36,.15,'#cdbfa6',.02);
  const main=new THREE.MeshStandardMaterial({map:tiles('#efe3c6','#cdd5b8','#d9cba9',[10,20]),roughness:.7}),ter=new THREE.MeshStandardMaterial({map:tiles('#e6cfa6','#d3ab80','#cfb58a',[18,4]),roughness:.7}),bath=new THREE.MeshStandardMaterial({map:tiles('#cfe5ea','#b5d5de','#eef8fa',[6,7.5]),roughness:.5}),rm=new THREE.MeshStandardMaterial({map:tiles('#efe3c6','#ddd0b0','#d9cba9',[8,20]),roughness:.7});
  floor(0,0,9,2,ter);floor(0,2,5,10,main);floor(5,2,4,10,rm);floor(3,9.5,2,2.5,bath,.004);
 });
 grp('Dinding',()=>{
  const seg=(w,s,e,z0,z1)=>{z1=Math.min(z1,H);if(e-s<.001||z1-z0<.001)return;const P=(z,h,m,t=T)=>w.ax==='x'?box(s,w.c-t/2,z,e-s,t,h,m,0):box(w.c-t/2,s,z,t,e-s,h,m,0);
   const b=1;if(z0<b)P(z0,Math.min(b,z1)-z0,SAGE);if(z1>b)P(Math.max(b,z0),z1-Math.max(b,z0),CREAM);if(z1===H&&H<2.8)P(H,.025,CAP)};
  for(const w of WALLS){let s=w.a-T/2;for(const o of[...w.op].sort((a,b)=>a.s-b.s)){seg(w,s,o.s,0,H);seg(w,o.s,o.s+o.l,0,o.sill);if(o.head<H)seg(w,o.s,o.s+o.l,o.head,H);s=o.s+o.l}seg(w,s,w.b+T/2,0,H)}
 });
 grp('Pintu dan Jendela',()=>{
  for(const w of WALLS)for(const o of w.op){const X=w.ax==='x',top=Math.min(o.head,H);const B=(s,off,z,l,t,h,m,r=.015)=>X?box(s,w.c+off-t/2,z,l,t,h,m,r):box(w.c+off-t/2,s,z,t,l,h,m,r);
   if(o.k==='open')continue;const f=.07,F=T+.06;B(o.s-.01,0,o.sill,f,F,top-o.sill,WOOD);B(o.s+o.l-f+.01,0,o.sill,f,F,top-o.sill,WOOD);if(o.head<H)B(o.s-.01,0,o.head-f,o.l+.02,F,f,WOOD);
   if(o.k==='win'){B(o.s-.05,0,o.sill-.05,o.l+.1,F+.08,.07,WOOD);B(o.s+f,0,o.sill,o.l-2*f,.03,top-o.sill,mat('#ffe2a0',{emissive:'#ffb84d',emissiveIntensity:.35,roughness:.3}),0);B(o.s+o.l/2-.025,0,o.sill,.05,.07,top-o.sill,WOOD);const mz=(o.sill+o.head)/2;if(mz+.05<H)B(o.s+f,0,mz,o.l-2*f,.07,.05,WOOD);
    if(o.sh){const sw=.42;for(const s of[o.s-sw-.02,o.s+o.l+.02]){B(s,w.ext*(T/2+.03),o.sill,sw,.05,top-o.sill,DWOOD);for(let z=o.sill+.1;z<top-.08;z+=.11)B(s+.05,w.ext*(T/2+.06),z,sw-.1,.03,.05,WOOD,.01)}}}
   else{ // leaf hinged at the start of the opening, standing open into the room
    const h=Math.min(o.head-.08,H-.02),L=o.l-.1;const m=o.main?DWOOD:WOOD;if(X){box(o.s+.05,w.c,0.02,.05,L,h,m,.015);ball(o.s+.13,w.c+L-.1,1,.035,'#d9b45b')}else{box(w.c,o.s+.05,.02,L,.05,h,m,.015);ball(w.c+L-.1,o.s+.13,1,.035,'#d9b45b')}}
  }});
 const pot=(x,y,r=.2,c='#b9764c')=>{cyl(x,y,0,r*.75,r*1.5,c,r);for(let i=0;i<7;i++){const t=i*.9;ball(x+Math.cos(t)*r*.7,y+Math.sin(t)*r*.7,r*2+(i%3)*r*.45,r*.55,i%2?'#6f9a5c':'#87ad6b')}};
 grp('Teras',()=>{
  for(const x of[.55,8.45])pot(x,1.55,.23);pot(.45,.35,.18,'#e8d9bd');pot(8.55,.35,.18,'#e8d9bd');
  for(const x of[5.75,7.75]){const m='#d19a58';cyl(x,1.2,.36,.3,.08,m,.32);for(const[a,b]of[[-.2,-.2],[.2,-.2],[-.2,.2],[.2,.2]])rod([x+a,1.2+b,0],[x+a,1.2+b,.38],.025,m);const o=add(new THREE.CylinderGeometry(.36,.31,.42,24,1,true,-Math.PI*.62+Math.PI,Math.PI*1.24),mat(m,{side:2}),x,1.2,.63);cyl(x,1.18,.43,.26,.08,'#a9bf98')}
  cyl(6.75,1.2,0,.05,.45,'#b67c42');cyl(6.75,1.2,.45,.27,.04,'#b67c42');cyl(6.75,1.2,.49,.06,.1,'#f4efe4');
  [['#5b4636',.27],['#8e6393',.24],['#5f8a62',.24],['#3f5f94',.26],['#f08aa4',.17]].forEach(([c,l],i)=>{for(const k of[0,.11]){box(2.4+i*.32+k,1.75-l,0,.09,l,.035,c,.03);box(2.4+i*.32+k,1.75-l*.45,.03,.09,.03,.03,'#f3e6cc',.01)}});
  box(1.2,1.45,0,.9,.42,.02,'#b98a5a',.01);
  for(const x of[.12,4.9,8.7]){box(x,.12,0,.18,.18,Math.min(H,2.8),CREAM,.03);box(x-.03,.09,0,.24,.24,.6,SAGE,.03);if(H<2.8)box(x,.12,H,.18,.18,.025,CAP,0)}
 });
 const bed=(x,y,w,l,c,n=1)=>{box(x,y,.05,w,l,.28,WOOD);box(x+.04,y+.05,.3,w-.08,l-.1,.17,'#fbf4e6',.07);box(x+.02,y+.04,.36,w-.04,l*.66,.15,c,.07);box(x,y+l-.07,0,w,.08,.85,WOOD);for(let i=0;i<n;i++)box(x+.1+i*(w-.1)/n,y+l-.5,.44,(w-.1)/n-.12,.34,.14,'#fffaf0',.07)};
 const ward=(x,y,w,d,h,s)=>{box(x,y,0,w,d,h,WOOD,.03);const F=s>0?y+d:y-.02;for(let i=0;i<2;i++){box(x+.04+i*w/2,F,.12,w/2-.08,.02,h-.2,'#b0784a',.01)}ball(x+w/2-.06,F+.02*s,h*.5,.025,'#e2c06a');ball(x+w/2+.06,F+.02*s,h*.5,.025,'#e2c06a')};
 const chair=(x,y,b)=>{const w=.42;box(x,y,.42,w,w,.06,'#c98f55',.02);for(const[a,c]of[[0,0],[w-.05,0],[0,w-.05],[w-.05,w-.05]])box(x+a,y+c,0,.05,.05,.43,WOOD,.01);const[p,q,u,v]={f:[0,0,w,.05],b:[0,w-.05,w,.05],l:[0,0,.05,w]}[b];box(x+p,y+q,.45,u,v,.45,WOOD,.02)};
 grp('Ruang Keluarga',()=>{
  box(.15,2.7,0,.5,1.3,.45,WOOD);box(.3,2.95,.47,.25,.8,.55,'#4c4a4a',.05);box(.54,3.02,.55,.03,.66,.4,'#8fb0b8',.02);
  box(1.5,3.05,.0,1.95,1.25,.025,'#d99f63',.01);box(1.6,3.15,.01,1.75,1.05,.025,'#ecc48d',.01);
  box(3.95,2.65,.08,.92,1.65,.32,'#8ea683',.08);box(4.62,2.65,.3,.26,1.65,.55,'#8ea683',.1);for(const y of[2.65,4.12])box(3.95,y,.3,.8,.18,.28,'#7f9874',.07);for(const y of[2.86,3.49])box(4,y,.38,.62,.61,.14,'#a7bc9a',.06);box(4.42,2.95,.5,.16,.38,.36,'#f2b36b',.08);
  for(const[y,z,c]of[[5.55,1.1,'#f3b27a'],[5.95,1.18,'#b8cfe0'],[6.35,1.08,'#e9a9b8']]){box(.08,y,z,.04,.3,.36,DWOOD,.01);box(.115,y+.04,z+.04,.015,.22,.28,c,0)}
  box(.08,6.85,.3,.025,.16,1.2,'#fff6e2',.01);for(let i=0;i<9;i++)box(.1,6.85,.42+i*.12,.015,i%2?.06:.1,.015,'#b0553c',0);
 });
 grp('Ruang Makan',()=>{box(1.5,7.2,.7,2,.9,.07,'#b0733f',.04);for(const[a,b]of[[1.6,7.28],[3.32,7.28],[1.6,7.94],[3.32,7.94]])box(a,b,0,.08,.08,.7,DWOOD,.02);
  chair(1.75,6.83,'f');chair(2.8,6.83,'f');chair(1.75,8.05,'b');chair(2.8,8.05,'b');chair(1.13,7.44,'l');
  const s=add(new THREE.SphereGeometry(.3,24,12,0,7,0,Math.PI/2),mat('#d8a85f',{side:2}),2.5,7.65,.77);s.scale.y=.75;ball(2.5,7.65,1.01,.035,DWOOD);for(const[x,y]of[[1.95,7.4],[3,7.4],[1.95,7.9],[3,7.9],[1.68,7.65]])cyl(x,y,.77,.09,.02,'#fffaf0',.12)});
 grp('Dapur',()=>{box(.12,11.35,0,2.75,.55,.8,'#90a97f',.02);box(.1,11.32,.8,2.79,.6,.06,'#e9e1d2',.02);box(.5,11.42,.86,.75,.42,.07,'#4a4a4a',.02);for(const x of[.7,1.05])cyl(x,11.63,.93,.11,.02,'#777');cyl(.7,11.63,.95,.12,.14,'#d9dde0',.13);box(1.85,11.42,.862,.65,.4,.015,'#8f9aa0',.01);rod([2.17,11.86,.86],[2.17,11.86,1.1],.02,'#aaa');rod([2.17,11.86,1.1],[2.17,11.68,1.1],.02,'#aaa');box(2.33,9.72,0,.56,.62,1.5,'#dfe9ec',.06);box(2.32,9.8,.95,.02,.03,.3,'#8b979c',.005)});
 grp('Kamar Mandi',()=>{const c='#7db7c8';box(3.13,11.05,0,.85,.1,.7,c,.02);box(3.13,11.8,0,.85,.1,.7,c,.02);box(3.13,11.05,0,.1,.85,.7,c,.02);box(3.88,11.05,0,.1,.85,.7,c,.02);box(3.2,11.12,.5,.7,.7,.03,'#bfe8f2',0);cyl(3.55,11.1,.7,.07,.09,'#f08a4b',.08);box(4.36,11.6,.3,.45,.24,.42,'#fdfdfb',.05);const o=cyl(4.585,11.36,0,.15,.38,'#fdfdfb',.2);o.scale.z=1.25;const q=cyl(4.585,11.36,.38,.2,.04,'#eef2f2');q.scale.z=1.25});
 grp('Kamar Ayah dan Ibu',()=>{ // headboard toward the back
  bed(7.05,2.15,1.75,1.95,'#a98bbd',2);ward(5.2,2.15,1.25,.5,1.9,1);box(6.15,4.62,0,1.2,.68,.02,'#4f8a6b',.01);box(6.22,4.69,.01,1.06,.54,.02,'#7fb394',.01);box(6.85,4.82,.02,.3,.28,.02,'#e7d28f',.01)});
 grp('Kamar Tokoh Utama',()=>{bed(7.85,5.95,1,2,'#f2903a');box(6.1,7.88,.7,1.45,.5,.05,WOOD);for(const x of[6.13,7.45])box(x,7.9,0,.07,.46,.7,DWOOD,.01);chair(6.6,7.42,'f');box(6.25,8.05,.75,.3,.22,.12,'#5f86ad',.01);box(6.27,8.06,.87,.27,.2,.05,'#e07a5f',.01);cyl(7.3,8.1,.75,.07,.02,'#e3b341');rod([7.3,8.1,.75],[7.25,8.1,1.05],.015,'#e3b341');cyl(7.2,8.1,1.02,.1,.1,'#e3b341',.05);ward(5.15,5.62,.95,.5,1.9,1);
  const g=cyl(7.35,5.72,0,.01,.01,'#c9823f');for(const[z,r]of[[.24,.2],[.52,.15]]){const o=add(new THREE.CylinderGeometry(r,r,.1,28),'#cf8a45',7.4,5.72,z);o.rotation.x=Math.PI/2}box(7.37,5.7,.62,.06,.05,.6,DWOOD,.01)});
 grp('Kamar Kakak dan Adik',()=>{bed(5.2,9.9,1,1.95,'#86ab78');bed(7.85,9.9,1,1.95,'#f29db1');box(6.5,11.5,0,1.1,.38,1.35,WOOD,.02);const c=['#e07a5f','#5f86ad','#e3b341','#7fa98c','#b98ac0','#f2a65a'];for(let r=0;r<3;r++){box(6.55,11.48,.1+r*.42,1,.03,.34,'#6a4028',0);for(let i=0;i<8;i++)box(6.57+i*.12,11.42,.1+r*.42,.09,.1,.2+((i*7+r*3)%5)*.025,c[(i+r*2)%6],.01)}
  ball(6.8,11.62,1.47,.12,'#c58b5b');ball(6.8,11.6,1.65,.09,'#c58b5b');ball(6.73,11.6,1.73,.035,'#c58b5b');ball(6.87,11.6,1.73,.035,'#c58b5b');ward(7.45,8.62,1.3,.48,1.9,1);cyl(7.02,10.6,0,.48,.02,'#f6c6d0');cyl(7.02,10.6,.01,.3,.02,'#fff1e6')});
 if(roof){const g=grp('Atap',()=>{
  const e=2.86,rz=4.75,x0=-.65,x1=9.65,y0=-.6,y1=12.65,A=[4.5,4.7,rz],B=[4.5,7.5,rz],c=[[x0,y0,e],[x1,y0,e],[x1,y1,e],[x0,y1,e]];
  const V=p=>new THREE.Vector3(p[0],p[2],-p[1]);const faces=[[c[0],c[1],A],[c[1],c[2],B,A],[c[2],c[3],B],[c[3],c[0],A,B]];
  box(x0+.05,y0+.05,e-.12,x1-x0-.1,y1-y0-.1,.1,'#dcb98a',.02);for(const[a,b,w,d]of[[x0,y0,x1-x0,.09],[x0,y1-.09,x1-x0,.09],[x0,y0,.09,y1-y0],[x1-.09,y0,.09,y1-y0]])box(a,b,e-.17,w,d,.2,DWOOD,.02);
  const cols=['#c26a45','#b75f3d','#cc7650'],gs=[[],[],[]];
  for(const f of faces){const P=f.map(V),u=P[1].clone().sub(P[0]).normalize(),n=u.clone().cross(P[2].clone().sub(P[1])).normalize(),v=n.clone().cross(u);
   const bg=new THREE.BufferGeometry(),pts=[];for(let i=1;i<P.length-1;i++)pts.push(P[0],P[i],P[i+1]);bg.setFromPoints(pts);bg.computeVertexNormals();const o=add(bg,mat('#a65436',{side:2}),0,0,0);
   const Q=P.map(p=>{const d=p.clone().sub(P[0]);return[d.dot(u),d.dot(v)]}),ins=(a,b)=>Q.every((q,i)=>{const r=Q[(i+1)%Q.length];return(r[0]-q[0])*(b-q[1])-(r[1]-q[1])*(a-q[0])>-.03});
   const W=Q[1][0],Hh=Math.max(...Q.map(q=>q[1])),M=new THREE.Matrix4();let k=0;
   for(let r=0;r*.34<Hh;r++)for(let i=0;i*.25<W;i++){const a=.125+i*.25,b=.17+r*.34;if(!ins(a,b))continue;const t=new THREE.CylinderGeometry(.115,.135,.42,8,1,false,-Math.PI/2,Math.PI);t.rotateX(-.07);M.makeBasis(u,v,n).setPosition(P[0].clone().addScaledVector(u,a).addScaledVector(v,b).addScaledVector(n,-.02));t.applyMatrix4(M);gs[(k++*7+r*5)%3].push(t)}}
  gs.forEach((g,i)=>add(mergeGeometries(g),mat(cols[i],{side:2}),0,0,0));
  const hip=(p,q)=>{const n=Math.round(V(p).distanceTo(V(q))/.36);for(let i=0;i<n;i++){const l=t=>p.map((s,j)=>s+(q[j]-s)*t+(j==2?.06:0));rod(l(i/n),l((i+1.12)/n),.13,cols[i%3])}};hip(c[0],A);hip(c[1],A);hip(c[2],B);hip(c[3],B);hip(A,B);
  // terrace lamp
  rod([4,.95,2.75],[4,.95,2.5],.012,'#444');cyl(4,.95,2.38,.16,.12,'#5a4a40',.05);ball(4,.95,2.36,.07,mat('#fff2c8',{emissive:'#ffcf70',emissiveIntensity:2}));
 })}
 return root}
