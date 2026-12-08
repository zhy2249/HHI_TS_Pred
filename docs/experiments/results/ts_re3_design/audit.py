#!/usr/bin/env python3
"""Independent scipy PCHIP reproduction of measured CE/B and existing authorized estimates.
Never changes raw data, creates new imputations, runs a codec, or uses elapsed times.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import spearmanr

HEAD='83fd167c52f2ff2bce6eabee311e4d104cc95b97'
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo-root',type=Path);ap.add_argument('--out',type=Path,default=HERE);args=ap.parse_args()
choices=[p for q in [HERE,*HERE.parents] for p in [q,q/'HHI_TS_Pred']]
ROOT=args.repo_root.resolve() if args.repo_root else next(p for p in choices if (p/'docs/experiments/results/re1_re2_20261208/rd_points.csv').is_file())
DATA=ROOT/'docs/experiments/results';LATEST=DATA/'re1_re2_20261208';OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
CE=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
B=['MarketPlace','RitualDance','Cactus','BasketballDrive','BQTerrace'];Q=[22,27,32,37]
MET=['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'];BD=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct'];INPUTS=[]
def read(p):
    p=Path(p);INPUTS.append(p);return pd.read_csv(p)
def save(df,name):
    assert not any('seconds' in c or 'ratio_pct' in c or 'timing' in c for c in df.columns)
    df.to_csv(OUT/name,index=False)
def integration(t,a):
    ans=[];ranges={}
    for i,c in enumerate('yuv',1):
        tt=t[np.argsort(t[:,i])];aa=a[np.argsort(a[:,i])]
        assert np.isfinite(tt).all() and np.isfinite(aa).all() and (tt[:,0]>0).all() and (aa[:,0]>0).all()
        assert (np.diff(tt[:,i])>0).all() and (np.diff(aa[:,i])>0).all()
        lo=max(tt[0,i],aa[0,i]);hi=min(tt[-1,i],aa[-1,i]);assert hi>lo
        ti=PchipInterpolator(tt[:,i],np.log(tt[:,0]));ai=PchipInterpolator(aa[:,i],np.log(aa[:,0]))
        ans.append(float(100*np.expm1((ti.integrate(lo,hi)-ai.integrate(lo,hi))/(hi-lo))))
        ranges[c+'_overlap_low_db']=float(lo);ranges[c+'_overlap_high_db']=float(hi)
    return {**dict(zip(BD,ans+[(6*ans[0]+ans[1]+ans[2])/8])),**ranges}
def getcurve(df,m,s,prefix='test_',qps=Q,permit_filled=False):
    r=df[(df.experiment==m)&(df.sequence==s)&df.qp.isin(qps)].sort_values('qp')
    if len(r)!=len(qps) or list(r.qp)!=qps:return None
    if not r.status.isin(['pass','authorized_existing_fill'] if permit_filled else ['pass']).all():return None
    return r[[prefix+x for x in MET]].to_numpy(float)
def summarize(rows,seqs):
    ix={r['sequence']:r for r in rows};ns=[s for s in seqs if s in ix];n=len(ns);full=n==len(seqs)
    vals=np.array([ix[s]['bd_611_pct'] for s in ns]);ordered=sorted(ns,key=lambda s:ix[s]['bd_611_pct'])
    z=dict(valid_sequences=n,planned_sequences=len(seqs),available_sequences=';'.join(ns),
           status='complete' if full else ('available_subset' if n else 'missing'),
           improved_sequences=int((vals<-1e-12).sum()),tied_sequences=int((np.abs(vals)<=1e-12).sum()),
           worse_sequences=int((vals>1e-12).sum()),
           loo_low_pct=float(min(np.delete(vals,i).mean() for i in range(n))) if full and n>1 else None,
           loo_high_pct=float(max(np.delete(vals,i).mean() for i in range(n))) if full and n>1 else None,
           leave_two_best_out_pct=float(np.sort(vals)[2:].mean()) if full and n>2 else None,
           two_best_sequences=';'.join(ordered[:2]),median_pct=float(np.median(vals)) if full else None)
    for k in BD:
        mean=float(np.mean([ix[s][k] for s in ns])) if n else None
        z[k]=mean if full else None;z['subset_'+k]=mean if not full else None
    z.update({s:ix[s]['bd_611_pct'] if s in ix else None for s in seqs})
    if seqs==CE and full:
        z['c_pct']=float(np.mean([ix[s]['bd_611_pct'] for s in CE[:4]]));z['e_pct']=float(np.mean([ix[s]['bd_611_pct'] for s in CE[4:]]))
        z['b_required_pct']=min(-.04,(-1.2-7*z['bd_611_pct'])/5)
        z['y_weighted_contribution_pp']=.75*z['bd_y_pct'];z['uv_weighted_contribution_pp']=(z['bd_u_pct']+z['bd_v_pct'])/8
    return z

raw=read(LATEST/'rd_points.csv');current=read(LATEST/'current_b.csv');authorized=read(LATEST/'b_imputed_points.csv')
history=[]
for p in ['bugfix_20261203/bugfix20/rd_points.csv','bugfix_20261203/next10/rd_points.csv','bugfix_b_20261204/intake_points.csv']:
    h=read(DATA/p);h['source']=p;history.append(h)
hist=pd.concat(history,ignore_index=True)
hist_ce=hist[hist.sequence.isin(CE)].drop_duplicates(['experiment','sequence','qp'],keep='last')
new_ce=raw[raw.sequence.isin(CE)].copy();new_ce['source']='re1_re2_20261208/rd_points.csv'
assert not (set(hist_ce.experiment)&set(new_ce.experiment))
ce=pd.concat([hist_ce,new_ce],ignore_index=True)
assert len(ce)==1680 and ce.experiment.nunique()==60 and ce.status.eq('pass').all()
for key,g in ce.groupby(['sequence','qp']):
    assert all(g['anchor_'+m].nunique()==1 for m in MET),('CE anchor mismatch',key)
ce_rows=[];ce_summary=[]
for name,g in ce.groupby('experiment',sort=False):
    seq=[dict(experiment=name,sequence=s,**integration(getcurve(ce,name,s),getcurve(ce,name,s,'anchor_'))) for s in CE]
    ce_rows+=seq
    ce_summary.append(dict(experiment=name,measured_points=28,**summarize(seq,CE)))
cs=pd.DataFrame(ce_summary).sort_values('bd_611_pct');cs.insert(0,'rank',range(1,61));css=cs.set_index('experiment')
save(cs,'ce_summary.csv');save(pd.DataFrame(ce_rows),'ce_sequences.csv');save(cs.head(15),'ce_top15.csv')
repo_ce=read(LATEST/'ce_ranking.csv')
cc=cs.merge(repo_ce,on='experiment',suffixes=('_audit','_repo'))
ce_gap=max(float((cc[c+'_audit']-cc[c+'_repo']).abs().max()) for c in BD+['c_pct','e_pct','leave_two_best_out_pct','b_required_pct'])

repo_pairs=read(LATEST/'ce_pairs.csv')
pairs=list(repo_pairs[['test','control']].itertuples(index=False,name=None))
for p in [('R8-3','R6-7'),('R8-17','R8-3'),('R8-3','R9-1'),('R8-6','R6-7'),('R8-17','R14-3'),('R8-3','R8-11'),('R6-7','R14-3')]:
    if p not in pairs:pairs.append(p)
pairseq=[];pairsummary=[]
for t,c in pairs:
    seq=[dict(test=t,control=c,sequence=s,**integration(getcurve(ce,t,s),getcurve(ce,c,s))) for s in CE]
    r=summarize(seq,CE);r.pop('b_required_pct',None)
    pairseq+=seq;pairsummary.append(dict(test=t,control=c,**r))
ps=pd.DataFrame(pairsummary);save(ps,'ce_direct_summary.csv');save(pd.DataFrame(pairseq),'ce_direct_sequences.csv')
pc=ps.merge(repo_pairs,on=['test','control'],suffixes=('_audit','_repo'))
pair_gap=max(float((pc[c+'_audit']-pc[c+'_repo']).abs().max()) for c in BD)

# Every current B point is now actual pass with a callback identifier.
assert len(current)==20 and current.run_status.eq('pass').all() and current.log_sha256.str.fullmatch('[0-9a-f]{64}').all()
cgrid=current.set_index(['sequence','qp']);brd=raw[raw.sequence.isin(B)].copy()
assert len(brd)==140 and brd.experiment.nunique()==7 and brd.status.eq('pass').sum()==122
missing=set(brd.loc[~brd.status.eq('pass'),['experiment','sequence','qp']].itertuples(index=False,name=None))
akeys=set(authorized[['experiment','sequence','qp']].itertuples(index=False,name=None))
assert len(authorized)==len(missing)==18 and missing==akeys
for _,r in brd.iterrows():
    a=cgrid.loc[(r.sequence,r.qp)];assert r.anchor_status=='pass'
    assert all(r['anchor_'+m]==a[m] for m in MET)
    if r.status!='pass':assert all(pd.isna(r['test_'+m]) for m in MET)
replay=brd.copy();fill_checks=[]
for _,r in authorized.iterrows():
    sel=(replay.experiment==r.experiment)&(replay.sequence==r.sequence)&(replay.qp==r.qp)
    assert sel.sum()==1;orig=replay.loc[sel].iloc[0];a=cgrid.loc[(r.sequence,r.qp)]
    assert orig.status!='pass' and r.raw_status==orig.status
    assert r.current_log_sha256==a.log_sha256 and r.source=='B_Current'
    assert all(r[m]==orig['anchor_'+m]==a[m] for m in MET)
    for m in MET:replay.loc[sel,'test_'+m]=r[m]
    replay.loc[sel,'status']='authorized_existing_fill'
    fill_checks.append(dict(experiment=r.experiment,sequence=r.sequence,qp=int(r.qp),raw_test_empty=True,
                            authorized_existing_point=True,current_verified=True,values_match_current=True))
save(pd.DataFrame(fill_checks),'existing_fill_verification.csv')

bs=[];bseq=[];b3seq=[];b3sum=[]
for name,g in brd.groupby('experiment',sort=False):
    for basis,inp,filled in [('measured4',brd,False),('existing_authorized_fill4',replay,True)]:
        rr=[]
        for s in B:
            t=getcurve(inp,name,s,permit_filled=filled);a=getcurve(inp,name,s,'anchor_',permit_filled=filled)
            if t is None:continue
            rr.append(dict(experiment=name,sequence=s,basis=basis,**integration(t,a)))
        bseq+=rr;bsumm=summarize(rr,B)
        mean=bsumm['bd_611_pct'];ce_mean=css.loc[name,'bd_611_pct']
        bce=(5*mean+7*ce_mean)/12 if mean is not None else None
        counts=int(g.status.eq('pass').sum());nfill=20-counts if filled else 0
        bs.append(dict(experiment=name,basis=basis,measured_test_points=counts,missing_test_points=20-counts,
                       imputed_test_points=nfill,**bsumm,ce_pct=ce_mean,bce_pct=bce,
                       **{'bce_'+k:(5*bsumm[k]+7*css.loc[name,k])/12 if mean is not None else None for k in BD},
                       b_without_BQTerrace_pct=(5*mean-bsumm['BQTerrace'])/4 if mean is not None else None,
                       b_required_pct=css.loc[name,'b_required_pct'],
                       B_threshold_met=bool(mean is not None and mean<=-.04),BCE_threshold_met=bool(bce is not None and bce<=-.10),
                       dual_threshold_met=bool(mean is not None and mean<=-.04 and bce<=-.10),
                       is_complete_measured_B=counts==20,
                       is_complete_measured_BCE=counts==20,
                       bce_gap_to_minus010_pp=bce+.10 if bce is not None else None))
    rr=[]
    for s in B:
        t=getcurve(brd,name,s,qps=Q[1:]);a=getcurve(brd,name,s,'anchor_',qps=Q[1:])
        if t is not None:rr.append(dict(experiment=name,sequence=s,basis='measured_27_32_37',**integration(t,a)))
    b3seq+=rr;b3sum.append(dict(experiment=name,basis='measured_27_32_37',**summarize(rr,B)))
bs=pd.DataFrame(bs);bseq=pd.DataFrame(bseq);b3sum=pd.DataFrame(b3sum)
save(bs,'b_bce_summary.csv');save(bseq,'b_sequences.csv');save(b3sum,'b_three_point_summary.csv');save(pd.DataFrame(b3seq),'b_three_point_sequences.csv')
repo_b=read(LATEST/'b_bce_bdrate.csv')
test_b=bs.copy();test_b['curve_or_qp']=test_b.basis.map({'measured4':'measured4','existing_authorized_fill4':'anchor_fill4'})
bb=test_b.merge(repo_b[repo_b.scope=='B'],on=['experiment','curve_or_qp'],suffixes=('_audit','_repo'))
b_gap=max(float((bb[c+'_audit']-bb[c+'_repo']).abs().max()) for c in BD+['subset_bd_611_pct'])
bce_cmp=test_b.merge(repo_b[repo_b.scope=='BCE'],on=['experiment','curve_or_qp'],suffixes=('_audit','_repo'))
bce_gap=float((bce_cmp.bce_pct-bce_cmp.bd_611_pct_repo).abs().max())
repo_b3=read(LATEST/'b_qp27_37.csv');b3c=pd.DataFrame(b3seq).merge(repo_b3,left_on=['experiment','sequence'],right_on=['experiment','scope'],suffixes=('_audit','_repo'))
b3_gap=max(float((b3c[c+'_audit']-b3c[c+'_repo']).abs().max()) for c in BD)

# Direct R8-11 / R14-3: measured three-point diagnostic and existing matched four-point estimates.
direct_b=[]
for basis,inp,qps,fill in [('existing_matched_fill4',replay,Q,True),('measured_27_32_37',brd,Q[1:],False)]:
    rr=[]
    for s in B:
        t=getcurve(inp,'R8-11',s,qps=qps,permit_filled=fill);c=getcurve(inp,'R14-3',s,qps=qps,permit_filled=fill)
        rr.append(dict(test='R8-11',control='R14-3',basis=basis,sequence=s,**integration(t,c)))
    direct_b+=rr
    rr_ce=[dict(sequence=s,**integration(getcurve(ce,'R8-11',s),getcurve(ce,'R14-3',s))) for s in CE]
    for scope,members,data in [('B',B,rr)]+([('CE',CE,rr_ce),('BCE',B+CE,rr+rr_ce)] if fill else []):
        direct_b.append(dict(test='R8-11',control='R14-3',basis=basis,sequence=scope,**summarize(data,members)))
save(pd.DataFrame(direct_b),'r8_11_vs_r14_3_direct.csv')

# Verify published masking backtests only for their existing ten approved masks.
back=read(LATEST/'imputation_backtest.csv');backrows=[]
for _,r in back.iterrows():
    control=r.complete_control;pattern=authorized[authorized.experiment==r.masked_like]
    mm=brd[brd.experiment==control].copy()
    assert len(mm)==20 and mm.status.eq('pass').all()
    for _,pt in pattern.iterrows():
        sel=(mm.sequence==pt.sequence)&(mm.qp==pt.qp)
        for k in MET:mm.loc[sel,'test_'+k]=mm.loc[sel,'anchor_'+k]
    rrs=[dict(sequence=s,**integration(getcurve(mm,control,s),getcurve(mm,control,s,'anchor_'))) for s in B]
    value=float(np.mean([x['bd_611_pct'] for x in rrs]));true=bs[(bs.experiment==control)&(bs.basis=='measured4')].iloc[0].bd_611_pct
    assert abs(value-r.masked_b_pct)<1e-10
    backrows.append(dict(complete_control=control,mask_as=r.masked_like,hidden_points=len(pattern),actual_b_pct=true,
                         reproduced_existing_masked_b_pct=value,error_b_pp=value-true,error_bce_pp=(value-true)*5/12))
save(pd.DataFrame(backrows),'existing_backtest_verification.csv')

# Previously accepted points remain separate source records; compare exact numeric tuples.
old_re1=read(DATA/'ts_re1_20261204/rd_points.csv')
old_ce=pd.concat([hist_ce,old_re1[old_re1.sequence.isin(CE)]],ignore_index=True).drop_duplicates(['experiment','sequence','qp'],keep='last')
old_b=history[-1][history[-1].sequence.isin(B)]
old_current=read(DATA/'ts_re1_20261204/current_b_received.csv')
stability=[]
for scope,old,new in [('CE',old_ce,ce),('B',old_b,brd)]:
    ix=new.set_index(['experiment','sequence','qp'])
    for _,r in old[old.status=='pass'].iterrows():
        k=(r.experiment,r.sequence,r.qp);n=ix.loc[k]
        same=all(r[p+m]==n[p+m] for p in ['test_','anchor_'] for m in MET)
        assert same and n.status=='pass',k
        stability.append(dict(scope=scope,experiment=r.experiment,sequence=r.sequence,qp=int(r.qp),same_rd=True))
for _,r in old_current[old_current.run_status=='pass'].iterrows():
    a=cgrid.loc[(r.sequence,r.qp)];assert all(r[m]==a[m] for m in MET)
    stability.append(dict(scope='Current_B',experiment='Current',sequence=r.sequence,qp=int(r.qp),same_rd=True))
save(pd.DataFrame(stability),'previous_point_stability.csv')

# Optional historical descriptive comparison; no inference that selected methods are independent draws.
inv=read(DATA/'ts_re1_design/experiment_inventory.csv')
old=inv[inv.historical_status=='native_complete_ce'][['experiment','historical_native_ce_bd_611_pct']]
paired=cs.merge(old,on='experiment');paired['sign_changed']=np.sign(paired.bd_611_pct)!=np.sign(paired.historical_native_ce_bd_611_pct)
save(paired,'historical_current_ce.csv')
selected=cs[cs.experiment.isin(['R8-3','R8-17','R6-7'])].copy()
for b in [-.04,-.06,-.08,-.10]:selected['bce_if_B_'+str(b)]=(7*selected.bd_611_pct+5*b)/12
save(selected,'new_b_candidates_thresholds.csv')

validation=dict(head=HEAD,raw_planned_rows=len(raw),raw_measured_rows=int(raw.status.eq('pass').sum()),raw_missing_rows=int(raw.status.ne('pass').sum()),
    complete_ce_methods=len(cs),measured_ce_points=len(ce),current_b_measured_points=int(current.run_status.eq('pass').sum()),
    b_test_measured_points=int(brd.status.eq('pass').sum()),existing_authorized_missing_points=len(authorized),
    complete_measured_B_methods=bs[(bs.basis=='measured4')&bs.is_complete_measured_B].experiment.tolist(),
    formal_dual_target_pass_methods=bs[(bs.basis=='measured4')&bs.dual_threshold_met].experiment.tolist(),
    even_authorized_estimate_dual_target_pass_methods=bs[(bs.basis=='existing_authorized_fill4')&bs.dual_threshold_met].experiment.tolist(),
    max_ce_reproduction_error_pp=ce_gap,max_ce_direct_error_pp=pair_gap,max_B_error_pp=b_gap,max_BCE_error_pp=bce_gap,max_B_threepoint_error_pp=b3_gap,
    previous_unchanged_rows=pd.DataFrame(stability).groupby('scope').size().to_dict(),
    historical_native_pairs=len(paired),historical_spearman=float(spearmanr(paired.historical_native_ce_bd_611_pct,paired.bd_611_pct).statistic),
    historical_sign_changed=paired[paired.sign_changed].experiment.tolist(),
    declared_server_frame_check_consistent=bool((raw[raw.status=='pass'].server_hash_frame_checks==10*raw[raw.status=='pass'].planned_frames).all()),
    note='Time fields excluded. Only the exact 18 existing authorized substitutions and ten existing backtests are reproduced; no new imputation or encoding.')
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n')
(OUT/'source_manifest.json').write_text(json.dumps(dict(head=HEAD,files=[dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(INPUTS))]),ensure_ascii=False,indent=2)+'\n')
print(json.dumps(validation,ensure_ascii=False,indent=2))
print(cs.head(15)[['rank','experiment','bd_611_pct','bd_y_pct','bd_u_pct','bd_v_pct','improved_sequences','leave_two_best_out_pct','b_required_pct']].to_string(index=False))
print(bs[['experiment','basis','measured_test_points','imputed_test_points','valid_sequences','bd_611_pct','subset_bd_611_pct','bce_pct','bce_gap_to_minus010_pp']].to_string(index=False))
