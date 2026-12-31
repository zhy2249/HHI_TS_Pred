"""Paired contrasts: make the strata identical for the two reference forecasts and E8."""
import sys,csv,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from mechanism import load,context,prob,price,save

def run(root):
    results=[]
    per=[]
    frames=list(csv.DictReader((root/'evaluation/frames.csv').open()))
    for role,name,n in (s.split() for s in (root/'hold.txt').read_text().splitlines()):
        d=root/'data'/name
        tables=defaultdict(list)
        for k in range(int(n)):
            c,r,y=context(load(d/f'{k}.ev'))
            m=np.memmap(d/f'{k}.view',dtype='<u2',mode='r').reshape(-1,44).astype(np.int32)
            q=np.fromfile(d/f'{k}.priors','<u2').reshape(-1,2)
            assert len(q)==len(c)
            for j,model in enumerate(('e41','e8')):
                ref=next(float(a['nll']) for a in frames if a['case']==name and a['model']==model and int(a['i'])==k)
                assert abs(price[q[:,j],y].sum()-ref)<1e-5
            for mark,select,u in [
                ('above_short',(c<10)&(m[:,19]!=0),m[:,19]<m[:,8]),
                ('above_skip',(c>=25)&(c<28)&(m[:,19]!=0),m[:,19]<=m[:,8]),
                ('empty',c==1223,m[:,28]==8),
                ('later_gate',m[:,38]>=4,m[:,38]>4)]:
                # Within a fixed title, location, QP, slice class, context and exact baseline row.
                a=np.stack([((c[select]*512+r[select])*2+(k>0)),u[select].astype(int),y[select],
                           prob[q[select,0]],prob[q[select,1]]],axis=1)
                tables[mark].append(a)
        for probe,values in tables.items():
            x=np.vstack(values);_,key=np.unique(x[:,0].astype(np.int32),return_inverse=True)
            idx=key*2+x[:,1].astype(np.int32)
            if len(idx)==0:continue
            slots=(int(key.max())+1)*2
            n0=np.bincount(idx,minlength=slots).reshape(-1,2)
            mask=n0.min(axis=1)>0
            N=n0[mask]
            w=N[:,0]*N[:,1]/N.sum(axis=1)
            if not w.size:continue
            def contrast(i):
                a=np.bincount(idx,weights=x[:,i],minlength=slots).reshape(-1,2)[mask]/N
                return float(w@(a[:,1]-a[:,0]))
            per.append(dict(role=role,case=name,probe=probe,n=len(x),overlap=int(N.sum()),
                            weight=float(w.sum()),truth_num=contrast(2),e41_num=contrast(3),e8_num=contrast(4)))
    for role in ('test','move'):
        for mark in sorted(set(x['probe'] for x in per)):
            sub=[x for x in per if x['role']==role and x['probe']==mark]
            w=sum(x['weight'] for x in sub)
            def rate(a):return sum(x[a+'_num'] for x in sub)/w
            results.append(dict(role=role,probe=mark,n=sum(x['n'] for x in sub),overlap=sum(x['overlap'] for x in sub),
              weight=round(w,6),observed=round(rate('truth'),7),e41=round(rate('e41'),7),e8=round(rate('e8'),7),
              agree=sum(x['truth_num']*rate('truth')>0 for x in sub),cases=len(sub)))
    save(root/'diagnostics/within_case.csv',per)
    save(root/'diagnostics/matched.csv',results)
    print((root/'diagnostics/matched.csv').read_text())
if __name__=='__main__':run(Path(sys.argv[1]))
