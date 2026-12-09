"""Separate immediate labeling, probability updates and context routing on recorded initial I / following B."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import json
from pathlib import Path

from window_replay import DATA,RAW,exposure,write_csv,sha,summary


def rows(path):
    with path.open() as f:return list(csv.DictReader(f))


def inputs():
    long={}
    sources={(r['sequence'],r['qp']):r for r in rows(DATA/'native_current/per_point.csv')}
    for subset in ('native_current','grouped_current'):
        for row in rows(DATA/subset/'per_point.csv'):
            name=f"{row['sequence']}_{row['qp']}.log"
            folder='current_traces' if subset=='native_current' else 'group_traces'
            p=RAW/folder/name
            if sha(p)!=row['log_sha256']:raise ValueError('changed full trace')
            original=sources[row['sequence'],row['qp']]
            if row['stream_sha256']!=original['stream_sha256']:raise ValueError('inconsistent full stream')
            key=(row['sequence'],0,int(original['frames']),int(row['qp']))
            long.setdefault(key,[]).append(p)
    short={}
    for row in rows(DATA/'anchor_exposure/checks.csv'):
        s,start,qp=row['sequence'],int(row['start']),int(row['qp'])
        for kind in ('prefix_observer','group_observer'):
            log=RAW/'window_traces'/f'{s}_{start}_q{qp}_{kind}.log'
            if sha(log)==row['log']:break
        else:raise ValueError('changed window trace')
        short.setdefault((s,start,32,qp),[]).append(log)
    if len(long)!=8 or len(short)!=16:raise ValueError('incomplete matched reference data')
    return {**long,**short}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=DATA/'slice_risk')
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    pooled={}
    for (seq,start,count,qp),(left,right) in inputs().items():
        sample=exposure(left.read_text(),right.read_text(),count)
        for scope,part in [('initial_I',sample[:1]),('following_B',sample[1:])]:
            total=pooled.setdefault((seq,start,count,scope),Counter())
            for observation in part:total.update(observation)
    methods=('parent','simple','price','partition')
    estimates=[];bounds=[]
    for (seq,start,count,scope),t in sorted(pooled.items()):
        if (not t['events'] or not t['classified_large'] or t['parent']-t['simple']!=t['direct_simple']+t['history_simple']
                or t['parent']-t['price']!=t['direct_price']+t['history_price']
                or t['simple']-t['partition']!=t['route_effect']):
            raise ValueError('incomplete price decomposition')
        parts=('direct_simple','history_simple','route_effect','direct_price','history_price')
        estimates.append(dict(sequence=seq,start=start,frames=count,scope=scope,**summary(t),
                              large_hit_fraction=t['high_correct']/t['classified_large'],
                              **{k+'_bits':t[k]/32768 for k in parts}))
    for scope in ('initial_I','following_B'):
        for method in methods:
            gain=[(Fraction(t['parent']-t[method],32768*t['events']),seq,start)
                  for (seq,start,count,label),t in pooled.items() if label==scope]
            lower,seq,start=min(gain)
            bounds.append(dict(scope=scope,method=method,minimum_bits_per_event=str(lower),
                               minimum_decimal=float(lower),worst_sequence=seq,worst_start=start,
                               positive_strata=sum(g>0 for g,_,_ in gain),strata=len(gain)))
    args.out.mkdir(parents=True)
    write_csv(args.out/'decomposition.csv',estimates)
    write_csv(args.out/'lower_bounds.csv',bounds)
    info={label:max((r for r in bounds if r['scope']==label),key=lambda r:Fraction(r['minimum_bits_per_event']))
          for label in ('initial_I','following_B')}
    (args.out/'selection.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    main()
