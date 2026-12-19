const { chromium } = require('playwright-core');
(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--autoplay-policy=no-user-gesture-required']});
  const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});
  const p=await ctx.newPage();
  p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('C',m.text().slice(0,200))});
  await p.goto('file:///home/claude/build/out/app.html');
  await p.waitForFunction(()=>window.__appReady===true,null,{timeout:15000}).catch(e=>console.log('not ready'));
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
  await p.screenshot({path:'shots/app_first.png'});
  await b.close();
})();
