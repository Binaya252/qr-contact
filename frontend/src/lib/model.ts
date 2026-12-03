export const fields = [['name','Full name'],['job','Job title'],['company','Company'],['email','Email'],['phone','Phone'],['website','Website'],['location','Location'],['bio','About']] as const;
export type FieldName = typeof fields[number][0];
export type Details = Partial<Record<FieldName,string>>;
export type Layout = 'classic'|'minimal'|'bold';
export type Profile = Details & {color:string; accent:string; layout:Layout; published:boolean; shared:FieldName[]};
export type PublicProfile = Details & Pick<Profile,'color'|'accent'|'layout'|'published'> & {token:string};
export type Contact = {id:number; details:Details; linked:boolean; live:boolean; tag:string; created:string};
export type EventRecord = {id:number; name:string; day:string; location:string; notes:string};
export type Meeting = {id:number; cid:number; eid:number|null; day:string; location:string; notes:string};
export type Workspace = {profile:Profile; token:string; shareUrl:string; contacts:Contact[]; events:EventRecord[]; meetings:Meeting[]};
export function initials(name?:string){return (name?.trim()||'?').split(/\s+/).slice(0,2).map(x=>x[0]).join('').toUpperCase()}
export function today(){const d=new Date();return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,10)}
export function fmt(day:string){return new Date(day+'T12:00:00').toLocaleDateString('en-AU',{day:'numeric',month:'short',year:'numeric'})}
export function shared(p:Profile){return Object.fromEntries(Object.entries(p).filter(([k])=>!fields.some(([f])=>f===k)||k==='name'||p.shared.includes(k as FieldName))) as Profile}
export function color(value:string|undefined,fallback:string){return /^#[\da-f]{6}$/i.test(value||'')?value!:fallback}
export function luminance(hex:string){const channels=color(hex,'#174b45').slice(1).match(/../g)!.map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*channels[0]+.7152*channels[1]+.0722*channels[2]}
export function contrast(a:string,b:string){const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
export function readable(bg:string){return contrast(bg,'#ffffff')>=contrast(bg,'#000000')?'#ffffff':'#000000'}
export function searchContacts(s:Workspace,q:string){return s.contacts.filter(c=>[...Object.values(c.details),c.tag,...s.meetings.filter(m=>m.cid===c.id).flatMap(m=>[m.location,m.notes,m.day,s.events.find(e=>e.id===m.eid)?.name])].join(' ').toLowerCase().includes(q.trim().toLowerCase()))}
export function tokenFrom(input:string){let t=input.trim();try{const u=new URL(t);if(!/^https?:$/.test(u.protocol)||!/^\/p\/[\w-]+\/?$/.test(u.pathname))throw Error();t=u.pathname.split('/')[2]}catch{if(!/^[\w-]+$/.test(t))throw Error('Enter a valid QR Contact profile URL or token.')}return t}
