import p from 'puppeteer-core';import fs from 'fs';
const[N,...names]=process.argv.slice(2);fs.writeFileSync('i.html','<!doctype html><meta charset=utf8><body><script src=b2.js></script>');
const b=await p.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,userDataDir:process.cwd()+'/prof',protocolTimeout:110000,args:['--allow-file-access-from-files','--ignore-gpu-blocklist','--use-angle=d3d11']});
try{const g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));g.on('console',m=>['error','warn'].includes(m.type())&&console.log(m.text().slice(0,300)));
await g.goto('file:///'+process.cwd().replace(/\\/g,'/')+'/i.html');const S={denah:[1800,2160],isi:[1800,1800],depan:[2560,1440]};
for(const n of names){const t=Date.now();if(n==='glb'){fs.writeFileSync('rumah-3d.glb',Buffer.from(await g.evaluate(()=>glb()),'base64'));console.log('glb');continue}
await g.setViewport({width:S[n][0],height:S[n][1]});console.log(n,await g.evaluate((n,N)=>render(n,N),n,+N),(Date.now()-t)/1000+'s');await g.screenshot({path:'latar.png'})}const u='file:///'+process.cwd().replace(/\\/g,'/')+'/';for(const[n,w,h]of[['logo',800,800],['banner',2560,1440]]){await g.setViewport({width:w,height:h});await g.goto(u+n+'.html');await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:n+'.png'})}}finally{await b.close()}
