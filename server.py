#!/usr/bin/env python3
"""QR Contact local MVP. Run: python server.py"""
import os, json, sqlite3, secrets, hashlib, hmac, io, re, datetime, mimetypes
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from http.cookies import SimpleCookie
import qrcode
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('QR_DB', ROOT/'contacts.sqlite3'))
PORT=int(os.environ.get('PORT','8000'))
FIELDS=['name','job','company','email','phone','website','location','bio']
DEFAULT={'name':'','job':'','company':'','email':'','phone':'','website':'','location':'','bio':'','color':'#174b45','accent':'#d4f4a3','layout':'classic','shared':['name','job','company','email','phone','website','location','bio'],'published':True}
def db():
 c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def pw(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),250000).hex()
def create_user(c,email,password,profile):
 salt=secrets.token_hex(16); token=secrets.token_urlsafe(18)
 cur=c.execute('INSERT INTO users(email,salt,hash,token,profile) VALUES(?,?,?,?,?)',(email,salt,pw(password,salt),token,json.dumps({**DEFAULT,**profile}))); return cur.lastrowid

def init():
 with db() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,salt TEXT,hash TEXT,token TEXT UNIQUE,profile TEXT);
 CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid INTEGER REFERENCES users(id),expires TEXT);
 CREATE TABLE IF NOT EXISTS contacts(id INTEGER PRIMARY KEY,uid INTEGER REFERENCES users(id),linked INTEGER REFERENCES users(id),details TEXT,tag TEXT DEFAULT '',created TEXT,UNIQUE(uid,linked));
 CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,uid INTEGER REFERENCES users(id),name TEXT,day TEXT,location TEXT,notes TEXT);
 CREATE TABLE IF NOT EXISTS meetings(id INTEGER PRIMARY KEY,uid INTEGER REFERENCES users(id),cid INTEGER REFERENCES contacts(id) ON DELETE CASCADE,eid INTEGER REFERENCES events(id) ON DELETE SET NULL,day TEXT,location TEXT,notes TEXT);''')
  if not c.execute('SELECT 1 FROM users LIMIT 1').fetchone():
   a=create_user(c,'demo@qrcontact.test','Demo1234!',{'name':'Alex Morgan','job':'Business Development Manager','company':'Studio North','email':'alex@example.com','phone':'+61 400 555 010','website':'https://example.com','location':'Sydney, NSW','bio':'Building meaningful business connections.'})
   b=create_user(c,'jordan@qrcontact.test','Demo1234!',{'name':'Jordan Lee','job':'Creative Director','company':'Fieldwork Studio','email':'jordan@example.com','location':'Melbourne, VIC','website':'https://example.com'})
   day=datetime.date.today().isoformat(); e=c.execute('INSERT INTO events(uid,name,day,location,notes) VALUES(?,?,?,?,?)',(a,'Sydney Business Meetup',day,'Sydney CBD','Meet founders and local businesses.')).lastrowid
   for linked,details,tag in [(b,{},'Partner'),(None,{'name':'Sam Taylor','job':'Real Estate Agent','company':'Harbour Property','email':'sam@example.com','location':'Sydney, NSW'},'Client'),(None,{'name':'Casey Nguyen','job':'Founder','company':'Good Earth Co.','email':'casey@example.com','location':'Brisbane, QLD'},'Supplier')]:
    cid=c.execute('INSERT INTO contacts(uid,linked,details,tag,created) VALUES(?,?,?,?,?)',(a,linked,json.dumps(details),tag,day)).lastrowid
    if linked: c.execute('INSERT INTO meetings(uid,cid,eid,day,location,notes) VALUES(?,?,?,?,?,?)',(a,cid,e,day,'Sydney CBD','Discussed a potential collaboration.'))

def public(row):
 p=json.loads(row['profile']); return {k:p.get(k,'') for k in FIELDS if k=='name' or k in p.get('shared',[])} | {k:p.get(k,DEFAULT[k]) for k in ['color','accent','layout','published']} | {'token':row['token']}
def tidy(data,keys,maxlen=500): return {k:str(data.get(k,'')).strip()[:maxlen] for k in keys}
def esc_v(s): return str(s).replace('\\','\\\\').replace('\r','').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
def vcard(p):
 return '\r\n'.join(['BEGIN:VCARD','VERSION:3.0','FN:'+esc_v(p.get('name','')),'N:'+esc_v(p.get('name',''))+';;;;']+[f'{k}:{esc_v(p[f])}' for k,f in [('ORG','company'),('TITLE','job'),('TEL;TYPE=CELL','phone'),('EMAIL','email'),('URL','website'),('NOTE','bio')] if p.get(f)]+['END:VCARD',''])
class Handler(BaseHTTPRequestHandler):
 def send(self,data,status=200,typ='application/json',headers=None):
  if not isinstance(data,bytes): data=(json.dumps(data,ensure_ascii=False) if typ=='application/json' else data).encode()
  self.send_response(status); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(data))); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Cache-Control','no-store'); self.send_header('X-Frame-Options','DENY')
  for k,v in (headers or {}).items(): self.send_header(k,v)
  self.end_headers(); self.wfile.write(data)
 def err(self,msg,status=400): self.send({'error':msg},status)
 def uid(self,c):
  try:
   cookie=SimpleCookie(self.headers.get('Cookie','')); token=cookie['qr_session'].value
   r=c.execute('SELECT uid FROM sessions WHERE token=? AND expires>?',(token,datetime.datetime.now(datetime.timezone.utc).isoformat())).fetchone(); return r['uid'] if r else None
  except (KeyError,ValueError): return None
 def login(self,c,uid):
  token=secrets.token_urlsafe(32); expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=7)).isoformat(); c.execute('INSERT INTO sessions VALUES(?,?,?)',(token,uid,expiry)); c.commit(); self.send({'ok':True},headers={'Set-Cookie':f'qr_session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=604800'+('; Secure' if os.environ.get('QR_SECURE_COOKIE')=='1' else '')})
 def get_data(self,c,uid):
  user=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone(); contacts=[]
  for r in c.execute('SELECT * FROM contacts WHERE uid=? ORDER BY id DESC',(uid,)):
   d=json.loads(r['details']); live=False
   if r['linked']:
    u=c.execute('SELECT * FROM users WHERE id=?',(r['linked'],)).fetchone()
    if u and json.loads(u['profile']).get('published',True): d={k:v for k,v in public(u).items() if k in FIELDS}; live=True
    else: d={'name':'Private profile'}
   contacts.append({'id':r['id'],'details':d,'linked':bool(r['linked']),'live':live,'tag':r['tag'],'created':r['created']})
  return {'profile':json.loads(user['profile']),'token':user['token'],'contacts':contacts,'events':[dict(r) for r in c.execute('SELECT * FROM events WHERE uid=? ORDER BY day DESC,id DESC',(uid,))],'meetings':[dict(r) for r in c.execute('SELECT * FROM meetings WHERE uid=? ORDER BY day DESC,id DESC',(uid,))]}
 def do_GET(self):
  path=urlparse(self.path).path
  if path=='/' or path.startswith('/p/'):
   return self.send((ROOT/'index.html').read_bytes(),typ='text/html; charset=utf-8')
  if path in ['/app.js','/style.css']:
   return self.send((ROOT/path[1:]).read_bytes(),typ=mimetypes.guess_type(path)[0]+'; charset=utf-8')
  with db() as c:
   if path=='/api/state':
    uid=self.uid(c); return self.send(self.get_data(c,uid)) if uid else self.err('Sign in to continue.',401)
   m=re.fullmatch(r'/api/(public|qr|vcard)/([\w-]+)',path)
   if m:
    kind,token=m.groups(); r=c.execute('SELECT * FROM users WHERE token=?',(token,)).fetchone()
    if not r or not json.loads(r['profile']).get('published',True): return self.err('This card is unavailable.',404)
    p=public(r)
    if kind=='public': return self.send(p)
    if kind=='vcard': return self.send(vcard(p),typ='text/vcard; charset=utf-8',headers={'Content-Disposition':'attachment; filename="qr-contact.vcf"'})
    base=os.environ.get('QR_PUBLIC_URL') or 'http://'+self.headers.get('Host',f'localhost:{PORT}')
    img=qrcode.make(base.rstrip('/')+'/p/'+token); buf=io.BytesIO(); img.save(buf,format='PNG'); return self.send(buf.getvalue(),typ='image/png')
  self.err('Not found',404)
 def do_POST(self):
  try:
   if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.err('JSON required',415)
   origin=self.headers.get('Origin'); host=self.headers.get('Host')
   if origin and urlparse(origin).netloc!=host: return self.err('Cross-origin request rejected',403)
   length=int(self.headers.get('Content-Length','0'))
   if length>100000: return self.err('Request too large',413)
   d=json.loads(self.rfile.read(length)); path=urlparse(self.path).path
   if not isinstance(d,dict): return self.err('Invalid input')
   with db() as c:
    if path in ['/api/login','/api/register']:
     email=str(d.get('email','')).strip().lower(); password=str(d.get('password',''))
     if path=='/api/register':
      name=str(d.get('name','')).strip()[:120]
      if not name or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(password)<8 or len(password)>256: return self.err('Enter a name, valid email and password of 8–256 characters.')
      try: uid=create_user(c,email,password,{'name':name,'email':email,'shared':['name','job','company','website'],'published':False})
      except sqlite3.IntegrityError: return self.err('This email is already registered.',409)
      return self.login(c,uid)
     r=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
     if not r or not hmac.compare_digest(r['hash'],pw(password,r['salt'])): return self.err('Incorrect email or password.',401)
     return self.login(c,r['id'])
    uid=self.uid(c)
    if not uid: return self.err('Sign in to continue.',401)
    if path=='/api/logout':
     co=SimpleCookie(self.headers.get('Cookie','')); c.execute('DELETE FROM sessions WHERE token=?',(co['qr_session'].value,)); c.commit(); return self.send({'ok':True},headers={'Set-Cookie':'qr_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'})
    if path=='/api/profile':
     p=tidy(d,FIELDS); p['name']=p['name'][:120]
     if not p['name']: return self.err('Name is required.')
     for k in ['color','accent']: p[k]=d.get(k) if re.fullmatch(r'#[0-9a-fA-F]{6}',str(d.get(k,''))) else DEFAULT[k]
     p['layout']=d.get('layout') if d.get('layout') in ['classic','minimal','bold'] else 'classic'; p['shared']=[k for k in FIELDS if k=='name' or k in d.get('shared',[])]; p['published']=bool(d.get('published',False))
     c.execute('UPDATE users SET profile=? WHERE id=?',(json.dumps(p),uid))
    elif path=='/api/contact':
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
    elif path=='/api/connect':
     r=c.execute('SELECT * FROM users WHERE token=?',(str(d.get('token','')),)).fetchone()
     if not r or not json.loads(r['profile']).get('published',True): return self.err('This card is unavailable.',404)
     if r['id']==uid: return self.err('You cannot save your own card.')
     c.execute('INSERT OR IGNORE INTO contacts(uid,linked,details,tag,created) VALUES(?,?,?,?,?)',(uid,r['id'],'{}','',datetime.date.today().isoformat()))
    elif path=='/api/event':
     e=tidy(d,['name','day','location','notes']);
     if not e['name'] or not e['day']: return self.err('Event name and date are required.')
     if d.get('id'): c.execute('UPDATE events SET name=?,day=?,location=?,notes=? WHERE id=? AND uid=?',(*e.values(),d['id'],uid))
     else: c.execute('INSERT INTO events(uid,name,day,location,notes) VALUES(?,?,?,?,?)',(uid,*e.values()))
    elif path=='/api/meeting':
     cid=d.get('cid'); eid=d.get('eid') or None
     if not c.execute('SELECT 1 FROM contacts WHERE id=? AND uid=?',(cid,uid)).fetchone(): return self.err('Choose a saved contact.')
     if eid and not c.execute('SELECT 1 FROM events WHERE id=? AND uid=?',(eid,uid)).fetchone(): return self.err('Choose your own event.')
     m=tidy(d,['day','location','notes']);
     if not m['day']: return self.err('Meeting date is required.')
     if d.get('id'): c.execute('UPDATE meetings SET cid=?,eid=?,day=?,location=?,notes=? WHERE id=? AND uid=?',(cid,eid,*m.values(),d['id'],uid))
     else: c.execute('INSERT INTO meetings(uid,cid,eid,day,location,notes) VALUES(?,?,?,?,?,?)',(uid,cid,eid,*m.values()))
    elif path=='/api/delete':
     table={'contact':'contacts','event':'events','meeting':'meetings'}.get(d.get('type'))
     if not table: return self.err('Invalid item')
     c.execute(f'DELETE FROM {table} WHERE id=? AND uid=?',(d.get('id'),uid))
    else: return self.err('Not found',404)
    c.commit(); self.send(self.get_data(c,uid))
  except (ValueError,TypeError,KeyError,json.JSONDecodeError): self.err('Invalid request.')
  except sqlite3.Error as e: print(e); self.err('Database error',500)
if __name__=='__main__':
 init(); host=os.environ.get('QR_HOST','127.0.0.1'); print(f'QR Contact running at http://{host}:{PORT}',flush=True); ThreadingHTTPServer((host,PORT),Handler).serve_forever()
