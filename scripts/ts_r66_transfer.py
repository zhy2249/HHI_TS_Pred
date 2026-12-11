#!/usr/bin/env python3
"""Evaluate fixed-reconstruction bytes on held temporal blocks and project finite GOP scenarios."""
import argparse
import csv
import itertools
import json
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder

PERIOD=8
START=9


def observed(w,n):
    receipt,base=read_arm(folder(n),'reference');sig=receipt['signature'];frames=sig['frames']
    md,rd=check_log(base/'encode.log',frames,False,False)
    p=w/n/'m28_picture_bits.csv'
    data=[(int(v['anchor_bits']),int(v['test_bits'])-int(v['anchor_bits'])) for v in csv.DictReader(p.open())]
    raw=base/'stream.bin';new=w/n/'wire_m28.bin'
    if [r[0] for r in data]!=[int(rd[i][0]) for i in range(frames)] or sum(r[1] for r in data)!=8*(new.stat().st_size-raw.stat().st_size) or sha(w/n/'wire_m0.bin')!=sha(raw):
        raise ValueError('invalid temporal rate identity')
    cfg=next(Path(k) for k in sig['identity'] if k.endswith('/'+sig['sequence']+'.cfg'))
    target=int(next(v.split(':')[1].split('#')[0].strip() for v in cfg.read_text().splitlines() if v.startswith('FramesToBeEncoded')))
    return data,target,dict(source=sha(raw),stream=sha(new),pictures=sha(p),md5=md)


def total(values):return tuple(sum(v[j] for v in values) for j in (0,1))


def forecast(data,end,target):
    steady=data[START:end];init=total(data[:end]);c=range(PERIOD)
    cycles=[steady[i:i+PERIOD] for i in range(0,len(steady)-PERIOD+1,PERIOD)]
    if not cycles:raise ValueError('no complete steady calibration cycle')
    phase=[total(steady[j::PERIOD]) for j in c];count=[len(steady[j::PERIOD]) for j in c]
    pred=list(init)
    by_block={}
    for i in range(end,target):by_block.setdefault((i-START)//PERIOD,[]).append((i-START)%PERIOD)
    patterns={}
    for phases in by_block.values():
        for j in phases:
            for a in (0,1):pred[a]+=phase[j][a]/count[j]
        t=tuple(phases);patterns[t]=patterns.get(t,0)+1
    # A linear-fractional rate on a convex set takes its extrema at vertices.
    # Identical complete GOP lengths can choose a common extremal vector.
    bounds=[]
    for vertices in itertools.product(range(len(cycles)),repeat=len(patterns)):
        v=list(init)
        for (ph,m),b in zip(patterns.items(),vertices):
            for a in (0,1):v[a]+=m*sum(cycles[b][j][a] for j in ph)
        bounds.append(100*v[1]/v[0])
    return pred,min(bounds),max(bounds),len(cycles)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r66/wire')
    p.add_argument('--out',type=Path,required=True);p.add_argument('--checked',type=Path,nargs='+',required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);checks={}
    for dr in a.checked:
        for v in csv.DictReader((dr/'checked.csv').open()):
            if int(v['mask'])==28:checks[v['name']]=v
    points=[];hold=[];ids=[];all_data={}
    for n in a.names:
        data,H,m=observed(a.wire,n);n0=len(data);v=checks[n]
        if m['stream']!=v['stream'] or int(v['decoded_pics'])!=n0:raise ValueError('missing independent decoder receipt')
        all_data[n]=data;ids.append(dict(name=n,source=m['source'],stream=m['stream'],pictures=m['pictures']))
        r,d=total(data);p0,lo,hi,k=forecast(data,n0,H)
        points.append(dict(name=n,measured_frames=n0,sequence_frames=H,measured_rate_pct=100*d/r,
            projected_anchor_bits=p0[0],projected_delta_bits=p0[1],projected_pct=100*p0[1]/p0[0],
            conditional_low_pct=lo,conditional_high_pct=hi,observed_complete_steady_GOPs=k))
        for end in range(START+PERIOD,n0,PERIOD):
            finish=min(n0,end+PERIOD);pr,l,h,cs=forecast(data,end,finish);r0,d0=total(data[:end]);rt,dt=total(data[:finish])
            actual=100*(dt-d0)/(rt-r0);projected=100*(pr[1]-d0)/(pr[0]-r0)
            hold.append(dict(name=n,calibration_frames=end,test_from=end,test_end=finish,tested_pics=finish-end,complete_steady_GOPs=cs,
                measured_only_test_pct=actual,predicted_only_test_pct=projected,error_percentage_points=projected-actual,
                predicted_total_pct=100*pr[1]/pr[0],observed_total_pct=100*dt/rt,low=l,high=h,inside_conditional_envelope=int(l-1e-10<=100*dt/rt<=h+1e-10)))
    transfers=[]
    for src,d1 in all_data.items():
        from_name=src.split('_s')[0];q=src.split('_q')[1].split('_')[0]
        for dst,d2 in all_data.items():
            if src==dst or dst.split('_s')[0]!=from_name or dst.split('_q')[1].split('_')[0]!=q:continue
            # For longer runs with the same offset require identical measured startup pictures
            # separately; the arithmetic sign of subsequent GOPs remains an empirical question.
            same_start=src.split('_q')[0]==dst.split('_q')[0]
            if same_start and len(d1)>=len(d2):continue
            start=min(32,len(d1)) if same_start else START
            if start>=len(d2):continue
            training=d1[START:min(32,len(d1))];phase=[total(training[j::8]) for j in range(8)];rp=dp=0.
            for i in range(start,len(d2)):
                j=(i-START)%8;items=len(training[j::8]);rp+=phase[j][0]/items;dp+=phase[j][1]/items
            rr,dd=total(d2[start:]);transfers.append(dict(calibration=src,test=dst,first_poc=start,frames=len(d2)-start,
                identical_first32=int(d1[:32]==d2[:32]) if same_start else '',actual_bits=rr,delta_bits=dd,actual_pct=100*dd/rr,
                predicted_pct=100*dp/rp,error_percentage_points=100*dp/rp-100*dd/rr))
    write_csv(out/'points.csv',points);write_csv(out/'withheld_gops.csv',hold)
    if transfers:write_csv(out/'time_transfers.csv',transfers)
    publish(out/'identity.json',json.dumps(dict(scope='conditional timing transfer of unchanged reconstruction; unmeasured content may lie outside observed envelopes',inputs=ids),indent=2)+'\n')


if __name__=='__main__':main()
