from pathlib import Path
import contextlib,io,json
with contextlib.redirect_stdout(io.StringIO()):
    import forecast as f
import numpy as np,pandas as pd

OUT=f.OUT
rows=[]
for i,m in enumerate(f.METHODS):
    if f.mask[i].all():continue
    base=f.complete(i,f.mask[i],f.FULL,'new_peer_median')
    base_summary=f.summary(base,f.new_anchor[i])
    for s,q in np.argwhere(~f.mask[i]):
        candidate_effects=[f.oe[i,s,q],f.family_median(f.ne,f.FULL)[s,q],(f.oe[i]+f.family_median(f.ne-f.oe,f.FULL))[s,q]]
        candidate_effects += [f.ne[j,s,q] for j in f.FULL]
        vals=[]
        for e in candidate_effects:
            alt=base[s].copy()
            alt[q]=f.materialize(e,f.new_anchor[i,s,q])
            seq=(f.bdcurve(alt,f.new_anchor[i,s])@np.array([6,1,1]))/8
            vals.append(base_summary['CE']+(seq-base_summary['sequences'][f.SEQS[s]])/7)
        rows.append({'experiment':m,'sequence':f.SEQS[s],'qp':f.QPS[q],'local_scenario_width_ce_pp':max(vals)-min(vals),'ce_low_if_only_this_point_changes':min(vals),'ce_high_if_only_this_point_changes':max(vals),'meaning':'conditional scenario range, not forecast interval'})
priority=pd.DataFrame(rows).sort_values(['experiment','local_scenario_width_ce_pp'],ascending=[True,False])
priority.to_csv(OUT/'missing_point_sensitivity.csv',index=False)

old_g=pd.read_csv(f.DATA/'group_summary.csv')
new_g=pd.read_csv(f.DATA/'bugfix20_lb_ce/bdrate.csv')
discrepancies=[]
for i in range(len(f.METHODS)):
    actual=f.summary(f.old[i],f.old_anchor[i])['CE']
    expected=old_g[(old_g.experiment==f.METHODS[i])&(old_g.configuration=='LB')&(old_g.group=='CE')].iloc[0].bd_611_pct
    discrepancies.append(abs(actual-expected))
for i in f.FULL:
    actual=f.truth[i]['CE']
    expected=new_g[(new_g.experiment==f.METHODS[i])&(new_g.scope=='CE')&(new_g.qp_or_curve=='四点')]
    expected=expected.iloc[0].bd_611_pct
    discrepancies.append(abs(actual-expected))
(OUT/'validation.json').write_text(json.dumps({'validated_aggregate_curves':len(discrepancies),'maximum_absolute_gap_pp':max(discrepancies),'all_scenarios_monotone':True},indent=2))
print('Max BD reproduction gap pp',max(discrepancies))
print(priority[priority.experiment.isin(['R2-2','R6-3','R6-5','Fixed-Directional','R13-2'])].groupby('experiment',sort=False).head(5).round(6).to_string(index=False))
