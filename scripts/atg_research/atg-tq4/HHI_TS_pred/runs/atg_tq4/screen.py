from pointlog import *
from local import charge
def screen():
 rows=[];cost=[];pts=[]
 for k in keys:
    B=int(cat[k]['bits'])
    before=np.loadtxt(R/'atlas'/k/'costs.csv',delimiter=',',skiprows=1)
    cover=before[before[:,11]==-1]
    x,z=data(k);ref,opt,T=matrix(x)
    b=T[:,0];scale=100/B
    y=100*cover[:,14].sum()/B
    rows.append(dict(case=k,bits=B,DCTblocks=len(cover),DCTbits=cover[:,14].sum(),DCTpct=y,N=len(z),nz=int(sum(z[:,13])),MTS=int(sum(z[:,19]>4)),NST=int(sum((z[:,19]>0)&(z[:,19]<4))),est=z[:,14].sum(),pct=z[:,14].sum()*scale))
    for m in range(1,T.shape[1]):
        cost.append(dict(case=k,mode=m,pct=scale*(b-T[:,m]).sum(),free=scale*(b-T[:,m]).clip(0).sum(),paid=scale*((b-T[:,m]).clip(0).sum()-len(b)),K8=scale*(b-np.minimum(opt(x[:,13]<8)[:,0],opt(x[:,13]>=8)[:,[0,m]].min(1)+1)).sum()))
    a,e,w,l,s=pxy(k)
    for cls,mask in [('low',1/w<.26),('mid',(1/w>=.26)&(1/w<=.36)),('high',1/w>.36),('all',l>=1)]:
       for name,g in [('entry',a[:,10]==a[:,11]),('other',a[:,10]!=a[:,11])]:
          j=mask&g
          pts.append(dict(case=k,level=cls,role=name,n=int(sum(j)),shift=float(w[j]@e[j]/w[j].sum())if any(j)else ''))
 save(R/'cover.csv',rows);save(R/'geometry.csv',cost);save(R/'pulses.csv',pts)
 for j in rows:print(j['case'],j['nz'],round(j['pct'],2))
if __name__=='__main__':screen()
