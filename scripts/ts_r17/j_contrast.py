"""Join Current-only local objectives to the independently issued, matched R17 curves."""
import argparse
import csv
import json
from pathlib import Path

from j_results import METHODS
from window_batch import WINDOWS
from results import sha, write_csv


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def index(rows, names):
    table = {tuple(row[field] for field in names): row for row in rows}
    if len(table) != len(rows):
        raise ValueError('repeated comparison key')
    return table


def sign(value):
    x = float(value)
    return (x>0)-(x<0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', type=Path, default=WINDOWS.parent/'j_full')
    parser.add_argument('--panel', type=Path, default=WINDOWS.parent/'joint_three')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('use an empty destination')
    base = ['sequence', 'start']
    curve = index([r for r in read(args.panel/'windows.csv') if r['anchor']=='current'], base+['test'])
    active = sorted({key[2] for key in curve})
    if set(active)-set(METHODS) or len(curve) != 4*len(active):
        raise ValueError('expected four complete intervals per R17 joint method')
    tails = index([r for r in read(args.panel/'poc_1_31.csv') if r['anchor']=='current'], base+['test'])
    partial = index([r for r in read(args.panel/'qp_bdrate.csv') if r['anchor']=='current'], base+['test','qp'])
    anchors = index([r for r in read(args.panel/'rd_points.csv') if r['mode']=='current'], base+['qp'])
    receipts = index(read(args.local/'receipts.csv'), base+['qp'])
    if len(anchors)!=16 or anchors.keys()!=receipts.keys():
        raise ValueError('missing paired programmes')
    for key, row in anchors.items():
        j = receipts[key]
        if (row['stream_sha']!=j['current_stream'] or row['resume_fingerprint']!=j['receipt'] or
                row['frames']!='32' or j['frames']!='32'):
            raise ValueError('different Current trajectory')
    windows = index(read(args.local/'intervals.csv'), base+['method','slice_type'])
    work = index(read(args.local/'windows.csv'), base+['method','qp','slice_type'])
    rows = []
    points = []
    for key, actual in sorted(curve.items()):
        seq, start, method = key
        all_pics = windows[key+('all',)]
        intra = windows[key+('I',)]
        inter = windows[key+('B',)]
        if (actual['status']!='complete' or tails[key]['status']!='complete' or all_pics['points']!='4'
                or int(all_pics['trials'])!=int(intra['trials'])+int(inter['trials'])):
            raise ValueError('incomplete window')
        row = dict(sequence=seq,start=start,method=method,
                   raw_j_pct=all_pics['raw_delta_pct'],best_j_pct=all_pics['best_delta_pct'],
                   i_best_j_pct=intra['best_delta_pct'],b_best_j_pct=inter['best_delta_pct'],
                   b_only_on_total_pct=100*float(inter['best_delta_bits_sum'])/float(all_pics['best_anchor_bits_sum']),
                   local_points_better=all_pics['improved_best_points'],
                   y_pct=actual['bd_y_pct'],u_pct=actual['bd_u_pct'],v_pct=actual['bd_v_pct'],
                   bd_611_pct=actual['bd_611_pct'],poc_1_31_bd_611_pct=tails[key]['bd_611_pct'],
                   same_sign=int(sign(all_pics['best_delta_pct'])==sign(actual['bd_611_pct'])))
        rows.append(row)
        for q in ('22','27','32','37'):
            candidate = partial[key+(q,)]
            local = work[key+(q,'all')]
            if candidate['target_status']!='measured' or candidate['target_record_status']!='pass':
                raise ValueError('missing QP replacement')
            points.append(dict(sequence=seq,start=start,method=method,qp=q,
                               raw_j_pct=local['raw_delta_pct'],best_j_pct=local['best_delta_pct'],
                               replacement_y_pct=candidate['bd_y_pct'],replacement_611_pct=candidate['bd_611_pct'],
                               same_sign=int(sign(local['best_delta_pct'])==sign(candidate['bd_611_pct']))))
    args.out.mkdir(parents=True)
    write_csv(args.out/'windows.csv',rows)
    write_csv(args.out/'qp_replacement.csv',points)
    stats = []
    for scope, data, metric in [('window',rows,'bd_611_pct'),('single_qp_replacement',points,'replacement_611_pct')]:
        for method in active:
            subset = [r for r in data if r['method']==method]
            stats.append(dict(scope=scope,method=method,count=len(subset),
                              better_j=sum(sign(r['best_j_pct'])<0 for r in subset),
                              better_611=sum(sign(r[metric])<0 for r in subset),
                              both_better=sum(sign(r['best_j_pct'])<0 and sign(r[metric])<0 for r in subset),
                              same_sign=sum(r['same_sign'] for r in subset)))
    write_csv(args.out/'signs.csv',stats)
    receipt = dict(local=sha(args.local/'identity.json'),panel=sha(args.panel/'sources.json'),
                   verified_streams=len(anchors),verified_pictures=32*len(anchors),
                   b_only_on_total_pct='B contribution to the same local Current denominator, no B-only bitstream',
                   replacement='one measured complete test RD tuple, other QPs from Current')
    (args.out/'identity.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    main()
