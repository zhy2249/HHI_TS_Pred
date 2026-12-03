from source_checks import verify_sources
verify_sources()
from pathlib import Path
import math,json,itertools
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[4]
DATA=ROOT/'docs/experiments/results/bugfix_20261203'
OUT=Path(__file__).parent
SEQ=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
QPS=[22,27,32,37]
METRICS=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
BD=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
NEW=pd.concat([pd.read_csv(DATA/'bugfix20/rd_points.csv'),pd.read_csv(DATA/'next10/rd_points.csv')],ignore_index=True)
NEW=NEW[(NEW.configuration=='LB') & NEW.sequence.isin(SEQ)]
OLD=pd.read_csv(ROOT/'docs/experiments/results/rd_points.csv')
OLD=OLD[(OLD.configuration=='LB') & OLD.sequence.isin(SEQ)]

def curve(df,m,s,p='test_'):
    a=df[(df.experiment==m)&(df.sequence==s)].sort_values('qp')
    if len(a)!=4 or list(a.qp)!=QPS or not a.status.isin(['pass','measured']).all():return None
    return a[[p+k for k in METRICS]].to_numpy(float)

def bd(t,a):
    vals=[]
    for j in [1,2,3]:
        ti=np.argsort(t[:,j]);ai=np.argsort(a[:,j]);tx=t[ti,j];ax=a[ai,j]
        lo=max(tx[0],ax[0]);hi=min(tx[-1],ax[-1]);assert hi>lo
        tp=PchipInterpolator(tx,np.log(t[ti,0]));ap=PchipInterpolator(ax,np.log(a[ai,0]));
        vals.append(100*np.expm1((tp.integrate(lo,hi)-ap.integrate(lo,hi))/(hi-lo)))
    return np.array(vals+[(6*vals[0]+vals[1]+vals[2])/8])

def summarize(row):
    a=np.array([r['bd_611_pct'] for r in row]); by={r['sequence']:r for r in row}
    n=len(a);ret={k:float(np.mean([r[k] for r in row])) for k in BD}
    cv=[by[s]['bd_611_pct'] for s in SEQ[:4] if s in by];ev=[by[s]['bd_611_pct'] for s in SEQ[4:] if s in by]
    ret.update(curves=n,summary_scope='full_CE' if n==7 else 'complete_curve_subset',status='complete' if n==7 else 'partial',improved=int(sum(a<-1e-12)),median=float(np.median(a)),loo_min=float(min(np.delete(a,i).mean() for i in range(n))),loo_max=float(max(np.delete(a,i).mean() for i in range(n))),without_best2=float(np.sort(a)[2:].mean()),best2=';'.join(sorted(by,key=lambda s:by[s]['bd_611_pct'])[:2]),c=float(np.mean(cv)) if len(cv)==4 else None,e=float(np.mean(ev)) if len(ev)==3 else None,c_curves=len(cv),e_curves=len(ev),available_c_mean=float(np.mean(cv)) if cv else None,available_e_mean=float(np.mean(ev)) if ev else None,ce_pct=float(a.mean()) if n==7 else None)
    ret.update({s:by[s]['bd_611_pct'] for s in by})
    if n==7:
        ret['without_RaceHorsesC']=float(np.mean([by[s]['bd_611_pct'] for s in SEQ if s!='RaceHorsesC']))
        c=[by[s]['bd_611_pct'] for s in SEQ[:4]];e=[by[s]['bd_611_pct'] for s in SEQ[4:]]
        boots=np.array([(sum(cc)+sum(ee))/7 for cc in itertools.product(c,repeat=4) for ee in itertools.product(e,repeat=3)])
        ret['boot025']=np.quantile(boots,.025);ret['boot975']=np.quantile(boots,.975)
    return ret

summary=[];allrows=[]
for m in NEW.experiment.unique():
    for ver,df in [('new',NEW),('old',OLD)]:
        rows=[]
        for s in SEQ:
            t=curve(df,m,s);a=curve(df,m,s,'anchor_')
            if t is None:continue
            rows.append(dict(method=m,version=ver,sequence=s,**dict(zip(BD,bd(t,a)))))
        allrows.extend(rows)
        if rows:summary.append(dict(method=m,version=ver,**summarize(rows)))
pd.DataFrame(allrows).to_csv(OUT/'sequence_results.csv',index=False)
summ=pd.DataFrame(summary);summ.to_csv(OUT/'method_results.csv',index=False)

pairs=[('R13-2','R13-1'),('R15-17','R15-3'),('R15-18','R15-7'),('R14-3','R13-2'),('R14-13','R13-2'),('R14-3','R14-13'),('R14-13','R14-11'),('R14-12','R14-10'),('R14-13','R14-12'),('R14-12','R14-3'),('R14-11','R14-10'),('R14-8','R13-2'),('R14-9','R13-2'),('R15-7','R15-3'),('R15-18','R15-17'),('R15-14','R15-3'),('R15-13','R15-2'),('R15-13','R15-14'),('R15-3','R15-2'),('R15-2','R2-2'),('R15-3','R2-2'),('R8-12','R13-2'),('R8-12','R7-1'),('R8-9','R7-1'),('R8-9','R6-3'),('R6-3','R2-2'),('R3-1','R2-2'),('R6-2','R3-1'),('R7-2','R7-1'),('R6-5','R3-1')]
pairs += [('R14-3','Fixed-NoPred'),('R14-3','R6-2'),('R13-2','Fixed-NoPred')]
prows=[];psum=[]
for t,b in pairs:
    for ver,df in [('new',NEW),('old',OLD)]:
        rows=[]
        for s in SEQ:
            tc=curve(df,t,s);bc=curve(df,b,s)
            if tc is None or bc is None:continue
            rows.append(dict(test=t,reference=b,version=ver,sequence=s,**dict(zip(BD,bd(tc,bc)))))
        prows.extend(rows)
        if rows:psum.append(dict(test=t,reference=b,version=ver,**summarize(rows)))
pd.DataFrame(prows).to_csv(OUT/'pair_sequences.csv',index=False)
ps=pd.DataFrame(psum);ps.to_csv(OUT/'pair_summary.csv',index=False)

repo=pd.read_csv(DATA/'overview.csv');repo=repo[repo.scope=='CE'];k=summ[(summ.version=='new')&(summ.curves==7)].merge(repo,left_on='method',right_on='experiment',suffixes=('_our','_repo'))
maxgap=max(abs(k[b+'_our']-k[b+'_repo']).max() for b in BD)
rp=pd.read_csv(DATA/'paired_methods.csv');kp=ps[(ps.version=='new')&(ps.curves==7)].merge(rp,on=['test','reference'],suffixes=('_our','_repo'))
maxpair=max(abs(kp[b+'_our']-kp[b+'_repo']).max() for b in ['bd_y_pct','bd_u_pct','bd_v_pct'])
panel=pd.read_csv(DATA/'bugfix20/rd_points.csv').experiment.unique();ranking=summ[(summ.method.isin(panel))&(summ.curves==7)].pivot(index='method',columns='version',values='bd_611_pct')
data={'matched_complete_methods':len(k),'max_method_error':maxgap,'matched_pairs':len(kp),'max_pair_component_error':maxpair,'oldnew20_ranking_spearman':spearmanr(ranking.old,ranking.new).statistic}
OUT.joinpath('validation.json').write_text(json.dumps(data,indent=2))
print(json.dumps(data,indent=2))
print(summ[(summ.version=='new')&(summ.curves==7)].sort_values('bd_611_pct')[['method','bd_611_pct','bd_y_pct','bd_u_pct','bd_v_pct','improved','loo_min','loo_max','without_best2','best2']].to_string(index=False))
print(ps[ps.version=='new'][['test','reference','curves','bd_611_pct','bd_y_pct','bd_u_pct','bd_v_pct','improved','loo_min','loo_max','without_best2','best2']].to_string(index=False))
