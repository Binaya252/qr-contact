import {E,F,B,field,fields,card,shared,head,contactRow,fmt} from '../components/ui.js';
export function build(S,timeline){
const C=id=>S.contacts.find(c=>c.id===Number(id)); const EV=id=>S.events.find(e=>e.id===Number(id));const empty=t=>`<div class="empty">${E(t)}</div>`;
function meetings(){return head('Meeting history','Your private history of conversations and introductions.',B('＋ Log meeting','add-meeting'))+`<section class="panel">${timeline(S.meetings)}</section>`}
return meetings;
}
