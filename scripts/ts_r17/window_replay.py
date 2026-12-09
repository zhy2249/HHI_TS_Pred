"""Decompose first-magnitude exposure and paired Q15 differences in each untouched 32-picture anchor."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from native import ROOT,RAW,replay,sha,write_csv

DATA=ROOT/'docs/experiments/results/r17_binary'


def temporal_events(trace,frames):
    events=[]
    expected=0
    for line in trace.splitlines():
        if line.startswith('POC'):
            if int(line.split()[1])!=expected:raise ValueError('nonchronological LBeu readback')
            expected+=1
        if line.startswith('@R17E '):
            events.append(list(map(int,line.split()[1:])))
        if line.startswith('@R17TU '):
            poc=int(line.split()[1])
            if not 0<=poc<frames or poc!=expected:raise ValueError('invalid native POC')
            for event in events:
                yield poc,event
            events.clear()
    if events or expected!=frames:raise ValueError('missing TU end or picture')


def exposure(prefix_trace,bank_trace,frames=32):
    source=list(temporal_events(prefix_trace,frames))
    grouped=[list(map(int,line.split()[1:])) for line in bank_trace.splitlines() if line.startswith('@R17G ')]
    if len(source)!=len(grouped):raise ValueError('nonmatching readbacks')
    totals=[Counter() for _ in range(frames)]
    for (poc,old),row in zip(source,grouped):
        scan,ctx,n,state,gt,par,error,priced,slot,fresh,reset,parent,simple,policy,partition=row
        if (old[:2]!=[scan,ctx] or old[3:7]!=[state,gt,par,error] or parent!=old[7+gt]
                or slot!=(2 if n==1 and state else n)):
            raise ValueError('changed source state')
        totals[poc].update(events=1,classified_large=int(state==2),price_flips=int(priced!=gt),
                           rerouted=int(slot!=n),resets=reset,parent=parent,simple=simple,price=policy,partition=partition)
        totals[poc].update(high_correct=int(state==2 and gt==1),direct_simple=parent-old[7+error],
                           direct_price=parent-old[7+priced],history_simple=old[7+error]-simple,
                           history_price=old[7+priced]-policy,route_effect=simple-partition)
    return totals


def summary(data):
    return {**{k:data[k] for k in ('events','classified_large','price_flips','rerouted','resets')},
            'parent_gt1_bits':data['parent']/32768,
            **{k+'_saved_bits':(data['parent']-data[k])/32768 for k in ('simple','price','partition')}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=RAW/'window_traces')
    p.add_argument('--out',type=Path,default=DATA/'anchor_exposure')
    args=p.parse_args()
    if args.out.exists():raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=True)
    probes=[]
    for label in ('prefix_observer','group_observer'):
        folder=RAW/label
        decoder=folder/'DecoderApp'
        meta=json.loads((folder/'identity.json').read_text())
        if meta['decoder_sha256']!=sha(decoder):raise ValueError('different native readback binary')
        probes.append(decoder)
    with (DATA/'anchor_32/rd_points.csv').open() as f:points=list(csv.DictReader(f))
    if len(points)!=16:raise ValueError('matched Current grid needed')
    details,groups,checks=[],[],[]
    for r in points:
        seq,start,q=r['sequence'],int(r['start']),int(r['qp'])
        key=dict(sequence=seq,start=start,qp=q)
        traces=[]
        for decoder in probes:
            path=args.raw/f'{seq}_{start}_q{q}_{decoder.parent.name}.log'
            traces.append(replay(r,decoder,path,RAW))
            checks.append(dict(**key,stream=r['stream_sha'],reader=sha(decoder),log=sha(path)))
        totals=exposure(*traces)
        for poc,t in enumerate(totals):
            details.append(dict(**key,poc=poc,source_frame=start+poc,**summary(t)))
        for scope,entries,bits in (('initial_I',totals[:1],int(r['initial_bits'])),
                                   ('following_B',totals[1:],int(r['total_bits'])-int(r['initial_bits'])),
                                   ('full_32',totals,int(r['total_bits']))):
            aggregate=Counter()
            for t in entries:aggregate.update(t)
            groups.append(dict(**key,scope=scope,pictures=len(entries),all_picture_bits=bits,**summary(aggregate)))
        print(seq,start,q,'verified',len(totals),flush=True)
    args.out.mkdir(parents=True)
    write_csv(args.out/'per_picture.csv',details)
    write_csv(args.out/'per_interval.csv',groups)
    write_csv(args.out/'checks.csv',checks)
    (args.out/'identity.json').write_text(json.dumps(dict(points=len(points),matched_pictures=len(details),
        readbacks=len(checks)*32,scope='fixed q, four independent paths, three-context banks reset at common boundaries',
        source=sha(DATA/'anchor_32/rd_points.csv')),indent=2)+'\n')


if __name__=='__main__':
    main()
