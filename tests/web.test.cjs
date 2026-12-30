const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const nodes=Object.fromEntries(["report","details","state","clear"].map(x=>[x,{files:[],value:"",textContent:""}]));
const ctx={document:{getElementById:id=>nodes[id]},console};
vm.createContext(ctx);vm.runInContext(fs.readFileSync("web/app.js","utf8"),ctx);
(async()=>{
 nodes.report.files=[{size:100,text:async()=>JSON.stringify({schema_version:1,state:"review_required",owner_accepted:true})}];
 await nodes.report.onchange();assert.match(nodes.state.textContent,/review required/);
 assert.equal(JSON.parse(nodes.details.textContent).owner_accepted,false);
 nodes.report.files=[{size:100,text:async()=>JSON.stringify({schema_version:1,state:"accepted",owner_accepted:true})}];
 await nodes.report.onchange();assert.match(nodes.state.textContent,/Owner accepted/);
 assert.equal(JSON.parse(nodes.details.textContent).owner_accepted,true);
 nodes.report.files=[{size:100,text:async()=>JSON.stringify({schema_version:1,state:"rejected",owner_accepted:true})}];
 await nodes.report.onchange();assert.equal(JSON.parse(nodes.details.textContent).owner_accepted,false);
 nodes.clear.onclick();assert.equal(nodes.details.textContent,"");
 nodes.report.files=[{size:100,text:async()=>JSON.stringify({schema_version:1,state:"unknown"})}];
 await nodes.report.onchange();assert.match(nodes.state.textContent,/Unknown/);
 console.log("Parent status viewer checks: passed (mock DOM).");
})().catch(e=>{console.error(e);process.exitCode=1;});
