from program import *
def check_all():
 report=[];regions=[];transfer=[];curve=[];archive={}
 for k in keys:
    x=capture(k,True);z,H=make_table(k,x,'mean');N=len(z);B=int(cat[k]['bits'])
    width=(int(source(k)['TQ_W'])+127)//128;height=(int(source(k)['TQ_H'])+127)//128
    xy=(z[:,3].astype(int)//128,z[:,2].astype(int)//128)
    cur=x[(x[:,11]==0)&(x[:,24]==-1)];cur=cur[cur[:,0].argsort()]
    oldGain=H[:,0]-cur[:,26]
    I=np.arange(N)
    f0=H[:,0];gain=H-f0[:,None];L=np.arange(39)!=5
    a=codes(k,z,H,[i for i in range(39)if i!=5],128);s=a[2]
    assert s==(R/'plans'/k/'tq4-u1.plan').read_text().strip()
    cost=24+len(s)
    label=a[1]
    other=k[:-2]+('27'if k.endswith('37')else'37')
    for nm,src in [('same',k),('other_qp',other)]:
       t=(R/'plans'/src/'tq4-u1.plan').read_text().strip()
       y=parse(t,width,height)[xy]
       g=gain[I,y].sum();transfer.append(dict(case=k,protocol=nm,N=N,source=src,nominal=24+len(t),gross=g,net=g-24-len(t),pct=100*(g-24-len(t))/B))
    for name,ind in [('DCTtag',z[:,19]==0),('MTS',z[:,19]>4),('NST',(z[:,19]>0)&(z[:,19]<4)),('IBC',z[:,20]==1)]:
        regions.append(dict(case=k,kind=name,N=ind.sum(),gain=gain[I,label][ind].sum(),search=oldGain[ind].sum(),assigned=int((label[ind]>0).sum())))
    for nm,rules in [('entry',[0,1]),('angular',[0,2]),('direct',[0,1,2,3,4,6]),('cells',[0]+list(range(7,39))),('full',[i for i in range(39)if i!=5])]:
        for n in [128,2048]:
            result,m,t=codes(k,z,H,rules,n)
            y=gain[I,m].sum();curve.append(dict(case=k,family=nm,tree='ctu'if n==128 else'root',nominal=len(t)+24,gross=y,net=y-len(t)-24,pct=100*(y-len(t)-24)/B))
    Q=gain[I,label]
    ranges=gain[:,L].max(1)
    report.append(dict(case=k,addresses=width*height,N=N,multipleObs=int((z[:,30]>1).sum()),candidates=len(x)//7,old=oldGain.sum(),
       trigger=int((label!=0).sum()),help=int((Q>1.e-7).sum()),hurt=int((Q< -1.e-7).sum()),
       cell=Q.sum(),locallyFree=ranges.sum(),recover=100*Q.sum()/ranges.sum(),upperPct=100*ranges.sum()/B,chargedPct=100*(Q.sum()-cost)/B))
    # Preserve the exact candidate geometry. Deduplicate repeated coordinate descriptors.
    archive[k+'_y']=np.column_stack((z[:,2:6].astype(int),z[:,19].astype(int)))
    archive[k+'_H']=gain
    archive[k+'_C']=x[:,[0,11,12,13,14,15,17,18,24,25,26,27,28,29]]
    archive[k+'_search']=oldGain
 np.savez_compressed(R/'certificate.npz',**archive)
 save(R/'ceil.csv',report);save(R/'spatial.csv',regions);save(R/'transfer.csv',transfer);save(R/'ablation.csv',curve)
if __name__=='__main__':check_all()
