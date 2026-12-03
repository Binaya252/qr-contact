import { readdirSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
function walk(dir){return readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?(['node_modules','dist','.git'].includes(e.name)?[]:walk(join(dir,e.name))):[join(dir,e.name)]);}
for(const f of walk('frontend').filter(x=>x.endsWith('.js'))){const p=spawnSync(process.execPath,['--check',f],{stdio:'inherit'});if(p.status!==0)process.exit(p.status||1);}
console.log('All frontend modules passed syntax validation.');
