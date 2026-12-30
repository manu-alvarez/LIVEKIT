"""Generate deliberately narrow public read-only snapshot from Nikolina's existing DB.
No customer/call rows, free-text notes, prompt, secrets, internal URLs, or logs are read.
No DB writes; all queries are explicitly allowlisted. Never run on a public web process.
"""
from pathlib import Path
import sqlite3,json,re,datetime,math,sys,os,tempfile,urllib.request
DB=Path.home()/'MSBrossAI/apps/livekit-nikolina/server/data/restaurant.db'
# Reject contact-shaped strings and control chars; no free description fields.
safe_text=re.compile(r'^[^\x00-\x1f\x7f<>]{1,120}$')
contact=re.compile(r'(?i)https?://|www\.|\b[^\s@]+@[^\s@]+\.[a-z]{2,}\b|\+?\d(?:[ -]?\d){6,}|\b(?:sk-|gsk_|AIza)[A-Za-z0-9_-]+')
def label(s):
 if not isinstance(s,str):return None
 s=s.strip()
 return s if safe_text.fullmatch(s) and not contact.search(s) else None
def number(x,low,high):
 return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and low<=x<=high
def build(db=DB):
 c=sqlite3.connect(db.as_uri()+'?mode=ro',uri=True);c.execute('PRAGMA query_only=ON');c.execute('BEGIN')
 now=datetime.datetime.now(datetime.timezone.utc)
 today=datetime.datetime.now().astimezone().date().isoformat()
 end=(datetime.datetime.now().astimezone().date()+datetime.timedelta(days=7)).isoformat()
 def scalar(q,args=()):return c.execute(q,args).fetchone()[0]
 totals={'reservations_total':scalar('SELECT COUNT(*) FROM reservations'),'reservations_today':scalar("SELECT COUNT(*) FROM reservations WHERE date=? AND status='confirmed'",(today,)),'reservations_next_7_days':scalar("SELECT COUNT(*) FROM reservations WHERE date>=? AND date<=? AND status='confirmed'",(today,end)),'guests_today':scalar("SELECT COALESCE(SUM(num_guests),0) FROM reservations WHERE date=? AND status='confirmed'",(today,)),'cancellations_today':scalar("SELECT COUNT(*) FROM reservations WHERE date=? AND status='cancelled'",(today,)),'total_calls':scalar('SELECT COUNT(*) FROM call_log'),'total_tables':scalar('SELECT COUNT(*) FROM tables WHERE is_active=1')}
 tables=[];menu=[];omitted_tables=omitted_menu=0
 # Omit private location descriptions and DB IDs. Table number is a numeric operational label.
 for n,cap,active in c.execute('SELECT table_number,capacity,is_active FROM tables ORDER BY table_number'):
  if isinstance(n,int) and 1<=n<=10000 and isinstance(cap,int) and 1<=cap<=1000 and active in (0,1):
   tables.append({'table_number':n,'capacity':cap,'is_active':bool(active)})
  else:omitted_tables+=1
 # Name/category/price only; allergen, description and URL omitted unless separately validated.
 for name,cat,price,available,special in c.execute('SELECT name,category,price,is_available,is_daily_special FROM menu_items ORDER BY id'):
  a,b=label(name),label(cat)
  if a and b and number(price,0,10000) and available in (0,1) and special in (0,1):
   menu.append({'name':a,'category':b,'price':price,'is_available':bool(available),'is_daily_special':bool(special)})
  else:omitted_menu+=1
 row=c.execute('SELECT architecture,realtime_provider,realtime_model FROM pipeline_configs WHERE is_active=1 ORDER BY id ASC LIMIT 1').fetchone()
 architecture,provider,model=(label(v) for v in row) if row else (None,None,None)
 c.rollback();c.close()
 try:
  with urllib.request.urlopen('http://127.0.0.1:8083/',timeout=2) as res: health=res.status==200
 except Exception:health=False
 return {'schema':'nikolina-public-observation-v1','observed_at':now.isoformat(),'status':'snapshot, not live monitoring','aggregate':totals,'table_directory':tables,'menu_directory':menu,'technical':{'architecture':architecture,'provider':provider,'model':model,'worker_health_verified':health},'omitted':{'table_rows':omitted_tables,'menu_rows':omitted_menu,'customer_records':'all','call_records':'all','free_text_and_private_fields':'all'}}
def write_snapshot(p,snap,public=False):
 p=Path(p)
 if public:
  expected=Path.home()/'Library/Application Support/MSBross Public/nikolina-paneles/visitor-docroot/app/nikolina-public-snapshot.json'
  assert p==expected and p.parent.is_dir() and not p.is_symlink() and p.parent.resolve()==expected.parent.resolve()
 fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.nikolina-snapshot-')
 try:
  os.fchmod(fd,0o644 if public else 0o600);data=(json.dumps(snap,ensure_ascii=False,indent=2)+'\n').encode();os.write(fd,data);os.fsync(fd);os.close(fd);fd=-1;os.replace(tmp,p)
 finally:
  if fd>=0:os.close(fd)
  if os.path.exists(tmp):os.unlink(tmp)
if __name__=='__main__':
 p=Path(sys.argv[1]);public='--public' in sys.argv[2:]
 snap=build();write_snapshot(p,snap,public)
 print('snapshot generated; tables',len(snap['table_directory']),'menu',len(snap['menu_directory']),'omitted table/menu',snap['omitted']['table_rows'],snap['omitted']['menu_rows'],'records excluded')
