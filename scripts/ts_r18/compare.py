"""Compare matched Current Y populations and test the predeclared spatial-feedback criterion."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path

from build import METHODS, ROOT, digest
from j_capture import CASES, FORWARD
from results import write_csv

DATA = ROOT/'docs/experiments/results'
PREFIX = ('r17_prefix','r17_price','r17_partition')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def key(row):
    return row['sequence'],int(row['start']),int(row['qp'])


def links(panel):
    rows=read(panel/'receipts.csv')
    table={key(r):(r['current_stream'],r['receipt']) for r in rows}
    if len(table)!=len(rows):
        raise ValueError('duplicated observation point')
    return table


def add(groups,method,k,row,fields):
    observation=Counter({dest:Decimal(row[src]) for dest,src in fields.items()})
    groups[k,method].update(observation)


def eligible(panel, methods):
    universe=links(panel)
    totals=defaultdict(Counter)
    covered={}
    fields=dict(calls='trials',n='comparable',base='best_anchor_bits_sum',change='best_delta_bits_sum',
                gain='gross_gain_bits_sum',harm='gross_harm_bits_sum',better='better_best',worse='worse_best')
    for r in read(panel/'owners.csv'):
        if r['component']!='Y':
            continue
        k=key(r)
        arm=r['method']
        if k not in universe or arm not in methods or r['owner'] not in ('intra_y','inter_separate'):
            raise ValueError('unregistered comparison stratum')
        owner=k+(r['slice_type'],r['owner'])
        previous=covered.setdefault(owner,{})
        if arm in previous:
            raise ValueError('repeated Y stratum')
        previous[arm]=tuple(r[x] for x in ('trials','comparable','anchor_wins','best_anchor_bits_sum'))
        add(totals,arm,k,r,fields)
    if any(set(arms)!=set(methods) or len(set(arms.values()))!=1 for arms in covered.values()):
        raise ValueError('unmatched incumbent or sampling coverage')
    return totals,{owner:next(iter(rows.values())) for owner,rows in covered.items()}


def issued(panel):
    table=defaultdict(Counter)
    folder=panel/'final_writer'
    meta=json.loads((folder/'identity.json').read_text())
    if not meta['complete_ownership'] or meta['panel_sha256']!=digest(panel/'identity.json'):
        raise ValueError('partial or altered selection')
    fields=dict(calls='tus',n='tus',base='anchor_bits',change='effective_bits',gain='gain_bits',
                harm='harm_bits',better='better',worse='worse',rate='rate_bits',dist='dist_bits',raw='raw_bits')
    for r in read(folder/'points.csv'):
        add(table,r['method'],key(r),r,fields)
    return table


def reduce(table,universe,methods,split,scope):
    groups=defaultdict(Counter)
    points=[]
    for k in sorted(universe):
        rows=[table[k,m] for m in methods]
        if len({(r['calls'],r['n'],r['base']) for r in rows})!=1 or rows[0]['base']<=0:
            raise ValueError('different or zero Current denominator')
        for m,r in zip(methods,rows):
            if abs(r['change']+r['gain']-r['harm'])>Decimal('0.000001'):
                raise ValueError('inconsistent loss and gain fields')
            for name in (k[0],'pooled'):
                acc=groups[name,m]
                acc.update(r)
                acc.update(points=1,improved=int(r['change']<0))
            points.append(dict(split=split,scope=scope,sequence=k[0],start=k[1],qp=k[2],method=m,
                               count=int(r['n']),change_pct=float(100*r['change']/r['base']),
                               delta_bits=float(r['change']),gain_bits=float(r['gain']),harm_bits=float(r['harm'])))
    totals=[]
    for (seq,mode),r in sorted(groups.items()):
        own=groups[seq,'r18_local']
        item=dict(split=split,scope=scope,sequence=seq,method=mode,points=r['points'],improved=r['improved'],
                  count=int(r['n']),better=int(r['better']),worse=int(r['worse']),
                  current_bits=float(r['base']),delta_bits=float(r['change']),
                  delta_pct=float(100*r['change']/r['base']))
        if mode in METHODS:
            item['retain_current_if_worse_pct']=float(-100*r['gain']/r['base'])
            item['difference_to_own_rank_bits']=float(r['change']-own['change'])
            if mode=='r18_children':
                item['passes']=int(r['change']<min(0,own['change']))
        if scope=='issued':
            item.update(raw_rate_bits=float(r['rate']),raw_scaled_dist_bits=float(r['dist']))
            if abs(r['rate']+r['dist']-r['raw'])>Decimal('0.000001'):
                raise ValueError('inconsistent untruncated cost')
        totals.append(item)
    return points,totals


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dev',type=Path,default=DATA/'r18_lattice/selected16')
    p.add_argument('--holdout',type=Path,default=DATA/'r18_lattice/holdout4')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():
        p.error('use a new output')
    original=DATA/'r17_binary/j_full'
    refs=links(original)
    points=[]
    totals=[]
    strata=0
    for split,panel in [('development',args.dev),('holdout',args.holdout)]:
        grid=links(panel)
        all_y,checked=eligible(panel,METHODS)
        methods=METHODS
        if split=='development':
            other,control=eligible(original,PREFIX)
            if not all(k in refs and refs[k]==v for k,v in grid.items()):
                raise ValueError('incompatible parent receipt')
            if checked!={k:v for k,v in control.items() if k[:3] in grid}:
                raise ValueError('Y owner counts or exact published denominators differ')
            strata=len(checked)
            all_y.update(other)
            methods=PREFIX+METHODS
        elif set(grid)&set(refs):
            raise ValueError('reused development points')
        for scope,rows,arms in [('eligible',all_y,methods),('issued',issued(panel),METHODS)]:
            r,t=reduce(rows,grid,arms,split,scope)
            points.extend(r)
            totals.extend(t)
    checks=[r for r in totals if r['split']=='holdout' and r['method']=='r18_children' and r['sequence']!='pooled']
    if len(checks)!=4:
        raise ValueError('require one search and one issued result for each of two held-out sources')
    evaluated=set(links(args.dev))
    # The registered transfer condition uses QP27 and QP32. The other two
    # QPs extend the development panel independently of this comparison.
    transfer=set(CASES[:8])<=evaluated and set(links(args.holdout))==set(FORWARD)
    full=evaluated==set(CASES) and transfer
    info=dict(registered_anchors=len(refs),matched_y_strata=strata,complete_grid=full,
              complete_transfer=transfer,holdout_passed=all(r['passes'] for r in checks) if transfer else None,
              formula='sum of paired cost differences divided by sum of original costs over the indicated population',
              fallback='same-syntax conditional local minimum; all bitstreams were Current',
              inputs={panel.name:digest(panel/'identity.json') for panel in (original,args.dev,args.holdout)})
    args.out.mkdir(parents=True)
    write_csv(args.out/'points.csv',points)
    write_csv(args.out/'summary.csv',totals)
    (args.out/'identity.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)


if __name__=='__main__':
    main()
