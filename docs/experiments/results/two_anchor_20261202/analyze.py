from pathlib import Path
import json, math, hashlib
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import spearmanr, pearsonr
from source_checks import verify_sources

verify_sources()

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)
base=ROOT/'docs/experiments/results'
old=pd.read_csv(base/'rd_points.csv')
old=old[old.configuration.eq('LB')].copy()
new=pd.read_csv(base/'bugfix20_lb_ce/rd_points.csv')
seqs=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
qps=[22,27,32,37]
ms=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
methods=list(new.experiment.unique())
complete=[m for m in methods if (new[new.experiment.eq(m)].status=='pass').all()]

def curve(df,m,s,prefix):
    rows=df[df.experiment.eq(m)&df.sequence.eq(s)].set_index('qp').loc[qps]
    return rows[[prefix+x for x in ms]].to_numpy(float)

def bd(a,t):
    values=[]
    for c in (1,2,3):
        aa=a[np.argsort(a[:,c])];tt=t[np.argsort(t[:,c])]
        lo=max(aa[0,c],tt[0,c]);hi=min(aa[-1,c],tt[-1,c])
        if hi<=lo: raise ValueError('no overlap')
        ai=PchipInterpolator(aa[:,c],np.log(aa[:,0]));ti=PchipInterpolator(tt[:,c],np.log(tt[:,0]))
        values.append(100*np.expm1((ti.integrate(lo,hi)-ai.integrate(lo,hi))/(hi-lo)))
    return np.r_[values,np.dot(values,[6,1,1])/8]

def common_integrals(curves):
    out=[]
    for c in (1,2,3):
        curves_sorted=[v[np.argsort(v[:,c])] for v in curves]
        lo=max(v[0,c] for v in curves_sorted);hi=min(v[-1,c] for v in curves_sorted)
        if hi<=lo: raise ValueError('no common overlap')
        out.append([PchipInterpolator(v[:,c],np.log(v[:,0])).integrate(lo,hi)/(hi-lo) for v in curves_sorted])
    return np.array(out)

oldseq=pd.read_csv(base/'sequence_bdrate.csv')
oldseq=oldseq[oldseq.configuration.eq('LB')]
new_bd=pd.read_csv(base/'bugfix20_lb_ce/bdrate.csv')
rows=[];anchors=[];decomp=[];pair_rows=[];qp_rows=[];bands=[]
maxgap=0
for s in seqs:
    a0=curve(old,'Fixed-NoPred',s,'anchor_');a1=curve(new,'Fixed-NoPred',s,'anchor_')
    vals=bd(a0,a1);anchors.append(dict(sequence=s,**dict(zip(['bd_y','bd_u','bd_v','bd_611'],vals))))
    for m in complete:
        assert np.array_equal(a0,curve(old,m,s,'anchor_'))
        assert np.array_equal(a1,curve(new,m,s,'anchor_'))
        t0=curve(old,m,s,'test_');t1=curve(new,m,s,'test_')
        o=bd(a0,t0);n=bd(a1,t1)
        expected=new_bd[new_bd.experiment.eq(m)&new_bd.scope.eq(s)&new_bd.qp_or_curve.eq('四点')][['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']].iloc[0].to_numpy(float)
        maxgap=max(maxgap,float(np.max(np.abs(n-expected))))
        rows.append(dict(method=m,sequence=s,old=o[3],new=n[3],shift=n[3]-o[3],same_sign=bool(o[3]*n[3]>0),old_y=o[0],old_u=o[1],old_v=o[2],new_y=n[0],new_u=n[1],new_v=n[2]))
        z=common_integrals([a0,t0,a1,t1])
        log_old=(z[:,1]-z[:,0])*100;log_new=(z[:,3]-z[:,2])*100
        log_shift=log_new-log_old;log_anchor=(z[:,2]-z[:,0])*100;log_test=(z[:,3]-z[:,1])*100
        d=dict(method=m,sequence=s)
        for label,v in [('old',log_old),('new',log_new),('interaction',log_shift),('anchor',log_anchor),('test',log_test)]:
            d.update({label+'_'+c:float(x) for c,x in zip(['y','u','v','611'],np.r_[v,np.dot(v,[6,1,1])/8])})
        decomp.append(d)
        for qi,q in enumerate(qps):
            at0=a0.copy();at0[qi]=t0[qi];at1=a1.copy();at1[qi]=t1[qi]
            ov=bd(a0,at0);nv=bd(a1,at1)
            qp_rows.append(dict(method=m,sequence=s,qp=q,old=ov[3],new=nv[3],shift=nv[3]-ov[3],new_y=nv[0],new_u=nv[1],new_v=nv[2]))
        for loidx,label in [(0,'high_QP22_27'),(1,'mid_QP27_32'),(2,'low_QP32_37')]:
            # Restrict integration to intersection of both curves over adjacent QP quality range,
            # retaining four-point PCHIP interpolants.
            vals=[]
            for c in (1,2,3):
                lo=max(a1[loidx+1,c],t1[loidx+1,c]);hi=min(a1[loidx,c],t1[loidx,c])
                ar=a1[np.argsort(a1[:,c])];tr=t1[np.argsort(t1[:,c])]
                z0=PchipInterpolator(ar[:,c],np.log(ar[:,0])).integrate(lo,hi)/(hi-lo)
                z1=PchipInterpolator(tr[:,c],np.log(tr[:,0])).integrate(lo,hi)/(hi-lo)
                vals.append(100*np.expm1(z1-z0))
            bands.append(dict(method=m,sequence=s,band=label,bd_611=np.dot(vals,[6,1,1])/8))
    for m in complete:
        for b in complete:
            if b==m: continue
            for version,frame in [('old',old),('new',new)]:
                vals=bd(curve(frame,b,s,'test_'),curve(frame,m,s,'test_'))
                pair_rows.append(dict(test=m,reference=b,version=version,sequence=s,bd_611=vals[3],bd_y=vals[0],bd_u=vals[1],bd_v=vals[2]))

paired=pd.DataFrame(rows);anch=pd.DataFrame(anchors);pairs=pd.DataFrame(pair_rows);q=pd.DataFrame(qp_rows);ds=pd.DataFrame(decomp);bands=pd.DataFrame(bands)
for name,df in [('old_new_paired_sequences',paired),('anchor_version_changes',anch),('direct_method_pairs',pairs),('old_new_qp_diagnostics',q),('common_support_log_decomposition',ds),('new_quality_bands',bands)]:
    df.to_csv(OUT/(name+'.csv'),index=False)

summary=[]
for m,g in paired.groupby('method',sort=False):
    oo=g.old.to_numpy();nn=g.new.to_numpy()
    req_b=(-1.2-7*nn.mean())/5
    summary.append(dict(method=m,old_ce=oo.mean(),new_ce=nn.mean(),shift=(nn-oo).mean(),same_sign=int((oo*nn>0).sum()),old_wins=int((oo<0).sum()),new_wins=int((nn<0).sum()),both_win=int(((oo<0)&(nn<0)).sum()),pearson=float(pearsonr(oo,nn).statistic),spearman=float(spearmanr(oo,nn).statistic),loo_max_ce=max((nn.sum()-x)/6 for x in nn),loo_min_ce=min((nn.sum()-x)/6 for x in nn),required_b_dual=min(-.04,req_b),bce_if_b_minus004=(7*nn.mean()-.2)/12))
sdf=pd.DataFrame(summary);sdf.to_csv(OUT/'complete_method_summary.csv',index=False)
oldgrp=pd.read_csv(base/'group_summary.csv')
oldgrp=oldgrp[oldgrp.configuration.eq('LB')&oldgrp.experiment.isin(methods)]
oldgrp.to_csv(OUT/'historical_panel_groups.csv',index=False)
coverage=[]
for m in methods:
    g=new[new.experiment.eq(m)];good=g[g.status.eq('pass')]
    d={'method':m,'measured_points':len(good),'missing_points':28-len(good)}
    for v in qps: d['qp'+str(v)+'_sequences']=int((good.qp==v).sum())
    for s in seqs:d[s]=';'.join(str(int(x)) for x in good[good.sequence.eq(s)].qp)
    coverage.append(d)
pd.DataFrame(coverage).to_csv(OUT/'coverage.csv',index=False)

meta={'head':'1bdfd4701185ffdf4681702b61c5d42333448e53','verified_complete_values':len(complete)*7*4,'max_abs_recompute_gap_pp':maxgap,'complete_methods':complete,'observed_points':int(new.status.eq('pass').sum()),'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [base/'rd_points.csv',base/'sequence_bdrate.csv',base/'group_summary.csv',base/'bugfix20_lb_ce/rd_points.csv',base/'bugfix20_lb_ce/bdrate.csv']}}
(OUT/'paired_validation.json').write_text(json.dumps(meta,indent=2))
print('Complete methods:');print(sdf.round(6).to_string(index=False))
print('\nOld/new per sequence:');print(paired.pivot(index='sequence',columns='method',values=['old','new','shift']).round(4).to_string())
print('\nAnchor change, new vs old:');print(anch.round(6).to_string(index=False))
print('\nDirect pairs CE:');print(pairs.groupby(['version','test','reference']).bd_611.mean().round(6).to_string())
print('\nSequence shift means/std over complete methods:');print(paired.groupby('sequence').agg(old=('old','mean'),new=('new','mean'),shift=('shift','mean'),shift_std=('shift','std'),sign=('same_sign','sum')).round(6).to_string())
print('\nQuality bands:');print(bands.groupby(['method','band']).bd_611.mean().round(6).to_string())
print('\nValidation:');print(json.dumps(meta,indent=2))
