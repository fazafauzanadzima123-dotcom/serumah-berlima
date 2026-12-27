import * as THREE from 'three';
// Character builder. Metres, y up, facing +z.
const cache={};export const mat=(c,o={})=>cache[c+JSON.stringify(o)]??=new THREE.MeshStandardMaterial({color:c,roughness:.8,...o});
export function pattern(bg,fg,kind,rep=[6,4]){const k=document.createElement('canvas');k.width=k.height=128;const g=k.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,128,128);g.fillStyle=g.strokeStyle=fg;
 if(kind==='bunga')for(const[x,y]of[[32,32],[96,96]]){for(let i=0;i<5;i++){g.beginPath();g.arc(x+Math.cos(i*1.257)*11,y+Math.sin(i*1.257)*11,7,0,7);g.fill()}}
 if(kind==='batik'){g.lineWidth=6;for(const[x,y]of[[32,32],[96,96]]){g.beginPath();g.ellipse(x,y,24,13,.8,0,7);g.stroke();g.beginPath();g.arc(x,y,5,0,7);g.fill()}for(const[x,y]of[[96,32],[32,96]]){g.beginPath();g.arc(x,y,7,0,7);g.fill()}}
 if(kind==='garis'){g.fillRect(0,0,128,40)}
 if(kind==='kotak'){g.globalAlpha=.55;g.fillRect(0,0,50,128);g.fillRect(0,0,128,50)}
 const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);return new THREE.MeshStandardMaterial({map:t,roughness:.85})}
export function orang(o){
 const G=new THREE.Group();G.name=o.nama;const M=m=>typeof m==='string'?mat(m):m;
 const add=(g,m,x,y,z,p=G)=>{const a=new THREE.Mesh(g,M(m));a.position.set(x,y,z);a.castShadow=a.receiveShadow=true;p.add(a);return a};
 const ball=(x,y,z,rx,ry,rz,m,p)=>{const a=add(new THREE.SphereGeometry(1,32,24),m,x,y,z,p);a.scale.set(rx,ry,rz);return a};
 const cap=(A,B,r,m,p=G)=>{const a=new THREE.Vector3(...A),b=new THREE.Vector3(...B),d=b.clone().sub(a),c=add(new THREE.CapsuleGeometry(r,d.length(),8,20),m,0,0,0,p);c.position.copy(a).addScaledVector(d,.5);c.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return c};
 const lathe=(pts,m,sz=.78)=>{const c=new THREE.SplineCurve(pts.map(p=>new THREE.Vector2(p[0],p[1]))),a=add(new THREE.LatheGeometry(c.getPoints(36),40),m,0,0,0);a.material=M(m).clone();a.material.side=2;a.scale.z=sz;return a};
 const h=o.h,R=o.R??.215,w=o.w??.2,sk=o.kulit??'#f0b98c',sh=h*.665,hip=h*.36,hy=sh+R*1.12;
 // legs, or a skirt/sarong
 for(const s of[-1,1]){const x=s*w*.48;if(!o.rok){cap([x,hip,0],[x,o.pendek?h*.24:.1,0],w*(o.pendek?.45:.43),o.celana);if(o.pendek)cap([x,h*.24,0],[x,.08,0],w*.27,sk)}else cap([x,.2,0],[x,.07,0],w*.25,sk);
  ball(x,.05,.045,.062,.045,.105,o.sepatu??sk);if(!o.sepatu){const q=ball(x,.018,.05,.07,.02,.125,o.sandal??'#6b4630');cap([x-.05,.075,.05],[x+.05,.075,.05],.014,o.sandal??'#6b4630')}}
 if(o.rok)lathe([[w*.9,hip+.12],[w*1.05,hip],[w*1.08,h*.2],[w*(o.lebar??1.1),.1],[w*(o.lebar??1.1)-.01,.085]],o.rok);
 const b=o.perut??1.05;lathe([[.001,sh+.035],[w*.45,sh+.03],[w*.86,sh-.035],[w*.98,sh-.12],[w*b,sh-.26],[w*b*.99,hip+.05],[w*.95,hip-.04],[.001,hip-.05]],o.baju,.8);
 cap([0,sh,0],[0,sh+.06,0],.07,sk);
 // arms: shoulder, elbow, hand
 for(const s of[-1,1]){const P=(o.tangan??{})[s<0?'kn':'kr']??[[.33,.2,.02],[.34,.4,.08]],S=[s*w*.93,sh-.075,0],E=[s*(w*.93+(P[0][0]-.2)*.36),sh-P[0][1],P[0][2]],H=[s*P[1][0]*w/.2*.86,sh-P[1][1],P[1][2]];
  cap(S,E,.062,o.lengan??o.baju);const V=H.map((q,i)=>q-E[i]),Ln=Math.hypot(...V),H2=H.map((q,i)=>q-V[i]/Ln*.062);cap(E,o.pendekL?H:H2,o.pendekL?.047:.056,o.pendekL?sk:(o.lengan??o.baju));ball(...H,.06,.065,.055,sk)}
 // head
 const K=new THREE.Group();K.position.set(0,hy,0);K.name='Kepala';if(o.miring)K.rotation.z=o.miring;G.add(K);ball(0,0,0,R,R*1.04,R*.94,sk,K);
 const on=(x,y,e=0)=>{const q=1-(x/R)**2-(y/(R*1.04))**2;return[x,y,Math.sqrt(Math.max(q,0))*R*.94+e]};
 for(const s of[-1,1]){
  if(!o.hijab)ball(s*R*.99,-R*.08,-.01,R*.2,R*.27,R*.14,sk,K);
  const ex=s*R*.36,ey=R*.06;let p=on(ex,ey,-.004);ball(...p,R*.125,R*.17,R*.06,'#fffaf2',K);p=on(ex*.97,ey,.004);ball(...p,R*.1,R*.145,R*.062,mat('#17120f',{roughness:.25}),K);p=on(ex*.97+R*.035,ey+R*.055,.0165);ball(...p,R*.03,R*.035,R*.015,mat('#ffffff',{emissive:'#ffffff',emissiveIntensity:.6}),K);
  const al=o.alis??'#2a1f1a',bp=[[.17,.4],[.28,.435],[.4,.43],[.52,.37]].map(q=>new THREE.Vector3(...on(s*R*q[0],R*q[1],.003)));add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bp),20,R*.05,10),al,0,0,0,K);for(const q of[bp[0],bp[3]])ball(q.x,q.y,q.z,R*.05,R*.05,R*.05,al,K);
  p=on(s*R*.58,-R*.25,-.012);const bl=ball(p[0],p[1],p[2]-R*.035,R*.17,R*.12,R*.06,o.pipi??sk,K);
  if(o.kacamata){const g=add(new THREE.TorusGeometry(R*.25,R*.022,8,32),o.kacamata,s*R*.36,R*.05,R*.98,K);cap([s*R*.6,R*.08,R*.95],[s*R*1,R*.08,0],R*.018,o.kacamata,K)}
 }
 if(o.kacamata)cap([-R*.12,R*.08,R*.99],[R*.12,R*.08,R*.99],R*.02,o.kacamata,K);
 ball(0,-R*.13,R*.95,R*.13,R*.1,R*.1,o.hidung??'#e6a578',K);
 {const pts=[];const L=o.senyum??.25,y0=-R*.44;for(let i=0;i<=12;i++){const t=i/6-1;pts.push(new THREE.Vector3(...on(t*R*L,y0+(o.cemberut?-1:1)*R*.09*t*t,.002)))}add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),24,R*.026,8),'#7a3427',0,0,0,K)}
 if(o.kumis)for(const s of[-1,1])cap(on(s*R*.07,-R*.29,.008),on(s*R*.3,-R*.35,.006),R*.07,o.kumis,K);
 if(o.jenggot)ball(0,-R*.82,R*.5,R*.3,R*.25,R*.25,o.jenggot,K);
 if(o.keriput)for(const s of[-1,1])cap(on(s*R*.4,-R*.28,.002),on(s*R*.45,-R*.48,.002),R*.014,'#b97a52',K);
 const cut=(r,th,tilt,m,sy=1.04)=>{const a=add(new THREE.SphereGeometry(r,40,24,0,Math.PI*2,0,th),m,0,0,0,K);a.material=M(m).clone();a.material.side=2;a.scale.y=sy;a.rotation.x=tilt;return a};
 if(o.rambut){const hm=o.rambut;ball(0,R*.17,-R*.2,R*1.07,R*1.0,R*.98,hm,K);for(const q of[-1,1])ball(q*R*.93,R*.12,-R*.08,R*.16,R*.36,R*.3,hm,K);
  if(o.jambul)for(const[x,y,z,r,t]of[[-.72,.62,.42,.3,.7],[-.42,.78,.62,.3,.45],[-.08,.84,.7,.31,.2],[.28,.82,.64,.31,-.1],[.62,.66,.46,.3,-.6],[-.5,1.02,.1,.34,.4],[.02,1.13,.12,.36,.1],[.5,1.0,.08,.34,-.4],[.2,1.02,-.4,.4,0],[-.3,1.0,-.42,.4,0]]){const b=ball(x*R,y*R,z*R,r*R,r*R*.72,r*R,hm,K);b.rotation.z=t}
  else if(!o.peci&&!o.topi)for(const[x,y,z,r,t]of o.sanggul?[[-.4,.8,.38,.5,.55],[.4,.8,.38,.5,-.55],[0,.98,.0,.6,0]]:[[-.62,.66,.36,.36,.7],[-.2,.86,.46,.4,.25],[.3,.84,.42,.42,-.3],[.66,.62,.3,.34,-.75],[0,1.0,-.05,.55,0]]){const b=ball(x*R,y*R,z*R,r*R,r*R*.6,r*R*.9,hm,K);b.rotation.z=t}}
 if(o.sanggul)ball(R*.12,R*1.12,-R*.62,R*.44,R*.4,R*.4,o.rambut,K);
 if(o.peci){const a=add(new THREE.CylinderGeometry(R*.93,R*1.0,R*.62,40),o.peci,0,R*.86,-R*.08,K);a.rotation.x=-.1;a.scale.z=1.02}
 if(o.topi){cut(R*1.1,1.35,-.1,o.topi);const v=ball(0,R*.33,R*1.18,R*.62,R*.05,R*.5,o.topi,K);v.rotation.x=.12;ball(0,R*1.15,0,R*.08,R*.05,R*.08,o.topi,K)}
 if(o.hijab){const H=o.hijab;ball(0,R*.05,-R*.27,R*1.17,R*1.21,R*1.05,H,K);const r=add(new THREE.TorusGeometry(R*.84,R*.17,16,56),H,0,-R*.03,R*.42,K);r.scale.set(1,1.1,1);
  lathe([[R*.62,hy-R*.72],[R*.88,sh+.03],[w*1.12,sh-.05],[w*1.28,sh-.16],[w*1.2,sh-.185]],H,.9)}
 if(o.celemek){const a=lathe([[w*1.03,sh-.17],[w*b*1.05,sh-.27],[w*b*1.08,hip],[w*1.16,h*.22]],o.celemek,.84);a.geometry=new THREE.LatheGeometry(new THREE.SplineCurve([[w*1.0,sh-.12],[w*b*1.05,sh-.27],[w*b*1.08,hip],[w*1.17,h*.2]].map(p=>new THREE.Vector2(...p))).getPoints(24),30,-.95,1.9)}
 if(o.rompi)for(const s of[-1,1]){const g=new THREE.LatheGeometry(new THREE.SplineCurve([[w*.8,sh+.0],[w*1.03,sh-.12],[w*b*1.05,sh-.26],[w*b*1.05,hip-.02]].map(p=>new THREE.Vector2(...p))).getPoints(24),30,s>0?.28:Math.PI,Math.PI-.28);const a=add(g,o.rompi,0,0,0);a.material=M(o.rompi).clone();a.material.side=2;a.scale.z=.84}
 if(o.handuk){const t=add(new THREE.TorusGeometry(.115,.036,12,36),o.handuk,0,sh+.035,.0);t.rotation.x=Math.PI/2-.18;t.scale.set(1.1,.95,1);for(const s of[-1,1]){const q=cap([s*.095,sh+.0,.1],[s*.1,sh-.12,.165],.034,o.handuk);q.scale.z=.8}}
 if(o.nomor){for(const y of[0,1]){}const k=document.createElement('canvas');k.width=k.height=128;const g=k.getContext('2d');g.fillStyle='#fff';g.font='bold 104px Arial';g.textAlign='center';g.fillText(o.nomor,64,100);const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;const a=add(new THREE.PlaneGeometry(.2,.2),new THREE.MeshStandardMaterial({map:t,transparent:true}),0,sh-.2,w*b*.8+.012);a.castShadow=false}
 (o.bawa??[]).forEach(f=>f({add,ball,cap,sh,hip,w}));
 return G}
const skin='#d99a6c';
export const WARGA=[
 {id:'sum',nama:'Bu Sum',ket:'50 th, pemilik warung',sifat:'Tahu semua kabar, sebelum kejadian',h:1.52,w:.225,perut:1.12,rok:'#7a5a86',baju:pattern('#d9776a','#ffe3cf','bunga'),hijab:'#4f8f8b',celemek:'#f3e3bd',sandal:'#c25b4a',senyum:.32,miring:.06,
  tangan:{kn:[[.36,.22,.05],[.2,.27,.25]],kr:[[.36,.24,.0],[.3,.1,.2]]},bawa:[({add,ball,cap,sh})=>{cap([-.17,sh-.3,.27],[-.17,sh+.02,.32],.012,'#a8662f');for(let i=-3;i<=3;i++)cap([-.17,sh+.0,.32],[-.17+i*.03,sh+.17,.34],.01,['#e8b64c','#d98b4c'][Math.abs(i)%2])}]},
 {id:'rt',nama:'Pak RT Gunawan',ket:'55 th, ketua RT',sifat:'Semua masalah dijadikan rapat',h:1.64,w:.225,perut:1.2,celana:'#3d3a3c',baju:pattern('#7a4a2b','#e7bf7d','batik',[5,3]),pendekL:true,peci:'#1f1c1e',rambut:'#4a4442',kumis:'#6d6663',alis:'#4a4442',sepatu:'#33241c',
  tangan:{kn:[[.37,.23,-.02],[.34,.42,.06]],kr:[[.36,.23,.06],[.16,.24,.27]]},bawa:[({add,sh})=>{const a=add(new THREE.BoxGeometry(.2,.27,.02),'#4f7fa8',.1,sh-.17,.3);a.rotation.x=-.35;const c=add(new THREE.BoxGeometry(.17,.22,.012),'#fffaf0',.1,sh-.165,.312);c.rotation.x=-.35}]},
 {id:'hasan',nama:'Pak Hasan',ket:'62 th, tukang jam',sifat:'Irit bicara, pandai menyimpan rahasia',h:1.6,w:.19,celana:'#6b5a48',baju:'#f0e6d2',rompi:'#6f7f5c',rambut:'#d8d4cc',jenggot:'#e4e0d8',alis:'#bdb7ad',kacamata:'#b98a35',keriput:true,sepatu:'#5a3b28',senyum:.18,
  tangan:{kn:[[.34,.22,.02],[.33,.41,.08]],kr:[[.35,.21,.06],[.2,.2,.27]]},bawa:[({add,ball,sh})=>{const a=add(new THREE.TorusGeometry(.045,.012,10,28),'#d8a93f',.17,sh-.12,.31);const b=add(new THREE.CylinderGeometry(.043,.043,.012,28),'#fffaf0',.17,sh-.12,.31);b.rotation.x=Math.PI/2}]},
 {id:'dimas',nama:'Dimas',ket:'17 th, sahabat Bimo',sifat:'Idenya banyak, yang berguna sedikit',h:1.62,w:.175,celana:'#2f3b52',pendek:true,baju:'#3f7fb0',pendekL:true,nomor:'7',rambut:'#2b2320',jambul:true,sepatu:'#f2efe8',kulit:'#dfa172',hidung:'#d29062',senyum:.36,miring:-.07,
  tangan:{kn:[[.37,.2,.03],[.33,.03,.12]],kr:[[.4,.19,-.02],[.3,.33,.1]]},bawa:[({ball,add})=>{ball(.33,.11,.12,.11,.11,.11,'#f7f3ea');for(const[x,y,z]of[[0,0,.1],[.08,.05,.05],[-.06,.075,.05],[.02,-.085,.06],[.0,.1,-.02]])ball(.33+x,.11+y,.12+z,.032,.032,.032,'#33302f')}]},
 {id:'ijah',nama:'Nenek Ijah',ket:'74 th, tetangga sebelah',sifat:'Kurang dengar, sering salah paham',h:1.4,w:.19,R:.205,rok:pattern('#6b4a35','#d9b27a','batik',[6,3]),lebar:1.0,baju:pattern('#b9d3b0','#fdfbf2','bunga'),rambut:'#e6e2da',sanggul:true,alis:'#c9c3b8',keriput:true,sandal:'#6b4630',senyum:.28,miring:.05,
  tangan:{kn:[[.34,.22,.06],[.3,.32,.24]],kr:[[.35,.22,.03],[.3,.4,.1]]},bawa:[({cap,sh,ball})=>{cap([-.26,.02,.27],[-.26,sh-.28,.25],.016,'#7d4c2c');cap([-.26,sh-.28,.25],[-.26,sh-.26,.16],.018,'#7d4c2c')}]},
 {id:'asep',nama:'Mang Asep',ket:'38 th, tukang bakso',sifat:'Selalu lewat di saat paling tegang',h:1.6,w:.195,perut:1.08,celana:'#5a6b7d',baju:'#e9b44c',pendekL:true,topi:'#b8493a',rambut:'#2b2320',kumis:'#2b2320',handuk:'#f6f1e6',kulit:'#dfa172',hidung:'#d29062',sandal:'#3e6b52',senyum:.33,
  tangan:{kn:[[.36,.22,.04],[.24,.2,.24]],kr:[[.35,.22,.05],[.22,.22,.25]]},bawa:[({add,ball,cap,sh})=>{const b=add(new THREE.CylinderGeometry(.095,.05,.075,28),'#fdfaf2',0,sh-.18,.31);for(const[x,z]of[[-.035,.0],[.035,.01],[0,-.035]])ball(x,sh-.138,.31+z,.034,.03,.034,'#a9795a')}]}];
export const WARGA2=[
 {id:'ucup',nama:'Ucup',ket:'7 th, teman Cici',sifat:'Percaya semua omongan Cici',h:1.16,w:.165,R:.2,celana:'#b8493a',pendek:true,baju:pattern('#fff3d9','#6fae96','garis',[1,7]),pendekL:true,rambut:'#2b2320',sepatu:'#4b7fa0',senyum:.36,miring:.08,tangan:{kn:[[.37,.17,.03],[.36,.0,.1]],kr:[[.33,.17,.02],[.31,.3,.06]]}},
 {id:'eti',nama:'Mak Eti',ket:'52 th, penjual sayur',sifat:'Tidak pernah kalah menawar',h:1.5,w:.23,perut:1.16,rok:pattern('#4f6a5a','#cfe0b0','batik',[6,3]),baju:'#e6a13c',hijab:'#b8493a',sandal:'#5a3b28',senyum:.3,tangan:{kn:[[.36,.22,.05],[.22,.24,.26]],kr:[[.38,.2,.02],[.3,.27,.12]]},bawa:[({add,ball,sh})=>{add(new THREE.CylinderGeometry(.15,.1,.14,24),'#cf9a58',-.12,sh-.2,.33);for(const[x,z,c]of[[-.18,.3,'#7ea35b'],[-.08,.37,'#e8553f'],[-.06,.29,'#7ea35b'],[-.16,.39,'#f2b33d']])ball(x,sh-.1,z,.06,.07,.06,c)}]},
 {id:'ratna',nama:'Bu Ratna',ket:'40 th, guru Bimo',sifat:'Hafal semua alasan murid',h:1.6,w:.19,rok:'#4a5570',lebar:1.05,baju:'#7f93b8',hijab:'#f0e2cf',kacamata:'#5a3b28',sepatu:'#33241c',senyum:.2,tangan:{kn:[[.33,.22,.04],[.2,.22,.26]],kr:[[.34,.22,.02],[.33,.41,.06]]},bawa:[({add,sh})=>{const c=['#c2473a','#e9b44c','#4f8f8b'];c.forEach((q,i)=>{const a=add(new THREE.BoxGeometry(.22,.045,.17),q,-.08,sh-.17+i*.046,.31);a.rotation.y=i*.12})}]},
 {id:'jali',nama:'Bang Jali',ket:'35 th, montir',sifat:'Selesai diservis, bunyinya bertambah',h:1.66,w:.215,perut:1.08,celana:'#3f5470',baju:'#5f7fa8',pendekL:true,topi:'#33302f',rambut:'#2b2320',jenggot:'#2b2320',kulit:'#dfa172',hidung:'#d29062',sepatu:'#33241c',senyum:.32,tangan:{kn:[[.36,.22,.02],[.35,.42,.06]],kr:[[.37,.21,.05],[.31,.08,.2]]},bawa:[({add,cap,sh,w})=>{const x=.27;cap([x,sh-.14,.22],[x,sh+.12,.24],.018,'#aab2b6');const t=add(new THREE.TorusGeometry(.045,.018,10,24,4.7),'#aab2b6',x,sh+.17,.24);t.rotation.z=-.8}]},
 {id:'yudha',nama:'Mas Yudha',ket:'21 th, anak kos',sifat:'Uang habis sejak tanggal lima',h:1.7,w:.17,celana:'#8a7f6a',baju:pattern('#6f5f8a','#a99bc4','kotak',[5,4]),rambut:'#2b2320',jambul:true,kacamata:'#33302f',sandal:'#3e6b52',senyum:.18,miring:-.06,tangan:{kn:[[.34,.22,.0],[.33,.42,.05]],kr:[[.34,.22,.05],[.2,.2,.26]]},bawa:[({add,cap,sh})=>{add(new THREE.CylinderGeometry(.075,.055,.13,24),'#f2b33d',.13,sh-.12,.3);cap([.13,sh-.06,.3],[.19,sh+.05,.31],.008,'#fffaf0')}]},
 {id:'raka',nama:'Raka',ket:'17 th, saingan Bimo',sifat:'Selalu selangkah di depan Bimo',h:1.68,w:.18,celana:'#33302f',baju:'#fffaf0',pendekL:true,rompi:'#b8493a',rambut:'#4a3020',sepatu:'#fffaf0',senyum:.2,miring:.05,tangan:{kn:[[.4,.2,-.02],[.27,.34,.1]],kr:[[.4,.2,-.02],[.27,.34,.1]]}}];
export function figuran(i){const r=k=>{const x=Math.sin(i*91.7+k*47.3)*43758.5;return x-Math.floor(x)},p=(k,a)=>a[Math.floor(r(k)*a.length)],f=r(1)<.5,b=p(2,['#d98b6a','#7fa88f','#e3b45a','#7f93b8','#c98aa0','#a5b96f']),o={nama:'Figuran',h:1.48+r(3)*.2,w:.18+r(4)*.04,baju:r(5)<.5?b:pattern(b,'#fff3d9',p(6,['bunga','garis','batik']),[5,4]),sandal:'#6b4630',kulit:p(7,['#f0b98c','#dfa172','#e7ae7e']),miring:(r(8)-.5)*.15};return orang(f?{...o,rok:p(9,['#5f7d8a','#7a5a86','#8d6b52','#4f6a5a']),hijab:p(10,['#f0e2cf','#c98aa0','#6f9a96','#d9a75a'])}:{...o,celana:p(9,['#3f4a5a','#6b5a48','#5a6b4d']),pendekL:true,rambut:'#2b2320',kumis:r(11)<.4?'#2b2320':undefined,peci:r(12)<.25?'#1f1c1e':undefined})}
