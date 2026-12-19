const { chromium } = require('playwright-core');
(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--autoplay-policy=no-user-gesture-required']});
  const mk=async(vw,vh,opts={})=>{const ctx=await b.newContext({viewport:{width:vw,height:vh},deviceScaleFactor:2,isMobile:!!opts.mobile,hasTouch:!!opts.mobile});const p=await ctx.newPage();
    p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('C',m.text().slice(0,200))});return [ctx,p]};
  const open=async(p,pre)=>{if(pre)await p.addInitScript(pre);await p.goto('file:///home/claude/build/out/app.html');await p.waitForFunction(()=>window.__appReady===true);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(350)};
  // 1. 휴대폰 첫 화면, 서랍 열고 카드 누르기
  let [c1,p]=await mk(390,844,{mobile:true});await open(p);
  await p.screenshot({path:'shots/m1_first.png'});
  await p.tap('#handle');await p.waitForTimeout(500);await p.screenshot({path:'shots/m2_open.png'});
  await p.tap('.card:nth-child(3) .chead');await p.waitForTimeout(1500);
  await p.screenshot({path:'shots/m3_card3.png'});
  await p.evaluate(()=>{window.__tl.pause();window.__tl.time(28);return 1});await p.waitForTimeout(300);await p.screenshot({path:'shots/m4_t28.png'});
  await p.evaluate(()=>{document.getElementById('pick').scrollIntoView({block:'start'});return 1});await p.waitForTimeout(400);
  await p.tap('.popt:nth-child(4)');await p.waitForTimeout(300);await p.screenshot({path:'shots/m5_pick.png'});
  const st=await p.evaluate(()=>localStorage.getItem('jooingong-na:v1'));console.log('saved',st);
  // 2. 다시 열기 (같은 저장소)
  const ctxState=null;
  await c1.close();
  const ctx2=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});
  const p2=await ctx2.newPage();await p2.addInitScript('localStorage.setItem("jooingong-na:v1",'+JSON.stringify(st)+')');p2.on('pageerror',e=>console.log('PAGEERR2',e.message));
  await p2.goto('file:///home/claude/build/out/app.html');await p2.waitForFunction(()=>window.__appReady===true);await p2.evaluate(()=>document.fonts.ready);await p2.waitForTimeout(400);
  await p2.screenshot({path:'shots/m6_again.png'});
  await p2.tap('#didit');await p2.waitForTimeout(300);await p2.screenshot({path:'shots/m7_didit.png'});
  console.log('after',await p2.evaluate(()=>localStorage.getItem('jooingong-na:v1')));
  // 3. 크게 보기 (세로 폰)
  await p2.tap('#bbig');await p2.waitForTimeout(500);await p2.screenshot({path:'shots/m8_big.png'});
  await ctx2.close();
  // 4. PC
  let [c3,p3]=await mk(1280,720);await open(p3);await p3.screenshot({path:'shots/d1_first.png'});
  await p3.click('#handle');await p3.waitForTimeout(500);await p3.click('.card:nth-child(1) .chead');await p3.waitForTimeout(1200);await p3.screenshot({path:'shots/d2_open.png'});
  await b.close();
})();
