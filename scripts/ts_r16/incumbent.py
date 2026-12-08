"""Re-audit the new RE1 intake and register the best complete CE mean for comparison."""
import argparse
import csv
from io import StringIO
import json
from pathlib import Path
from statistics import mean
import sys

from results import BD, QPS, ROOT, sequence_result, write_csv

sys.path.insert(0, str(ROOT/'docs/experiments/results/ts_re1_20261204'))
from re1_results import CE, panel
from verify_intake import audit


def direct_point(anchor, test):
    metrics = ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
    shared = ('sequence','configuration','qp','planned_frames',*('anchor_'+k for k in metrics))
    if any(anchor[k] != test[k] for k in shared) or any(r['status'] != 'pass' for r in (anchor,test)):
        raise ValueError('RE1 methods have different measurement conditions or official reference')
    return dict(qp=int(test['qp']), status='measured', anchor_record_status='pass', test_record_status='pass',
                **{side+'_'+k:float(r['test_'+k]) for side,r in (('anchor',anchor),('test',test)) for k in metrics})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    receipt = audit(args.reports)
    points = list(csv.DictReader(StringIO(receipt['rd_points.csv'])))
    identity = json.loads(receipt['sources.json'])
    rates, overview = panel(points)
    complete = sorted((r for r in overview if r['scope'] == 'CE'
                       and r['measured_points'] == r['planned_points'] == 28), key=lambda r:r['bd_611_pct'])
    if len(complete) != 20:
        raise ValueError('expected the second complete CE intake')
    best, previous = complete[0], 'RE1-05'
    if best['run_id'] == previous:
        raise ValueError('expected the new complete-batch leader')
    selected = [r for r in points if r['run_id'] == best['run_id']]
    if any(r['status'] != 'pass' or r['anchor_status'] != 'pass' for r in selected):
        raise ValueError('incomplete retained method')
    grid = {(r['run_id'],r['sequence'],int(r['qp'])):r for r in points}
    curves = []
    for sequence in CE:
        base = [grid[previous,sequence,q] for q in QPS]
        test = [grid[best['run_id'],sequence,q] for q in QPS]
        direct = sequence_result([direct_point(a,t) for a,t in zip(base,test)])
        if direct['status'] != 'complete':
            raise ValueError(f'failed direct comparison {sequence}')
        rated, = (r for r in rates if r['run_id'] == best['run_id']
                  and r['scope'] == sequence and r['qp_or_curve'] == '四点')
        costs = {k+'_ratio_pct':100*sum(float(t['test_'+k+'_seconds']) for t in test) /
                 sum(float(t['anchor_'+k+'_seconds']) for t in test) for k in ('enc','dec')}
        curves.append(dict(sequence=sequence, **{k:rated[k] for k in BD}, **costs,
                           **{'vs_R8_11_'+k:direct[k] for k in BD}))
    status = dict(scope='independent RE1 intake, local source copies verified; reported server encodes',
                  protocol=identity['protocol'], source=identity['source'], tree=identity['source_tree_sha256'],
                  repaired_anchor_sha256=identity['ce_anchor_csv_sha256'],
                  source_files_sha256=identity['local_source_sha256'],
                  measured_ce_points=sum(r['measured_points'] for r in complete),
                  leader=best['experiment'], leader_identity=identity['methods'][best['run_id']],
                  former_leader=next(r['experiment'] for r in complete if r['run_id'] == previous),
                  direct_vs_former_leader={k:mean(r['vs_R8_11_'+k] for r in curves) for k in BD})
    args.out.mkdir(parents=True, exist_ok=False)
    write_csv(args.out/'ce_overview.csv', complete)
    write_csv(args.out/'leader_sequences.csv', curves)
    write_csv(args.out/'leader_rd_points.csv', selected)
    write_csv(args.out/'leader_qp_bdrate.csv', [r for r in rates if r['run_id'] == best['run_id']
                                               and r['qp_or_curve'] in QPS])
    (args.out/'identity.json').write_text(json.dumps(status, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    main()
