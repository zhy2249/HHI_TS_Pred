"""Finite diagnostic action envelope. Read-only with respect to all frozen models."""
import math,csv,sys,json
from pathlib import Path
import numpy as np
def rows(path):return list(csv.DictReader(path.open()))
def analyze(root):
    data=rows(root/'diagnostics/menu.csv')
    frames=rows(root/'evaluation/frames.csv')
    A=['current','e41','e8']
    reports={}
    for role in ('test','move'):
        chosen=[x for x in data if x['role']==role]
        cases=sorted({x['case'] for x in chosen})
        coords=sorted({(x['group'],x['branch']) for x in chosen})
        M=np.zeros((len(cases),len(coords),99))
        for x in chosen:
            M[cases.index(x['case']),coords.index((x['group'],x['branch'])),
              33*int(x['anchor'])+int(x["bias"])+16]=float(x['price'])
        for j,c in enumerate(cases):
            for a,tag in enumerate(A):
                base=sum(float(x['nll']) for x in frames if x['case']==c and x['model']==tag)
                assert abs(base-M[j,:,33*a+16].sum())<1e-4
        # relative to original Current, in bits.
        G=M[:,:,16:17]-M
        z=G.sum(0)
        def envelope(array):
            best=array.max(1)
            mix=best+np.log2(np.exp2(array-best[:,None]).mean(1))
            return dict(oracle=round(float(best.sum()),7),mixture=round(float(mix.sum()),7),
                    regret_bound=round(len(best)*math.log2(array.shape[1]),7))
        result=dict(ncells=len(coords),models={tag:round(float(z[:,33*i+16].sum()),7)
            for i,tag in enumerate(A)},prices=envelope(z),
            restricted={tag:envelope(z[:,33*i:33*(i+1)]) for i,tag in enumerate(A)})
        if role=='test':
            # Worst of two titles in units of saved bits/Current RBSP bit.
            names=sorted(set(n.split('_')[0] for n in cases))
            assert len(names)==2
            signals=[]
            for title in names:
                titleRows=[i for i,c in enumerate(cases) if c.startswith(title+'_')]
                signal=G[titleRows].sum(0)
                D=sum(int(x['bits']) for x in frames if x['model']=='current' and x['case'].startswith(title+'_'))
                signals.append((signal-signal[:,49:50])*100/D)
            a,b=signals
            left,right=0.,1.
            best=1e30
            for _ in range(75):
                p=(left+right)*.5
                cost=p*a+(1-p)*b
                idx=cost.argmax(1)
                s1=a[np.arange(len(idx)),idx].sum();s2=b[np.arange(len(idx)),idx].sum()
                best=min(best,float(cost.max(1).sum()))
                if s1-s2>0:right=p
                else:left=p
            result['robust']=dict(titles=names,adversarial_first=round(left,9),certified_upper_pct=round(best+1e-9,9),
             common_e8_pct=[round(float(x[:,82].sum()),9) for x in signals])
        reports[role]=result
    (root/'diagnostics/frontier.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports))
if __name__=='__main__':analyze(Path(sys.argv[1]))
