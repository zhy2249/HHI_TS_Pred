from eight import *
def score(k):
 a=tab8('policy_'+k);plans={z['id']:z for z in tab8('plan_index')}
 blank={z['i']:z for z in tab8('blank_select')}
 for r in a:
  i=r['i'];m=co[i];q=plans[r['id']];assert r['bytes']==q['used'] and m['part']=='select'
  assert abs((float(blank[i]['cost'])-float(blank[i]['original']))-(float(r['value'])-float(r['delta'])))<.001
  r.update(cfg=m['cfg'],seq=m['seq'],qp=m['qp'],gain=100*float(r['delta'])/int(m['bits']),allgain=100*float(r['value'])/int(m['bits']),touches=float(r['reads'])/int(r['n']),moved=100*int(r['changes'])/int(r['n']),bits=q['score'])
 b=report(a,['gain','allgain','touches','moved'],['id','bytes','amp'])
 for r in b:
  v=[q for q in a if all(q[j]==r[j]for j in ('id','amp','cfg'))];d=[q['gain']for q in v]
  r.update(win=sum(x>0 for x in d),worst=min(d),best=max(d))
 save8('price_'+k,b)
 for (i,amp),z in sorted(by(b,lambda v:(int(v['id']),int(v['amp']))).items()):
  print(i,amp,z[0]['bytes'],round(z[0]['touches'],2),*[round(r[n],5) for r in z for n in ['gain','win']])
if __name__=='__main__':
 for k in sys.argv[1:]:score(k)
