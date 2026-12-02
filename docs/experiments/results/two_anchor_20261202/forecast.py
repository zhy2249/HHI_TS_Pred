"""Exploratory repaired-anchor forecasts. Synthetic completion never enters measured ledgers."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from source_checks import verify_sources

verify_sources()

ROOT=Path(__file__).resolve().parents[4]
DATA=ROOT/'docs/experiments/results'
OUT=Path(__file__).resolve().parent
OLD=pd.read_csv(DATA/'rd_points.csv')
NEW=pd.read_csv(DATA/'bugfix20_lb_ce/rd_points.csv')
METHODS=NEW.experiment.drop_duplicates().tolist()
SEQS=NEW.sequence.drop_duplicates().tolist()
QPS=[22,27,32,37]
MET=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
OLD=OLD[(OLD.configuration=='LB')&(OLD.sequence.isin(SEQS))&(OLD.experiment.isin(METHODS))]
assert len(OLD)==len(METHODS)*28
assert set(OLD.status)=={'measured'}

def arrays(df,prefix):
    return np.array([[[[df[(df.experiment==m)&(df.sequence==s)&(df.qp==q)].iloc[0][prefix+x] for x in MET] for q in QPS] for s in SEQS] for m in METHODS],float)

old=arrays(OLD,'test_'); old_anchor=arrays(OLD,'anchor_')
new=arrays(NEW,'test_'); new_anchor=arrays(NEW,'anchor_')
mask=np.isfinite(new[...,0])
assert np.all(np.isfinite(old)) and np.all(np.isfinite(old_anchor))
assert np.all(new_anchor==new_anchor[0])

def effects(a,b):
    x=a-b
    x[...,0]=np.log(a[...,0]/b[...,0])
    return x

def materialize(e,a):
    x=e+a
    x[...,0]=a[...,0]*np.exp(e[...,0])
    return x

oe=effects(old,old_anchor); ne=effects(new,new_anchor)
FULL=[i for i in range(len(METHODS)) if mask[i].all()]
MODELS=['old_effect','new_peer_median','old_plus_median_shift']

def bdcurve(a,b):
    result=[]
    for c in [1,2,3]:
        ai=np.argsort(a[:,c]); bi=np.argsort(b[:,c])
        ax=a[ai,c]; bx=b[bi,c]
        if np.min(np.diff(ax))<=0 or np.min(np.diff(bx))<=0: raise ValueError('nonmonotone')
        lo=max(ax[0],bx[0]); hi=min(ax[-1],bx[-1]); assert hi>lo
        pa=PchipInterpolator(ax,np.log(a[ai,0])); pb=PchipInterpolator(bx,np.log(b[bi,0]))
        result.append(np.expm1((pa.integrate(lo,hi)-pb.integrate(lo,hi))/(hi-lo))*100)
    return np.array(result)

def summary(curves,anchors):
    comp=np.array([bdcurve(a,b) for a,b in zip(curves,anchors)])
    vals=(comp@np.array([6,1,1]))/8
    return {'C':float(vals[:4].mean()),'E':float(vals[4:].mean()),'CE':float(vals.mean()),'sequences':dict(zip(SEQS,vals))}

def donors_for(i):
    # R3-1/R3-2 are a close family with identical new E curves; hold both out together.
    excluded={i}
    if METHODS[i] in ['R3-1','R3-2']:
        excluded|={METHODS.index('R3-1'),METHODS.index('R3-2')}
    return [j for j in FULL if j not in excluded]

def family_median(values, donors):
    groups={}
    for j in donors:
        family='R3' if METHODS[j] in ['R3-1','R3-2'] else METHODS[j]
        groups.setdefault(family,[]).append(values[j])
    return np.median(np.array([np.median(rows,axis=0) for rows in groups.values()]),axis=0)

def complete(i,observed,donors,model):
    if model=='old_effect': e=oe[i].copy()
    elif model=='new_peer_median': e=family_median(ne,donors)
    elif model=='old_plus_median_shift': e=oe[i]+family_median(ne-oe,donors)
    elif model=='neutral': e=np.zeros_like(oe[i])
    else: raise ValueError(model)
    e=np.where(observed[...,None],ne[i],e)
    return materialize(e,new_anchor[i])

truth={i:summary(new[i],new_anchor[i]) for i in FULL}
validation=[]; predictions=[]; sequence_rows=[]
for i,m in enumerate(METHODS):
    if i in FULL: continue
    obs=mask[i]
    estimates={model:summary(complete(i,obs,FULL,model),new_anchor[i]) for model in MODELS}
    neutral=summary(complete(i,obs,FULL,'neutral'),new_anchor[i])
    errors=[]
    for j in FULL:
        preds={model:summary(complete(j,obs,donors_for(j),model),new_anchor[j])['CE'] for model in MODELS}
        ensemble=float(np.median(list(preds.values())))
        err=ensemble-truth[j]['CE']; errors.append(err)
        validation.append({'mask_of':m,'test_method':METHODS[j],'observed_points':int(obs.sum()),'actual_ce_pct':truth[j]['CE'],**{k+'_ce_pct':v for k,v in preds.items()},'ensemble_ce_pct':ensemble,'ensemble_error_pp':err})
    vals=[v['CE'] for v in estimates.values()]
    center=float(np.median(vals)); maxerr=float(np.max(np.abs(errors))); rmse=float(np.sqrt(np.mean(np.square(errors))))
    # Scenario envelope plus worst held-family-out CE error under the same missingness pattern.
    lo=float(min(vals)-maxerr);hi=float(max(vals)+maxerr)
    old_result=summary(old[i],old_anchor[i])
    predictions.append({'experiment':m,'observed_points':int(obs.sum()),'missing_points':int((~obs).sum()),'old_ce_pct':old_result['CE'],**{k+'_ce_pct':v['CE'] for k,v in estimates.items()},'center_ce_pct':center,'scenario_low_pct':lo,'scenario_high_pct':hi,'backtest_rmse_pp':rmse,'backtest_maxabs_pp':maxerr,'zero_missing_effect_scenario_pct':neutral['CE'],'forecast_missing_contribution_pp':center-neutral['CE'],'all_methods_same_missing_count':len(FULL)})
    for s,seq in enumerate(SEQS):
        values=[v['sequences'][seq] for v in estimates.values()]
        sequence_rows.append({'experiment':m,'sequence':seq,'observed_qps':';'.join(str(q) for qi,q in enumerate(QPS) if obs[s,qi]),'missing_qps':';'.join(str(q) for qi,q in enumerate(QPS) if not obs[s,qi]),'old_bd_pct':old_result['sequences'][seq],**{k+'_bd_pct':v['sequences'][seq] for k,v in estimates.items()},'center_pct':float(np.median(values)),'neutral_pct':neutral['sequences'][seq]})

# Pair sharing is a separate, explicitly stronger assumption for R6-3.
i=METHODS.index('R6-3'); k=METHODS.index('R2-2')
shared=mask[i]&mask[k]
assert np.all(new[i][shared]==new[k][shared])
pair_points=int(shared.sum()); extra=mask[k]&~mask[i]
original=ne[i].copy(); originalmask=mask[i].copy()
ne[i][extra]=ne[k][extra]; mask[i]|=extra
pair={model:summary(complete(i,mask[i],FULL,model),new_anchor[i]) for model in MODELS}
ne[i]=original;mask[i]=originalmask

# Cross-version consistency of full methods, descriptive only.
old_full=[summary(old[i],old_anchor[i])['CE'] for i in FULL]
new_full=[truth[i]['CE'] for i in FULL]

OUT.mkdir(exist_ok=True)
pd.DataFrame(predictions).to_csv(OUT/'forecasts.csv',index=False)
pd.DataFrame(validation).to_csv(OUT/'backtests.csv',index=False)
pd.DataFrame(sequence_rows).to_csv(OUT/'sequence_forecasts.csv',index=False)
meta={'methods':METHODS,'sequences':SEQS,'complete_methods':[METHODS[i] for i in FULL],'measured_truth':{METHODS[i]:truth[i] for i in FULL},'pair_r6_3_r2_2':{'shared_measured_equal_points':pair_points,'borrowed_for_scenario_only_points':int(extra.sum()),'borrowed_positions':[(SEQS[s],QPS[q]) for s,q in np.argwhere(extra)],'predictions':pair},'scope':'Scenario forecasts, not measurements or calibrated confidence intervals. Old rate ratio and PSNR deltas are transferred to repaired anchors; observed tuples remain exact. Five completed methods give limited non-independent leave-family-out error evidence. R3-1/2 held out together and collapsed to one family in every donor median.'}
(OUT/'metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
print(pd.DataFrame(predictions).round(6).to_string(index=False))
print('R6-3 pair sharing scenario',pair_points,int(extra.sum()),{k:v['CE'] for k,v in pair.items()})
