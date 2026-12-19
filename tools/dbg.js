const { chromium } = require('playwright-core');
(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>console.log('C',m.type(),m.text().slice(0,300)));
  await p.goto('file:///home/claude/build/out/index.html',{timeout:20000});
  await p.waitForTimeout(3000);
  console.log('ready',await p.evaluate(()=>window.__ready));
  await b.close();
})();
