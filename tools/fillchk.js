const { chromium } = require('playwright-core');
(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  await p.goto('file:///home/claude/build/out/index.html');
  await p.waitForFunction(()=>window.__ready===true);await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(()=>{window.__tl.pause();return 1});
  const info=await p.evaluate(()=>window.__info.scenes);console.log(JSON.stringify(info));
  await p.evaluate(()=>{window.__tl.time(21,false);return 1});
  const r=await p.evaluate(()=>{const e=document.querySelectorAll('#fx > div')[0];const d=e.firstElementChild;const rg=document.createRange();rg.selectNodeContents(d);const b=rg.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom,getComputedStyle(e).opacity,getComputedStyle(e).transform]});
  console.log('fill text box',r);
  // loop check: compare frame 5 before/after visiting 59
  await p.evaluate(()=>{window.__tl.time(5,false);return 1});await p.screenshot({path:'shots/loop1.png'});
  await p.evaluate(()=>{window.__tl.time(59.9,false);return 1});
  await p.evaluate(()=>{window.__tl.time(5,false);return 1});await p.screenshot({path:'shots/loop2.png'});
  await b.close();
})();
