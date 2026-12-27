import p from 'puppeteer-core';
const b=await p.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,userDataDir:process.cwd()+'/prof'});
try{const g=await b.newPage();await g.setViewport({width:2560,height:1440});await g.goto('file:///'+process.cwd().replace(/\\/g,'/')+'/banner.html');await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:'banner.png'})}finally{await b.close()}
