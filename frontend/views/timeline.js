import {E,F,B,field,fields,card,shared,head,contactRow,fmt} from '../components/ui.js';
export function build(S){
const C=id=>S.contacts.find(c=>c.id===Number(id)); const EV=id=>S.events.find(e=>e.id===Number(id));const empty=t=>`<div class="empty">${E(t)}</div>`;
function timeline(rows){return rows.length?`<div class="timeline">${rows.map(m=>`<article><div class="row spread"><b>${E(C(m.cid)?.details.name||'Contact')}</b><small>${E(fmt(m.day))}</small></div><p class="muted">${E([EV(m.eid)?.name,m.location].filter(Boolean).join(' · ')||'Meeting')}</p><p>${E(m.notes)}</p><div class="row">${B('Edit','edit-meeting','ghost',`data-id="${m.id}"`)}${B('Delete','delete-meeting','ghost',`data-id="${m.id}"`)}</div></article>`).join('')}</div>`:empty('No meetings recorded yet.')}
return timeline;
}
