"""Price two predeclared PPS policies from the original complete, paired RE1 encodes."""
import argparse
import csv
from io import StringIO
from pathlib import Path
from statistics import mean

from incumbent import BD, CE, QPS, audit, direct_point, sequence_result, write_csv


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    result = audit(args.reports)
    all_points = list(csv.DictReader(StringIO(result['rd_points.csv'])))
    parents = ('R8-17','R8-11')
    grid = {(r['experiment'],r['sequence'],int(r['qp'])):r for r in all_points if r['experiment'] in parents}
    if len(grid)!=56 or any(r['status']!='pass' or r['anchor_status']!='pass' for r in grid.values()):
        raise ValueError('two complete, successful station profiles required')
    curves, points, groups = [], [], []
    for policy,low,high in (('low_minimax_high_reject',*parents),('low_reject_high_minimax',*reversed(parents))):
        for seq in CE:
            selected = [grid[low if q < 32 else high,seq,q] for q in QPS]
            for row in selected:
                points.append(dict(policy=policy,selected_parent=row['experiment'],**row))
            for base in ('current',*parents):
                pair = []
                for q,test in zip(QPS,selected):
                    anchor = grid[parents[0] if base=='current' else base,seq,q]
                    if base=='current':
                        anchor = dict(anchor,**{'test_'+k[7:]:v for k,v in anchor.items() if k.startswith('anchor_')})
                    pair.append(direct_point(anchor,test))
                bd = sequence_result(pair)
                if bd['status']!='complete':
                    raise ValueError(f'incomplete curve {policy} {seq} {base}')
                curves.append(dict(policy=policy,anchor=base,sequence=seq,**{k:bd[k] for k in BD}))
        for base in ('current',*parents):
            rows = [r for r in curves if r['policy']==policy and r['anchor']==base]
            for scope,seqs in (('C',CE[:4]),('E',CE[4:]),('CE',CE)):
                chosen = [r for r in rows if r['sequence'] in seqs]
                scores = [r['bd_611_pct'] for r in chosen]
                groups.append(dict(policy=policy,anchor=base,scope=scope,sequences=len(chosen),
                    improved=sum(v<0 for v in scores),**{k:mean(r[k] for r in chosen) for k in BD},
                    leave_best_out_pct=mean(sorted(scores)[1:]),worst_sequence_pct=max(scores)))
    args.out.mkdir(parents=True,exist_ok=False)
    write_csv(args.out/'selected_points.csv',points)
    write_csv(args.out/'sequences.csv',curves)
    write_csv(args.out/'groups.csv',groups)


if __name__=='__main__':
    main()
