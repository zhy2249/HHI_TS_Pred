"""Audit native lattice trials, including all three inverse planes of each sampled TU."""
import subprocess
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ts_r17'))
import j_results
from verify import ENV, LEAN, verify_theorems
from build import METHODS, digest
from line_build import ARMS


def replay(traces):
    return subprocess.run(['lake', 'env', 'lean', '--run', 'CheckLattice.lean'], env=ENV,
                          cwd=LEAN, input='\n'.join(traces)+'\n', text=True, capture_output=True)


def verify_lattice(methods, totals, traces):
    if methods not in (METHODS,ARMS) or not traces:
        raise ValueError('missing lattice study')
    rows = [totals[m, 'all'] for m in methods]
    if len({r['regular_price_calls'] for r in rows}) != 1:
        raise ValueError('different initial nonzero support between trials')
    if (methods==METHODS and any(r['estimated_gt1'] for r in rows[:2])) or not rows[2]['estimated_gt1']:
        raise ValueError('wrong child-price control')
    if methods==ARMS and any(len({r[key] for r in rows})!=1 for key in ('swapped_prices','estimated_gt1')):
        raise ValueError('line refinements did not share a common first sweep')
    names = ['exact_exchange', 'legal', 'minimum', 'offset', 'inverse_range',
             'price_bound', 'distortion_bound', 'accumulator_bound',
             'child_difference', 'adjustment_exact', 'stencil_choice', 'three_colors',
             'row_start', 'localize', 'separate', 'color_minimum', 'nonincrease', 'sweep_bound']
    proofs = verify_theorems('TSPred.Lattice', 'TSPred.R18', names)
    records = [list(map(int, x.split())) for x in traces]
    expected = [len(records), sum(r[1]*r[2] for r in records),
                sum(r[9] for r in records), sum(r[10] for r in records)]
    good = replay(traces)
    if good.returncode or good.stdout.split() != ['PASS', *map(str, expected)]:
        raise ValueError(good.stdout+good.stderr)
    # Mutate a final signed level, leaving all inputs and all prices intact.
    corrupt = records[0].copy()
    corrupt[35] += 1
    bad = replay([' '.join(map(str, corrupt))])
    if not bad.returncode or 'lattice winner mismatch' not in bad.stderr:
        raise ValueError('corrupt level accepted')
    return dict(lattice_audit=dict(
        module=digest(LEAN / 'TSPred/Lattice.lean'), checker=digest(LEAN / 'CheckLattice.lean'),
        statements=proofs, sampled_tus=expected[0], sampled_sites=expected[1],
        inverse_values=3*expected[1], edits=expected[2], child_decisions=expected[3],
        observed_cutoffs=sorted({cut for r in records for cut in r[29::8]}),
        corrupt_level='rejected'))


if __name__ == '__main__':
    j_results.main(lattice=verify_lattice)
