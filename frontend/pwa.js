const bar=document.querySelector('#pwa-bar'), message=document.querySelector('#pwa-message'), install=document.querySelector('#pwa-install'), update=document.querySelector('#pwa-update');
let promptEvent, waiting;
function refresh(){bar.hidden=navigator.onLine&&!promptEvent&&!waiting;message.textContent=!navigator.onLine?'Offline · Reconnect to access or change contacts.':waiting?'A new version is ready.':'Install QR Contact for quick access.';install.hidden=!promptEvent;update.hidden=!waiting;}
window.addEventListener('online',refresh);window.addEventListener('offline',refresh);
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();promptEvent=e;refresh();});
window.addEventListener('appinstalled',()=>{promptEvent=null;refresh();});
install.addEventListener('click',async()=>{if(promptEvent){await promptEvent.prompt();promptEvent=null;refresh();}});
update.addEventListener('click',()=>{if(waiting&&confirm('Reload the app? Unsaved changes will be lost.')){waiting.postMessage('SKIP_WAITING');}});
if('serviceWorker' in navigator){let reload=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(reload)location.reload();});navigator.serviceWorker.register('/sw.js').then(reg=>{function offer(){if(reg.waiting&&navigator.serviceWorker.controller){waiting=reg.waiting;reload=true;refresh();}}offer();reg.addEventListener('updatefound',()=>reg.installing?.addEventListener('statechange',offer));}).catch(()=>{});}
refresh();
