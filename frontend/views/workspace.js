import {build as makeTimeline} from './timeline.js';
import {build as makeOverview} from './overview.js';
import {build as makeStudio} from './card-studio.js';
import {build as makeContacts} from './contacts.js';
import {build as makeEvents} from './events.js';
import {build as makeMeetings} from './meetings.js';

export function workspace(state, query='') {
 const timeline=makeTimeline(state);
 return {home:makeOverview(state,timeline),studio:makeStudio(state),...makeContacts(state,query),events:makeEvents(state),meetings:makeMeetings(state,timeline),timeline};
}
