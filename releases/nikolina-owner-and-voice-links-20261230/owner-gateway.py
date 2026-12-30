"""Owner-only Nikolina gateway. Loopback behind Tailscale Serve identity injection.
No browser credentials; upstream application JWT obtained via existing local login.
"""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import http.client,json,urllib.parse,hmac,re,os,sys,threading,time
from pathlib import Path
from dotenv import dotenv_values

MAX_BODY=2*1024*1024
MAX_REPLY=16*1024*1024
ROUTES={
 'admin-dashboard':{'','reservations','tables','menu','calls','settings'},
 'dev-dashboard':{'','pipeline','tools','vad','status'}
}
API_RULES=[
 ('GET',r'/api/(?:health|stats|reservations|tables|restaurant|calls|menu|check_availability)'),
 ('POST',r'/api/(?:reservations|tables|menu)'),
 ('PUT',r'/api/(?:restaurant|tables/\d+|menu/\d+)'),
 ('DELETE',r'/api/(?:reservations|tables|menu)/\d+'),
 ('GET',r'/api/dev/(?:llm-config|models|voices|pipeline-catalog|pipeline-config|pipeline-configs|providers/status|status|logs)'),
 ('PUT',r'/api/dev/(?:llm-config|pipeline-config/\d+)'),
 ('POST',r'/api/dev/(?:pipeline-config/\d+/activate|reset-agent)'),
]
class Upstream:
 def __init__(self,config):
  self.port=config['upstream_port']; self.envpath=Path(config['dotenv_path']);self.token=None;self.until=0;self.lock=threading.Lock()
 def request(self,method,path,body=None,token=None,content_type='application/json'):
  conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=12)
  try:
   headers={'Accept':'application/json','Content-Type':content_type,'Connection':'close'}
   if token:headers['Authorization']='Bearer '+token
   conn.request(method,path,body=body,headers=headers)
   res=conn.getresponse();data=res.read(MAX_REPLY+1)
   if len(data)>MAX_REPLY:raise RuntimeError('upstream response too large')
   ct=res.getheader('Content-Type','application/json')
   if not ct.lower().startswith('application/json'):raise RuntimeError('unexpected upstream content type')
   return res.status,data
  finally:conn.close()
 def auth(self,force=False):
  with self.lock:
   if not force and self.token and time.monotonic()<self.until:return self.token
   vals=dotenv_values(self.envpath)
   user=vals.get('ADMIN_USERNAME');pwd=vals.get('ADMIN_PASSWORD')
   if not user or not pwd:raise RuntimeError('upstream authorization not configured')
   body=urllib.parse.urlencode({'username':user,'password':pwd}).encode()
   code,b=self.request('POST','/api/login',body,content_type='application/x-www-form-urlencoded')
   if code!=200:raise RuntimeError('upstream authorization failed')
   d=json.loads(b);tok=d.get('access_token')
   if not isinstance(tok,str) or not tok or len(tok)>8192:raise RuntimeError('upstream authorization invalid')
   self.token=tok;self.until=time.monotonic()+240
   return tok
 def authenticated(self,method,path,body=None):
  result=self.request(method,path,body,self.auth())
  # Retry only read-only once if JWT expired; do not retry mutations.
  if result[0]==401 and method=='GET':result=self.request(method,path,body,self.auth(True))
  if result[0]==401:
   with self.lock:self.token=None;self.until=0
  return result

def make_handler(config):
 upstream=Upstream(config);owner=config['owner_login'];host=config['host'];origin='https://'+host
 app_root=Path(config['public_root']);assets={}
 for rel,meta in config['assets'].items():assets['/app/'+rel]=app_root/'app'/rel
 def constant_eq(a,b):return isinstance(a,str) and hmac.compare_digest(a.encode(),b.encode())
 class Handler(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.1'
  def log_message(self,*a):pass  # No request URIs, headers, payloads, or credentials in logs.
  def allowed_identity(self):
   logins=self.headers.get_all('Tailscale-User-Login') or []
   hosts=self.headers.get_all('Host') or []
   return len(logins)==len(hosts)==1 and constant_eq(logins[0],owner) and constant_eq(hosts[0].lower(),host.lower())
  def emit(self,status,body=b'',content='application/json',location=None):
   self.send_response(status);self.send_header('Cache-Control','no-store, max-age=0');self.send_header('X-Content-Type-Options','nosniff')
   self.send_header('X-Frame-Options','DENY');self.send_header('Content-Security-Policy',"frame-ancestors 'none'");self.send_header('Referrer-Policy','no-referrer')
   self.send_header('Content-Type',content);self.send_header('Content-Length',str(len(body)));self.send_header('Connection','close')
   if location:self.send_header('Location',location)
   self.end_headers();self.close_connection=True
   if self.command!='HEAD' and body:self.wfile.write(body)
  def deny(self,status=403):self.emit(status,json.dumps({'error':'access denied' if status==403 else 'not found' if status==404 else 'request refused'}).encode())
  def parse(self):
   raw=self.path
   if len(raw)>4096 or not raw.startswith('/') or raw.startswith('//'):return None
   u=urllib.parse.urlsplit(raw)
   if u.scheme or u.netloc or u.fragment or '%' in u.path or '\\' in u.path or '..' in u.path or '//' in u.path or re.search(r'[\x00-\x1f\x7f]',u.path):return None
   return u
  def dispatch(self):
   try:
    if not self.allowed_identity():return self.deny()
    u=self.parse()
    if not u:return self.deny(400)
    method=self.command;path=u.path
    # Origin + fetch metadata on API requests. No CORS, cookies, or public auth endpoint.
    orig=self.headers.get_all('Origin') or [];site=self.headers.get_all('Sec-Fetch-Site') or []
    document_route=(path=='/' or bool(re.fullmatch(r'/operaciones/(admin-dashboard|dev-dashboard)(?:/[a-z-]+)?/?',path)))
    navigation=(method in ('GET','HEAD') and document_route and self.headers.get('Sec-Fetch-Mode')=='navigate' and self.headers.get('Sec-Fetch-Dest')=='document')
    if len(orig)>1 or len(site)>1 or (orig and not constant_eq(orig[0],origin)) or (site and site[0] not in ('same-origin','none') and not navigation):return self.deny()
    if method in ('POST','PUT','DELETE') and (len(orig)!=1 or not constant_eq(orig[0],origin)):return self.deny()
    if method in ('GET','HEAD') and path=='/':
     return self.emit(302,b'',location='/operaciones/admin-dashboard/')
    if method in ('GET','HEAD') and path=='/healthz':
     code,body=upstream.request('GET','/health')
     return self.emit(200 if code==200 else 503,json.dumps({'ready':code==200}).encode())
    if method in ('GET','HEAD') and path in assets:
     data=assets[path].read_bytes();return self.emit(200,data,'text/javascript; charset=utf-8')
    match=re.fullmatch(r'/operaciones/(admin-dashboard|dev-dashboard)(?:/([a-z-]+))?/?',path)
    if method in ('GET','HEAD') and match and (match.group(2) or '') in ROUTES[match.group(1)]:
     data=(app_root/'app'/match.group(1)/'index.html').read_bytes();return self.emit(200,data,'text/html; charset=utf-8')
    if not any(method==m and re.fullmatch(pattern,path) for m,pattern in API_RULES):return self.deny(404)
    if u.query and method!='GET':return self.deny(400)
    body=None
    if method in ('POST','PUT','DELETE'):
     if self.headers.get('Transfer-Encoding'):return self.deny(400)
     lengths=self.headers.get_all('Content-Length') or []
     if len(lengths)>1 or (lengths and not lengths[0].isdigit()):return self.deny(400)
     length=int(lengths[0]) if lengths else 0
     if length>MAX_BODY:return self.deny(413)
     if length:
      if not self.headers.get('Content-Type','').split(';',1)[0].strip().lower()=='application/json':return self.deny(400)
      body=self.rfile.read(length)
      if len(body)!=length:return self.deny(400)
      json.loads(body)  # validate content boundary; never log.
    response,data=upstream.authenticated(method,path+('?'+u.query if u.query else ''),body)
    if not 200<=response<=599:return self.deny(502)
    return self.emit(response,data)
   except (ValueError,TypeError,json.JSONDecodeError):return self.deny(400)
   except (OSError,RuntimeError,http.client.HTTPException):return self.emit(502,b'{"error":"upstream unavailable"}')
  do_GET=do_HEAD=do_POST=do_PUT=do_DELETE=do_OPTIONS=do_PATCH=dispatch
 return Handler

if __name__=='__main__':
 config=json.loads(Path(sys.argv[1]).read_text())
 assert config['listen_host']=='127.0.0.1' and config['owner_login'] and config['host']
 server=ThreadingHTTPServer(('127.0.0.1',config['listen_port']),make_handler(config));server.serve_forever()
