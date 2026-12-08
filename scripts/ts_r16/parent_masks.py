"""Enumerate two measured parents at the four QPs and select a common assignment out of fold."""
import argparse
from collections import Counter
import csv
from io import StringIO
import json
from pathlib import Path
from statistics import mean

from incumbent import BD, CE, QPS, audit, direct_point, sequence_result, write_csv
from results import ROOT, sha

def preference(mask):
    values = [(mask >> i)&1 for i in range(4)]
    return sum(a != b for a,b in zip(values,values[1:])), sum(values), mask

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports',type=Path,required=True)
    p.add_argument('--registered',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/re1_halves')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    receipt=audit(args.reports)
    rows=list(csv.DictReader(StringIO(receipt['rd_points.csv'])))
    parents=('R8-17','R8-11')
    grid={(r['experiment'],r['sequence'],int(r['qp'])):r for r in rows if r['experiment'] in parents}
    if len(grid)!=2*7*4 or any(r['status']!='pass' or r['anchor_status']!='pass' for r in grid.values()):
        raise ValueError('incomplete or unsuccessful measured parents')
    curves={}
    for mask in range(16):
        choices=[parents[(mask>>i)&1] for i in range(4)]
        for seq in CE:
            anchor=[grid[parents[0],seq,q] for q in QPS]
            test=[grid[m,seq,q] for m,q in zip(choices,QPS)]
            current=[dict(a,**{'test_'+k[7:]:v for k,v in a.items() if k.startswith('anchor_')}) for a in anchor]
            for base,data in [('current',current),('R8-17',anchor)]:
                result=sequence_result([direct_point(a,t) for a,t in zip(data,test)])
                if result['status']!='complete': raise ValueError('invalid curve')
                curves[base,mask,seq]=dict(anchor=base,mask=mask,sequence=seq,parents_qp_order=','.join(choices),
                                           **{k:result[k] for k in BD})
    if args.out.exists(): raise FileExistsError(args.out)
    registered=list(csv.DictReader((args.registered/'sequences.csv').open()))
    for row in registered:
        if row['anchor'] not in ('current','R8-17'): continue
        m=12 if row['policy']=='low_minimax_high_reject' else 3
        lookup=curves[row['anchor'],m,row['sequence']]
        if any(abs(float(row[k])-lookup[k])>1e-10 for k in BD): raise ValueError('original gate did not reproduce')
    masks=list(range(16))
    def select(which):
        return min(masks,key=lambda m:(mean(curves['current',m,s]['bd_611_pct'] for s in which),*preference(m)))
    best=select(CE)
    held={s:select([other for other in CE if other!=s]) for s in CE}
    oracle={s:select([s]) for s in CE}
    groups,folds=[],[]
    for label,decisions in [('uniform_all_training',{s:best for s in CE}),('leave_one_out',held),
                            ('sequence_oracle',oracle),('original_pps_gate',{s:12 for s in CE}),
                            ('minimax_parent',{s:0 for s in CE})]:
        for base in ('current','R8-17'):
            selected=[curves[base,decisions[s],s] for s in CE]
            folds.extend(dict(selection=label,**r) for r in selected)
            weighted=[r['bd_611_pct'] for r in selected]
            groups.append(dict(selection=label,anchor=base,**{k:mean(r[k] for r in selected) for k in BD},
                improved=sum(x<0 for x in weighted),unchanged=sum(x==0 for x in weighted),
                leave_best_out_611_pct=mean(sorted(weighted)[1:])))
    fixed=[]
    for m in masks:
        for base in ('current','R8-17'):
            selected=[curves[base,m,s] for s in CE]
            fixed.append(dict(mask=m,parents_qp_order=selected[0]['parents_qp_order'],anchor=base,
                **{k:mean(r[k] for r in selected) for k in BD},
                worst_611_pct=max(r['bd_611_pct'] for r in selected)))
    args.out.mkdir(parents=True)
    write_csv(args.out/'curves.csv',list(curves.values()))
    write_csv(args.out/'uniform.csv',fixed)
    write_csv(args.out/'folds.csv',folds)
    write_csv(args.out/'groups.csv',groups)
    with (args.out/'identity.json').open('x') as f:
        json.dump(dict(scope='original parent RD tuples, zero added syntax, four scheduled QPs',
            source_sha256=json.loads(receipt['sources.json'])['local_source_sha256'],
            checked_against=sha(args.registered/'sequences.csv'),unique_parent_points=len(grid),global_mask=best,
            held_out_mask_counts=dict(Counter(held.values())),qp_order=QPS,mask_bit_1='R8-11',mask_bit_0='R8-17',
            tie_order=['nearest-QP switches','R8-11 count','mask integer']),f,indent=2)
        f.write('\n')
    for row in groups:
        print(row['selection'],row['anchor'],row['bd_611_pct'],row['improved'])

if __name__=='__main__':
    main()
