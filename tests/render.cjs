const {JSDOM} = require("../.sandbox/check/node_modules/jsdom");
const base="http://127.0.0.1:19231";
const assert=require("node:assert/strict");
const fs=require("node:fs");
async function render(path) {
  const html=await (await fetch(base+path)).text();
  const {window:w}=new JSDOM(html,{url:base+path,runScripts:"outside-only",pretendToBeVisual:true});
  const d=w.document;
  w.fetch=(url,opts)=>{
    const target=new URL(url,base);
    assert.equal(target.origin,base);
    return fetch(target,opts);
  };
  Object.assign(w,{Headers,Request,Response,TextEncoder,TextDecoder});
  for (const s of [...d.scripts]) {
    if (s.type==="application/json") continue;
    if(s.src) assert.ok(s.src.startsWith(base+"/"));
    w.eval(s.src?await (await fetch(s.src)).text():s.textContent);
  }
  for(let i=0;i<100 && !d.querySelector("h1");i++) await new Promise(r=>setTimeout(r,25));
  assert.ok(d.querySelector("h1"));
  const output=d.querySelector("main").outerHTML+[...d.querySelectorAll('script[src$="plandalf-sdk.js"]')].map(s=>{
    assert.equal(s.async,true);
    s.setAttribute("async","");
    return s.outerHTML;
  }).join("");
  if(path==="/inline" && d.querySelector("[data-plandalf-mount]")){
    const leaf=d.querySelector("[data-plandalf-mount]");
    const child=leaf.appendChild(d.createElement("input"));
    w.dash_clientside.set_props("page",{title:"changed"});
    await new Promise(r=>setTimeout(r,70));
    assert.equal(d.querySelector("[data-plandalf-mount]").firstChild,child);
    const sdk=d.querySelector('script[src$="plandalf-sdk.js"]');
    w.history.pushState({},"","/buy");
    w.dispatchEvent(new w.PopStateEvent("popstate"));
    for(let i=0;i<60&&!d.querySelector("button");i++)await new Promise(r=>setTimeout(r,25));
    assert.ok(d.querySelector("[data-plandalf-present]"));
    assert.deepEqual([...d.querySelectorAll('script[src$="plandalf-sdk.js"]')],[sdk]);
  }
  w.close();
  return output;
}
render(process.argv[2]).then(result=>{fs.writeFileSync(1,result);process.exit(0)}).catch(e=>{console.error(e);process.exit(1)});
