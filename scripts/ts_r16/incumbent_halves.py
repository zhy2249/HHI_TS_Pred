"""Price two predeclared PPS policies from the original complete, paired RE1 encodes."""
import argparse
import csv
from io import StringIO
from pathlib import Path
from statistics import mean

from incumbent import BD, CE, QPS, audit, direct_point, sequence_result, write_csv
from ts_results_ledger import qp_result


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
    curves, points, groups, replacements, times = [], [], [], [], []
    for policy,low,high in (('low_minimax_high_reject',*parents),('low_reject_high_minimax',*reversed(parents))):
        for seq in CE:
            selected = [grid[low if q < 32 else high,seq,q] for q in QPS]
            for row in selected:
                points.append(dict(policy=policy,selected_parent=row['experiment'],**row))
            for base in ('current',*parents):
                pair = []
                totals = {side+'_'+key:0.0 for side in ('anchor','selected') for key in ('enc_seconds','dec_seconds')}
                for q,test in zip(QPS,selected):
                    anchor = grid[parents[0] if base=='current' else base,seq,q]
                    if base=='current':
                        anchor = dict(anchor,**{'test_'+k[7:]:v for k,v in anchor.items() if k.startswith('anchor_')})
                    pair.append(direct_point(anchor,test))
                    for side,source in (('anchor',anchor),('selected',test)):
                        for key in ('enc_seconds','dec_seconds'):
                            totals[side+'_'+key] += float(source['test_'+key])
                bd = sequence_result(pair)
                if bd['status']!='complete':
                    raise ValueError(f'incomplete curve {policy} {seq} {base}')
                curves.append(dict(policy=policy,anchor=base,sequence=seq,**{k:bd[k] for k in BD}))
                times.append(dict(policy=policy,anchor=base,sequence=seq,**totals))
                for q in QPS:
                    value=qp_result(pair,q)
                    if value['status']!='calculated':
                        raise ValueError(f'invalid QP comparison {policy} {seq} {base} {q}')
                    replacements.append(dict(policy=policy,anchor=base,sequence=seq,selected_parent=low if q<32 else high,**value))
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
    write_csv(args.out/'qp_bdrate.csv',replacements)
    grouped=[]
    for g in groups:
        scope=g['scope']
        selection=CE[:4] if scope=='C' else CE[4:] if scope=='E' else CE
        chosen=[r for r in times if r['policy']==g['policy'] and r['anchor']==g['anchor'] and r['sequence'] in selection]
        grouped.append(dict(policy=g['policy'],anchor=g['anchor'],sequence=scope,
            **{k:sum(r[k] for r in chosen) for k in totals}))
    for row in times+grouped:
        for key in ('enc_seconds','dec_seconds'):
            row['selected_parent_'+key+'_ratio_pct']=100*row['selected_'+key]/row['anchor_'+key]
    write_csv(args.out/'parent_times.csv',times+grouped)


if __name__=='__main__':
    main()
