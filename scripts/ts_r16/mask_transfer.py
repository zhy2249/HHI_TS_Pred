"""Evaluate the fixed CE-trained assignment on new measured D parent points."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from results import BD, QPS, ROOT, matched, sequence_result, sha, write_csv

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--training',type=Path,default=ROOT/'docs/experiments/results/r16_spatial/parent_masks')
    p.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    p.add_argument('--parent-check',type=Path,help='verified PPS and selected-parent equivalence on the full panel')
    args=p.parse_args()
    identity=json.loads((args.training/'identity.json').read_text())
    mask=identity['global_mask']
    with (args.panel/'rd_points.csv').open() as f: rows=list(csv.DictReader(f))
    for row in rows:
        row['qp']=int(row['qp'])
        for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
            row[k]=float(row[k])
    phase=rows[0]['phase']
    if phase not in ('dev_pps_r8_3','pps_r8_race150') or args.out.exists(): raise ValueError('wrong panel or destination')
    r8='r8_minimax'
    gate='r16_pps_minimax_reject'
    reject='r8_reject_sparse_max'
    seqs=sorted({r['sequence'] for r in rows})
    grid={(r['mode'],r['sequence'],int(r['qp'])):r for r in rows}
    if phase=='pps_r8_race150':
        if set(seqs)!={'RaceHorses'} or not args.parent_check: raise ValueError('need native full D parent differential')
        checked=json.loads(args.parent_check.read_text())
        if len(checked['streams'])!=4: raise ValueError('incomplete native PPS proof')
    res,points=[],[]
    for seq in seqs:
        chosen=[]
        for i,q in enumerate(QPS):
            mode=reject if mask>>i&1 else r8
            if (mode,seq,q) not in grid and phase=='pps_r8_race150' and mode==reject and q>=32:
                r=grid[gate,seq,q]
                proved=[s for s in checked['streams'] if s['sequence']==seq and s['qp']==q]
                if len(proved)!=1 or proved[0]['stream_sha256']!=r['stream_sha'] or proved[0]['parent']!=reject:
                    raise ValueError('reference not decoded by selected legacy parent')
            else:
                r=grid[mode,seq,q]
            if r['status']!='measured' or sha((args.runs/r['result']).with_suffix('.bin'))!=r['stream_sha']:
                raise ValueError('wrong original stream')
            chosen.append(r)
            points.append(dict(sequence=seq,qp=q,selected_parent=mode,actual_program=r['mode'],result=r['result'],
                               stream_sha256=r['stream_sha']))
        for base in ('current',r8,gate):
            a=[grid[base,seq,q] for q in QPS]
            curves=sequence_result([matched(x,y) for x,y in zip(a,chosen)])
            if curves['status']!='complete': raise ValueError('missing sequence RD')
            res.append(dict(sequence=seq,anchor=base,**{k:curves[k] for k in BD}))
    groups=[dict(anchor=base,**{k:mean(r[k] for r in res if r['anchor']==base) for k in BD}) for base in ('current',r8,gate)]
    args.out.mkdir(parents=True)
    write_csv(args.out/'points.csv',points)
    write_csv(args.out/'sequences.csv',res)
    write_csv(args.out/'groups.csv',groups)
    (args.out/'identity.json').write_text(json.dumps(dict(scope='held D original parent stream RD, no new signalling',
        panel=phase,trained_mask=mask,training_identity_sha256=sha(args.training/'identity.json'),
        parent_check_sha256=sha(args.parent_check) if args.parent_check else None,
        original_panel_sha256=sha(args.panel/'rd_points.csv')),indent=2)+'\n')

if __name__=='__main__':
    main()
