from thirteen import *
def assess(file='test',write=True):
 a=tab13(file);r={v['id']:v for v in tab13('phase')}
 for z in a:
  p=r[z['id']];v=co[z['i']];assert v['part']=='select'and int(z['switches'])==0
  z.update(seq=v['seq'],cfg=v['cfg'],qp=v['qp'],name=p['name'],reg=p['reg'])
 dims=['id','name','reg','storage'];fields=['exact','smooth','few']
 agg=report(a,fields,dims);per=report(a,fields,dims+['seq'])
 for v in agg:
  p=[x['exact']for x in per if v['id']==x['id']and x['cfg']==v['cfg']]
  v.update(low=min(p),high=max(p),pos=sum(z>0 for z in p),wins=sum(float(x['exact'])>0 for x in a if x['cfg']==v['cfg']and x['id']==v['id']))
 if write:
  save13(file+'_score',agg);save13(file+'_clips',per)
  for k,a in by(agg,lambda z:z['id']).items():print(k,a[0]['name'],a[0]['storage'],*[f"{r['exact']:.6f}({r['wins']})"for r in a])
 return agg
if __name__=='__main__':assess(*sys.argv[1:])
