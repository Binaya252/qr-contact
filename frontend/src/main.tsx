import {useEffect,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {HashRouter} from 'react-router-dom';
import {Brand} from './components/ui';
import {PwaStatus} from './components/PwaStatus';
import {Auth,PublicCard} from './features/auth';
import {WorkspaceView} from './features/workspace';
import {api,ApiError,message} from './lib/api';
import type {PublicProfile,Workspace} from './lib/model';
import './styles.css';
const publicToken=/^\/p\/([\w-]+)\/?$/.exec(location.pathname)?.[1];
function App(){const [s,setS]=useState<Workspace|null>(null),[publicProfile,setPublic]=useState<PublicProfile|null>(null),[loading,setLoading]=useState(true),[demo,setDemo]=useState(false),[err,setErr]=useState('');async function login(){let state=await api<Workspace>('state');const pending=sessionStorage.getItem('qr_pending');if(pending){sessionStorage.removeItem('qr_pending');try{state=await api<Workspace>('connect',{token:pending})}catch(e){window.alert(message(e))}}setS(state)}useEffect(()=>{let live=true;async function init(){try{if(publicToken){const p=await api<PublicProfile>('public/'+publicToken);if(live)setPublic(p)}else{const c=await api<{demo:boolean}>('config');if(live)setDemo(c.demo);await login()}}catch(e){if(live&&(!(e instanceof ApiError)||e.status!==401||publicToken))setErr(message(e))}finally{if(live)setLoading(false)}}void init();return()=>{live=false}},[]);return <><PwaStatus/>{loading?<main className="authwrap"><Brand/><p role="status">Loading QR Contact…</p></main>:err?<main className="authwrap"><Brand/><section className="panel stack"><h1>{publicToken?'Card unavailable':'Connection required'}</h1><p role="alert">{err}</p><a href="/">{publicToken?'Open QR Contact':'Try again'}</a></section></main>:publicProfile?<PublicCard p={publicProfile}/>:s?<HashRouter><WorkspaceView s={s} setState={setS} logout={()=>{setS(null);location.hash='/'}}/></HashRouter>:<Auth demo={demo} onLogin={login}/>}</>}
createRoot(document.getElementById('root')!).render(<App/>);
