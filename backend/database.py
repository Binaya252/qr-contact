import sqlite3, secrets, json, datetime
from contextlib import contextmanager
from backend.config import DB, DEMO
from backend.profiles import DEFAULT
from backend.security import pw

@contextmanager
def db():
 DB.parent.mkdir(parents=True, exist_ok=True)
 c=sqlite3.connect(DB, timeout=10); c.row_factory=sqlite3.Row
 c.execute('PRAGMA foreign_keys=ON')
 try:
  with c: yield c
 finally: c.close()
def create_user(c,email,password,profile):
 salt=secrets.token_hex(16); token=secrets.token_urlsafe(18)
 cur=c.execute('INSERT INTO users(email,salt,hash,token,profile) VALUES(?,?,?,?,?)',(email,salt,pw(password,salt),token,json.dumps({**DEFAULT,**profile}))); return cur.lastrowid

def init():
 with db() as c:
  c.execute('PRAGMA journal_mode=WAL')
  c.execute('CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY)')
  from pathlib import Path
  for file in sorted(Path(__file__).with_name('migrations').glob('*.sql')):
   version=int(file.name.split('_')[0])
   if not c.execute('SELECT 1 FROM schema_migrations WHERE version=?',(version,)).fetchone():
    c.executescript('BEGIN IMMEDIATE;\n'+file.read_text()+f'\nINSERT INTO schema_migrations VALUES({version});\nCOMMIT;')
  c.execute('DELETE FROM sessions WHERE expires<=?',(datetime.datetime.now(datetime.timezone.utc).isoformat(),))
  if DEMO and not c.execute('SELECT 1 FROM users LIMIT 1').fetchone():
   a=create_user(c,'demo@qrcontact.test','Demo1234!',{'name':'Alex Morgan','job':'Business Development Manager','company':'Studio North','email':'alex@example.com','phone':'+61 400 555 010','website':'https://example.com','location':'Sydney, NSW','bio':'Building meaningful business connections.'})
   b=create_user(c,'jordan@qrcontact.test','Demo1234!',{'name':'Jordan Lee','job':'Creative Director','company':'Fieldwork Studio','email':'jordan@example.com','location':'Melbourne, VIC','website':'https://example.com'})
   day=datetime.date.today().isoformat(); e=c.execute('INSERT INTO events(uid,name,day,location,notes) VALUES(?,?,?,?,?)',(a,'Sydney Business Meetup',day,'Sydney CBD','Meet founders and local businesses.')).lastrowid
   for linked,details,tag in [(b,{},'Partner'),(None,{'name':'Sam Taylor','job':'Real Estate Agent','company':'Harbour Property','email':'sam@example.com','location':'Sydney, NSW'},'Client'),(None,{'name':'Casey Nguyen','job':'Founder','company':'Good Earth Co.','email':'casey@example.com','location':'Brisbane, QLD'},'Supplier')]:
    cid=c.execute('INSERT INTO contacts(uid,linked,details,tag,created) VALUES(?,?,?,?,?)',(a,linked,json.dumps(details),tag,day)).lastrowid
    if linked: c.execute('INSERT INTO meetings(uid,cid,eid,day,location,notes) VALUES(?,?,?,?,?,?)',(a,cid,e,day,'Sydney CBD','Discussed a potential collaboration.'))
