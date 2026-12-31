from ledger16 import *
import numpy as np
from collections import Counter
out=r/'smooth16data'
sets={'static':list(range(8)),'self':list(range(8,11)),'family':list(range(11,14)),'band':list(range(14,17)),'shift':list(range(17,23)),'oriented':list(range(23,26)),'global':list(range(26,29)),'past':[29],'others':[30],'same':[31],'history':list(range(8,32)),'joint':list(range(32)),'short':[8,11,23,29,30],'calibrated':[0,1,2,4,8,11,23,29,30]}
def fit(parent):
    load()
    subprocess.run([r/'smooth16',r,','.join(train16),str(parent),'learn'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    files=[out/f'{k}-{parent}.mom'for tag,k,n,p in inventory()if tag in train16]
    x=sum(np.fromfile(p,'f8').reshape(40,-1) for p in files)
    assert len(files)==21 and x.shape==(40,1057)
    coefs=np.zeros((len(sets),40,32))
    for i,row in enumerate(x):
        H=row[:1024].reshape(32,32)
        H=H+np.tril(H,-1).T
        grad=row[1024:-1]
        for j,(label,pick)in enumerate(sets.items()):
            mat=H[np.ix_(pick,pick)]
            penalty=16+.075*np.diag(mat)
            coefs[j,i,pick]=np.linalg.solve(mat+np.diag(penalty),grad[pick])
    coefs.tofile(out/f'lin{parent}.f64')
    print('trained',parent,int(x[:,-1].sum()),flush=True)
def screen16(parent,tags,rerun=True):
    load()
    if rerun:subprocess.run([r/'smooth16',r,','.join(tags),str(parent),'apply'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    results=[]
    for tag,k,n,p in inventory():
        if tag not in tags:continue
        z=rows(out/f'{k}-{parent}.csv')
        assert len(z)==20*n
        for segment in ['first','later']:
            block=[v for v in z if (int(v['frame'])==0)==(segment=='first')]
            for g in range(20):
                group=[v for v in block if int(v['g'])==g]
                results.append(dict(scope=tag,case=k,segment=segment,syntax=g,regular=sum(int(x['n'])for x in group),price=sum(float(x['nominal'])for x in group),**{name:sum(float(x[f'a{i}']) for x in group)for i,name in enumerate(sets)}))
    save(out/f'results_{tags[0]}_{parent}.csv',results)
    summary=[]
    for name,selected in [('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32']),('CE3alt',['hold']),('C32alt',['extra']),('CE32check',['unseen32']),('B8',['freshB'])]:
        sub=[x for x in results if x['scope']in selected]
        if not sub:continue
        denom=sum(count((p/'input.bin').read_bytes())for tag,k,n,p in inventory()if tag in selected)
        v=dict(scope=name,current=denom,**{s:100*sum(x[s]for x in sub)/denom for s in sets})
        summary.append(v)
        print(parent,name,[(m,round(v[m],4))for m in sets],flush=True)
    save(out/f'means_{tags[0]}_{parent}.csv',summary)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    compile_it('smooth16')
    fit(28);screen16(28,screen)
