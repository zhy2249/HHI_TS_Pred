"""Verify TS-RE2 scope, modes, input identity and no resubmission of existing plans."""
from pathlib import Path
import hashlib,json,math
import pandas as pd
H=Path(__file__).resolve().parent
R=H.parents[3]
frozen=json.loads((H/'sources.json').read_text())
for item in frozen['files']:
 b=(R/item['path']).read_bytes()
 assert hashlib.sha256(b).hexdigest()==item['sha256'],item['path']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==item['git_blob_sha1'],item['path']
cat=pd.read_csv(H/'catalog.csv');ce=cat[cat.scope=='CE'];b=cat[cat.scope=='B']
assert len(cat)==13 and len(ce)==10 and len(b)==3
assert cat.row_id.is_unique and cat.schedule_order.is_unique
assert sorted(cat.schedule_order)==list(range(1,14))
assert list(ce.row_id)==[f'RE2-{x:02d}' for x in range(1,11)]
assert list(b.row_id)==['RE2-B1','RE2-B2','RE2-B3']
assert list(ce.experiment)==['R9-2','R9-1','R8-8','R8-4','R8-7','R9-7','R8-18','R8-3','R8-6','R15-4']
assert list(b.experiment)==['R8-11','R8-16','R6-4']
assert ce.planned_points.eq(28).all() and b.planned_points.eq(20).all()
assert cat.planned_points.sum()==340 and cat.status.eq('planned_not_submitted').all()
assert cat.repaired_points_at_snapshot.eq(0).all()
assert cat.source_head.eq(frozen['head']).all()
registry=(R/'source/Lib/CommonLib/TsFixedPrediction.h').read_text()
defines=(R/'source/Lib/CommonLib/TypeDef.h').read_text()
oldcomp=pd.read_csv(R/'docs/experiments/results/ts_re1_design/complexity_catalog.csv').set_index('method')
local=pd.read_csv(H/'complexity_selected.csv').set_index('method')
for x in cat.itertuples():
 c=oldcomp.loc[x.experiment]
 assert x.runtime==c.runtime_selector and x.macro==c.macro and int(x.macro_value)==int(c.macro_value)
 assert f'"{x.runtime}"' in registry and x.macro in defines
 assert x.master_macro=='JVET_BJUT_TS_FIXED_PREDICTOR=1'
 if x.scope=='CE':
  q=local.loc[x.experiment]
  assert q.runtime_selector==x.runtime and q.macro==x.macro and int(q.macro_value)==x.macro_value
prior=pd.read_csv(H/'ce_method_summary.csv').set_index('experiment')
assert len(prior)==50 and prior.measured_points.sum()==1112
assert (prior.complete_curves==7).sum()==39 and (prior.bd_611_pct<0).sum()==34
assert set(ce.experiment).isdisjoint(prior.index)
remaining28=pd.read_csv(R/'docs/experiments/results/ts_re1_design/remaining_28_candidates.csv')
assert set(ce.experiment)<=set(remaining28.experiment)
remaining18=pd.read_csv(H/'remaining_18_candidates.csv')
assert len(remaining18)==18 and set(remaining18.experiment)==set(remaining28.experiment)-set(ce.experiment)
oldB={'R13-2','Fixed-NoPred','R14-3','R8-12'}
assert set(b.experiment).isdisjoint(oldB)
for x in b.itertuples():
 v=prior.loc[x.experiment]
 assert v.complete_curves==7 and v.measured_points==28
 assert math.isclose(x.current_ce_pct,v.bd_611_pct,abs_tol=1e-12)
 required=min(-.04,(-1.2-7*v.bd_611_pct)/5)
 assert math.isclose(x.required_full_b_pct,required,abs_tol=1e-12)
 assert (7*v.bd_611_pct+5*required)/12<=-.10+1e-12
pending=pd.read_csv(H/'existing_pending.csv')
assert pending.outstanding_points.sum()==336
assert pending[pending.scope=='CE'].outstanding_points.sum()==288
assert pending[pending.scope=='B'].outstanding_points.sum()==46
assert pending[pending.scope=='B_reference'].outstanding_points.sum()==2
assert pending.already_submitted.all()
for filename in ['selected_ce.csv','selected_b.csv']:
 scope='CE' if filename=='selected_ce.csv' else 'B'
 pd.testing.assert_frame_equal(pd.read_csv(H/filename),cat[cat.scope==scope].reset_index(drop=True),check_dtype=False)
for filename in ['ce_method_summary.csv','ce_sequence_bdrate.csv','direct_pair_summary.csv','direct_pair_sequences.csv','b_method_summary.csv','b_sequence_bdrate.csv','b_anchor_provenance.csv','old_new_complete_ce.csv']:
 cols=pd.read_csv(H/filename,nrows=0).columns
 assert not any('seconds' in c or 'ratio_pct' in c or 'timing' in c for c in cols),filename
out=dict(status='pass',data_head=frozen['head'],frozen_inputs_verified=len(frozen['files']),full_ce_methods=39,new_ce=10,new_b=3,new_rd_points=340,
 existing_ce_plan=50,existing_outstanding=336,no_duplicate_existing_scope_methods=True,remaining_screened=18,macros_runtime_verified=13,
 algorithm_changes=0,new_rd_measurements=0,encoding_jobs_launched=0,imputation_added=0,log_timing_used=False)
(H/'plan_validation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
