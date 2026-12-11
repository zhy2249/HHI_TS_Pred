#!/usr/bin/env python3
"""Attribute actual file bits across delayed signs, residual gates, unaffected bins, arithmetic flush, SPS and escapes."""
import argparse
import collections
import csv
import json
import os
import subprocess
from decimal import Decimal,localcontext,ROUND_HALF_UP
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r48_wire import compile_probe
from ts_wire_replay import run_case

SCOPE=('delayed_sign','TS_levels','ordinary_Y','ordinary_CbCr','CBF','skip','other_regular','bypass','termination','alignment')
B=32768


def aggregate(work,n,frames,items,finals,table):
    native_rows=list(csv.DictReader((work/n/'m28_picture_bits.csv').open()))
    if len(native_rows)!=frames:raise ValueError('wrong number of actual access units')
    detail=[];account=[];cert=[]
    for i,native in enumerate(native_rows):
        stat=[[items.get((i,a,f),[0]*6) for f in range(10)] for a in (0,28)]
        for a,arm in enumerate((0,28)):
            written,range_,length,start,stop=finals[i,arm];v=stat[a]
            if sum(r[1] for r in v)!=written or sum(r[3] for r in v)!=B*written+start-stop or len((work/n/f'segment_{i:06}_m{arm}.bin').read_bytes())!=length:
                raise ValueError('independent native clock/price verification failed')
            if start!=table[510] or stop!=table[range_]:raise ValueError('wrong actual arithmetic endpoints')
        totals=[0,0,0];shifts=[]
        for f,(x,y) in enumerate(zip(*stat)):
            if x[0]!=y[0]:raise ValueError('semantic event count changed within fixed-syntax class')
            k,frac,info=(y[j]-x[j] for j in (1,2,3));shifts.append(k)
            for j,z in enumerate((k,frac,info)):totals[j]+=z
            detail.append(dict(name=n,poc=i,family=SCOPE[f],events=x[0],anchor_virtual=x[1],candidate_virtual=y[1],virtual_delta=k,
                native_frac_delta=frac,exact_interval_delta=info,price_to_interval_bits=(info-frac)/B,anchor_short_range=x[4],candidate_short_range=y[4],
                anchor_min_range=x[5],candidate_min_range=y[5]))
        old,new=finals[i,0],finals[i,28];raw=8*(new[2]-old[2]);flush=raw-totals[0]
        if old[1]!=new[1] or totals[2]!=B*totals[0]:raise ValueError('different normalized end or nonclosing range sum')
        vcl=int(native['vcl_delta']);header=int(native['sps_delta']);esc=vcl-raw;delta=int(native['test_bits'])-int(native['anchor_bits'])
        if delta!=sum(shifts)+flush+esc+header:raise ValueError('physical per-picture file delta does not close')
        account.append(dict(name=n,poc=i,anchor_bits=int(native['anchor_bits']),native_frac_bits=totals[1]/B,
            interval_bits=totals[2]/B,virtual_bits=totals[0],flush_alignment=flush,escape=esc,sps=header,file_delta_bits=delta,
            local_to_file_error_bits=delta-totals[1]/B))
        cert.append(' '.join(map(str,[delta,flush,esc,header,totals[2],*shifts])))
    return detail,account,cert


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='*');p.add_argument('--capture',nargs='*',default=[])
    p.add_argument('--version',type=int,choices=(69,72),default=69);p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);fs=ROOT/'docs/experiments/results'
    for k,env in [('r61_temporal','HHI_R61_TABLE'),('r62_zero','HHI_R62_TABLE')]:
        d=fs/k/'development';t=d/'table.txt'
        if sha(t)!=json.loads((d/'frozen.json').read_text())['table']:raise ValueError('wrong normative table')
        os.environ[env]=str(t)
    profile='joint_online' if a.version==69 else 'joint_reduced'
    if not (w/'DecoderApp').exists():compile_probe(a.build.resolve(),w,profile,compact=True,account=True)
    decoder=ROOT/f'runs/ts_r{a.version}/native_v1/DecoderApp';detail=[];pictures=[];points=[];groups=[];ids=[]
    cases=[]
    for n in a.names:
        dr=folder(n);reference=read_arm(dr,'reference');prev=ROOT/f'runs/ts_r{a.version}/wire'/n/'wire_m28.bin'
        cases.append((n,dr,reference,prev))
    for n in a.capture:
        dr=ROOT/'runs/ts_r76'/n;m=json.loads((dr/'ok.json').read_text());data=dr/m['attempt']
        if any(sha(data/k)!=v for k,v in m['files'].items()):raise ValueError('changed original captured state')
        prev=ROOT/'runs/ts_r76'/f'wire_{a.version}_compact'/n/'wire_m28.bin'
        if not prev.exists():prev=ROOT/'runs/ts_r76'/f'wire_{a.version}'/n/'wire_m28.bin'
        cases.append((n,dr,({'signature':m['identity']},data),prev))
    for n,dr,ref,prev in cases:
        wire=run_case(w,out,dr,decoder,policies=(0,28),profile=profile,reference=ref)
        if sha(prev)!=wire[1]['stream_sha']:raise ValueError('instrumentation changed committed bytes')
        tr=w/n/'trace.log';items={};finals={};samples=[];table=None
        for ln in tr.read_text().splitlines():
            if ln.startswith('R78_P '):
                i,arm,f,*v=map(int,ln.split()[1:])
                if len(v)!=6 or (i,arm,f) in items:raise ValueError('incorrect class accounting')
                items[i,arm,f]=v
            elif ln.startswith('R78_END '):
                i,arm,*v=map(int,ln.split()[1:]);finals[i,arm]=v
            elif ln.startswith('R78_LOG '):
                table=list(map(int,ln.split()[1:]))
            elif ln.startswith('R78_V '):samples.append(ln[6:])
        if not table or len(table)!=513:raise ValueError('missing dyadic width table')
        with localcontext() as ctx:
            ctx.prec=70;unit=Decimal(2).ln()
            for j in range(1,513):
                predicted=int((Decimal(j).ln()*B/unit).to_integral_value(rounding=ROUND_HALF_UP))
                if table[j]!=predicted:raise ValueError('unverified integer log price')
        frames=int(wire[0]['segments']);d,acc,cert=aggregate(w,n,frames,items,finals,table);detail+=d;pictures+=acc
        tf=w/n/'potential.txt';wf=w/n/'real_ranges.txt';pf=w/n/'exact_files.txt'
        publish(tf,' '.join(map(str,table))+'\n');publish(wf,'\n'.join(samples)+'\n');publish(pf,'\n'.join(cert)+'\n')
        proof=subprocess.check_output(['lake','env','lean','--run','CheckArithmeticCost.lean',str(tf),str(wf),str(pf)],cwd=ROOT/'lean',text=True).strip()
        intervals=[(0,frames)]+([(j,min(j+32,frames)) for j in range(0,frames,32)] if frames>32 else [])
        for start,end in intervals:
            p1=acc[start:end]
            keys=('anchor_bits','native_frac_bits','interval_bits','virtual_bits','flush_alignment','escape','sps','file_delta_bits','local_to_file_error_bits')
            summed={k:sum(v[k] for v in p1) for k in keys}
            points.append(dict(name=n,first=start,end=end,**summed,J_pct=100*summed['file_delta_bits']/summed['anchor_bits']))
            for f in SCOPE:
                vals=[v for v in d if start<=v['poc']<end and v['family']==f]
                sums={k:sum(v[k] for v in vals) for k in ('events','virtual_delta','native_frac_delta','exact_interval_delta','anchor_short_range','candidate_short_range')}
                mins=[v['anchor_min_range'] for v in vals if v['events']]
                groups.append(dict(name=n,first=start,end=end,family=f,**sums,min_native_range=min(mins) if mins else 0))
        ids.append(dict(name=n,version=a.version,reference=wire[0]['stream_sha'],actual=wire[1]['stream_sha'],native_decoder=sha(decoder),
            mirror=sha(w/'DecoderApp'),trace=sha(tr),lean=proof))
    write_csv(out/'events_by_picture.csv',detail);write_csv(out/'access_units.csv',pictures);write_csv(out/'points.csv',points);write_csv(out/'classes.csv',groups)
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
