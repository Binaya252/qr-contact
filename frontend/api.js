export async function api(path,data){
 let r;
 try { r=await fetch('/api/v1/'+path,{cache:'no-store',credentials:'same-origin',...(data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-QR-Request':'1'},body:JSON.stringify(data)})}); }
 catch { throw Error('You are offline or the server is unavailable. Reconnect and retry.'); }
 let j=await r.json(); if(!r.ok){let e=Error(j.error||'Request failed');e.status=r.status;throw e;} return j;
}
