from proj import *
def exact(part):
 q=take('exact_'+part);out=[]
 for (i,mode),rows in by(q,lambda x:(x['i'],x['mode'])).items():
  m=co[i];den=int(m['bits'])
  assert len(rows)==38 and len({x['role']for x in rows})==38 and len({x['digest']for x in rows})==1
  v={k:m[k]for k in ('seq','cfg','qp','frames','i','bits')}
  def sum0(k):return sum(float(x[k])for x in rows)
  assert int(sum0('n'))==int(m['regular'])+int(m['ep']) and m['part']==part
  v.update(mode=mode,raw=sum0('current'),old=sum0('base'),fee=sum0('test'),n=int(sum0('n')),live=int(sum0('use')),refresh=int(sum0('refresh')),changed=int(sum0('alter')),digest=rows[0]['digest'])
  v.update(extra=100*(sum0('flux')-v['fee'])/den,total=100*(v['raw']-v['fee'])/den,flux=100*(v['raw']-sum0('flux'))/den,host=100*(v['raw']-v['old'])/den,rel567=100*(v['old']-v['fee'])/den)
  v.update({'r'+x['role']:100*(float(x['flux'])-float(x['test']))/den for x in rows});out.append(v)
 assert len(out)==2*sum(r['part']==part for r in co.values())
 keys=['total','extra','flux','host','rel567']+['r'+str(j)for j in range(38)]
 z=report(out,keys,['mode'])
 for v in z:
  sub=[r for r in out if v['mode']==r['mode']and v['cfg']==r['cfg']]
  v.update(wins=sum(r['extra']>0 for r in sub),lo=min(r['extra']for r in sub),hi=max(r['extra']for r in sub))
  print(part,v['cfg'],v['mode'],v['wins'],v['n'],*[round(v[k],6)for k in ['extra','flux','total','lo']])
 export('review_'+part,out);export('result_'+part,z)
if __name__=='__main__':exact(sys.argv[1])
