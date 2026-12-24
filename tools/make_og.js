// node tools/make_og.js  → img/og-NN.png for every issue in tools/issues.json
const {chromium}=require('playwright');const fs=require('fs');
const issues=JSON.parse(fs.readFileSync(__dirname+'/issues.json','utf8'));
const svg=fs.readFileSync(__dirname+'/../img/logo.svg','utf8').replace('width="256" height="256"','width="300" height="300"');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
for(const it of issues){
  const lab=it.n===1?'공정한 시선 창간호':`공정한 시선 ${it.n}호`;
  const t=it.h1.split('|').join('<br>');
  await p.setContent(`<html><body style="margin:0;width:1200px;height:630px;background:#ffc400;font-family:'Noto Sans CJK KR',sans-serif;display:flex;align-items:center;gap:56px;padding:0 80px;box-sizing:border-box"><div style="flex:none">${svg}</div><div style="color:#111"><div style="font-size:30px;font-weight:700">${lab}</div><div style="font-size:${t.length>28?54:64}px;font-weight:900;line-height:1.2;margin:18px 0 22px;word-break:keep-all">${t}</div><div style="font-size:26px">工程의 눈으로 읽는 반도체 위클리 · ${it.date}</div></div></body></html>`);
  await p.screenshot({path:`${__dirname}/../img/og-${String(it.n).padStart(2,'0')}.png`});
}
await b.close();})();
