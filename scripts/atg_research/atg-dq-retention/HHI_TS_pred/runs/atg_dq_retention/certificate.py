from digest import visits
from amounts import *
def check(k,final):
    folder='m1'if k in keys else'validation'
    path=R/folder/k;prev={int(x['visit']):x for x in read(path/'entry.csv')};witness=[];records=[];events=[]
    gh=defaultdict(dict);off=0;counts=defaultdict(int)
    # Retain one representative per distinct observed visit, reflecting the original reduction.
    for f,a in visits(k,folder):
        v=int(f['visit']);t=prev[v];i=int(f['id']);assert t['id']==str(i)
        key=tuple(y for j,y in t.items()if j!='visit')
        lam=float(f['lambda'])
        J=a[:,23]/lam+a[:,24]/32768;G=J[0]-J
        base=(a[:,2]<=2)
        med=base|(a[:,2]==3)
        k0=int(np.where(base,G,-np.inf).argmax())
        k1=int(np.where(med,G,-np.inf).argmax())
        issue=G[k1]-G[k0]
        assert abs(issue-float(t['early']))<1.e-6
        h=a[k1];old=a[k0]
        noSupport=(h[17]==0 and old[17]==0)
        mustMove=(h[17]!=old[17]or h[15]!=old[15]or h[16]!=old[16])
        assert not(noSupport and mustMove)
        A=np.where(a[:,2]==3)[0];I=A[np.argsort(a[A,12],kind='stable')]
        nr=int((a[:,2]==1).sum());idx0=np.where(a[:,2]<=1)[0];g1=G[idx0].max()
        nrExtra=np.where((a[:,2]==2)|(a[:,2]==3))[0]
        ids=nrExtra[np.argsort(a[nrExtra,12],kind='stable')]
        certain = issue if mustMove else 0.0
        maybe = issue if not noSupport else 0.0
        score=lambda ix:float(np.max(G[ix],initial=0.))
        y=G[k0]
        entry=dict(visit=v,id=i,lam=lam,poc=int(t['poc']),K=int(t['K']),L=int(t['L']),winner=k1,old=k0,
          early=issue,moveLower=certain,moveUpper=maybe,countChange=issue*(h[16]!=old[16]),lastChange=issue*(h[15]!=old[15]),
          oldMeaningful=int(y>1.e-8),sameTerminal=issue*(h[3]==(old[3] if old[3]>=0 else int(f['originalEnd']))),
          plusD=issue*int(h[23]>old[23]),plusR=issue*int(h[24]>old[24]),both=issue*int(h[23]<=old[23]and h[24]<=old[24]),
          rawCandidateGain=float(t['rawReal']),k8=float(t['K8']),dD=int(h[23]-old[23]),dR=(h[24]-old[24])/32768,
          cand=len(a),survivors=nr,stage0=int(sum(a[:,2]==2)),branch=len(I),k8work=min(8,len(I)),
          forced=float(t['forced']),k8joint=max(g1,score(ids[:8])),k8inc=max(0.,score(ids[:8])-g1),k8allcost=min(len(ids),8),
          k8mask=(max(0.,score(ids[:8])-g1)if int(t['K'])>=8 else 0.),k8maskcost=(min(len(ids),8)if int(t['K'])>=8 else 0.),
          gated4=max(0.,score(I[:4])-y)if int(t['K'])>=8 else 0.,gated8=max(0.,score(I[:8])-y)if int(t['K'])>=8 else 0.,
          j=int(h[4]),H0=int(old[18]),H1=int(h[18]),prevK=int(old[16]),newK=int(h[16]),prior=old[24],revised=h[24],D0=old[23],D1=h[23],
          margin=h[11]/32768,priority=h[12]/32768)
        entry['jEarlyHit']=int(issue>1.e-8)
        entry['low8']=max(0.,score(I[:8])-y)
        m=I[I>=0]
        pick=(np.argmin(np.where(med,a[:,22]/lam+a[:,24]/32768,np.inf)))
        entry['rawReversal']=int(G[pick]<-1.e-8)
        entry['rawCostLoss']=max(0.,-G[pick])
        # A selector certificate. All valid candidates' price components and order fields;
        # header integers only, plus full prices for the within-visit reconstruction controls.
        if key not in gh[i]:
            entry['offset']=off;off+=len(a)
            # retain exact signed 64-bit differences
            b=a[:,[2,3,4,11,12,15,16,17,18,22,23,24]]
            assert np.max(np.abs(b))<2**60
            records.append(b)
            gh[i][key]=entry
        counts['rows']+=len(a)
    for gid,vs in gh.items():
        for z in vs.values():z['weight']=1/len(vs);events.append(z)
    events.sort(key=lambda x:x['offset'])
    assert len(gh)==len(read(path/'blocks.csv'))
    save(path/'audit.csv',events)
    ary=np.concatenate(records,axis=0)
    assert off==len(ary)
    if final:np.savez_compressed(path/'prices.npz',price=ary.T)
    out=[];bits=int(cat[k]['bits'])
    for name,lower,upper in [('all',0,99999),('sparse',0,7),('busy',8,99999),('rich',16,99999)]:
        b=[q for q in events if lower<=q['K']<=upper]
        S=lambda n:sum(r[n]*r['weight']for r in b)
        row=dict(case=k,part=name,n=len(set(x['id']for x in b)),tariff=bits,
          **{c:S(c)for c in ['early','moveLower','moveUpper','countChange','lastChange','oldMeaningful','sameTerminal','plusD','plusR','both','k8','cand','survivors','stage0','branch','k8work','k8joint','k8inc','k8allcost','k8mask','k8maskcost','gated4','gated8','jEarlyHit','rawReversal','rawCostLoss']})
        out.append(row)
    print(k,'support interval',round(out[0]['moveLower']/out[0]['early'],3),round(out[0]['moveUpper']/out[0]['early'],3),'capped 8 incl last',round(out[0]['k8joint']*100/bits,5),'N',len(gh),'stored',len(ary),flush=True)
    return out
if __name__=='__main__':
    save(R/'control.csv',sum([check(k,'save'in sys.argv)for k in keys+hold],[]))
