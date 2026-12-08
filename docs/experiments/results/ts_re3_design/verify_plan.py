"""Verify frozen TS-RE3 evidence, method identities, scope and nonduplicated work.

This only reads existing evidence and writes plan_validation.json. It never
builds/runs a codec, submits a job, changes RD records or imputes a Test point.
"""
from pathlib import Path
import hashlib,json,math
import pandas as pd

H=Path(__file__).resolve().parent
R=H.parents[3]
DATA=R/'docs/experiments/results'
frozen=json.loads((H/'sources.json').read_text())
HEAD='83fd167c52f2ff2bce6eabee311e4d104cc95b97'
assert frozen['head']==HEAD
for item in frozen['files']:
    b=(R/item['path']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==item['sha256'],item['path']
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==item['git_blob_sha1'],item['path']

cat=pd.read_csv(H/'catalog.csv');ce=cat[cat.scope=='CE'];bs=cat[cat.scope=='B']
ce_names=['R8-2','R8-5','R8-13','R8-14','R9-4','R9-5','R9-6','R4-1','R4-2','R12-11']
b_names=['R8-3','R8-17','R6-7']
assert len(cat)==13 and len(ce)==10 and len(bs)==3
assert list(ce.experiment)==ce_names and list(bs.experiment)==b_names
assert cat.row_id.is_unique and cat.schedule_order.is_unique
assert list(cat.schedule_order)==list(range(1,14))
assert list(ce.row_id)==[f'RE3-{n:02d}' for n in range(1,11)]
assert list(bs.row_id)==['RE3-B1','RE3-B2','RE3-B3']
assert ce.planned_points.eq(28).all() and bs.planned_points.eq(20).all()
assert cat.planned_points.sum()==340 and cat.repaired_points_at_snapshot.eq(0).all()
assert cat.status.eq('planned_not_submitted').all()
assert cat.round_id.eq('TS-RE3-10CE-3B-v1').all()
assert cat.batch_directory.eq('test_ts_re3_LB_CE_B').all()
assert cat.source_head.eq(HEAD).all()

reg=pd.read_csv(DATA/'ts_re1_design/complexity_catalog.csv').set_index('method')
names=(R/'source/Lib/CommonLib/TsFixedPrediction.h').read_text()
defines=(R/'source/Lib/CommonLib/TypeDef.h').read_text()
budget=pd.read_csv(H/'proposed_next10_complexity.csv').set_index('experiment')
for x in cat.itertuples():
    g=reg.loc[x.experiment]
    assert x.runtime==g.runtime_selector and x.macro==g.macro and x.macro_value==int(g.macro_value)
    assert f'"{x.runtime}"' in names and x.macro in defines
    assert x.master_macro=='JVET_BJUT_TS_FIXED_PREDICTOR=1'
    assert 'R12_EXACT_OPT=1' in x.implementation_options and 'R36_EXACT_OPT=1' in x.implementation_options
    assert 'TS_COND_TRACE' in x.observation_environment and x.observation_environment.startswith('unset_')
    assert x.runtime_environment=='unset_TS_FIXED_PREDICTOR_then_verify_compiled_default;TS_R10_CACHE=0'
    assert 'R15_engine' not in x.implementation_options
    if x.scope=='CE':
        q=budget.loc[x.experiment]
        assert q.runtime==x.runtime and q.algorithm_macro==x.macro and q.macro_value==x.macro_value
assert budget.loc['R9-6','cf_calls_upper']==119
assert budget.loc['R12-11','ci_calls_upper']==budget.loc['R12-11','cf_calls_upper']==75

rank=pd.read_csv(H/'ce_summary.csv').set_index('experiment')
assert len(rank)==60 and rank.measured_points.sum()==1680 and rank.valid_sequences.eq(7).all()
assert (rank.bd_611_pct<-1e-12).sum()==53
assert (rank.bd_611_pct.abs()<=1e-12).sum()==1
assert (rank.bd_611_pct>1e-12).sum()==6
assert (rank.bd_611_pct<=-.1).sum()==11
assert set(ce_names).isdisjoint(rank.index) and set(b_names)<=set(rank.index)
old18=pd.read_csv(DATA/'ts_re2_design/remaining_18_candidates.csv')
assert len(set(ce_names)&set(old18.experiment))==9
assert set(ce_names)-set(old18.experiment)=={'R12-11'}
old52=pd.read_csv(DATA/'ts_re1_design/deferred_52_methods.csv')
assert 'R12-11' in set(old52.experiment)
state=pd.read_csv(H/'inventory_status.csv')
assert state.experiment.is_unique and len(state)==132
expected={'measured_complete_ce':60,'selected_re3_ce':10,'eligible_remaining':9,
          'complexity_deferred':51,'covered_equivalent_control':2}
assert state.current_state.value_counts().to_dict()==expected
assert set(state[state.current_state=='measured_complete_ce'].experiment)==set(rank.index)
assert set(state[state.current_state=='selected_re3_ce'].experiment)==set(ce_names)
left=pd.read_csv(H/'remaining_9_candidates.csv')
assert len(left)==9 and set(left.experiment)==set(old18.experiment)-set(ce_names)
assert (ce.historical_native_ce_pct>0).sum()==6

raw=pd.read_csv(DATA/'re1_re2_20261208/rd_points.csv')
bseq=['MarketPlace','RitualDance','Cactus','BasketballDrive','BQTerrace']
oldb=raw[raw.sequence.isin(bseq)]
assert len(oldb)==140 and oldb.status.eq('pass').sum()==122
assert set(b_names).isdisjoint(oldb.experiment)
cur=pd.read_csv(DATA/'re1_re2_20261208/current_b.csv')
assert len(cur)==20 and cur.run_status.eq('pass').all()
for x in bs.itertuples():
    actual=rank.loc[x.experiment,'bd_611_pct']
    required=min(-.04,(-1.2-7*actual)/5)
    assert math.isclose(x.current_ce_pct,actual,abs_tol=1e-12)
    assert math.isclose(x.required_full_b_pct,required,abs_tol=1e-12)
    assert required<=-.04 and (7*actual+5*required)/12<=-.10+1e-12
pending=pd.read_csv(H/'existing_b_pending.csv')
keys=['run_id','experiment','sequence','qp']
assert len(pending)==18 and not pending.duplicated(keys).any()
assert set(map(tuple,pending[keys].to_numpy()))==set(map(tuple,oldb[oldb.status!='pass'][keys].to_numpy()))
assert pending.qp.value_counts().to_dict()=={22:15,27:3}
assert pending.groupby('experiment').size().to_dict()=={'R14-3':3,'R6-4':5,'R8-11':3,'R8-12':2,'R8-16':5}

mx=pd.read_csv(H/'sequence_matrix.csv').fillna('')
assert mx.sequence.is_unique and len(mx)==12 and mx.qps.eq('22;27;32;37').all()
assert mx.groupby('scope').size().to_dict()=={'B':5,'CE':7}
assert mx.base_configuration.eq('encoder_lowdelay_nx2High.cfg').all()
assert mx[mx.scope=='B'].class_configuration.eq('per-class/classB_lowdelay.cfg').all()
assert mx[mx.scope=='CE'].class_configuration.eq('').all()
assert mx.test_channel.eq('LBeu2').all() and mx.already_half_frames.all()
for x in mx.itertuples():
    actual=raw[raw.sequence==x.sequence].planned_frames.unique()
    assert len(actual)==1 and int(actual[0])==x.actual_frames
assert 10*len(mx[mx.scope=='CE'])*4+3*len(mx[mx.scope=='B'])*4==340
for filename in ['ce_summary.csv','ce_sequences.csv','ce_direct_summary.csv','ce_direct_sequences.csv',
                 'b_bce_summary.csv','b_sequences.csv','b_three_point_summary.csv','historical_current_ce.csv']:
    cols=pd.read_csv(H/filename,nrows=0).columns
    assert not any('seconds' in c or 'ratio_pct' in c or 'timing' in c for c in cols),filename
numeric=json.loads((H/'validation.json').read_text())
assert numeric['formal_dual_target_pass_methods']==[]
assert numeric['even_authorized_estimate_dual_target_pass_methods']==[]
assert numeric['previous_unchanged_rows']=={'B':34,'CE':1112,'Current_B':18}
for k in ['max_ce_reproduction_error_pp','max_ce_direct_error_pp','max_B_error_pp','max_BCE_error_pp']:
    assert numeric[k]<1e-10,k
out=dict(status='pass',data_head=HEAD,frozen_inputs_verified=len(frozen['files']),
    full_ce_methods=60,real_ce_points=1680,current_b_real_points=20,b_method_real_points=122,
    new_ce=10,new_b=3,new_rd_points=340,existing_b_pending=18,total_if_no_new_returns=358,
    inventory_counts=expected,old_positive_ce_retests=6,expert_promotions=1,
    macros_runtime_verified=13,no_duplicate_existing_scope_methods=True,
    algorithm_changes=0,new_rd_measurements=0,encoding_jobs_launched=0,imputation_added=0,
    log_timing_used=False,source_workbooks_redownloaded=False)
(H/'plan_validation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
