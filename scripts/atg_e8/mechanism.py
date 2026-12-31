"""Post-freeze descriptive diagnostics. None of the statistics is fed into the reader."""
from pathlib import Path
import numpy as np,sys,math,json,hashlib,csv
from collections import defaultdict,Counter
DT=np.dtype([("c","<u2"),("p","<u2"),("v","<u2"),("lps","u1"),("y","u1")])
rows=np.arange(512)
prob=(rows+.5)/512
odds=np.vstack([np.minimum(511,(512*(prob*2**(a/16)/(1-prob+prob*2**(a/16)))).astype(np.int32)) for a in range(-48,49)])
price=-np.log2(np.array([1-prob,prob]).T)
def save(p,r):
    with p.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=r[0].keys());w.writeheader();w.writerows(r)
def load(path):
    a=np.fromfile(path,DT)
    assert a[-1]['c']==65535
    return a[a['c']<1362]
def context(a):
    return a['c'].astype(np.int32),a['p'].astype(np.int32)>>6,a['y'].astype(np.int32)
def past(c,y):
    t=np.concatenate((np.zeros(4,dtype=np.int32),2+2*c+y))
    return [t[3-j:-j-1] for j in range(4)]
def prior(r):
    M=np.zeros((4,1362,2726),np.int16)
    for c,j,x,a in np.loadtxt(r/'base.tbl',dtype=int):
        M[j,c,x]=a
    return M
def distill(r,er,M):
    # Compare frozen teacher with removing prior values by conditional means,
    # and using only the typical predecessor under (current ID,old ID).
    counts=np.zeros((4,1362,1363,2),np.uint32)
    cases=[s.split() for s in (er/'split.txt').read_text().splitlines()]
    def walk(role):
        for name,split,n in cases:
            if split!=role:continue
            for i in range(int(n)):
                yield context(load(er/'windows'/name/f"{i}.ev"))
    for c,_,y in walk('0'):
        for j,h in enumerate(past(c,y)):np.add.at(counts[j],(c,h>>1,h&1),1)
    total=counts.sum(3)
    mu=(M[:,: ,0::2]*counts[:,:,:,0]+M[:,:,1::2]*counts[:,:,:,1])/np.maximum(total,1)
    maj=np.where(counts[:,:,:,0]>=counts[:,:,:,1],M[:,:,0::2],M[:,:,1::2])
    err=defaultdict(float);full=defaultdict(float)
    for c,p,y in walk('1'):
        a=np.zeros(len(c),dtype=np.int32)
        u=np.zeros(len(c));v=a.copy()
        for j,h in enumerate(past(c,y)):
            a+=M[j,c,h];u+=mu[j,c,h>>1];v+=maj[j,c,h>>1]
        q=odds[48+a.clip(-48,48),p]
        full["n"]+=len(c)
        full["saved"]+=(price[p,y]-price[q,y]).sum()
        for tag,shift in [('avg',np.rint(u).astype(np.int32)),('map',v)]:
            z=odds[48+shift.clip(-48,48),p]
            b=prob[z];w=prob[q]
            err[tag+"_saved"]+=(price[p,y]-price[z,y]).sum()
            err[tag+"_equal"]+=int((z==q).sum())
            err[tag+"_kl"]+=(w*np.log2(w/b)+(1-w)*np.log2((1-w)/(1-b))).sum()
            err[tag+"_work"]+=((w-y)*np.log2(b*(1-w)/(w*(1-b)))).sum()
    for tag in ('avg','map'):
        assert abs(full['saved']-err[tag+'_saved']-err[tag+'_kl']-err[tag+'_work'])<1e-5
    assert abs(full['saved']-28257.873437392)<1e-5
    (r/'diagnostics/projection.json').write_text(json.dumps(dict(**full,**err),indent=2)+'\n')
def matched(C,q,y,flag,store):
    key=(C*512+q)*2+flag.astype(np.int64)
    for idx,k in enumerate([key,key[y==1]]):
        arr=np.bincount(k)
        store[idx,:len(arr)]+=arr
def analyze(r,er):
    M=prior(r);out=r/'diagnostics';out.mkdir(exist_ok=True)
    distill(r,er,M)
    summary=[]
    for role in ('fit','dev','test','move'):
        counts=defaultdict(lambda:np.zeros((2,1362*512*2),np.int64))
        examples=defaultdict(lambda:np.zeros(6))
        for rr,name,n in (line.split() for line in (r/'confirm.txt').read_text().splitlines()):
            if rr!=role:continue
            d=r/'data'/name
            info=Counter()
            for i in range(int(n)):
                c,p,y=context(load(d/f"{i}.ev"))
                a=np.memmap(d/f"{i}.view",dtype='<u2',mode='r').reshape(-1,44).astype(np.int32)
                assert len(a)==len(c)
                tok=past(c,y)
                sign=[(v>=2+1299*2)&(v<=3+1306*2) for v in tok]
                sx=np.logical_or.reduce(sign)
                step=[M[j,c,h] for j,h in enumerate(tok)]
                adj=sum(step)
                q=odds[48+adj.clip(-48,48),p]
                z=odds[48+sum(d*(~s) for d,s in zip(step,sign)).clip(-48,48),p]
                ix=(c==1223);empty=a[:,28]==8
                gates=np.fromfile(d/f"{i}.gates",dtype="<u4").reshape(-1,6)
                index={(int(v[0]),int(v[1])&65535):v for v in gates}
                assert len(index)==len(gates)
                for pos in np.flatnonzero(ix):
                    w=index[int(pos),int(a[pos,2])]
                    assert w[4] and w[5]==a[pos,28] and a[pos,0]==4052
                    if w[3]:info["nores"]+=1
                    if w[3] and w[2] and empty[pos]:info['empty_sbt_nores']+=1
                    if sx[pos]:
                        hits=[pos-h-1 for h,S in enumerate(sign) if S[pos]]
                        if all(a[h,1]==a[pos,1] and a[h,2]!=a[pos,2] for h in hits):info['same_cu_prev_tu']+=1
                for g,sel in [('empty',ix&empty),('active',ix&~empty),('withsign',ix&sx),('joint',ix&empty&sx)]:
                    info[g]+=int(sel.sum());info[g+'_one']+=int(y[sel].sum())
                    info[g+'_gain']+=float((price[p[sel],y[sel]]-price[q[sel],y[sel]]).sum())
                    info[g+'_bySign']+=float((price[z[sel],y[sel]]-price[q[sel],y[sel]]).sum())
                info['n']+=len(c)
                info['signDrop']+=float((price[z,y]-price[q,y]).sum())
                info['signCount']+=int(((c>=1299)&(c<=1306)).sum())
                for label,test,flag in [
                 ('split_all',c<10,(a[:,19]<a[:,8])),
                 ('split_neigh',(c<10)&(a[:,19]!=0),a[:,19]<a[:,8]),
                 ('skip_neigh',(c>=25)&(c<28)&(a[:,19]!=0),a[:,19]<=a[:,8]),
                 ('silent',ix,empty),
                 ('gt_repeat',a[:,38]>=4,a[:,38]>4),
                 ('sign_proxy',ix,sx)]:
                    f=flag[test];x=y[test]
                    if not len(x):continue
                    # Matched within exact current context and exact row, not feature buckets.
                    lab=np.unique(c[test])
                    for ref,Qv in [('current',p),('e41',q)]:
                        if (label,ref) not in counts:
                            counts[label,ref]=np.zeros((2,1362*1024),dtype=np.int64)
                        matched(c[test],Qv[test],x,f,counts[(label,ref)])
                # k>=4 uses shared contexts. Group by the exact decoder loop marker.
            summary.append(dict(role=role,case=name,**{k:info[k] for k in sorted(info)}))
        for (label,ref),mat in counts.items():
            a0=mat.reshape(2,-1,2)
            n=a0[0].astype(float);y=a0[1].astype(float)
            den=n.sum(1)
            hit=n.min(1)>0
            u=n[hit];x=y[hit]/u;w=u[:,0]*u[:,1]/u.sum(1)
            wsum=w.sum()
            diff=w@(x[:,1]-x[:,0])/wsum if wsum else 0.
            H=lambda a: -a*np.log2(a.clip(1e-300,None))-(1-a)*np.log2((1-a).clip(1e-300,None))
            mix=y[hit].sum(1)/u.sum(1)
            info=float((u.sum(1)*H(mix)-(u*H(x)).sum(1)).sum())
            lb=float(2/math.log(2)*wsum*diff**2)
            assert lb<=info+1e-6
            examples[role,label,ref]=dict(role=role,probe=label,reference=ref,n=int(den.sum()),both=int(den[hit].sum()),
              strata=int(hit.sum()),weight=wsum,difference=diff,forced_lb=lb,empirical_cmi=info,
              p0=y[:,0].sum()/max(n[:,0].sum(),1),p1=y[:,1].sum()/max(n[:,1].sum(),1))
        if role=='fit':matched_rows=[]
        matched_rows.extend(examples.values())
    keys=sorted(set().union(*(s.keys() for s in summary))-{'role','case'})
    save(out/'witness.csv',[dict(role=z['role'],case=z['case'],**{k:z.get(k,0) for k in keys}) for z in summary])
    save(out/'contrasts.csv',matched_rows)
    print((out/'projection.json').read_text())
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    analyze(Path(sys.argv[1]),Path(sys.argv[2]))
