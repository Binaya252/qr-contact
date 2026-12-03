"""Real HTTP integration tests, isolated in a temporary SQLite database."""
import json, threading, http.client, sqlite3
from http.server import ThreadingHTTPServer
from pathlib import Path
import pytest
from backend import database, api, security

class Client:
    def __init__(self, port): self.port=port; self.cookie=''
    def call(self, path, body=None, headers=None):
        c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=5)
        h={'Cookie':self.cookie} if self.cookie else {}
        if body is not None: h.update({'Content-Type':'application/json','X-QR-Request':'1'})
        h.update(headers or {})
        c.request('GET' if body is None else 'POST',path,json.dumps(body) if body is not None else None,h)
        r=c.getresponse(); data=r.read(); result=(r.status,dict(r.getheaders()),json.loads(data) if 'application/json' in r.getheader('Content-Type','') else data)
        if r.getheader('Set-Cookie'): self.cookie=r.getheader('Set-Cookie').split(';')[0]
        c.close(); return result
    def get(self,path): return self.call('/api/v1/'+path)
    def post(self,path,body,**kw): return self.call('/api/v1/'+path,body,**kw)
    def register(self,email,name): assert self.post('register',{'email':email,'password':'TestPass123!','name':name})[0]==200
    def state(self): return self.get('state')[2]

@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setattr(database,'DB',tmp_path/'test.sqlite3');monkeypatch.setattr(database,'DEMO',False);monkeypatch.setattr(api,'DEMO',False)
    security._attempts.clear(); database.init();database.init()
    server=ThreadingHTTPServer(('127.0.0.1',0),api.Handler);port=server.server_address[1]
    monkeypatch.setattr(api,'PUBLIC_URL',f'http://127.0.0.1:{port}')
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try: yield Client(port),Client(port),tmp_path/'test.sqlite3'
    finally: server.shutdown();server.server_close();thread.join()

def test_auth_and_hashed_session(app):
    a,b,db=app; assert a.get('state')[0]==401; a.register('a@test.com','A'); assert a.state()['profile']['published'] is False
    with sqlite3.connect(db) as c:
        token=c.execute('SELECT token FROM sessions').fetchone()[0]; assert token!=a.cookie.split('=',1)[1]; assert len(token)==64
        assert c.execute('SELECT COUNT(*) FROM schema_migrations').fetchone()[0]==2
    assert a.post('logout',{})[0]==200; assert a.get('state')[0]==401
    assert a.post('login',{'email':'a@test.com','password':'wrong'})[0]==401
    assert a.post('login',{'email':'a@test.com','password':'TestPass123!'})[0]==200

def test_living_contact_privacy_and_rotation(app):
    a,b,_=app;a.register('a@test.com','Alice');b.register('b@test.com','Ben');token=b.state()['token']
    assert a.get('public/'+token)[0]==404
    p=b.state()['profile'];p.update(published=True,job='Director',phone='private',shared=['name','job']);assert b.post('profile',p)[0]==200
    assert a.get('public/'+token)[2]['job']=='Director';assert 'phone' not in a.get('public/'+token)[2]
    assert a.get('qr/'+token)[2].startswith(b'\x89PNG');assert b'BEGIN:VCARD' in a.get('vcard/'+token)[2]
    assert a.post('connect',{'token':token})[0]==200;assert a.post('connect',{'token':token})[0]==200;assert len(a.state()['contacts'])==1
    cid=a.state()['contacts'][0]['id'];a.post('contact',{'id':cid,'tag':'Client'})
    p['job']='Founder';b.post('profile',p);assert a.state()['contacts'][0]['details']['job']=='Founder';assert a.state()['contacts'][0]['tag']=='Client'
    assert b.post('rotate-link',{})[0]==200;assert a.get('public/'+token)[0]==404;assert a.state()['contacts'][0]['live']
    p['published']=False;b.post('profile',p);assert a.state()['contacts'][0]['details']=={'name':'Private profile'}

def test_events_meetings_isolation(app):
    a,b,_=app;a.register('a@test.com','A');b.register('b@test.com','B')
    a.post('contact',{'name':'Contact','job':'Designer'});cid=a.state()['contacts'][0]['id']
    a.post('event',{'name':'Sydney meetup','day':'2026-11-28','location':'Sydney'});eid=a.state()['events'][0]['id']
    assert a.post('meeting',{'cid':cid,'eid':eid,'day':'2026-11-28','location':'Sydney CBD','notes':'Private'})[0]==200
    mid=a.state()['meetings'][0]['id'];assert b.state()['meetings']==[]
    assert b.post('meeting',{'cid':cid,'eid':eid,'day':'2026-11-28'})[0]==400
    assert b.post('delete',{'type':'meeting','id':mid})[0]==404
    assert b.post('event',{'id':eid,'name':'Changed','day':'2026-11-28'})[0]==404
    assert b.post('contact',{'id':cid,'name':'Changed'})[0]==404
    assert a.state()['meetings'][0]['notes']=='Private'
    assert a.post('event',{'name':'Bad date','day':'invalid'})[0]==400
    assert a.post('delete',{'type':'event','id':eid})[0]==200;assert a.state()['meetings'][0]['eid'] is None

def test_csrf_headers_and_export_deletion(app):
    a,b,_=app;a.register('a@test.com','A')
    assert a.post('contact',{'name':'Bad'},headers={'X-QR-Request':'0'})[0]==403
    assert a.post('contact',{'name':'Bad'},headers={'Origin':'https://foreign.test'})[0]==403
    status,h,data=a.get('state');assert h['Cache-Control']=='no-store';assert "script-src 'self'" in h['Content-Security-Policy']
    assert a.get('export')[0]==200;assert b.get('export')[0]==401
    assert a.post('delete-account',{'password':'wrong'})[0]==403
    assert a.post('delete-account',{'password':'TestPass123!'})[0]==200;assert a.get('state')[0]==401

def test_pwa_assets(app):
    a,_,_=app
    assert a.call('/')[0]==200;assert a.call('/manifest.webmanifest')[0]==200
    assert a.call('/sw.js')[0]==200;assert a.call('/assets/icon-192.png')[2].startswith(b'\x89PNG')
    assert a.call('/backend/config.py')[0]==404
    assert a.call('/components/ui.js')[0]==200
    assert a.get('config')[2]=={'demo':False}

def test_rate_limit(app):
    a,_,_=app
    for _ in range(15): assert a.post('login',{'email':'unknown@test.com','password':'wrong'})[0]==401
    assert a.post('login',{'email':'unknown@test.com','password':'wrong'})[0]==429

def test_react_build_static_routes(app,tmp_path,monkeypatch):
    a,_,_=app;dist=tmp_path/'frontend'/'dist';(dist/'assets').mkdir(parents=True)
    (dist/'index.html').write_text('<div id="root">React test fixture</div>')
    (dist/'sw.js').write_text('/* test fixture */')
    (dist/'assets'/'index-test.js').write_text('/* test fixture */')
    monkeypatch.setattr(api,'ROOT',tmp_path);monkeypatch.setattr(api,'REACT_BUILD',True)
    assert a.call('/')[0]==200 and a.call('/index.html')[0]==200
    assert a.call('/p/sample-token')[2]==b'<div id="root">React test fixture</div>'
    assert a.call('/sw.js')[0]==200 and a.call('/assets/index-test.js')[0]==200
    assert a.call('/assets/missing.js')[0]==404 and a.call('/backend/config.py')[0]==404
    assert a.get('state')[0]==401
