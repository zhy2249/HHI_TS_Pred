"""Recheck frozen coverage, selection and job counts without encoding or filling RD."""
from pathlib import Path
import hashlib
import json
import math
import pandas as pd
from scipy.stats import spearmanr, pearsonr

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
META = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))
BLOBS = {x['path']: x['git_blob_sha1'] for x in META['files']}


def checked(path):
    data = (ROOT / path).read_bytes()
    digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    if digest != BLOBS[path]:
        raise ValueError(f'Frozen input changed: {path}; obtain the file at {META["head"]}')
    return ROOT / path


old = pd.read_csv(checked('docs/experiments/results/group_summary.csv'))
old = old[(old.configuration == 'LB') & (old.group == 'CE')].set_index('experiment')
new = pd.read_csv(checked('docs/experiments/results/bugfix_20261203/overview.csv'))
new = new[new.scope == 'CE'].set_index('experiment')
registry = checked('source/Lib/CommonLib/TsFixedPrediction.h').read_text(encoding='utf-8')
defines = checked('source/Lib/CommonLib/TypeDef.h').read_text(encoding='utf-8')
inv = pd.read_csv(HERE / 'experiment_inventory.csv').set_index('experiment')
cat = pd.read_csv(HERE / 'catalog.csv')
ce = cat[cat.scope == 'CE']
b = cat[cat.scope == 'B']
evidence = pd.read_csv(HERE / 'historical_decision_evidence.csv')
comp = pd.read_csv(HERE / 'complexity_catalog.csv')
comp = comp[~comp.is_anchor].set_index('method')
assert len(inv) == 132 and inv.index.is_unique
assert inv.index.equals(inv.index.drop_duplicates())
assert set(inv.index) == set(comp.index)
assert len(old) == 117 and len(new) == 30 and old.index.is_unique and new.index.is_unique
assert set(old.index) | set(new.index) <= set(inv.index)

for name, row in inv.iterrows():
    if name in old.index:
        raw = old.loc[name]
        for key in ('measured_points', 'imputed_points', 'missing_points', 'valid_sequences'):
            assert row['historical_' + key] == raw[key], (name, key)
        full = (raw.measured_points == 28 and raw.imputed_points == 0 and raw.missing_points == 0
                and raw.valid_sequences == 7 and raw.scope_status == 'full')
        assert (row.historical_status == 'native_complete_ce') == full
        if full:
            assert math.isclose(row.historical_native_ce_bd_611_pct, raw.bd_611_pct, abs_tol=1e-12)
        else:
            assert pd.isna(row.historical_native_ce_bd_611_pct)
    else:
        assert row.historical_status == 'no_formal_rd'
    if name in new.index:
        raw = new.loc[name]
        assert row.repaired_measured_points == raw.points
        assert row.repaired_complete_curves == raw.curves
        assert (row.repaired_status == 'native_complete_ce') == (raw.points == 28 and raw.curves == 7)
        if row.repaired_status == 'native_complete_ce':
            assert math.isclose(row.repaired_native_ce_bd_611_pct, raw.bd_611_pct, abs_tol=1e-12)
        else:
            assert pd.isna(row.repaired_native_ce_bd_611_pct)
    else:
        assert row.repaired_status == 'no_formal_rd'

assert len(ce) == 20 and len(b) == 2 and ce.experiment.nunique() == 20
assert set(ce.experiment).isdisjoint(new.index)
assert set(b.experiment) == {'R14-3', 'R8-12'}
assert ce.planned_points.eq(28).all() and b.planned_points.eq(20).all()
assert cat.planned_points.sum() == 600
assert cat.status.eq('planned_not_submitted').all()
for row in cat.itertuples():
    src = comp.loc[row.experiment]
    assert row.runtime == src.runtime_selector and f'"{row.runtime}"' in registry
    assert row.macro == src.macro and int(row.macro_value) == int(src.macro_value)
    assert row.macro in defines
    if row.scope == 'CE':
        assert bool(src.eligible_fresh_unique) and not bool(src.defer_for_complexity)
    else:
        raw_ce = inv.loc[row.experiment, 'repaired_native_ce_bd_611_pct']
        required = min(-.04, (-1.20 - 7 * raw_ce) / 5)
        assert math.isclose(row.required_full_b_pct, required, abs_tol=1e-12)
        assert math.isclose(row.current_ce_pct, raw_ce, abs_tol=1e-12)

tiers = ['explicit_stop', 'explicit_no_full_expansion', 'explicit_deprioritization']
stop_counts = [int(evidence[evidence.tier.isin(tiers[:i])].experiment.nunique()) for i in (1, 2, 3)]
assert stop_counts == [11, 17, 20]
selected = inv.loc[ce.experiment]
selected_stop_counts = [int(evidence[evidence.experiment.isin(ce.experiment) & evidence.tier.isin(tiers[:i])]
                            .experiment.nunique()) for i in (1, 2, 3)]
assert selected_stop_counts == [4, 5, 7]
paired = inv[(inv.historical_status == 'native_complete_ce') & (inv.repaired_status == 'native_complete_ce')]
assert len(paired) == 25
rho = float(spearmanr(paired.historical_native_ce_bd_611_pct, paired.repaired_native_ce_bd_611_pct).statistic)
corr = float(pearsonr(paired.historical_native_ce_bd_611_pct, paired.repaired_native_ce_bd_611_pct).statistic)
assert math.isclose(rho, -.23, abs_tol=1e-12)
flips = int(((paired.historical_native_ce_bd_611_pct < 0) != (paired.repaired_native_ce_bd_611_pct < 0)).sum())
assert flips == 5

out = {
    'source_head': META['head'], 'implemented_methods': len(inv),
    'historical_registered': len(old),
    'historical_real_complete': int((inv.historical_status == 'native_complete_ce').sum()),
    'historical_imputed_complete': int((inv.historical_status == 'complete_ce_with_historical_imputation').sum()),
    'historical_partial': int((inv.historical_status == 'partial_ce').sum()),
    'repaired_measured_methods': len(new),
    'repaired_complete': int((inv.repaired_status == 'native_complete_ce').sum()),
    'repaired_partial': int((inv.repaired_status == 'partial_ce').sum()),
    'only_historical': int((inv.coverage_state == 'historical_only').sum()),
    'never_formal_rd': int((inv.coverage_state == 'never_formal_rd').sum()),
    'repaired_untested': int((inv.repaired_status == 'no_formal_rd').sum()),
    'structurally_deferred': int(comp.defer_for_complexity.sum()),
    'equivalence_controls': int(comp.defer_for_equivalence.sum()),
    'fresh_eligible': int(comp.eligible_fresh_unique.sum()),
    'selected_ce': len(ce), 'selected_b': len(b),
    'selected_ce_points': int(ce.planned_points.sum()), 'selected_b_points': int(b.planned_points.sum()),
    'remaining_eligible': int((inv.after_re1_priority == 'eligible_reserve').sum()),
    'selected_old_complete': int((selected.historical_status == 'native_complete_ce').sum()),
    'selected_old_partial': int((selected.historical_status == 'partial_ce').sum()),
    'selected_never_rd': int((selected.coverage_state == 'never_formal_rd').sum()),
    'selected_old_absolute_loss': int((selected.historical_native_ce_bd_611_pct > 0).sum()),
    'selected_old_zero': int((selected.historical_native_ce_bd_611_pct == 0).sum()),
    'historical_stop_tiers': stop_counts, 'selected_stop_tiers': selected_stop_counts,
    'old_new_pairs': len(paired), 'spearman': rho, 'pearson': corr, 'sign_flips': flips,
    'new_encoding_jobs_launched': 0, 'new_rd_measurements': 0, 'imputation_added': 0,
}
assert [out[k] for k in ['historical_real_complete','historical_imputed_complete','historical_partial',
                         'repaired_complete','repaired_partial','only_historical','never_formal_rd',
                         'repaired_untested','structurally_deferred','equivalence_controls','fresh_eligible',
                         'remaining_eligible','selected_old_complete','selected_old_partial','selected_never_rd',
                         'selected_old_absolute_loss','selected_old_zero']] == [110,5,2,28,2,90,12,102,52,2,48,28,17,1,2,4,1]
(HERE / 'validation.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=2))
