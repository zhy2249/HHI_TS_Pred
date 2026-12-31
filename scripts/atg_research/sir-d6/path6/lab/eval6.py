from six import *
def report6():
 a=take('word_select');v=[]
 for (i,mode,w),rs in by(a,lambda r:(r['i'],r['mode'],r['width'])).items():
  k=co[i];assert k['part']=='select'
  assert len(rs)==38 and len({u['digest']for u in rs})==1
  ag=lambda s:sum(float(t[s])for t in rs)
  u={p:k[p]for p in ('i','cfg','seq','qp','bits')}
  assert ag('n')==int(k['regular'])+int(k['ep'])
  z=100/int(k['bits'])
  u.update(mode=mode,width=w,updates=int(ag('writes')),gain=z*ag('gain'),total=z*ag('total'),host=z*ag('vs567'),digest=rs[0]['digest'])
  u.update({'r'+r['task']:z*float(r['gain'])for r in rs})
  u.update(sig=u['r31'],mag=sum(u['r'+str(h)]for h in (13,14,15,16)),ep=u['r37'])
  u['other']=u['gain']-u['sig']-u['mag']-u['ep']
  v.append(u)
 export('word_points',v)
 s=report(v,['gain','total','host','sig','mag','ep','other']+['r'+str(i)for i in range(38)],['mode','width'])
 for r in s:
  l=[q for q in v if all(q[k]==r[k]for k in ('mode','width','cfg'))]
  r['writes']=sum(q['updates']for q in l)
  r['wins']=sum(q['gain']>1.e-8 for q in l)
  print(r['mode'],r['width'],r['cfg'],*[round(r[k],5)for k in ('gain','sig','mag','ep','other','writes','wins')])
 export('word_summary',s)
if __name__=='__main__':report6()
