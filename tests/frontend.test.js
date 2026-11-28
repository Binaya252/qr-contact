import test from 'node:test';
import assert from 'node:assert/strict';
import {E,card,shared,field} from '../frontend/components/ui.js';
import {workspace} from '../frontend/views/workspace.js';
const sample={profile:{name:'Alex Morgan',job:'Manager',company:'Studio',phone:'secret',published:true,shared:['name','job','company'],color:'#174b45',accent:'#d4f4a3',layout:'classic'},contacts:[{id:1,details:{name:'Jordan Lee',job:'Director'},tag:'Partner',live:true}],events:[{id:2,name:'Sydney meetup',day:'2026-11-28',location:'Sydney',notes:'Event'}],meetings:[{id:3,cid:1,eid:2,day:'2026-11-28',location:'Barangaroo',notes:'Discussed partnership'}]};
test('card preview respects shared fields',()=>{assert.equal(shared(sample.profile).phone,undefined);assert.ok(!card(shared(sample.profile)).includes('secret'));assert.match(card(shared(sample.profile)),/Alex Morgan/);});
test('escaping untrusted profile and form content',()=>{assert.equal(E('<script>'), '&lt;script&gt;');assert.ok(!card({name:'<img src=x onerror=alert(1)>',color:'red;bad'}).includes('<img'));assert.match(field('name','Name','" onfocus="evil'),/&quot;/);});
test('workspace renders each view with no browser dependencies',()=>{let w=workspace(sample);for(const name of ['home','studio','contacts','events','meetings'])assert.ok(w[name]().length>100);assert.match(w.home(),/Hello, Alex/);assert.match(w.events(),/Sydney meetup/);});
test('search includes meeting location, event title and private notes',()=>{for(const q of ['Barangaroo','Sydney meetup','partnership','director'])assert.match(workspace(sample,q).filtered(),/Jordan Lee/);assert.match(workspace(sample,'not found').filtered(),/No matching contacts/);});
test('service worker bypasses API and mutating requests',async()=>{const fs=await import('node:fs/promises');const sw=await fs.readFile(new URL('../frontend/sw.js',import.meta.url),'utf8');assert.match(sw,/req.method!==\x27GET\x27/);assert.match(sw,/url.pathname.startsWith\(\x27\/api\/\x27\)/);});

test('custom card colours retain at least 4.5:1 foreground contrast',async()=>{
 const {readable,contrast}=await import('../frontend/components/digital-card.js');
 for(let r=0;r<=255;r+=17)for(let g=0;g<=255;g+=17)for(let b=0;b<=255;b+=17){
  const bg='#'+[r,g,b].map(n=>n.toString(16).padStart(2,'0')).join('');
  assert.ok(contrast(bg,readable(bg))>=4.5,bg);
 }
 assert.match(card({name:'Light card',color:'#ffffff',accent:'#000000'}),/--card-ink:#000000;--badge-ink:#ffffff/);
});
test('empty workspace has direct contact and event actions',()=>{
 const w=workspace({...sample,contacts:[],events:[],meetings:[]});
 assert.match(w.home(),/Start your network/);assert.match(w.home(),/data-act="connect"/);
 assert.match(w.events(),/data-act="add-event"/);assert.match(w.events(),/Remember where you met/);
});
test('manifest icons and versioned static shell files exist',async()=>{
 const fs=await import('node:fs/promises');const root=new URL('../frontend/',import.meta.url);
 const manifest=JSON.parse(await fs.readFile(new URL('manifest.webmanifest',root),'utf8'));
 assert.equal(manifest.display,'standalone');assert.equal(manifest.start_url,'/');
 for(const icon of manifest.icons){const bytes=await fs.readFile(new URL(icon.src.slice(1),root));const [w,h]=icon.sizes.split('x').map(Number);assert.equal(bytes.readUInt32BE(16),w);assert.equal(bytes.readUInt32BE(20),h);}
 const sw=await fs.readFile(new URL('sw.js',root),'utf8');const entries=sw.match(/const SHELL=\[(.*?)\]/)[1].match(/'[^']+'/g).map(x=>x.slice(1,-1));
 for(const entry of entries){assert.ok(!entry.startsWith('/api/'));await fs.access(new URL(entry==='/'?'index.html':entry.slice(1),root));}
});
