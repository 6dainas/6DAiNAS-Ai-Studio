"use strict";
const $=id=>document.getElementById(id);
let epoch=0;
const STATES={running:"Running (last recorded state)",failed:"Failed",review_required:"Technical QC complete — review required",
  accepted:"Owner accepted (as recorded in this file)",rejected:"Owner rejected — render a new job"};
// Browsers skip the change event when the same file is chosen again, so forget it first.
$("report").onclick=()=>{$("report").value="";};
$("report").onchange=async()=>{
  const ticket=++epoch;const f=$("report").files[0];$("details").textContent="";
  if(!f){$("state").textContent="No report selected";return;}
  try{
    if(f.size>1024*1024)throw Error("Report exceeds 1 MiB");
    const r=JSON.parse(await f.text());if(ticket!==epoch)return;
    if(r.schema_version!==1||!Object.hasOwn(STATES,r.state))throw Error("Unknown job report format");
    $("state").textContent=STATES[r.state];
    $("details").textContent=JSON.stringify({updated_utc:r.updated_utc,phase:r.phase,error_type:r.error_type,technical_pass:r.technical_pass,formats:r.formats,owner_accepted:r.state==="accepted"&&r.owner_accepted===true,review_note:r.review_note,reviewed_sha256:r.reviewed_sha256},null,2);
  }catch(e){if(ticket===epoch)$("state").textContent=e.message;}
};
$("clear").onclick=()=>{epoch++;$("report").value="";$("details").textContent="";$("state").textContent="No report selected";};