#!/usr/bin/env python3
"""Combine nonoverlapping paired timings by sequence without merging frame counts or accepting class D."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_target_scope import GROUPS,role


def aggregate(folders,frames,group):
    records={};machine=None;ignored=[];sources=[]
    for folder in folders:
        manifest=json.loads((folder/'identity.json').read_text())
        with (folder/'points.csv').open() as fp:points=list(csv.DictReader(fp))
        with (folder/'pairs.csv').open() as fp:pairs=list(csv.DictReader(fp))
        if len(points)!=len(manifest['checks']):raise ValueError('different window count')
        sources.append({f:sha(folder/f) for f in ('points.csv','pairs.csv','identity.json')})
        for point in points:
            name=point['name']
            kind,sequence,_,span,qp=name.split('_')
            if kind!='RA' or int(span[1:])!=int(point['frames']):raise ValueError('recipe')
            if role('RA',sequence)=='reference_only' or int(span[1:])!=frames or GROUPS[sequence]!=group:
                ignored.append(name)
                continue
            ident=manifest['checks'][name]
            if name in records:raise ValueError('duplicate timing entry')
            params=(ident['boot'],ident['core'],ident['build'],manifest['encode'])
            if machine is not None and machine!=params:raise ValueError('time controls changed')
            machine=params
            selected=[p for p in pairs if p['name']==name]
            if any(p['boot']!=ident['boot'] or int(p['frames'])!=frames for p in selected):
                raise ValueError('different boot or duration')
            n=int(point['pairs'])
            if len(selected)!=2*n or n<=0:raise ValueError('incomplete pair')
            x=defaultdict(dict)
            for entry in selected:
                x[entry['block']][entry['arm']]=float(entry['cpu'])
            if len(x)!=n or any(set(v)!={'candidate','control'} for v in x.values()):raise ValueError('invalid pair')
            for arm in ('candidate','control'):
                if abs(sum(v[arm] for v in x.values())-float(point[arm+'_s']))>1e-9:
                    raise ValueError('inconsistent time totals')
            records[name]=(sequence,qp,n,float(point['control_s']),float(point['candidate_s']))
    if not records:raise ValueError('no eligible timings')
    sets=defaultdict(list)
    for seq,qp,n,b,c in records.values():sets[seq].append((qp,n,b,c))
    summaries=[]
    for seq,series in sorted(sets.items()):
        control=sum(x[2] for x in series)
        candidate=sum(x[3] for x in series)
        summaries.append(dict(sequence=seq,group=group,frames=frames,windows=len(series),
             total_pairs=sum(x[1] for x in series),control_s=control,candidate_s=candidate,cpu_pct=100*candidate/control))
    total=100*sum(x['candidate_s'] for x in summaries)/sum(x['control_s'] for x in summaries)
    return summaries,dict(group=group,frames=frames,sequence_count=len(summaries),windows=len(records),
        pairs=sum(x['total_pairs'] for x in summaries),time_ratio_pct=total,sequence_equal_pct=statistics.mean(x['cpu_pct'] for x in summaries),
        ignored=ignored,boot=machine[0],core=machine[1],build=machine[2],encode=machine[3],sources=sources)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folders',type=Path,nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--group',choices=('B','C'),default='C')
    p.add_argument('--frames',choices=(33,65),type=int,default=33)
    a=p.parse_args()
    rows,stats=aggregate(a.folders,a.frames,a.group)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'sequences.csv',rows)
    publish_text(a.out/'summary.json',json.dumps(stats,indent=2)+'\n')
    print(stats['pairs'],stats['time_ratio_pct'],stats['sequence_equal_pct'])
