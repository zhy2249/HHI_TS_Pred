"""Compare all three binary prediction rules and Current with identical context-bank resets."""
import argparse
import csv
import json
from pathlib import Path
from native import ROOT,RAW,build,points,replay,sha,write_csv

REGISTER=ROOT/'docs/experiments/results/r17_binary'


def report(args):
    if args.out.exists():raise FileExistsError(args.out)
    args.raw.mkdir(exist_ok=True,parents=True)
    probe=json.loads((args.probe/'identity.json').read_text())
    decoder=args.probe/'DecoderApp'
    if sha(decoder)!=probe['decoder_sha256']:raise ValueError('different native bank runner')
    with (REGISTER/'native_current/per_point.csv').open() as f:
        frozen={(r['sequence'],r['qp']):r for r in csv.DictReader(f)}
    rows=[]
    for point in points():
        seq,qp=point['sequence'],point['qp']
        path=args.raw/f'{seq}_{qp}.log'
        ref=RAW/'current_traces'/path.name
        row=frozen[seq,qp]
        if sha(ref)!=row['log_sha256']:raise ValueError('changed original sequence')
        parent=[r.split()[1:] for r in ref.read_text().splitlines() if r.startswith('@R17E ')]
        events=[r.split()[1:] for r in replay(point,decoder,path).splitlines() if r.startswith('@R17G ')]
        if len(events)!=len(parent):raise ValueError('incomplete gt1 population')
        costs=[0,0,0,0]
        changes=starts=resets=0
        for a,b in zip(parent,events):
            s,idx,n,d,g,par,e,f,slot,start,reset,*rates=map(int,b)
            if (a[:2]!=b[:2] or a[3:7]!=b[3:7] or rates[0]!=int(a[7+g]) or
                    slot!=(2 if n==1 and d else n) or (n==0 and d) or len(rates)!=4):
                raise ValueError('mismatch against the verified native amplitude trace')
            changes+=n!=slot
            starts+=start
            resets+=reset
            costs=[x+y for x,y in zip(costs,rates)]
        rows.append(dict(sequence=seq,qp=qp,events=len(events),rerouted=changes,
                         initializations=starts,resets=resets,stream_sha256=point['stream_sha'],log_sha256=sha(path),
                         **dict(zip(('parent_q15','simple_q15','price_q15','grouped_q15'),costs)),
                         **{name+'_saved_bits':(costs[0]-v)/32768 for name,v in zip(('simple','price','grouped'),costs[1:])}))
        print(seq,qp,costs,flush=True)
    summary=[]
    for seq in sorted({r['sequence'] for r in rows}):
        selected=[r for r in rows if r['sequence']==seq]
        summary.append(dict(sequence=seq,**{name:sum(r[name] for r in selected) for name in
                     ('events','rerouted','resets','simple_saved_bits','price_saved_bits','grouped_saved_bits')}))
    passed=all(r['grouped_saved_bits']>max(r['simple_saved_bits'],r['price_saved_bits']) for r in summary)
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_point.csv',rows)
    write_csv(args.out/'per_sequence.csv',summary)
    (args.out/'identity.json').write_text(json.dumps(dict(probe=probe,improved_on_both=passed,
        reset='whole three-context bank on native discontinuity or slice initialization',
        partition_sha256=sha(REGISTER/'partition/identity.json')),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('build','report'))
    p.add_argument('--probe',type=Path,default=RAW/'group_observer')
    p.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_suffix_off12')
    p.add_argument('--raw',type=Path,default=RAW/'group_traces')
    p.add_argument('--out',type=Path,default=REGISTER/'grouped_current')
    args=p.parse_args()
    policy=json.loads((REGISTER/'partition/identity.json').read_text())
    if not policy['qualifies_for_replay'] or policy['physical']!=[0,1,2,2,2,2,2]:
        raise ValueError('different or ineligible partition')
    args.price=False
    args.grouped=True
    (build if args.action=='build' else report)(args)
