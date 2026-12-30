import tempfile,time,json
from pathlib import Path
from session_gateway import SessionStore,PAIR_TTL,SESSION_IDLE,RENEW_AFTER,digest,cookie
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'sessions.sqlite';s=SessionStore(p);n=1_000_000
 pair=s.issue('fixture-iPhone',n)
 assert pair.encode() not in p.read_bytes()
 sess=s.claim(pair,n+1);assert sess and s.claim(pair,n+2) is None
 assert sess.encode() not in p.read_bytes() and pair.encode() not in p.read_bytes()
 assert s.check(sess,n+10)==(True,False)
 assert s.check(sess,n+RENEW_AFTER+2)==(True,True)
 assert s.check(sess,n+RENEW_AFTER+SESSION_IDLE+3)==(False,False)
 expired=s.issue('expired',n);assert s.claim(expired,n+PAIR_TTL+1) is None
 pair=s.issue('revoked',n);sess=s.claim(pair,n+1);assert s.check(sess,n+2)[0];s.revoke('revoked');assert not s.check(sess,n+3)[0]
 pair=s.issue('logout',n);sess=s.claim(pair,n+1);s.logout(sess);assert not s.check(sess,n+2)[0]
 assert 'HttpOnly' in cookie('fixture') and 'Secure' in cookie('fixture') and 'SameSite=Strict' in cookie('fixture')
 assert cookie().find('Max-Age=0')>=0
 print('PASS synthetic store: one-use pairing, expiry, renewal, idle timeout, integrity/hash-only persistence, revoke and logout; no real token generated')
