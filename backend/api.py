import json, sqlite3, secrets, hmac, io, re, datetime, mimetypes
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse
from http.cookies import SimpleCookie
import qrcode
from backend.config import ROOT, PUBLIC_URL, DEMO, REACT_BUILD
from backend.database import db, create_user
from backend.profiles import FIELDS, DEFAULT, public, tidy, vcard
from backend.security import pw, session_digest, session_cookie, allow_auth
class Handler(BaseHTTPRequestHandler):
 def log_message(self, format, *args): pass
 server_version="QRContact"
 sys_version=""
 def send(self,data,status=200,typ='application/json',headers=None):
  if not isinstance(data,bytes): data=(json.dumps(data,ensure_ascii=False) if typ=='application/json' else data).encode()
  self.send_response(status); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(data))); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Cache-Control','no-store'); self.send_header('X-Frame-Options','DENY'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"); self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()'); self.send_header('X-Robots-Tag','noindex, nofollow')
  for k,v in (headers or {}).items(): self.send_header(k,v)
  self.end_headers(); self.wfile.write(data)
 def err(self,msg,status=400): self.send({'error':msg},status)
 def uid(self,c):
  try:
   cookie=SimpleCookie(self.headers.get('Cookie','')); token=cookie['qr_session'].value
   r=c.execute('SELECT uid FROM sessions WHERE token=? AND expires>?',(session_digest(token),datetime.datetime.now(datetime.timezone.utc).isoformat())).fetchone(); return r['uid'] if r else None
  except (KeyError,ValueError): return None
 def login(self,c,uid):
  old=SimpleCookie(self.headers.get('Cookie','')).get('qr_session')
  if old: c.execute('DELETE FROM sessions WHERE token=?',(session_digest(old.value),))
  token=secrets.token_urlsafe(32); expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=7)).isoformat(); c.execute('DELETE FROM sessions WHERE expires<=?',(datetime.datetime.now(datetime.timezone.utc).isoformat(),)); c.execute('INSERT INTO sessions VALUES(?,?,?)',(session_digest(token),uid,expiry)); c.commit(); self.send({'ok':True},headers={'Set-Cookie':session_cookie(token)})
 def get_data(self,c,uid):
  user=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone(); contacts=[]
  for r in c.execute('SELECT * FROM contacts WHERE uid=? ORDER BY id DESC',(uid,)):
   d=json.loads(r['details']); live=False
   if r['linked']:
    u=c.execute('SELECT * FROM users WHERE id=?',(r['linked'],)).fetchone()
    if u and json.loads(u['profile']).get('published',True): d={k:v for k,v in public(u).items() if k in FIELDS}; live=True
    else: d={'name':'Private profile'}
   contacts.append({'id':r['id'],'details':d,'linked':bool(r['linked']),'live':live,'tag':r['tag'],'created':r['created']})
  return {'profile':json.loads(user['profile']),'token':user['token'],'shareUrl':PUBLIC_URL+'/p/'+user['token'],'contacts':contacts,'events':[dict(r) for r in c.execute('SELECT * FROM events WHERE uid=? ORDER BY day DESC,id DESC',(uid,))],'meetings':[dict(r) for r in c.execute('SELECT * FROM meetings WHERE uid=? ORDER BY day DESC,id DESC',(uid,))]}
 def do_GET(self):
  path=urlparse(self.path).path
  if path=='/api/v1/health': return self.send({'status':'ok','version':'0.3.0-alpha.1'})
  if path=='/api/v1/config': return self.send({'demo':DEMO})
  if REACT_BUILD:
   if path in ['/', '/index.html'] or re.fullmatch(r'/p/[\w-]+/?',path):
    return self.send((ROOT/'frontend/dist/index.html').read_bytes(),typ='text/html; charset=utf-8')
   if path in ['/sw.js','/manifest.webmanifest','/offline.html'] or re.fullmatch(r'/assets/[\w.-]+',path):
    file=ROOT/'frontend/dist'/path[1:]
    if not file.is_file(): return self.err('Not found',404)
    typ={'.js':'text/javascript','.webmanifest':'application/manifest+json','.css':'text/css','.html':'text/html'}.get(file.suffix,mimetypes.guess_type(path)[0] or 'application/octet-stream')
    return self.send(file.read_bytes(),typ=typ)
  if not REACT_BUILD and (path=='/' or re.fullmatch(r'/p/[\w-]+',path)):
   return self.send((ROOT/'frontend/legacy.html').read_bytes(),typ='text/html; charset=utf-8')
  if not REACT_BUILD and (path in ['/sw.js','/manifest.webmanifest','/offline.html'] or re.fullmatch(r'/(?:assets|components|views)/[\w.-]+',path) or path in ['/app.js','/api.js','/pwa.js','/style.css']):
   file=ROOT/'frontend'/path[1:]
   if file.is_file():
    typ={'.js':'text/javascript','.webmanifest':'application/manifest+json','.css':'text/css','.html':'text/html'}.get(file.suffix,mimetypes.guess_type(path)[0] or 'application/octet-stream')
    return self.send(file.read_bytes(),typ=typ)
  with db() as c:
   if path=='/api/v1/export':
    uid=self.uid(c)
    return self.send(self.get_data(c,uid),headers={'Content-Disposition':'attachment; filename="qr-contact-export.json"'}) if uid else self.err('Sign in to continue.',401)
   if path=='/api/v1/state':
    uid=self.uid(c); return self.send(self.get_data(c,uid)) if uid else self.err('Sign in to continue.',401)
   m=re.fullmatch(r'/api/v1/(public|qr|vcard)/([\w-]+)',path)
   if m:
    kind,token=m.groups(); r=c.execute('SELECT * FROM users WHERE token=?',(token,)).fetchone()
    if not r or not json.loads(r['profile']).get('published',True): return self.err('This card is unavailable.',404)
    p=public(r)
    if kind=='public': return self.send(p)
    if kind=='vcard': return self.send(vcard(p),typ='text/vcard; charset=utf-8',headers={'Content-Disposition':'attachment; filename="qr-contact.vcf"'})
    base=PUBLIC_URL
    img=qrcode.make(base.rstrip('/')+'/p/'+token); buf=io.BytesIO(); img.save(buf,format='PNG'); return self.send(buf.getvalue(),typ='image/png')
  self.err('Not found',404)
 def do_POST(self):
  try:
   if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.err('JSON required',415)
   origin=self.headers.get('Origin'); host=self.headers.get('Host')
   if self.headers.get('X-QR-Request')!='1' or (origin and origin != PUBLIC_URL): return self.err('Cross-origin request rejected',403)
   length=int(self.headers.get('Content-Length','0'))
   if length<1 or length>100000: return self.err('Request too large',413)
   d=json.loads(self.rfile.read(length)); path=urlparse(self.path).path
   if not isinstance(d,dict): return self.err('Invalid input')
   with db() as c:
    if path in ['/api/v1/login','/api/v1/register']:
     email=str(d.get('email','')).strip().lower(); password=str(d.get('password',''))
     if not allow_auth(self.client_address[0]): return self.err('Too many attempts. Try again later.',429)
     if len(email)>254 or len(password)>256: return self.err('Invalid credentials.')
     if path=='/api/v1/register':
      name=str(d.get('name','')).strip()[:120]
      if not name or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(password)<8 or len(password)>256: return self.err('Enter a name, valid email and password of 8–256 characters.')
      try: uid=create_user(c,email,password,{'name':name,'email':email,'shared':['name','job','company','website'],'published':False})
      except sqlite3.IntegrityError: return self.err('This email is already registered.',409)
      return self.login(c,uid)
     r=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
     candidate=pw(password,r['salt'] if r else '00'*16)
     if not r or not hmac.compare_digest(r['hash'],candidate): return self.err('Incorrect email or password.',401)
     return self.login(c,r['id'])
    uid=self.uid(c)
    if not uid: return self.err('Sign in to continue.',401)
    if path=='/api/v1/logout':
     co=SimpleCookie(self.headers.get('Cookie','')); c.execute('DELETE FROM sessions WHERE token=?',(session_digest(co['qr_session'].value),)); c.commit(); return self.send({'ok':True},headers={'Set-Cookie':session_cookie('',0)})
    if path=='/api/v1/profile':
     p=tidy(d,FIELDS); p['name']=p['name'][:120]
     if p['website'] and (urlparse(p['website']).scheme not in ('http','https') or not urlparse(p['website']).hostname): return self.err('Website must use HTTP or HTTPS.')
     if not p['name']: return self.err('Name is required.')
     for k in ['color','accent']: p[k]=d.get(k) if re.fullmatch(r'#[0-9a-fA-F]{6}',str(d.get(k,''))) else DEFAULT[k]
     if not isinstance(d.get('shared',[]),list) or any(not isinstance(k,str) for k in d.get('shared',[])): return self.err('Sharing fields must be a list.')
     p['layout']=d.get('layout') if d.get('layout') in ['classic','minimal','bold'] else 'classic'; p['shared']=[k for k in FIELDS if k=='name' or k in d.get('shared',[])]; p['published']=d.get('published') is True
     c.execute('UPDATE users SET profile=? WHERE id=?',(json.dumps(p),uid))
    elif path=='/api/v1/contact':
     tag=str(d.get('tag',''))[:80]; details=tidy(d,FIELDS); cid=d.get('id')
     if cid:
      old=c.execute('SELECT * FROM contacts WHERE id=? AND uid=?',(cid,uid)).fetchone()
      if not old: return self.err('Contact not found',404)
      if old['linked']: c.execute('UPDATE contacts SET tag=? WHERE id=? AND uid=?',(tag,cid,uid))
      else:
       if not details['name']: return self.err('Name is required.')
       c.execute('UPDATE contacts SET details=?,tag=? WHERE id=? AND uid=?',(json.dumps(details),tag,cid,uid))
     else:
      if not details['name']: return self.err('Name is required.')
      c.execute('INSERT INTO contacts(uid,details,tag,created) VALUES(?,?,?,?)',(uid,json.dumps(details),tag,datetime.date.today().isoformat()))
    elif path=='/api/v1/connect':
     r=c.execute('SELECT * FROM users WHERE token=?',(str(d.get('token','')),)).fetchone()
     if not r or not json.loads(r['profile']).get('published',True): return self.err('This card is unavailable.',404)
     if r['id']==uid: return self.err('You cannot save your own card.')
     c.execute('INSERT OR IGNORE INTO contacts(uid,linked,details,tag,created) VALUES(?,?,?,?,?)',(uid,r['id'],'{}','',datetime.date.today().isoformat()))
    elif path=='/api/v1/event':
     e=tidy(d,['name','day','location','notes']);
     if e['day']: datetime.date.fromisoformat(e['day'])
     if not e['name'] or not e['day']: return self.err('Event name and date are required.')
     if d.get('id') and not c.execute('SELECT 1 FROM events WHERE id=? AND uid=?',(d['id'],uid)).fetchone(): return self.err('Event not found',404)
     if d.get('id'): c.execute('UPDATE events SET name=?,day=?,location=?,notes=? WHERE id=? AND uid=?',(*e.values(),d['id'],uid))
     else: c.execute('INSERT INTO events(uid,name,day,location,notes) VALUES(?,?,?,?,?)',(uid,*e.values()))
    elif path=='/api/v1/meeting':
     cid=d.get('cid'); eid=d.get('eid') or None
     if not c.execute('SELECT 1 FROM contacts WHERE id=? AND uid=?',(cid,uid)).fetchone(): return self.err('Choose a saved contact.')
     if eid and not c.execute('SELECT 1 FROM events WHERE id=? AND uid=?',(eid,uid)).fetchone(): return self.err('Choose your own event.')
     m=tidy(d,['day','location','notes']);
     if m['day']: datetime.date.fromisoformat(m['day'])
     if not m['day']: return self.err('Meeting date is required.')
     if d.get('id') and not c.execute('SELECT 1 FROM meetings WHERE id=? AND uid=?',(d['id'],uid)).fetchone(): return self.err('Meeting not found',404)
     if d.get('id'): c.execute('UPDATE meetings SET cid=?,eid=?,day=?,location=?,notes=? WHERE id=? AND uid=?',(cid,eid,*m.values(),d['id'],uid))
     else: c.execute('INSERT INTO meetings(uid,cid,eid,day,location,notes) VALUES(?,?,?,?,?,?)',(uid,cid,eid,*m.values()))
    elif path=='/api/v1/rotate-link':
     c.execute('UPDATE users SET token=? WHERE id=?',(secrets.token_urlsafe(18),uid))
    elif path=='/api/v1/delete-account':
     u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
     if not hmac.compare_digest(u['hash'],pw(str(d.get('password',''))[:256],u['salt'])): return self.err('Incorrect password.',403)
     c.execute('DELETE FROM meetings WHERE uid=?',(uid,))
     c.execute('DELETE FROM events WHERE uid=?',(uid,))
     c.execute('DELETE FROM contacts WHERE uid=?',(uid,))
     c.execute('UPDATE contacts SET linked=NULL,details=? WHERE linked=?',(json.dumps({'name':'Deleted profile'}),uid))
     c.execute('DELETE FROM sessions WHERE uid=?',(uid,))
     c.execute('DELETE FROM users WHERE id=?',(uid,)); c.commit()
     return self.send({'ok':True},headers={'Set-Cookie':session_cookie('',0)})
    elif path=='/api/v1/delete':
     table={'contact':'contacts','event':'events','meeting':'meetings'}.get(d.get('type'))
     if not table: return self.err('Invalid item')
     if not c.execute(f'DELETE FROM {table} WHERE id=? AND uid=?',(d.get('id'),uid)).rowcount: return self.err('Item not found',404)
    else: return self.err('Not found',404)
    c.commit(); self.send(self.get_data(c,uid))
  except (ValueError,TypeError,KeyError,json.JSONDecodeError): self.err('Invalid request.')
  except sqlite3.Error: self.err('Database error',500)
