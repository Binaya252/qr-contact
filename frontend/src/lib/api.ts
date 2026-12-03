export class ApiError extends Error {constructor(message:string,public status:number){super(message)}}
export async function api<T>(path:string,data?:object):Promise<T>{
 let response:Response;
 try{response=await fetch('/api/v1/'+path,{credentials:'same-origin',cache:'no-store',...(data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-QR-Request':'1'},body:JSON.stringify(data)})})}catch{throw new Error('Cannot reach QR Contact. Check your connection and try again.')}
 const json=await response.json().catch(()=>({error:'Unexpected server response. Is the backend running?'}));
 if(!response.ok)throw new ApiError(json.error||'Request failed.',response.status);
 return json as T;
}
export function message(e:unknown){return e instanceof Error?e.message:'Something went wrong.'}
