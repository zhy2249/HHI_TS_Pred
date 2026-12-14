#!/usr/bin/env python3
"""Verify complete same-window curves, show missing coverage, and condition the group comparison on missing means."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
import io
import json
from pathlib import Path
import subprocess

from ts_durable_result import publish_text
from ts_target_scope import GROUPS,OFFICIAL,PRIMARY,SIZES,role,validate_roster
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import RESULTS,load,verify
from ts_r89_bridge import curves


def panel(folder,kind,method,frames):
    names=validate_roster(kind)
    points=folder/('points.csv' if kind=='LB' else 'knots.csv')
    indexed=defaultdict(list)
    data=[];diagnostic=[]
    with points.open() as stream:
        for row in csv.DictReader(stream):
            if int(row['frames'])!=frames:continue
            if GROUPS[row['sequence']]=='D':
                diagnostic.append(dict(configuration=kind,sequence=row['sequence'],frames=frames,
                    start=int(row['start']),qp=int(row['qp']),role='reference_only'))
                continue
            if row['sequence'] not in names:raise ValueError('not in target class')
            point={k:float(row[k]) for k in ('Y','U','V','Current',method)}
            point.update(sequence=row['sequence'],start=int(row['start']),frames=frames,qp=int(row['qp']))
            data.append(point)
            indexed[point['sequence'],point['start']].append(point['qp'])
    for key,qps in indexed.items():
        if len(qps)!=len(set(qps)) or not set(qps)<={22,27,32,37}:raise ValueError('duplicate or wrong QP')
    calculated={(r['sequence'],r['start']):r for r in curves(data,[],(method,))}
    known=[]
    if (folder/'curves.csv').exists():
        with (folder/'curves.csv').open() as stream:
            known=[r for r in csv.DictReader(stream) if r['method']==method and int(r['frames'])==frames
                   and GROUPS[r['sequence']]!='D']
    if {(r['sequence'],int(r['start'])) for r in known}!=set(calculated) or len(calculated)!=len(known):
        raise ValueError('different coverage')
    seq=defaultdict(list)
    for row in known:
        k=(row['sequence'],int(row['start']))
        if row['against']!='Current' or any(abs(calculated[k][f]-float(row[f]))>1e-10 for f in ('Y','U','V','weighted')):
            raise ValueError('different curve')
        seq[k[0]].append([Fraction(row[f]) for f in 'YUV'])
    output=[];values=[]
    for name,c in names.items():
        windows=sorted((i,sorted(q)) for (n,i),q in indexed.items() if n==name)
        entry=dict(configuration=kind,method=method,frames=frames,group=c,sequence=name,role=role(kind,name),
                 qps_per_start=json.dumps(dict(windows)),complete_windows=len(seq[name]))
        if seq[name]:
            terms=tuple(sum(col)/len(col) for col in zip(*seq[name]))
            values.append((c,terms))
            entry.update(Y=float(terms[0]),U=float(terms[1]),V=float(terms[2]),weighted=float(weight(terms)))
        else:entry.update(Y='',U='',V='',weighted='')
        output.append(entry)
    return output,values,dict(knots=sha(points),curves=sha(folder/'curves.csv') if known else None,
                              evidence=sha(folder/'identity.json')),diagnostic


def join_ra(primary,extra,method,frames):
    """Keep independently signed supplemental sequences visible, without pooling QPs across reports."""
    rows,values,source,refs=panel(primary,'RA',method,frames)
    if not extra:return rows,values,source,refs
    signatures=[source]
    for folder in extra:
        other,terms,metadata,ignored=panel(folder,'RA',method,frames)
        for i,(a,b) in enumerate(zip(rows,other,strict=True)):
            if a['sequence']!=b['sequence']:raise ValueError('different sequence order')
            if not json.loads(b['qps_per_start']):continue
            if json.loads(a['qps_per_start']):raise ValueError('sequence repeated across supplementary reports')
            rows[i]=b
        signatures.append(metadata)
        values+=terms
        refs+=ignored
    return rows,values,signatures,refs


def receiver(lb,folder,version):
    """Require a verified identical R82 payload for every included LB point."""
    root=ROOT/f'runs/ts_r{version}'
    meta=load(folder/'identity.json')
    if meta['panel']!=sha(lb/'points.csv') or meta['program']!=sha(root/'native/identity.json'):
        raise ValueError('different LB panel or receiver')
    with (folder/'receiver.csv').open() as f:checks=list(csv.DictReader(f))
    with (lb/'points.csv').open() as f:
        refs={f"LB_{r['sequence']}_s{r['start']}_n32_q{r['qp']}":r for r in csv.DictReader(f)
              if GROUPS[r['sequence']]!='D'}
    checks=[r for r in checks if GROUPS[r['name'].split('_')[1]]!='D']
    if {r['name'] for r in checks}!=set(refs) or len(checks)!=len(refs):raise ValueError('incomplete LB receipts')
    decoder=sha(root/'native/DecoderApp')
    if decoder!=load(root/'native/identity.json')['programs']['DecoderApp']:raise ValueError('changed decoder')
    for r in checks:
        name=r['name'];p=refs[name]
        record,path=verify(root/'fixed/v82'/name)
        if (int(p['frames'])!=32 or int(r['matched'])!=32 or r['enabled']!='0' or
            record['inputs']['version']!=82 or record['frames']!=32 or record['inputs']['decoder']!=decoder or
            record['inputs']['reference_receipt']!=p['reference'] or sha(path.parent/'ok.json')!=r['receipt'] or
            r['group']!=p['group'] or r['r82']!=p['r82'] or r['r82']!=record['outputs']['stream.bin']):
            raise ValueError('different frozen LB payload '+name)
    return dict(version=version,cases=len(refs),frames=len(refs)*32,identity=sha(folder/'identity.json'),
                points=sha(folder/'receiver.csv'),scope='Frozen decisions and R82 stream identity only')


def weight(x):
    return (6*x[0]+x[1]+x[2])/8


def mean(values):
    return sum(weight(x) for _,x in values)/len(values) if values else None


def summary(kind,values):
    groups={}
    for group in dict.fromkeys([*OFFICIAL[kind],PRIMARY[kind],OFFICIAL[kind]]):
        selected=[(c,x) for c,x in values if c in group]
        count=sum(c in group for c in validate_roster(kind).values())
        partial=mean(selected)
        groups[group]=dict(complete_sequences=len(selected),total_sequences=count,
            subset_weighted_pct=None if partial is None else float(partial),
            complete_mean_pct=float(partial) if len(selected)==count else None)
    return groups


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lb',type=Path,default=RESULTS/'r102_prefix/lb_with_cactus')
    p.add_argument('--ra',type=Path,default=RESULTS/'r109_contrast/checked17')
    p.add_argument('--version',choices=(109,114,122,123,126,131,136,142),type=int,default=109)
    p.add_argument('--frames',choices=(33,65),type=int,default=33)
    p.add_argument('--ra-extra',action='append',type=Path,default=[],help='Additional disjoint RA sequences of the same length')
    p.add_argument('--lb-receiver',type=Path,help='Check all LB payloads against the corresponding receiver run')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    base,l,lb,ld=panel(a.lb,'LB','R82',32)
    rows,r,ra,rd=join_ra(a.ra,a.ra_extra,'R'+str(a.version),a.frames)
    same=receiver(a.lb,a.lb_receiver,a.version) if a.lb_receiver else None
    ml=SIZES['LB']-len(l);mr=SIZES['RA']-len(r)
    witness=io.StringIO()
    for tag,table in enumerate((l,r)):
        for group,terms in table:
            print(1,tag,ord(group)-ord('A'),*(n for t in terms for n in (t.numerator,t.denominator)),file=witness)
    target=None
    if l and r:
        conditional=mean(l)
        target=SIZES['RA']*conditional-sum(weight(x) for _,x in r)
        print(2,ml,mr,conditional.numerator,conditional.denominator,target.numerator,target.denominator,file=witness)
    else:
        print(3,ml,mr,file=witness)
    a.out.mkdir(parents=True,exist_ok=True)
    proof=a.out/'exact.txt'
    publish_text(proof,witness.getvalue())
    result=subprocess.check_output(['lake','env','lean','--run','CheckPanelGap.lean',str(proof.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    if result!=f'completed_lb={len(l)} completed_ra={len(r)} conditional={str(bool(l and r)).lower()}':
        raise ValueError(result)
    write_csv(a.out/'coverage.csv',base+rows)
    if ld or rd:write_csv(a.out/'excluded_d.csv',ld+rd)
    report=dict(sources=dict(lb=lb,ra=ra),checked=result,proof=sha(proof),missing_lb=ml,missing_ra=mr,
       groups=dict(LB=summary('LB',l),RA=summary('RA',r)),excluded_d_points=len(ld)+len(rd),
       needed_ra_missing_mean_if_lb_mean_unchanged=float(target/mr) if mr and target is not None else None,
       scope='RA A/B/C, local C primary and B supplementary. LB B/C/E, local C/E primary. D reference only. Equal sequence weights. No missing curves imputed.')
    if same:report['lb_receiver']=same
    publish_text(a.out/'identity.json',json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':main()
