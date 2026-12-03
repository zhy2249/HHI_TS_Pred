from source_checks import verify_sources
verify_sources()
"""Explicit QP22 completion scenarios, never treated as measured curves."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

ROOT=Path(__file__).resolve().parents[4]
DATA=ROOT/'docs/experiments/results/bugfix_20261203'
OUT=Path(__file__).resolve().parent
first=pd.read_csv(DATA/'bugfix20/rd_points.csv')
second=pd.read_csv(DATA/'next10/rd_points.csv')
new=pd.concat([first,second],ignore_index=True)
SEQS=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
QPS=[22,27,32,37]
new=new[(new.configuration=='LB')&new.sequence.isin(SEQS)].copy()
old=pd.read_csv(ROOT/'docs/experiments/results/rd_points.csv')
old=old[(old.configuration=='LB')&old.sequence.isin(SEQS)].copy()
METRICS=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
assert not new.duplicated(['experiment','sequence','qp']).any()

def array(df,m,prefix):
    g=df[df.experiment==m]
    if len(g)!=28: return None
    return np.array([[[g[(g.sequence==s)&(g.qp==q)].iloc[0][prefix+x] for x in METRICS] for q in QPS] for s in SEQS],float)

methods=new.experiment.drop_duplicates().tolist()
curves={m:array(new,m,'test_') for m in methods}
anchors={m:array(new,m,'anchor_') for m in methods}
oldcurves={m:array(old,m,'test_') for m in methods}
oldanchors={m:array(old,m,'anchor_') for m in methods}
complete=[m for m in methods if np.isfinite(curves[m]).all()]
assert all(np.all(anchors[m]==anchors[methods[0]]) for m in methods)

def effects(a,b):
    x=a-b;x[...,0]=np.log(a[...,0]/b[...,0]);return x
def transfer(e,b):
    x=e+b;x[...,0]=b[...,0]*np.exp(e[...,0]);return x
def bd(a,b):
    vals=[]
    for k in [1,2,3]:
        ai=np.argsort(a[:,k]);bi=np.argsort(b[:,k]);ax=a[ai,k];bx=b[bi,k]
        assert (np.diff(ax)>0).all() and (np.diff(bx)>0).all()
        lo=max(ax[0],bx[0]);hi=min(ax[-1],bx[-1]);assert hi>lo
        fa=PchipInterpolator(ax,np.log(a[ai,0]));fb=PchipInterpolator(bx,np.log(b[bi,0]))
        vals.append(np.expm1((fa.integrate(lo,hi)-fb.integrate(lo,hi))/(hi-lo))*100)
    return np.array(vals)
def summary(c,a):
    components=np.array([bd(x,y) for x,y in zip(c,a)])
    values=components@np.array([6,1,1])/8
    return {'c_pct':float(values[:4].mean()),'e_pct':float(values[4:].mean()),'ce_pct':float(values.mean()),'y_pct':float(components[:,0].mean()),'u_pct':float(components[:,1].mean()),'v_pct':float(components[:,2].mean()),**dict(zip(SEQS,values))}

def fill(target,mask,scenario):
    c=curves[target].copy();a=anchors[target]
    if scenario=='neutral_missing_effect': donor=a
    elif scenario=='own_old_relative_effect':
        if oldcurves[target] is None: return None
        donor=transfer(effects(oldcurves[target],oldanchors[target]),a)
    else:
        name=scenario.replace('borrow_','')
        if name==target:return None
        donor=curves[name]
    c[mask]=donor[mask]
    return c

scenarios={'R8-9':['borrow_R6-3','borrow_R7-1','own_old_relative_effect','neutral_missing_effect'],
           'R14-5':['borrow_R14-3','borrow_R14-12','own_old_relative_effect','neutral_missing_effect']}
results=[];backtests=[]
for target,choices in scenarios.items():
    missing=~np.isfinite(curves[target][...,0])
    for name in choices:
        c=fill(target,missing,name);stats=summary(c,anchors[target])
        results.append({'experiment':target,'scenario':name,'observed_points':28-int(missing.sum()),'missing_points':int(missing.sum()),'missing_keys':';'.join(f'{SEQS[s]}:Q{QPS[q]}' for s,q in np.argwhere(missing)),**stats})
        for m in complete:
            c=fill(m,missing,name)
            if c is None:continue
            estimate=summary(c,anchors[m])['ce_pct'];truth=summary(curves[m],anchors[m])['ce_pct']
            backtests.append({'mask_of':target,'scenario':name,'test_method':m,'estimate_ce_pct':estimate,'actual_ce_pct':truth,'error_pp':estimate-truth})
results=pd.DataFrame(results);backtests=pd.DataFrame(backtests)
results.to_csv(OUT/'missing_q22_scenarios.csv',index=False)
backtests.to_csv(OUT/'missing_q22_backtests.csv',index=False)
error_rows=[]
for (mask,name),g in backtests.groupby(['mask_of','scenario'],sort=False):
    e=g.error_pp
    error_rows.append({'mask_of':mask,'scenario':name,'n_methods':len(g),'mean_error_pp':e.mean(),'mae_pp':e.abs().mean(),'median_abs_error_pp':e.abs().median(),'max_abs_error_pp':e.abs().max(),'error_min_pp':e.min(),'error_max_pp':e.max()})
errors=pd.DataFrame(error_rows);errors.to_csv(OUT/'missing_q22_backtest_summary.csv',index=False)
meta={'scope':'Forecast scenarios only; reported measurements remain unchanged; same-mask completed-method tests are descriptive, not independent statistical replications or confidence intervals',
      'complete_methods':complete,'complete_methods_n':len(complete),
      'self_donor_leakage':'a method is excluded when its own new point would be borrowed',
      'criterion':'compare full CE with R14-3 -0.1078118%, not summed single-QP substitutions'}
(OUT/'missing_q22_metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
print(results.round(6).to_string(index=False))
print(errors.round(6).to_string(index=False))
