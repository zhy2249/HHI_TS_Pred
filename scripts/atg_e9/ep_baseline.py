"""Causal coding audit of EP sites; widths are only those of current decodeBinsEP calls."""
from foundation import *
import numpy as np
from collections import Counter
from remux import rewrite,signal
def harvest():
    feats=[];caseset=[]
    c=Counter()
    roster=[]
    for tag,k,n,p in cases():
        f=r/'rows'/k;orig=(p/'input.bin').read_bytes()
        trial=signal(rewrite(orig,p,f,n)[0],0xe855)
        if tag in ['main','hold','classB','bq']:
            assert trial==(b8/'clock3'/k/'v11.bin' if tag!='bq' else b8/'test3'/k/'v11/stream.bin').read_bytes()
        for i in range(n):
            a=np.fromfile(p/f'{i}.ep',dtype='<u2').reshape(-1,8)
            if len(a):feats.append(a);caseset.append(np.full(len(a),len(roster),np.int16))
        roster.append(dict(scope=tag,key=k,n=n,current=count(orig),m=count(trial),hash=bytedigest(trial)))
    save(result/'replay.csv',roster)
    return np.vstack(feats),np.concatenate(caseset),roster
def evaluate():
    a,ix,roster=harvest()
    mask=lambda labels:np.array([z['scope']in labels for z in roster])[ix]
    fit=mask(['fit','transfer'])
    groups=['fit','stability','main','hold','history','classB','extra']
    total={tag:sum(int(x['m'])for x in roster if x['scope']==tag)for tag in groups}
    for k in range(5):
        site,step,rice,word,width,phase,plane,y=a.astype(np.int64).T
        index=site
        if k:index=(index*9+np.minimum(8,step))*9+np.minimum(width,8)
        if k>=2:index=index*9+np.minimum(8,rice)
        if k>=3:index=index*16+(word&15)
        if k>=4:index=index*4+np.minimum(3,plane)
        _,j=np.unique(index,return_inverse=True)
        j=j.ravel()
        cnt=np.bincount(j,fit);pos=np.bincount(j,fit*y)
        p=(pos+16)/(cnt+32)
        q=np.maximum(1,np.minimum(1023,np.rint(p*1024)))/1024.
        gain=1+np.log2(np.where(y,q[j],1-q[j]))
        print(k,len(p),[f'{g}:{100*gain[mask([g])].sum()/total[g]:.4f}'for g in groups],flush=True)
        if k==3:
            rows1=[]
            for tag in groups:
                ids=mask([tag])
                net=np.bincount(site[ids],gain[ids]);n=np.bincount(site[ids])
                for t in n.nonzero()[0]:
                    rows1.append(dict(scope=tag,site=t,n=n[t],saved=net[t],pct=net[t]*100/total[tag]))
                print(tag,[(int(v),round(net[v]))for v in np.argsort(-net)[:7]])
            save(result/'bypass.csv',rows1)
if __name__=='__main__':evaluate()

