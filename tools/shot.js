const { chromium } = require('playwright-core');
(async()=>{
  const times=(process.argv[2]||'3,11,19.5,21,29,37,47,59').split(',').map(Number);
  const tag=process.argv[3]||'f';
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--font-render-hinting=none']});
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto("file:///home/claude/build/out/index.html");await p.evaluate(()=>{window.__noKick=1;return 1});
  await p.waitForFunction(()=>window.__ready===true,null,{timeout:10000});
  await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(()=>{window.__tl.pause();return 1});
  for(const t of times){
    await p.evaluate(t=>{window.__tl.time(t,false);return 1},t);
    await p.waitForTimeout(150);
    await p.screenshot({path:`shots/${tag}_${String(t).replace('.','_')}.png`});
  }
  console.log('errors:',JSON.stringify(errs));
  await b.close();
})();
