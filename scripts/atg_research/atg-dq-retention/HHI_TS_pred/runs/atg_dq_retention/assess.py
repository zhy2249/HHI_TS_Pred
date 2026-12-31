import numpy as np
from digest import *
from anchors import records
KLIST=(1,2,4,8,16,32,64)
def analyze(k,folder='m1',fin=True):
 path=R/folder/k
 basebits=int(cat[k]['bits'])
 vv=[];rows=[]
 roster=list(records(k))
 selectkeys=[]
 for f,a in visits(k,folder,fin):
    j=int(f['id']);pos=f['visit'];h,ar=roster[j]
    lam=float(f['lambda']);end=int(f['originalEnd'])
    assert (int(h[0]),int(h[1]),int(h[2]),int(h[5]),int(h[6]),int(h[15]))==tuple(int(f[z])for z in ['poc','x','y','qp','L','type'])
    raw=(ar[:,0]-np.clip(ar[:,1]+ar[:,2],0,1023)).astype(np.int64)
    assert raw@raw==a[0,22] and lam>0
    cats=a[:,2]
    rates=a[:,24]/32768.;D=a[:,23]
    J=D/lam+rates
    rawj=a[:,22]/lam+rates
    exact=np.flatnonzero((cats==1)&(a[:,3]==end))
    assert len(exact)==1 and a[exact[0],18]==0 and J[exact[0]]==J[0]
    ok=J[0]-J
    take=lambda mask:np.where(mask,ok,-np.inf).argmax()
    winners=[int(take(cats<=i))for i in range(6)]
    # One extra path is charged by its old prefix deficit + the chosen terminal's original margin.
    # Sort before using measured costs. Broken ties use encounter order.
    sp=np.flatnonzero(cats==3)
    assert np.all(a[sp,4]>0)and np.all(a[cats==2,4]==0)
    byterminal=sp[a[sp,3]==end]
    seq=sp[np.argsort(a[sp,12],kind='stable')]
    pool=(cats==1)|(cats==0)|(cats==3)
    m=take(pool)
    a3=winners[3];e=winners[2]
    a4=winners[4];w=winners[5]
    rawCandidate=np.argmin(np.where(cats<=3,rawj,np.inf))
    rawTerm=np.argmin(np.where(cats<=2,rawj,np.inf))
    proxy=(D[0]-D[rawCandidate])/lam+rates[0]-rates[rawCandidate]
    t=dict(visit=int(pos),id=j,poc=int(h[0]),x=int(h[1]),y=int(h[2]),w=int(h[3]),h=int(h[4]),type=int(h[15]),intra=int(h[8]),ibc=int(h[12]),K=int(h[7]),L=int(h[6]),lam=lam,bif=int(f['bif']),nEdges=int(f['nEdges']),lost=int(f['losers']),splices=len(sp),nwords=int(f['accepted']),invalid=int(f['invalid']),srcDiff=int(f['sourceDiff']),base=J[0],bits0=rates[0],D0=int(D[0]),G1=ok[winners[1]],G2=ok[e],G3=ok[a3],G4=ok[a4],G5=ok[w],last=ok[e]-ok[winners[1]],early=ok[a3]-ok[e],forced=ok[a4]-ok[a3],threshold=ok[w]-ok[a4],withoutLast=ok[m]-ok[winners[1]],raw=rawj[0]-rawj[rawCandidate],rawReal=proxy,rawRegret=ok[a3]-proxy,rawEarly=rawj[rawTerm]-rawj[rawCandidate],deltaD=int(D[a3]-D[e]),deltaR=rates[a3]-rates[e],eqD=(D[a3]-D[e])/lam,firstEnd=end,terminal=a[e,3],winEnd=a[a3,3],kind=a[a3,6],prev=a[a3,7],mag=a[a3,8],origPrev=a[a3,9],state=a[a3,5],stage=a[a3,4],margin=a[a3,11]/32768,priority=a[a3,12]/32768,newK=a[a3,16],newL=a[a3,15],dnz=a[a3,17],ham=a[a3,18],lo=a[a3,19],hi=a[a3,20],winnerRank=0,fromOriginal=0.,entry0=0.)
    if t['early']>1.e-8:
        t['winnerRank']=1+int(np.flatnonzero(seq==a3)[0])
    t['fromOriginal']=max(0.,float(np.max(ok[byterminal],initial=0.)-ok[e]))
    t['entry0']=max(0.,float(np.max(ok[byterminal],initial=0.)))
    assert abs(t['early']+t['eqD']+t['deltaR'])<1.e-6
    assert np.all(np.diff(ok[winners])>=-1.e-10) and t['rawRegret']>=-1.e-7
    # flag if adding a branch to the same surviving terminal improves that exact word
    t['hit']=int(t['early']>1e-8);t['sameSupportHit']=int(t['hit']and t['dnz']==0)
    for b in KLIST:
       t['K'+str(b)]=max(0.,float(np.max(ok[seq[:b]],initial=0.)-ok[e]))
       t['replay'+str(b)]=max(0.,float(np.max(ok[(cats==4)&(a[:,10]<=b)],initial=0.)-ok[e]))
    t['nCheap']=int(np.sum(a[sp,12]<2*32768))
    for r in [1,2,4,8]:
       t['within'+str(r)]=max(0.,float(np.max(ok[sp[a[sp,12]<r*32768]],initial=0.)-ok[e]))
    vv.append(t)
 # Average distinct observations within each non-overlapping reference TU, not raw visit frequency
 table={}
 for q in vv:
    ident=tuple(v for name,v in q.items()if name!='visit')
    table.setdefault(q['id'],{})[ident]=q
 if fin:
    print(k,'matched',len(table),'total',len(roster),flush=True)
    save(path/'entry.csv',vv)
 for j,records0 in sorted(table.items()):
    v=list(records0.values());x=dict(v[0]);x['distinct']=len(v)
    for name in ['G1','G2','G3','G4','G5','last','early','forced','threshold','withoutLast','raw','rawReal','rawRegret','rawEarly','deltaD','deltaR','eqD','fromOriginal','entry0','hit','sameSupportHit','nEdges','lost','splices','nwords','invalid','nCheap']+['K'+str(i)for i in KLIST]+['replay'+str(i)for i in KLIST]+['within'+str(i)for i in [1,2,4,8]]:
        x[name]=stat.mean(float(a[name])for a in v)
    x['low']=min(a['early']for a in v);x['high']=max(a['early']for a in v)
    rows.append(x)
 if fin:
    save(path/'blocks.csv',rows)
    missing=[j for j in range(len(roster)) if j not in table]
    (path/'missing.json').write_text(json.dumps(missing))
 S=lambda col:sum(q[col]for q in rows)
 print(k,len(rows),'% total;',*[round(100*S(k0)/basebits,4)for k0 in ('G1','last','early','forced','threshold','G5')], 'hits',round(S('hit'),1),'recovered%',[round(100*S('K'+str(n))/max(1.e-9,S('early')),1)for n in KLIST],flush=True)
 return rows
if __name__=='__main__':
 for k in keys:
    if (R/'m1'/k/'receipt.json').exists():analyze(k)
    elif 'partial'in sys.argv:analyze(k,fin=False)
