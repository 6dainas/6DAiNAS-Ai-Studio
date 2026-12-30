"use strict";
const $=id=>document.getElementById(id);
let epoch=0;
$("report").onchange=async()=>{
  const ticket=++epoch;const f=$("report").files[0];$("details").textContent="";
  if(!f){$("state").textContent="No report selected";return;}
  try{
    if(f.size>1024*1024)throw Error("Report exceeds 1 MiB");
    const r=JSON.parse(await f.text());if(ticket!==epoch)return;
    if(r.schema_version!==1||!["running","failed","review_required"].includes(r.state))throw Error("Unknown job report format");
    $("state").textContent=({running:"Running (last recorded state)",failed:"Failed",review_required:"Technical QC complete — review required"})[r.state];
    $("details").textContent=JSON.stringify({updated_utc:r.updated_utc,phase:r.phase,error_type:r.error_type,technical_pass:r.technical_pass,formats:r.formats,owner_accepted:false},null,2);
  }catch(e){if(ticket===epoch)$("state").textContent=e.message;}
};
$("clear").onclick=()=>{epoch++;$("report").value="";$("details").textContent="";$("state").textContent="No report selected";};