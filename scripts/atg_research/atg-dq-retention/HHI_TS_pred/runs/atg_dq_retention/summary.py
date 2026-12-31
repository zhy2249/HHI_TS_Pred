from amounts import *
from itertools import groupby
def describe(z,fields):
 return {t:round(stat.mean(float(x[t])for x in z),5)for t in fields}
def cohort(ks,tag):
 groups=[z for z in read(R/'groups.csv')if z['case']in ks]
 all0=[z for z in groups if z['part']=='all']
 n=sum(int(z['n'])for z in all0);B=sum(int(z['bits'])for z in all0);E=sum(float(z['early'])for z in all0)
 out=[]
 for p in ['all','POC0','POC12','DCT','NST','MTS','K1','K2_7','K8_15','K16','BIF','nonBIF','K8plus']:
    members=['K8_15','K16']if p=='K8plus'else[p]
    t=[z for z in groups if z['part']in members];S=lambda field:sum(float(x[field])for x in t)
    sel=lambda field:100*S(field)/B
    out.append(dict(sample=tag,part=p,n=int(S('n')),units_pct=100*S('n')/n,hits=S('hit'),saved=S('early'),contribution=100*S('early')/E,top8=S('K8'),K8all=100*S('K8')/E,
         evtCost=S('splices'),G1_weighted=sel('G1'),G2_weighted=sel('G2'),earlyWeighted=sel('early'),G3_weighted=sel('G3'),G5_weighted=sel('G5'),top8Weighted=sel('K8'),K8mean=S('K8_pct')/len(ks)))
 stats=[dict(sample=tag,measure='testpoint_mean',**describe(all0,['G1_pct','last_pct','G2_pct','early_pct','forced_pct','threshold_pct','G3_pct','G4_pct','G5_pct','G2K8_pct','K8_pct','K8_capture','raw_pct','rawReal_pct','low_pct','high_pct','fromOriginal_pct','fracSupport']))]
 print(stats[-1]);print('K8plus',out[-1]);print('all',out[0])
 s=read(R/'structure.csv')
 ss=[];levels=sorted(set((x['by'],x['level'])for x in s))
 for typ,level in levels:
    q=[z for z in s if z['case']in ks and z['by']==typ and z['level']==level]
    v=sum(float(z['hit'])for z in q);score=sum(float(z['bitsSaved'])for z in q)
    ss.append(dict(sample=tag,by=typ,level=level,winners=v,hitPct=100*v/out[0]['hits'],delta=score,pct=100*score/E))
 budgets=[]
 for count in KLIST:
    name='K'+str(count)
    budgets.append(dict(sample=tag,k=count,meanPct=stat.mean(100*float(z[name])/int(z['bits'])for z in all0),meanFrac=stat.mean(float(z[name+'_capture'])for z in all0),minFrac=min(float(z[name+'_capture'])for z in all0),maxFrac=max(float(z[name+'_capture'])for z in all0),pooled=100*sum(float(z[name])for z in all0)/E))
 return out,stats,ss,budgets
if __name__=='__main__':
 rows=[cohort(keys,'main')]
 if 'final'in sys.argv:rows.append(cohort(hold,'other'))
 for fn,out in zip(('volume','means','topology','budget'),zip(*rows)):save(R/(fn+'.csv'),sum(out,[]))
