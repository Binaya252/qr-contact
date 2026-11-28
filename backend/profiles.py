import json
FIELDS=['name','job','company','email','phone','website','location','bio']
DEFAULT={'name':'','job':'','company':'','email':'','phone':'','website':'','location':'','bio':'','color':'#174b45','accent':'#d4f4a3','layout':'classic','shared':['name','job','company','email','phone','website','location','bio'],'published':True}
def public(row):
 p=json.loads(row['profile']); return {k:p.get(k,'') for k in FIELDS if k=='name' or k in p.get('shared',[])} | {k:p.get(k,DEFAULT[k]) for k in ['color','accent','layout','published']} | {'token':row['token']}
def tidy(data,keys,maxlen=500): return {k:str(data.get(k) or '').strip()[:maxlen] for k in keys}
def esc_v(s): return str(s).replace('\\','\\\\').replace('\r','').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
def vcard(p):
 return '\r\n'.join(['BEGIN:VCARD','VERSION:3.0','FN:'+esc_v(p.get('name','')),'N:'+esc_v(p.get('name',''))+';;;;']+[f'{k}:{esc_v(p[f])}' for k,f in [('ORG','company'),('TITLE','job'),('TEL;TYPE=CELL','phone'),('EMAIL','email'),('URL','website'),('NOTE','bio')] if p.get(f)]+['END:VCARD',''])
