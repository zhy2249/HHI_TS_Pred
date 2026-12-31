"""A conditional log-score diagnostic within each class. No coding, RD, or remapping."""
import numpy as np
import csv, math
from counts import read
import cell,connected
classes=sorted(cell.FULL)
labels={k:i for i,k in enumerate(classes)}
def features(u): return sum(u[3:]),sum(t>0 for t in u[3:])
F={k:np.array([features(x) for x in cell.FULL[k]],dtype=float) for k in classes}
def data(key='all'):
    D=np.zeros((len(classes),3))
    for u in read('sums'):
        if key not in ('all',u['scope'],u['qp'],'first' if u['frame']=='0' else 'later') and ('_'+key+'_') not in u['case']:continue
        s=(int(u['S']),int(u['K']),int(u['even']))
        D[labels[s]]+=np.array([float(u[t]) for t in ('n','mass','nz')])
    return D
def delta(D,b):
    g=np.zeros(2); H=np.zeros((2,2)); L=0
    for (n,X,Y),k in zip(D,classes):
        if not n:continue
        f=F[k]; v=f@b
        p=np.exp(v-v.max()); z=p.sum(); p/=z
        t=np.array([X,Y])
        L+=t@b-n*(np.log(z/len(v))+v.max())
        mean=p@f
        g+=t-n*mean
        H+=(f-mean).T@((p*n)[:,None]*(f-mean))
    return L/math.log(2),g,H
def train(D,ix):
    b=np.zeros(2)
    for j in range(24):
        val,g,H=delta(D,b)
        if np.max(abs(g[ix]))<1e-7:break
        dx=np.linalg.solve(H[np.ix_(ix,ix)],g[ix])
        c=b.copy(); c[ix]+=dx
        while delta(D,c)[0]+1e-8<val:c=(c+b)/2
        b=c
    assert np.max(abs(delta(D,b)[1][ix]))<1e-6
    return b
if __name__=='__main__':
    stats=read('classes')
    key2={(int(a['S']),int(a['K']),int(a['even'])):int(a['c2']) for a in stats}
    a=data('main');assert np.all(data('all')==a+data('hold'))
    tables=[]
    for ix in [[0],[1],[0,1]]:
        b=train(a,ix);print(ix,b)
        for label in ['main','hold','all','22','37','first','later','RaceHorsesC','FourPeople']:
            D=data(label)
            n=int(D[:,0].sum())
            n4=int(sum(w[0] for w,k in zip(D,classes) if key2[k]>1))
            L,g,H=delta(D,b)
            null=sum(w[0]*math.log2(len(cell.FULL[k])) for w,k in zip(D,classes))
            row=dict(feature=['mass','support','joint'][2 if len(ix)>1 else ix[0]],scope=label,
                n=n,disc=n4,mass_slope=round(b[0],9),nz_slope=round(b[1],9),
                uniform_bits=round(null,6),contrast_bits=round(null-L,6),saving_bits_per_cell=round(L/n,7))
            tables.append(row);print(label,n,n4,round(null/n,5),round(L/n,5))
    with open('contrast.csv','w',newline='') as f:
        wr=csv.DictWriter(f,list(tables[0]),lineterminator='\n');wr.writeheader();wr.writerows(tables)
