from means import *
def grad():
 x=get('gradient');z=[]
 for (w,c),ks in scopes().items():
  v=weights(ks)
  for i in [*range(10),-1,-2]:
   ys=[a for a in x if a['case']in ks and (i==-1 or i==-2 and int(a['unit'])!=9 or int(a['unit'])==i)]
   d={k:sum(float(a[k])*100*v[a['case']]/exp(a['case']) for a in ys)for k in 'gh gv hh hv vv'.split()}
   e,f,h,j,k=d.values()
   factor=j/k if k>0 else 0
   rho=j/math.sqrt(h*k) if k*h else 0.
   gr=e-f*factor;cur=h-j*factor
   z.append(dict(**head(w,c,ks),task=('all' if i==-1 else'active'if i==-2 else'N09.5'if i==9 else f'N{i+1:02d}'),**d,rho=rho,proj=factor,adjust=gr/cur if cur else 0.,ori=e/h if h else 0.,cal=f/k if k else 0.,cal_gain=f*f/(2*k*math.log(2.)) if k else 0.,remaining_local=max(0.,gr)**2/(2*cur*math.log(2.))if cur else 0.))
 save('decouple',z)
def profiles():
 x=get('prices')
 names=[r['method']for r in get('lifetimes')]
 count=list(x[0])[3:13];fields=list(x[0])[13:-2]
 out=[];rates=[];per=[];binaries=by(x,lambda z:(z['case'],z['method']))
 assert len(x)==64*10*len(names)
 for k in cases:
  for n in names:
   rows=binaries[k,n];assert len(rows)==10
   u=dict(case=k,method=n,cfg=cases[k]['cfg'],name=cases[k]['seq'],position=cases[k]['start'],qp=cases[k]['qp'],**{b:sum(int(r[b])for r in rows)for b in count if b!='peak'})
   u['peak']=max(int(r['peak'])for r in rows)
   a={k0:sum(float(r[k0])for r in rows)*100/exp(k) for k0 in fields}
   rates.append(dict(**u,**a));assert a['fused_min']-1e-9<=a['fused0']<=a['fused_max']+1e-9
 for (w,c),ks in scopes().items():
  v=weights(ks)
  for n in names:
   r=[z for z in rates if z['case']in ks and z['method']==n]
   den=sum(o['events']for o in r)
   hz=by(r,lambda q:q['name'])
   seq=[mean(a['extra567'] for a in y)for y in hz.values()]
   for name,y in hz.items():per.append(dict(**head(w,c,ks),method=n,name=name,n=len(y),**{f:mean(a[f]for a in y)for f in fields}))
   g=dict(**head(w,c,ks),method=n,events=den,peak=max(y['peak']for y in r),wins=sum(o['extra567']>0 for o in r),winsseq=sum(t>0 for t in seq),worst=min(seq),best=max(seq))
   g.update({key:sum(o[key] for o in r)/den for key in count[1:]if key!='peak'})
   g.update({key:sum(o[key]*v[o['case']]for o in r)for key in fields})
   out.append(g)
 save('costs',out);save('points',rates);save('curves_nominal',per)
 paired=idx(out,'scope','cfg','method')
 prior=idx(get('values'),'scope','cfg','version','section')
 for (w,c),ks in scopes().items():
  for a in ['508','567']:
   p=prior[w,c,a,'All'];assert abs(float(p['quarter'])-paired[w,c,'all']['weak'])<1e-8 if a=='567'else True
   assert abs(float(prior[w,c,a,'N09.5']['naive'])-paired[w,c,'sig']['extra'+a])<1e-8
 for n in names:
  col=[paired[w,c,n]for w,c in [('LB7','LB'),('RAC','RA')]]
  print(n,*(f"{y['extra567']:.5f}/{y['early']:.5f} {y['fused_min']:.5f}..{y['fused_max']:.5f} q{y['queries']:.2f} to {y['fold']:.2f}"for y in col))
if __name__=='__main__':grad();profiles()
