from source_checks import verify_sources
verify_sources()
"""Read-only timing audit: same sequence, QP, and reported node in Next10."""
from pathlib import Path
import json
import itertools
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[4]
DATA=ROOT/'docs/experiments/results/bugfix_20261203'
OUT=Path(__file__).resolve().parent
data=pd.read_csv(DATA/'next10/rd_points.csv')
data=data[(data.configuration=='LB')&(data.class_name.isin(['C','E']))&(data.status=='pass')].copy()
assert not data.duplicated(['experiment','sequence','qp']).any()
methods=data.experiment.drop_duplicates().tolist()
RD=['test_rate_kbps','test_psnr_y_db','test_psnr_u_db','test_psnr_v_db']

def pair(a,b):
    t=data[data.experiment==a]; r=data[data.experiment==b]
    shared=t.merge(r,on=['sequence','qp'],suffixes=('_test','_ref'),validate='one_to_one')
    matched=shared[shared.node_group_test.notna()&(shared.node_group_test==shared.node_group_ref)].copy()
    results={'test':a,'reference':b,'shared_points':len(shared),'same_node_points':len(matched),
             'matched_sequences':';'.join(sorted(matched.sequence.unique())),
             'matched_keys':';'.join(f'{x.sequence}:Q{x.qp}:{x.node_group_test}' for x in matched.itertuples()),
             'same_rd_tuples':int(sum(np.all(matched[[x+'_test' for x in RD]].to_numpy()==matched[[x+'_ref' for x in RD]].to_numpy(),axis=1)))}
    details=[]
    for metric in ['enc','dec']:
        tc=f'test_{metric}_seconds_test'; rc=f'test_{metric}_seconds_ref'
        ratios=100*matched[tc]/matched[rc]
        results.update({metric+'_sum_ratio_pct':float(100*matched[tc].sum()/matched[rc].sum()) if len(matched) else None,
                        metric+'_point_median_pct':float(ratios.median()) if len(matched) else None,
                        metric+'_point_min_pct':float(ratios.min()) if len(matched) else None,
                        metric+'_point_max_pct':float(ratios.max()) if len(matched) else None,
                        metric+'_point_p25_pct':float(ratios.quantile(.25)) if len(matched) else None,
                        metric+'_point_p75_pct':float(ratios.quantile(.75)) if len(matched) else None,
                        metric+'_test_seconds':float(matched[tc].sum()),metric+'_ref_seconds':float(matched[rc].sum())})
    for r in matched.itertuples():
        details.append({'test':a,'reference':b,'sequence':r.sequence,'qp':r.qp,'node_group':r.node_group_test,
                        'enc_test_seconds':r.test_enc_seconds_test,'enc_ref_seconds':r.test_enc_seconds_ref,
                        'enc_ratio_pct':100*r.test_enc_seconds_test/r.test_enc_seconds_ref,
                        'dec_test_seconds':r.test_dec_seconds_test,'dec_ref_seconds':r.test_dec_seconds_ref,
                        'dec_ratio_pct':100*r.test_dec_seconds_test/r.test_dec_seconds_ref})
    return results,details

allpairs=[];details=[]
for a,b in itertools.permutations(methods,2):
    r,d=pair(a,b);allpairs.append(r);details.extend(d)
allpairs=pd.DataFrame(allpairs)
allpairs.to_csv(OUT/'same_node_all_pairs.csv',index=False)
pd.DataFrame(details).to_csv(OUT/'same_node_pair_points.csv',index=False)

pairs=[(m,'R14-8') for m in ['R14-3','R14-13','R14-12','R15-7','R15-18','R15-13','R8-9']]
pairs += [('R14-13','R14-3'),('R14-12','R14-3'),('R14-13','R14-12'),('R15-18','R15-7'),('R15-13','R15-7'),('R8-9','R14-3')]
selected=pd.DataFrame([pair(a,b)[0] for a,b in pairs])
selected.to_csv(OUT/'same_node_selected_pairs.csv',index=False)

unmatched=[]
for m,g in data.groupby('experiment',sort=False):
    row={'experiment':m,'valid_points':len(g),'planned_points':28,'node_counts':';'.join(f'{n}:{len(x)}' for n,x in g.groupby('node_group'))}
    for metric in ['enc','dec']:
        ratios=100*g[f'test_{metric}_seconds']/g[f'anchor_{metric}_seconds']
        row.update({metric+'_ratio_vs_historical_anchor_pct':float(100*g[f'test_{metric}_seconds'].sum()/g[f'anchor_{metric}_seconds'].sum()),
                    metric+'_point_median_pct':float(ratios.median()),metric+'_point_min_pct':float(ratios.min()),metric+'_point_max_pct':float(ratios.max())})
    unmatched.append(row)
pd.DataFrame(unmatched).to_csv(OUT/'historical_anchor_descriptive_only.csv',index=False)

validation={'source_head':'e893fb9a1f2e8d8900c991cf014ce5bb9aa202f1','next10_pass_points':len(data),
            'same_node_rule':'same sequence + QP + identical nonempty node_group; no anchor node is available',
            'pairing_scope':'only within Next10; never infer a node for Bugfix20 or historical Current',
            'timing_scope':'observational sums/medians; no controlled load or repeated independent encodes; decoder seconds kept separate'}
registered=pd.read_csv(DATA/'paired_methods.csv')
gaps=[]
for row in registered[registered.same_node_points.notna()].itertuples():
    local=allpairs[(allpairs.test==row.test)&(allpairs.reference==row.reference)].iloc[0]
    assert local.same_node_points==row.same_node_points
    gaps.append(abs(local.enc_sum_ratio_pct-row.same_node_enc_ratio_pct))
validation['registered_pair_checks']=len(gaps)
validation['maximum_registered_pair_ratio_gap_pct']=max(gaps)
(OUT/'timing_validation.json').write_text(json.dumps(validation,indent=2,ensure_ascii=False))
cols=['test','reference','same_node_points','enc_sum_ratio_pct','enc_point_median_pct','enc_point_min_pct','enc_point_max_pct','dec_sum_ratio_pct','dec_point_median_pct','dec_point_min_pct','dec_point_max_pct']
print(selected[cols].round(3).to_string(index=False))
print('\nMatched counts:',selected[['test','reference','matched_keys']].to_string(index=False))
