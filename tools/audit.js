const { chromium } = require('playwright-core');
const ORIG={
 s1:'생성형 AI를 쓰기 전, ‘왜’ 쓰는지 말할 수 있어야 해요.',
 s2:'생성형 AI에게 물어보기 전, 내 생각을 먼저 말해요.',
 s3:'생성형 AI가 틀릴 수 있다는 점을 알아요.',
 s4:'나의 정보와 비밀을 말하지 않아요.',
 s5:'생성형 AI의 도움을 받았다면 숨기지 않고 정직하게 이야기해요.'};
const END={sc1:12.85,sc2:20.5,sc3:29.0,sc4:35.92,sc5:45.15,scClose:56.69};
const SCN={sc1:'s1',sc2:'s2',sc3:'s3',sc4:'s4',sc5:'s5'};
(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  await p.goto("file:///home/claude/build/out/index.html");await p.evaluate(()=>{window.__noKick=1;return 1});
  await p.waitForFunction(()=>window.__ready===true);await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(()=>{window.__tl.pause();return 1});
  for(const [sid,t] of Object.entries(END)){
    await p.evaluate(t=>{window.__tl.time(t,false);return 1},t);
    const r=await p.evaluate((sid)=>{
      const sc=document.getElementById(sid);const out={};
      const R=e=>{const b=e.getBoundingClientRect();return {l:b.left,t:b.top,r:b.right,b:b.bottom}};
      const vis=e=>{let x=e;while(x&&x!==document.body){const cs=getComputedStyle(x);if(cs.visibility==='hidden'||+cs.opacity<.05)return false;x=x.parentElement}return true};
      // sentence text
      const sent=[...sc.querySelectorAll('.tx-sent')].map(s=>s.textContent.replace(/\s+/g,' ').trim());
      out.sent=sent;
      // font sizes of words / tiles
      out.wordMin=Math.min(...[...sc.querySelectorAll('.tx-w')].map(e=>parseFloat(getComputedStyle(e).fontSize)));
      out.tile=[...sc.querySelectorAll('.tx-tile')].map(e=>parseFloat(getComputedStyle(e).fontSize))[0];
      out.hiddenWords=[...sc.querySelectorAll('.tx-w')].filter(e=>!vis(e)).length;
      // text boxes margin
      const tb=[...sc.querySelectorAll('.tx-line,.tx-tile,.tx-big,.tx-src,.tx-tag')].filter(vis).map(e=>({c:e.className,...R(e)}));
      out.margin=tb.filter(b=>b.l<120-1||b.r>1800+1||b.t<120-1||b.b>960+1).map(b=>b.c+':'+[b.l,b.t,b.r,b.b].map(Math.round));
      // overlaps: text boxes vs pieces
      const pcs=[...sc.querySelectorAll('.pc')].filter(vis).map(e=>({id:e.getAttribute('data-dev')?'DEV':'pc',main:!!e.getAttribute('data-main'),dev:!!e.getAttribute('data-dev'),...R(e)}));
      const ov=(a,b)=>a.l<b.r&&b.l<a.r&&a.t<b.b&&b.t<a.b;
      out.textOverPiece=[];tb.forEach(x=>pcs.forEach((q,i)=>{if(ov(x,q))out.textOverPiece.push(x.c+' x piece'+i+(q.dev?'(dev)':''))}));
      out.pieceOverlap=[];pcs.forEach((a,i)=>pcs.forEach((q,j)=>{if(j>i&&ov(a,q)&&(a.main||q.main))out.pieceOverlap.push(i+'-'+j+(a.dev||q.dev?'(dev)':''))}));
      out.clipped=pcs.filter(q=>q.l<0||q.t<0||q.r>1920||q.b>1080).length;
      // last line short check: words per row
      out.rows=[...sc.querySelectorAll('.tx-line')].map(l=>[...l.querySelectorAll('.tx-w')].map(w=>w.textContent.length).reduce((a,b)=>a+b,0));
      return out;},sid);
    const key=SCN[sid];
    console.log(sid,t,JSON.stringify(r));
    if(key) console.log('  EXACT:',r.sent[0]===ORIG[key]?'OK':'DIFF -> '+r.sent[0]);
  }
  await b.close();
})();
