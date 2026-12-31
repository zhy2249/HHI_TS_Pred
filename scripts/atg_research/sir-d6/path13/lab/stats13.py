from thirteen import *
def charge(k='select'):
 rows=tab13('diagnose_'+k)
 m={r['i']:r for r in tab13('probe_'+k)};spec={r['id']:r for r in tab13('signals')}
 for r in rows:
  i=r['i'];w=m[i];a=co[i];s=spec[r['id']]
  assert w['digest']==r['digest']and w['n']==r['n']and a['part']==k
  r.update(seq=a['seq'],qp=a['qp'],cfg=a['cfg'],key=s['key'],reg=s['reg'])
 v=report(rows,'distance first few later net smooth'.split(),['id','key','reg'])
 save13('approx_'+k,v)
 for k,s in by(v,lambda a:a['id']).items():print(k,s[0]['key'],*[round(r['net'],6) for r in s],*[round(r['first'],6)for r in s])
if __name__=='__main__':charge()

