from base import *
ids='N01.1 N01.2 N01.3 N01.4 N03.3 N03.1 N03.2 N06.1 N06.2 N06.3 N04.2 N04.1 N04.3 N05.1 N05.2 N05.4 N05.3 N02.1 N02.3 N02.2 N07.3 N07.4 N07.6 N07.5 N08.4 N08.3 N08.1 N08.6 N07.1 N09.4 N09.2 N09.5 N08.2 N09.3 N09.1 N08.5 N07.2'.split()
titles={q['key']:q['what'] for q in loadfile(meta/'review.csv')};assert set(ids)==set(titles)and len(ids)==37
cases=ctcs()
def scopes():
 w=co.defaultdict(list)
 for k,c in cases.items():
  for u in [c['window'],*c['pools'].split()]:w[u,c['cfg']].append(k)
  if c['seq'] not in ('Johnny','BQMall'):w['outside',c['cfg']].append(k)
 return w
def weights(ks):
 byseq=by(ks,lambda k:cases[k]['seq'])
 return {k:1/len(byseq)/len(v)for v in byseq.values()for k in v}
def exp(k):return int(cases[k]['ref_bits'])
def head(w,c,ks):
 return dict(scope=w,cfg=c,seqs=len({cases[k]['seq']for k in ks}),points=len(ks))
def compute():
 p=get('parts');assert len(p)==len(cases)*74
 mapping=idx(p,'case','version','task')
 measures=list(p[0].keys())[10:]
 labels=['All','Active',*[f'N{i:02d}'for i in range(1,10)],*ids]
 presets={label:[str(j)for j,h in enumerate(ids)if label in ('All',h,h[:3])or (label=='Active'and h!='N09.5')] for label in labels}
 aggregated=[];frozen=[]
 for ver in ('508','567'):
  for (w,c),ks in scopes().items():
   a=weights(ks)
   for label,tasks in presets.items():
    events=[(mapping[k,ver,j],100*a[k]/exp(k)) for k in ks for j in tasks]
    n=sum(int(x['n'])for x,r in events)
    z=dict(version=ver,**head(w,c,ks),section=label,n=n,hits=sum(int(x['hits'])for x,r in events))
    z.update({j:sum(float(q[j])*wt for q,wt in events)for j in measures})
    z.update(d0=z['G']/math.log(2),dir=z['C']/math.log(2),lower=(z['G']-z['Q']/8)/math.log(2),quadratic=(z['G']**2/(2*z['H']*math.log(2))if z['H']>0 and z['G']>0 else 0),step=z['G']/z['H']if z['H']else 0)
    aggregated.append(z)
    if label in ('All','Active','N09.5') and w in ('LB7','RAC','outside','main'):
     print(ver,w,c,label,*(round(z[v],6)for v in ['parent_vs_raw','hist_vs_raw','naive','half','quarter','neutral','agree','d0','step','quadratic','continuous']))
 save('values',aggregated)
if __name__=='__main__':compute()
