"""One exact public session RPC for original Nikolina panels.
Only an associated persistent, HttpOnly cookie authorizes real API operations.
No public mutations or private records, no browser upstream credentials.
"""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,sqlite3,os,sys,json,time,hashlib,hmac,re,secrets,urllib.parse
from pathlib import Path
from http.cookies import SimpleCookie
from contextlib import contextmanager
from existing_upstream import Upstream,API_RULES,MAX_BODY

COOKIE='__Host-nikolina-owner'
TOKEN_RE=re.compile(r'^[A-Za-z0-9_-]{43}$')
SESSION_IDLE=90*24*3600
PAIR_TTL=15*60
RENEW_AFTER=24*3600
QUERY_KEYS={'date','status','active_only','category','available_only','limit','num_guests','time','exclude_id'}
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def valid_token(token):return isinstance(token,str) and TOKEN_RE.fullmatch(token) is not None
class SessionStore:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
  if self.path.is_symlink():raise RuntimeError('invalid session store')
  os.chmod(self.path.parent,0o700)
  fd=os.open(self.path,os.O_CREAT|os.O_RDWR,0o600);os.close(fd);os.chmod(self.path,0o600)
  with self.connection() as c:
   c.executescript('''CREATE TABLE IF NOT EXISTS pairing(keyhash TEXT PRIMARY KEY, label TEXT NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(keyhash TEXT PRIMARY KEY, label TEXT NOT NULL, created INTEGER NOT NULL, used INTEGER NOT NULL, expires INTEGER NOT NULL);''')
 @contextmanager
 def connection(self):
  c=sqlite3.connect(self.path,timeout=5)
  try:
   yield c;c.commit()
  except BaseException:
   c.rollback();raise
  finally:c.close()
 def issue(self,label,now=None):
  if not isinstance(label,str) or not re.fullmatch(r'[A-Za-z0-9 _.-]{1,60}',label):raise ValueError('invalid device label')
  now=int(time.time()) if now is None else now
  token=secrets.token_urlsafe(32);assert valid_token(token)
  with self.connection() as c:
   c.execute('DELETE FROM pairing WHERE expires<=?',(now,));c.execute('DELETE FROM sessions WHERE expires<=?',(now,))
   c.execute('INSERT INTO pairing(keyhash,label,expires) VALUES(?,?,?)',(digest(token),label,now+PAIR_TTL))
  return token
 def claim(self,token,now=None):
  if not valid_token(token):return None
  now=int(time.time()) if now is None else now
  fresh=secrets.token_urlsafe(32)
  with self.connection() as c:
   # Invalid random claim attempts do not acquire a write lock.
   row=c.execute('SELECT label,expires FROM pairing WHERE keyhash=?',(digest(token),)).fetchone()
   if not row or row[1]<=now:return None
   c.execute('BEGIN IMMEDIATE')
   row=c.execute('SELECT label,expires FROM pairing WHERE keyhash=?',(digest(token),)).fetchone()
   if not row or row[1]<=now:return None
   c.execute('DELETE FROM pairing WHERE keyhash=?',(digest(token),))
   c.execute('INSERT INTO sessions(keyhash,label,created,used,expires) VALUES(?,?,?,?,?)',(digest(fresh),row[0],now,now,now+SESSION_IDLE))
  return fresh
 def check(self,token,now=None):
  if not valid_token(token):return False,False
  now=int(time.time()) if now is None else now
  with self.connection() as c:
   row=c.execute('SELECT used,expires FROM sessions WHERE keyhash=?',(digest(token),)).fetchone()
   if not row or row[1]<=now:return False,False
   renew=now-row[0]>=RENEW_AFTER
   if renew:
    changed=c.execute('UPDATE sessions SET used=?,expires=? WHERE keyhash=? AND expires>?',(now,now+SESSION_IDLE,digest(token),now)).rowcount
    if changed!=1:return False,False
  return True,renew
 def logout(self,token):
  if valid_token(token):
   with self.connection() as c:c.execute('DELETE FROM sessions WHERE keyhash=?',(digest(token),))
 def revoke(self,label):
  with self.connection() as c:
   c.execute('DELETE FROM sessions WHERE label=?',(label,));c.execute('DELETE FROM pairing WHERE label=?',(label,))
 def revoke_all(self):
  with self.connection() as c:c.execute('DELETE FROM sessions');c.execute('DELETE FROM pairing')
 def metadata(self):
  with self.connection() as c:return [dict(zip(('label','created','used','expires'),r)) for r in c.execute('SELECT label,created,used,expires FROM sessions ORDER BY created')]
def cookie_value(headers):
 values=headers.get_all('Cookie') or []
 if len(values)!=1:return None
 # Reject duplicates, never accept a header passed through URL or request body.
 if len(re.findall(r'(?:^|;\s*)'+re.escape(COOKIE)+r'=',values[0]))!=1:return None
 try:c=SimpleCookie();c.load(values[0]);v=c[COOKIE].value
 except Exception:return None
 return v if valid_token(v) else None
def cookie(token=None):
 val=token or '';return f'{COOKIE}={val}; Path=/; Max-Age={SESSION_IDLE if token else 0}; Secure; HttpOnly; SameSite=Strict'
def same(a,b):return isinstance(a,str) and hmac.compare_digest(a.encode(),b.encode())
def make_handler(config,store,upstream=None):
 upstream=upstream or Upstream(config);host=config['host'];origin='https://'+host
 class Handler(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.1'
  def setup(self):
   super().setup();self.connection.settimeout(15)
  def log_message(self,*a):pass
  def emit(self,status,body=None,set_cookie=None):
   b=json.dumps(body or {},ensure_ascii=False,separators=(',',':')).encode()
   self.send_response(status);self.send_header('Cache-Control','no-store, max-age=0');self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Security-Policy',"frame-ancestors 'none'");self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(b)));self.send_header('Connection','close')
   if set_cookie:self.send_header('Set-Cookie',set_cookie)
   self.end_headers();self.close_connection=True
   if self.command!='HEAD':self.wfile.write(b)
  def dispatch(self):
   try:
    # Exact RPC only. Never accept query, direct /api, other methods, or CORS preflight.
    if self.path!='/owner/session' or self.command!='POST':return self.emit(404,{'error':'not_found'})
    hosts=self.headers.get_all('Host') or [];orig=self.headers.get_all('Origin') or [];sites=self.headers.get_all('Sec-Fetch-Site') or []
    if len(hosts)!=1 or not same(hosts[0].lower(),host.lower()) or len(orig)!=1 or not same(orig[0],origin) or len(sites)>1 or (sites and sites[0] not in ('same-origin','none')):return self.emit(403,{'error':'origin_denied'})
    if self.headers.get('Transfer-Encoding') or self.headers.get('Content-Type','').split(';',1)[0].strip().lower()!='application/json':return self.emit(400,{'error':'invalid_request'})
    lengths=self.headers.get_all('Content-Length') or []
    if len(lengths)!=1 or not lengths[0].isdigit():return self.emit(400,{'error':'invalid_request'})
    n=int(lengths[0])
    if not 0<n<=MAX_BODY:return self.emit(413,{'error':'invalid_request'})
    data=json.loads(self.rfile.read(n))
    if not isinstance(data,dict):return self.emit(400,{'error':'invalid_request'})
    action=data.get('action');tok=cookie_value(self.headers)
    if action=='claim' and set(data)=={'action','token'}:
     fresh=store.claim(data['token'])
     if fresh and tok:store.logout(tok)
     return self.emit(200,{'authenticated':True},cookie(fresh)) if fresh else self.emit(401,{'error':'pairing_invalid','authenticated':False})
    valid,renew=store.check(tok)
    if action=='status' and set(data)=={'action'}:
     if not valid:return self.emit(200,{'authenticated':False})
     try: available=upstream.request('GET','/health')[0]==200
     except Exception:available=False
     return self.emit(200,{'authenticated':True,'available':available},cookie(tok) if renew else None)
    if action=='logout' and set(data)=={'action'}:
     store.logout(tok);return self.emit(200,{'authenticated':False},cookie())
    if action!='api':return self.emit(400,{'error':'invalid_request'})
    if not valid:return self.emit(401,{'error':'session_expired','authenticated':False},cookie())
    if not set(data)<={'action','method','path','query','body'}:return self.emit(400,{'error':'invalid_request'})
    method,path,query=data.get('method'),data.get('path'),data.get('query','')
    if not isinstance(method,str) or not isinstance(path,str) or not any(method==m and re.fullmatch(pattern,path) for m,pattern in API_RULES):return self.emit(404,{'error':'not_found'})
    if not isinstance(query,str) or len(query)>2048 or (method!='GET' and query):return self.emit(400,{'error':'invalid_query'})
    values=urllib.parse.parse_qsl(query,keep_blank_values=True,strict_parsing=True,max_num_fields=12)
    if any(k not in QUERY_KEYS or len(v)>200 for k,v in values):return self.emit(400,{'error':'invalid_query'})
    if method=='GET' and data.get('body') is not None:return self.emit(400,{'error':'invalid_request'})
    body=None if data.get('body') is None else json.dumps(data['body'],ensure_ascii=False,separators=(',',':')).encode()
    validated_query=urllib.parse.urlencode(values)
    status,result=upstream.authenticated(method,path+('?' + validated_query if validated_query else ''),body)
    if not 200<=status<=599:return self.emit(502,{'error':'upstream_unavailable'})
    return self.emit(200,{'status':status,'data':json.loads(result),'authenticated':True},cookie(tok) if renew else None)
   except (ValueError,TypeError,json.JSONDecodeError):return self.emit(400,{'error':'invalid_request'})
   except (OSError,RuntimeError,sqlite3.Error):return self.emit(502,{'error':'service_unavailable'})
  do_GET=do_HEAD=do_POST=do_PUT=do_DELETE=do_OPTIONS=do_PATCH=dispatch
 return Handler
def main():
 p=argparse.ArgumentParser();p.add_argument('config');p.add_argument('command',choices=['serve','issue','revoke','revoke-all','list']);p.add_argument('--label');p.add_argument('--output');args=p.parse_args()
 cfg=json.loads(Path(args.config).read_text());store=SessionStore(cfg['session_store'])
 if args.command=='serve':
  assert cfg['listen_host']=='127.0.0.1';ThreadingHTTPServer(('127.0.0.1',cfg['listen_port']),make_handler(cfg,store)).serve_forever()
 elif args.command=='issue':
  # Never print the one-time pairing secret. Exclusive private file only.
  if not args.output or not args.label:raise ValueError('private output and device label required')
  p=Path(args.output);assert p.is_absolute() and p.parent.resolve()==Path(cfg['session_store']).parent.resolve()
  fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  try:
   token=store.issue(args.label);os.write(fd,('https://'+cfg['host']+'/app/admin-dashboard/#pair='+token+'\n').encode());os.fsync(fd)
  finally:os.close(fd)
 elif args.command=='revoke':store.revoke(args.label)
 elif args.command=='revoke-all':store.revoke_all()
 elif args.command=='list':print(json.dumps(store.metadata()))
if __name__=='__main__':main()
