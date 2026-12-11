"""Freeze the cheapest adequate member of the registered same-syntax bank."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'docs/experiments/results/r19_owner'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def select(panel):
    with (panel/'points.csv').open() as stream:
        points=list(csv.DictReader(stream))
    observed={(r['sequence'],int(r['start']),int(r['qp'])) for r in points}
    required={(seq,start,q) for seq in ('BasketballPass','BQSquare') for start,q in ((96,32),(352,27))}
    if observed!=required or len(points)!=4*2*7:
        raise ValueError('requires the four registered development points')
    with (panel/'summary.csv').open() as stream:
        lookup={(r['sequence'],r['scope'],int(r['mask'])):r for r in csv.DictReader(stream)}
    rows=[]
    for mask in (4,5,6,7):
        fractions={}
        for seq in ('BasketballPass','BQSquare'):
            for scope in ('eligible','issued'):
                total=Decimal(lookup[seq,scope,7]['gain_bits'])
                if total<=0:
                    raise ValueError('empty reference opportunity')
                fraction=Decimal(lookup[seq,scope,mask]['gain_bits'])/total
                fractions[seq+'_'+scope]=fraction
        row=lookup['pooled','eligible',mask]
        rows.append(dict(mask=mask,extra_planes=int(row['extra_planes']),trials=int(row['trials']),
                         minimum_fraction=float(min(fractions.values())),
                         passes=min(fractions.values())>=Decimal('0.95'),
                         fractions={k:float(v) for k,v in fractions.items()}))
    winner=min((r for r in rows if r['passes']),key=lambda r:(r['extra_planes'],r['mask'].bit_count(),r['mask']))
    return dict(rule='minimum number of extra distinct coefficient planes among masks containing 4 with >=95% of the full-bank saving on both materials and both populations',
                chosen=winner['mask'],decision_rows=rows,panel=digest(panel/'identity.json'),
                source_table=digest(panel/'summary.csv'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel',type=Path,default=DATA.parent/'r18_lattice/bank4/offers')
    parser.add_argument('--out',type=Path,default=DATA/'selection.json')
    args=parser.parse_args()
    info=select(args.panel)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    text=json.dumps(info,indent=2)+'\n'
    if args.out.exists():
        if args.out.read_text()!=text:raise ValueError('selection was already frozen with different inputs')
    else:
        with args.out.open('x') as f:f.write(text)
    print('selected mask',info['chosen'],flush=True)
