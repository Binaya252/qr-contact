import {E,F,B,field,fields,card,shared,head,contactRow,fmt} from '../components/ui.js';
export function build(S,Q){
const C=id=>S.contacts.find(c=>c.id===Number(id)); const EV=id=>S.events.find(e=>e.id===Number(id));const empty=t=>`<div class="empty">${E(t)}</div>`;
function filtered(){let q=Q.toLowerCase().trim();let rows=S.contacts.filter(c=>(Object.values(c.details).join(' ')+' '+c.tag+' '+S.meetings.filter(m=>m.cid===c.id).map(m=>[m.location,m.notes,m.day,EV(m.eid)?.name].join(' ')).join(' ')).toLowerCase().includes(q));return rows.length?rows.map(contactRow).join(''):empty('No matching contacts.')}
function contacts(){return head('Contacts','Search names, jobs, events, companies and places you met.',B('＋ Add contact','add-contact'))+`<section class="panel"><div class="search"><input id="search" aria-label="Search contacts" placeholder="Search your network…">${B('⌗ Connect by link','connect','secondary')}${B('Refresh','refresh','secondary')}</div><div id="contactlist">${filtered()}</div></section>`}
return {contacts,filtered};
}
