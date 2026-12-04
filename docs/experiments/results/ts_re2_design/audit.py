#!/usr/bin/env python3
"""Independent PCHIP audit. Reads archived RD, never encodes or writes source data.

No elapsed-time fields are read for inference or copied into the derived CSVs.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import spearmanr, kendalltau

HEAD='c7ac9afb53053f97cea80a884ef19609c63b78b7'
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--repo-root',type=Path)
ap.add_argument('--out',type=Path,required=True,help='Scratch output directory, e.g. runs/ts_re2_audit')
args=ap.parse_args()
if args.repo_root:
    ROOT=args.repo_root.resolve()
else:
    choices=[p for q in [HERE,*HERE.parents] for p in [q,q/'HHI_TS_Pred']]
    ROOT=next(p for p in choices if (p/'docs/experiments/results/ts_re1_20261204/rd_points.csv').is_file())
OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
DATA=ROOT/'docs/experiments/results'
CE=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
B=['MarketPlace','RitualDance','Cactus','BasketballDrive','BQTerrace']
QP=[22,27,32,37]
M=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
BD=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
read_files=[]
FROZEN=json.loads((HERE/'sources.json').read_text())
EXPECT={x['path']:x for x in FROZEN['files']}
for spec in FROZEN['files']:
    raw=(ROOT/spec['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==spec['sha256'],('Frozen input changed',spec['path'])

def read(path):
    p=DATA/path;read_files.append(p)
    df=pd.read_csv(p)
    return df
def save(df,name):
    assert not any('seconds' in c or 'ratio_pct' in c or 'timing' in c for c in df.columns)
    df.to_csv(OUT/name,index=False)

parts=[]
for order,path in enumerate(['bugfix_20261203/bugfix20/rd_points.csv','bugfix_20261203/next10/rd_points.csv',
                            'bugfix_b_20261204/intake_points.csv','ts_re1_20261204/rd_points.csv']):
    d=read(path);d=d[d.sequence.isin(CE)].copy();d['source']=path;d['source_order']=order
    parts.append(d)
allpoints=pd.concat(parts,ignore_index=True)
# Later intake replaces only the same method/sequence/QP; old complete rows may not change.
duplicate_checks=[]
for key,g in allpoints.groupby(['experiment','sequence','qp']):
    passed=g[g.status=='pass']
    if len(passed)>1:
        same=all(passed['test_'+m].nunique()==1 and passed['anchor_'+m].nunique()==1 for m in M)
        duplicate_checks.append(dict(experiment=key[0],sequence=key[1],qp=key[2],records=len(passed),same_rd=same))
        assert same, key
points=allpoints.sort_values('source_order').drop_duplicates(['experiment','sequence','qp'],keep='last').copy()
keep=['experiment','run_id','mode','configuration','class_name','sequence','qp','status','anchor_status','source']
keep += ['test_'+m for m in M]+['anchor_'+m for m in M]
points=points[[c for c in keep if c in points]].sort_values(['experiment','sequence','qp'])
save(points,'ce_rd_points.csv')
save(pd.DataFrame(duplicate_checks),'unchanged_previous_points.csv')

anchors={}
for (s,q),g in points[points.status=='pass'].groupby(['sequence','qp']):
    vals=g[['anchor_'+m for m in M]].to_numpy(float)
    assert np.isfinite(vals).all() and (vals==vals[0]).all(),('anchor mismatch',s,q)
    anchors[s,q]=vals[0]
assert len(anchors)==28

def curve(df,method,seq,prefix='test_',qps=QP,status='status'):
    d=df[(df.experiment==method)&(df.sequence==seq)&df.qp.isin(qps)].sort_values('qp')
    if len(d)!=len(qps) or list(d.qp)!=qps or not d[status].eq('pass').all():return None
    v=d[[prefix+m for m in M]].to_numpy(float)
    if not np.isfinite(v).all() or not (v[:,0]>0).all():return None
    return v

def bd(test,ref):
    vals=[];bounds={}
    for i,c in enumerate('yuv',1):
        t=test[np.argsort(test[:,i])];r=ref[np.argsort(ref[:,i])]
        assert (np.diff(t[:,i])>0).all() and (np.diff(r[:,i])>0).all()
        lo=max(t[0,i],r[0,i]);hi=min(t[-1,i],r[-1,i]);assert hi>lo
        tf=PchipInterpolator(t[:,i],np.log(t[:,0]));rf=PchipInterpolator(r[:,i],np.log(r[:,0]))
        vals.append(float(100*np.expm1((tf.integrate(lo,hi)-rf.integrate(lo,hi))/(hi-lo))))
        bounds[f'{c}_overlap_low_db']=float(lo);bounds[f'{c}_overlap_high_db']=float(hi)
    return dict(zip(BD,vals+[(6*vals[0]+vals[1]+vals[2])/8])),bounds

def summary(rows,seqs):
    by={r['sequence']:r for r in rows};a=np.array([by[s]['bd_611_pct'] for s in seqs if s in by])
    n=len(a);full=n==len(seqs)
    ret=dict(expected_curves=len(seqs),complete_curves=n,summary_scope='full' if full else ('complete_curve_subset' if n else 'no_complete_curves'),
             improved_curves=int((a<-1e-12).sum()),tied_curves=int((np.abs(a)<=1e-12).sum()),worse_curves=int((a>1e-12).sum()),
             available_curve_mean_pct=float(a.mean()) if n else None,
             median_pct=float(np.median(a)) if full else None,
             loo_min_pct=float(min(np.delete(a,i).mean() for i in range(n))) if full and n>1 else None,
             loo_max_pct=float(max(np.delete(a,i).mean() for i in range(n))) if full and n>1 else None,
             omit_two_largest_savings_pct=float(np.sort(a)[2:].mean()) if full and n>2 else None,
             two_largest_savings=';'.join(sorted(by,key=lambda s:by[s]['bd_611_pct'])[:2]) if n else '')
    ret.update({k:float(np.mean([by[s][k] for s in seqs])) if full else None for k in BD})
    ret.update({s:by[s]['bd_611_pct'] if s in by else None for s in seqs})
    if seqs==CE:
        ret['c_pct']=float(np.mean([by[s]['bd_611_pct'] for s in CE[:4]])) if all(s in by for s in CE[:4]) else None
        ret['e_pct']=float(np.mean([by[s]['bd_611_pct'] for s in CE[4:]])) if all(s in by for s in CE[4:]) else None
        ret['required_b_pct']=min(-.04,(-1.2-7*a.mean())/5) if full else None
        if full:
            yy=ret['bd_y_pct']
            ret['y_contribution_pp']=.75*yy
            ret['uv_contribution_pp']=(ret['bd_u_pct']+ret['bd_v_pct'])/8
            for s in CE:
                ret['omit_'+s+'_pct']=float(np.mean([by[z]['bd_611_pct'] for z in CE if z!=s]))
    return ret

seqrows=[];methodrows=[]
for method,g in points.groupby('experiment',sort=False):
    rr=[]
    for seq in CE:
        t=curve(points,method,seq);a=curve(points,method,seq,'anchor_')
        if t is None:continue
        result,bounds=bd(t,a);rr.append(dict(experiment=method,sequence=seq,**result,**bounds))
    seqrows+=rr
    methodrows.append(dict(experiment=method,measured_points=int(g.status.eq('pass').sum()),planned_points=len(g),
                           **summary(rr,CE)))
seqdf=pd.DataFrame(seqrows);methods=pd.DataFrame(methodrows)
methods['full_ce_rank']=methods.bd_611_pct.rank(method='min',ascending=True,na_option='keep')
methods=methods.sort_values(['full_ce_rank','experiment'],na_position='last')
save(seqdf,'ce_sequence_bdrate.csv');save(methods,'ce_method_summary.csv')
save(methods[methods.complete_curves==7].head(10),'top10_complete_ce.csv')

PAIRS=[('R14-4','R14-3'),('R14-2','R14-1'),('R14-3','R14-1'),('R14-4','R14-2'),
       ('R8-11','R8-12'),('R8-11','R14-3'),('R8-16','R8-15'),('R8-15','R7-1'),
       ('R8-12','R8-10'),('R8-10','R7-1'),('R8-10','R6-4'),('R6-4','R6-3'),
       ('R4-4','R3-1'),('R9-13','R9-3'),('R8-11','R8-16'),('R8-16','R6-4'),
       ('R8-11','R13-2'),('R8-11','Fixed-NoPred'),('R8-16','R14-3'),('R8-16','R13-2'),
       ('R8-16','Fixed-NoPred'),('R6-4','R2-2'),('R6-4','Fixed-NoPred'),('R6-4','R14-3'),
       ('R6-4','R13-2'),('R8-11','R6-4'),('R14-5','R14-3'),('R8-9','R7-1'),
       ('R8-9','R6-3'),('R13-2','R13-1'),('R15-17','R15-3'),('R15-7','R15-3')]
pairrows=[];pairsumm=[]
for test,ref in PAIRS:
    rr=[]
    for seq in CE:
        t=curve(points,test,seq);r=curve(points,ref,seq)
        if t is None or r is None:continue
        result,bounds=bd(t,r);rr.append(dict(test=test,reference=ref,sequence=seq,**result,**bounds))
    pairrows+=rr;pairsumm.append(dict(test=test,reference=ref,**summary(rr,CE)))
ps=pd.DataFrame(pairsumm).drop(columns=['required_b_pct'],errors='ignore')
save(pd.DataFrame(pairrows),'direct_pair_sequences.csv');save(ps,'direct_pair_summary.csv')

# Verify published full CE and direct results using independent scipy PCHIP integration.
ov=read('ts_re1_20261204/overview.csv')
cmp=methods.merge(ov,on='experiment',suffixes=('_audit','_repo'))
cmp=cmp[(cmp.scope=='CE')&(cmp.complete_curves_audit==7)]
max_ce=max(float((cmp[k+'_audit']-cmp[k+'_repo']).abs().max()) for k in BD)
rp=read('ts_re1_20261204/paired.csv')
pc=ps.merge(rp,left_on=['test','reference'],right_on=['test','control'],suffixes=('_audit','_repo'))
pcfull=pc[(pc.complete_curves_audit==7)&(pc.complete_curves_repo==7)]
max_pair=max(float((pcfull[k+'_audit']-pcfull[k+'_repo']).abs().max()) for k in BD[:3])
inv=read('ts_re1_design/experiment_inventory.csv')
historical=inv[inv.historical_status=='native_complete_ce'][['experiment','historical_native_ce_bd_611_pct']]
hist=methods[methods.complete_curves==7].merge(historical,on='experiment')
hist['historical_better']=hist.historical_native_ce_bd_611_pct<0
hist['repaired_better']=hist.bd_611_pct<0
hist['sign_changed']=hist.historical_better!=hist.repaired_better
save(hist,'old_new_complete_ce.csv')
hc=dict(paired_native_complete_methods=len(hist),spearman=float(spearmanr(hist.historical_native_ce_bd_611_pct,hist.bd_611_pct).statistic),
        kendall_tau=float(kendalltau(hist.historical_native_ce_bd_611_pct,hist.bd_611_pct).statistic),
        historical_gain_now_loss=hist[hist.historical_better&~hist.repaired_better].experiment.tolist(),
        historical_loss_now_gain=hist[~hist.historical_better&hist.repaired_better].experiment.tolist(),
        same_sign=int((~hist.sign_changed).sum()))

# Cross-check every complete method against published values, without using timing columns.
old_panel=read('bugfix_20261203/overview.csv')
old_panel=old_panel[(old_panel.scope=='CE')&(old_panel.curves==7)]
completed=read('bugfix_b_20261204/ce_completed_bdrate.csv')
completed=completed[(completed.scope=='CE')&(completed.qp_or_curve=='四点')]
new_panel=ov[(ov.scope=='CE')&(ov.complete_curves==7)]
published=pd.concat([old_panel[['experiment']+BD],completed[['experiment']+BD],new_panel[['experiment']+BD]],ignore_index=True)
assert len(published)==39 and published.experiment.is_unique
all_compare=methods[methods.complete_curves==7].merge(published,on='experiment',suffixes=('_audit','_published'))
max_all_ce=max(float((all_compare[k+'_audit']-all_compare[k+'_published']).abs().max()) for k in BD)
assert len(all_compare)==39 and max_all_ce<1e-10

# B provenance: registered values and verified callbacks are separate facts.
registered=read('bugfix_b_20261204/current_b.csv')
received=read('ts_re1_20261204/current_b_received.csv')
prov=registered.merge(received,on=['sequence','qp'],suffixes=('_registered','_latest'))
prov['verified_in_latest_intake']=prov.run_status_latest.eq('pass')
prov['registration_only_latest']=~prov.verified_in_latest_intake
for m in M:
    active=prov.verified_in_latest_intake
    assert (prov.loc[active,m+'_registered']==prov.loc[active,m+'_latest']).all()
prov['newly_verified_since_previous_b_intake']=prov.verified_in_latest_intake & ~prov.run_status_registered.eq('pass')
save(prov,'b_anchor_provenance.csv')
brd=read('bugfix_b_20261204/intake_points.csv');brd=brd[brd.sequence.isin(B)].copy()
b_est=read('bugfix_b_20261204/b_estimate_inputs.csv')
provenance_grid=prov.set_index(['sequence','qp'])
for _,r in brd[brd.status=='pass'].iterrows():
    a=provenance_grid.loc[(r.sequence,r.qp)]
    assert a.verified_in_latest_intake
    assert all(r['anchor_'+m]==a[m+'_latest'] for m in M)
for _,r in b_est.iterrows():
    a=provenance_grid.loc[(r.sequence,r.qp)]
    assert all(r['anchor_'+m]==a[m+'_registered'] for m in M)
brd_cols=['experiment','sequence','qp','status','anchor_status','server_log_sha256']+['test_'+m for m in M]+['anchor_'+m for m in M]
save(brd[brd_cols],'b_measured_rd_points.csv')
bseq=[];bsum=[];b3pair=[]
for method,g in brd.groupby('experiment',sort=False):
    by_basis={}
    for basis,qps in [('four_point_measured',QP),('three_point_measured',[27,32,37]),('four_point_anchor_imputed_estimate',QP)]:
        rr=[]
        for seq in B:
            if basis=='four_point_anchor_imputed_estimate':
                z=b_est[(b_est.experiment==method)&(b_est.sequence==seq)].sort_values('qp')
                assert len(z)==4 and list(z.qp)==QP
                t=z[['test_'+m for m in M]].to_numpy(float);a=z[['anchor_'+m for m in M]].to_numpy(float)
                imputed=int(z.four_point_test_source.eq('anchor_imputed').sum())
                raw=g[(g.sequence==seq)].set_index('qp')
                for _,pt in z.iterrows():
                    if pt.four_point_test_source=='measured':
                        assert raw.loc[pt.qp,'status']=='pass'
                        assert all(raw.loc[pt.qp,'test_'+m]==pt['test_'+m] for m in M)
                    else:
                        assert raw.loc[pt.qp,'status']!='pass'
                        assert all(pt['test_'+m]==pt['anchor_'+m] for m in M)
            else:
                t=curve(brd,method,seq,qps=qps);a=curve(brd,method,seq,'anchor_',qps=qps);imputed=0
                if t is None:continue
                assert prov[(prov.sequence==seq)&prov.qp.isin(qps)].verified_in_latest_intake.all()
            result,bounds=bd(t,a)
            rr.append(dict(experiment=method,sequence=seq,basis=basis,measured_test_points=len(qps)-imputed,
                           imputed_test_points=imputed,registration_only_anchor_points_used=int(prov[(prov.sequence==seq)&prov.qp.isin(qps)].registration_only_latest.sum()),
                           **result,**bounds))
        bseq+=rr;by_basis[basis]=rr
        sm=summary(rr,B)
        sm['formal_four_point_B_complete']=(basis=='four_point_measured' and len(rr)==5)
        ce=methods.set_index('experiment').loc[method,'bd_611_pct']
        required_b=methods.set_index('experiment').loc[method,'required_b_pct']
        complete4=by_basis.get('four_point_measured',[])
        sm['ce_complete_bd_611_pct']=ce
        sm['required_full_b_pct']=required_b
        sm['bce_full_value_pct']=(7*ce+5*sm['bd_611_pct'])/12 if len(rr)==5 and basis!='three_point_measured' else None
        sm['bce_value_is_estimate']=bool(basis=='four_point_anchor_imputed_estimate')
        sm['formal_target_verified']=bool(sm['formal_four_point_B_complete'] and sm['bd_611_pct']<=-.04 and sm['bce_full_value_pct']<=-.10)
        sm['required_missing_full_curve_average_pct']=(5*required_b-sum(r['bd_611_pct'] for r in complete4))/(5-len(complete4)) if len(complete4)<5 else None
        bsum.append(dict(experiment=method,basis=basis,measured_points=int(g.status.eq('pass').sum()),planned_points=20,**sm))
save(pd.DataFrame(bseq),'b_sequence_bdrate.csv');save(pd.DataFrame(bsum),'b_method_summary.csv')
for seq in B:
    t=curve(brd,'R13-2',seq,qps=[27,32,37]);r=curve(brd,'Fixed-NoPred',seq,qps=[27,32,37])
    result,bounds=bd(t,r);b3pair.append(dict(test='R13-2',reference='Fixed-NoPred',sequence=seq,basis='three_point_measured',**result,**bounds))
save(pd.DataFrame(b3pair),'b_direct_three_point_sequences.csv')

# Cross-check archived B estimates and genuine three-point diagnostics, not their epistemic status.
bst=pd.DataFrame(bseq)
repo_b=read('bugfix_b_20261204/b_bce_bdrate.csv')
bb=bst[bst.basis=='four_point_anchor_imputed_estimate'].merge(repo_b[repo_b.curve_or_qp=='four_point_estimate'],
        left_on=['experiment','sequence'],right_on=['experiment','scope'],suffixes=('_audit','_repo'))
max_b=max(float((bb[k+'_audit']-bb[k+'_repo']).abs().max()) for k in BD)
repo_b3=read('bugfix_b_20261204/b_qp27_37.csv')
b3=bst[bst.basis=='three_point_measured'].merge(repo_b3,left_on=['experiment','sequence'],right_on=['experiment','scope'],suffixes=('_audit','_repo'))
max_b3=max(float((b3[k+'_audit']-b3[k+'_repo']).abs().max()) for k in BD)

validation=dict(head=HEAD,ce_planned_methods=len(methods),ce_measured_points=int(points.status.eq('pass').sum()),
                ce_complete_methods=int(methods.complete_curves.eq(7).sum()),ce_partial_methods=int(methods.complete_curves.between(1,6).sum()),
                ce_no_complete_methods=int(methods.complete_curves.eq(0).sum()),ce_complete_sequence_curves=len(seqdf),
                unchanged_previously_measured_duplicates=len(duplicate_checks),re1_full_methods_compared=len(cmp),max_re1_bd_difference_pp=max_ce,
                direct_full_pairs_compared=len(pcfull),max_direct_pair_component_difference_pp=max_pair,
                all_complete_ce_compared=len(all_compare),max_all_complete_ce_difference_pp=max_all_ce,old_new=hc,b_current_registered_points=len(registered),b_current_verified_latest=int(prov.verified_in_latest_intake.sum()),
                b_current_registration_only=prov[prov.registration_only_latest][['sequence','qp']].to_dict('records'),
                b_current_newly_verified=prov[prov.newly_verified_since_previous_b_intake][['sequence','qp']].to_dict('records'),
                b_targets_measured=brd.groupby('experiment').status.apply(lambda x:int(x.eq('pass').sum())).to_dict(),
                max_b_estimate_reintegration_difference_pp=max_b,max_b_three_point_reintegration_difference_pp=max_b3,
                direct_b_three_point_r13_minus_nopred_pct=float(np.mean([r['bd_611_pct'] for r in b3pair])),
                note='No log time fields are exported or used to infer algorithm complexity. No estimator means are formal B/BCE acceptance results.')
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n')
(OUT/'source_manifest.json').write_text(json.dumps(dict(head=HEAD,files=[dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(read_files))]),ensure_ascii=False,indent=2)+'\n')
print(json.dumps(validation,ensure_ascii=False,indent=2))
print(methods[methods.complete_curves==7].head(15)[['experiment','bd_611_pct','bd_y_pct','bd_u_pct','bd_v_pct','improved_curves','loo_max_pct','omit_two_largest_savings_pct','required_b_pct']].to_string(index=False))
print(pd.DataFrame(bsum)[['experiment','basis','complete_curves','bd_611_pct','available_curve_mean_pct','bce_full_value_pct','required_full_b_pct','required_missing_full_curve_average_pct']].to_string(index=False))
