import {E,F,B,field,fields,card,shared,head,contactRow,fmt} from '../components/ui.js';
export function build(S){
const C=id=>S.contacts.find(c=>c.id===Number(id)); const EV=id=>S.events.find(e=>e.id===Number(id));const empty=t=>`<div class="empty">${E(t)}</div>`;
function events(){return head('Events','Create private networking groups and remember people you met.',B('＋ New event','add-event'))+`<div class="grid cols2">${S.events.length?S.events.map(e=>{let n=new Set(S.meetings.filter(m=>m.eid===e.id).map(m=>m.cid)).size;return `<section class="panel eventcard"><div class="row spread"><span class="datebox">${E(fmt(e.day))}</span><span class="tag">${n} contact${n===1?'':'s'}</span></div><h2>${E(e.name)}</h2><p class="muted">⌖ ${E(e.location||'No location')}</p><p>${E(e.notes)}</p><div class="actionrow">${B('View event','event-detail','',`data-id="${e.id}"`)}${B('Edit','edit-event','secondary',`data-id="${e.id}"`)}</div></section>`}).join(''):`<div class="empty event-empty"><h3>Remember where you met</h3><p>Create a private event to group introductions and meeting notes.</p>${B('Create an event','add-event')}</div>`}</div>`}
return events;
}
