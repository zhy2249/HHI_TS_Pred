"""Compare raw five donors, family collapsing, and drop-R3-2 donor weighting."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    import forecast as f
import numpy as np,pandas as pd

original=f.family_median
rows=[]
for policy in ['family_collapsed','raw_five','drop_R3_2']:
    if policy=='family_collapsed':
        f.family_median=original
        donors=f.FULL
    else:
        f.family_median=lambda values,donors:np.median(values[donors],axis=0)
        donors=f.FULL if policy=='raw_five' else [j for j in f.FULL if f.METHODS[j]!='R3-2']
    for i,m in enumerate(f.METHODS):
        if i in f.FULL:continue
        predictions={model:f.summary(f.complete(i,f.mask[i],donors,model),f.new_anchor[i])['CE'] for model in f.MODELS}
        rows.append({'experiment':m,'donor_policy':policy,**predictions,'center':float(np.median(list(predictions.values())))})
f.family_median=original
data=pd.DataFrame(rows)
data.to_csv(f.OUT/'donor_sensitivity.csv',index=False)
forecasts=pd.read_csv(f.OUT/'forecasts.csv')
for ix,row in forecasts.iterrows():
    candidates=data[data.experiment==row.experiment][f.MODELS].to_numpy()
    forecasts.loc[ix,'scenario_low_including_donor_sensitivity_pct']=float(candidates.min()-row.backtest_maxabs_pp)
    forecasts.loc[ix,'scenario_high_including_donor_sensitivity_pct']=float(candidates.max()+row.backtest_maxabs_pp)
    centers=data[data.experiment==row.experiment]['center']
    forecasts.loc[ix,'donor_center_min_pct']=float(centers.min())
    forecasts.loc[ix,'donor_center_max_pct']=float(centers.max())
forecasts.to_csv(f.OUT/'forecasts.csv',index=False)
print(data.round(6).to_string(index=False))
print('FINAL FORECAST ENVELOPE')
print(forecasts[['experiment','center_ce_pct','scenario_low_including_donor_sensitivity_pct','scenario_high_including_donor_sensitivity_pct','donor_center_min_pct','donor_center_max_pct']].round(6).to_string(index=False))
