import tempfile,threading,http.client,json,time,sqlite3
from pathlib import Path
from http.server import ThreadingHTTPServer
import session_gateway as g
class Mock:
 def __init__(self):self.calls=[];self.up=True
 def request(self,method,path):return (200 if self.up else 503),b'{}'
 def authenticated(self,method,path,body):
  self.calls.append((method,path,body));return 200,b'{"fixture":"private-synthetic"}'
with tempfile.TemporaryDirectory() as td:
 store=g.SessionStore(Path(td)/'sessions.sqlite');m=Mock();h='fixture.invalid:443';origin='https://'+h
 s=ThreadingHTTPServer(('127.0.0.1',0),g.make_handler({'host':h},store,m));threading.Thread(target=s.serve_forever,daemon=True).start()
 def req(data,ident=None,origin_value=origin,site='same-origin',method='POST',path='/owner/session',host=h):
  hdr={'Host':host,'Content-Type':'application/json','Sec-Fetch-Site':site}
  if origin_value is not None:hdr['Origin']=origin_value
  if ident is not None:hdr['Cookie']=ident
  conn=http.client.HTTPConnection('127.0.0.1',s.server_address[1],timeout=4)
  try:
   conn.request(method,path,body=json.dumps(data).encode(),headers=hdr);r=conn.getresponse();b=r.read();return r.status,json.loads(b),r.getheader('Set-Cookie'),r.getheader('Access-Control-Allow-Origin')
  finally:conn.close()
 action={'action':'api','method':'GET','path':'/api/reservations'}
 assert req(action)[0]==401 and not m.calls
 assert req({'action':'status'})[:2]==(200,{'authenticated':False})
 assert req(action,method='GET')[0]==404 and req(action,path='/owner/session?x=1')[0]==404
 assert req(action,origin_value=None)[0]==403 and req(action,host='evil.invalid')[0]==403
 pair=store.issue('fixture-browser');code,b,cookie,cors=req({'action':'claim','token':pair})
 assert code==200 and b=={'authenticated':True} and cors is None and all(x in cookie for x in ('HttpOnly','Secure','SameSite=Strict','Path=/'))
 ident=cookie.split(';',1)[0];token=ident.split('=',1)[1]
 assert token not in json.dumps(b) and pair not in json.dumps(b)
 assert req({'action':'claim','token':pair})[0]==401
 assert req(action,ident,origin_value='https://evil.invalid',site='cross-site')[0]==403
 assert req(action,ident,site='cross-site')[0]==403
 assert req(action,ident+'; '+ident)[0]==401
 assert req(action,ident[:-1]+('A' if ident[-1]!='A' else 'B'))[0]==401
 assert req({'action':'api','method':'GET','path':'/api/login'},ident)[0]==404
 assert req({'action':'api','method':'POST','path':'/api/token'},ident)[0]==404
 assert req({'action':'api','method':'GET','path':'/api/reservations','query':'secret=x'},ident)[0]==400
 assert not m.calls
 st,b,cookie,_=req(action,ident);assert st==200 and b['data']=={'fixture':'private-synthetic'} and b['authenticated']
 assert m.calls==[('GET','/api/reservations',None)]
 write={'action':'api','method':'POST','path':'/api/reservations','body':{'fixture':True}}
 assert req(write,ident,origin_value=None)[0]==403 and len(m.calls)==1
 assert req(write,ident)[0]==200 and m.calls[-1][:2]==('POST','/api/reservations')
 # Renewal reissues exactly same HttpOnly session cookie, no body token.
 with sqlite3.connect(store.path) as c:c.execute('UPDATE sessions SET used=? WHERE keyhash=?',(int(time.time())-g.RENEW_AFTER-5,g.digest(token)))
 st,b,renew,_=req({'action':'status'},ident);assert st==200 and b=={'authenticated':True,'available':True} and renew.startswith(ident+';') and token not in json.dumps(b)
 m.up=False;st,b,_,_=req({'action':'status'},ident);assert st==200 and b=={'authenticated':True,'available':False}
 m.up=True;assert req({'action':'status'},ident)[1]=={'authenticated':True,'available':True}
 assert req({'action':'logout'},ident)[2].find('Max-Age=0')>=0 and req(action,ident)[0]==401
 pair=store.issue('revocation');_,_,c,_=req({'action':'claim','token':pair});ident2=c.split(';',1)[0];store.revoke('revocation');assert req(action,ident2)[0]==401
 print('PASS RPC exact POST only, Host/Origin/CSRF, no CORS, anon/tampered/duplicate/replay denied, mock owner read+write, no token in body, renewal, owner offline fallback status, logout/revoke')
 s.shutdown()
