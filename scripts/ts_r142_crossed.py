#!/usr/bin/env python3
"""Two concurrent ordinary encodes per wave. Swap physical cores once, then verify sealed trajectories."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import time

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r142_macro import POINT,WORK
from ts_resource_watch import DEFAULT,records,bootid

ORDERS=(('candidate','control'),('control','candidate'))


def physical(c):
    root=Path(f'/sys/devices/system/cpu/cpu{c}/topology')
    return tuple(int((root/n).read_text()) for n in ('physical_package_id','core_id'))


def pair_ratio(group):
    # A and B are compared in both waves and on each physical core.
    # The square root cancels constant multiplicative core and wave effects.
    if len(group)!=4 or {x['wave'] for x in group}!={0,1}:raise ValueError('two complete waves required')
    if len({x['core'] for x in group})!=2:raise ValueError('two cores required')
    for key in ('wave','core'):
        if any({r['arm'] for r in group if r[key]==v}!={'candidate','control'} for v in {r[key] for r in group}):
            raise ValueError('unbalanced crossing')
    output={}
    for metric in ('cpu','wall'):
        vals={arm:[r[metric] for r in group if r['arm']==arm] for arm in ORDERS[0]}
        if any(t<=0 for row in vals.values() for t in row):raise ValueError('positive times required')
        output[metric+'_geometric_pct']=100*math.sqrt(math.prod(vals['candidate'])/math.prod(vals['control']))
        output[metric+'_total_pct']=100*sum(vals['candidate'])/sum(vals['control'])
    return output


def inside(c,argv):
    return ['taskset','-c',str(c),'python3','-B',*argv]


def bounds(timing,metric):
    """Use the binary64 timing inputs exactly. Percent bounds have a 1e-6 percentage point step."""
    x=[Fraction(v[metric]) for v in timing]
    if len(x)!=4 or min(x)<=0:raise ValueError('expected four positive measurements')
    den=math.lcm(*(v.denominator for v in x))
    a,b,c,d=[int(v*den) for v in x]
    low=math.isqrt(a*d*10**16//(b*c))
    ok=int(10000*a*d<10201*b*c)
    return (a,b,c,d,den,low,low+1,ok)


def phase_samples(samples,timing,wave):
    # The sampler stores the first four directory components. For
    # cross runs the fourth field identifies the clip, not the arm.
    # Separate core reuse by *monotonic* wave start, never by wall clock.
    starts=[min(r['launch_ns'] for r in timing if r['wave']==i) for i in (0,1)]
    if starts[1]<=max(r['launch_ns'] for r in timing if r['wave']==0):
        raise ValueError('overlapping launch records')
    return [s for s in samples if s['mono']*1e9>=starts[wave] and
            (wave==1 or s['mono']*1e9<starts[1])]


def run(folder,out,cores):
    if not set(cores)<=os.sched_getaffinity(0) or len(set(map(physical,cores)))!=2:
        raise ValueError('separate physical cores required')
    folder.mkdir(exist_ok=False,parents=True)
    out.mkdir(exist_ok=False,parents=True)
    machine=bootid()
    for wave,arms in enumerate(ORDERS):
        procs=[]
        for c,arm in zip(cores,arms,strict=True):
            base=folder/f'cpu{c}'
            argv=inside(c,['scripts/ts_r85_point.py',arm,'RA','BQMall','256','33','37','--bin',
                str(WORK/'native'),'--out',str(base)])
            if arm=='candidate':argv+=['--expect-version','142']
            record=dict(wave=wave,core=c,arm=arm,launch_ns=time.monotonic_ns())
            proc=subprocess.Popen(argv,cwd=ROOT)
            procs.append((record,proc))
        for rec,proc in procs:rec['exit']=proc.wait(timeout=2200)
        if any(rec['exit'] for rec,_ in procs):raise ValueError('failed encode')
        for rec,_ in procs:
            target=folder/f"cpu{rec['core']}"/POINT/rec['arm']
            m,path=verify(target)
            if (m['boot']!=machine or m['affinity']!=[rec['core']] or (path/'checkpoints').exists()
                or m['signature']['role']!=rec['arm']):raise ValueError('wrong execution')
            z=m['times']['encode']
            rec.update(cpu=z['cpu'],wall=z['wall'],receipt=sha(target/'ok.json'))
        publish_text(folder/f'wave{wave}.json',json.dumps([z for z,_ in procs],indent=2)+'\n')
        print('closed wave',wave,[(z['core'],z['arm'],z['cpu']) for z,_ in procs],flush=True)
    reconcile(folder,out,cores)


def reconcile(folder,out,cores):
    machine=bootid()
    timing=[]
    for wave,arms in enumerate(ORDERS):
        values=load(folder/f'wave{wave}.json')
        for c,arm,r in zip(cores,arms,values,strict=True):
            target=folder/f'cpu{c}'/POINT/arm
            m,path=verify(target)
            if ((r['wave'],r['core'],r['arm'],r['exit'])!=(wave,c,arm,0) or
                m['boot']!=machine or m['affinity']!=[c] or (path/'checkpoints').exists() or
                m['signature']['role']!=arm or r['receipt']!=sha(target/'ok.json') or
                any(r[k]!=m['times']['encode'][k] for k in ('cpu','wall'))):
                raise ValueError('unverified wave')
            timing.append(r)
    shared=None
    for c,expected in zip(cores,ORDERS,strict=True):
        dest=out/f'cpu{c}'
        argv=inside(c,['scripts/ts_r96_time.py',POINT,'--encode','--version','142','--programs',
                   str(WORK/'native'),'--work',str(folder/f'cpu{c}'),'--out',str(dest)])
        if not (dest/'identity.json').exists():
            subprocess.run(argv,cwd=ROOT,check=True,timeout=180)
        sig=load(dest/'identity.json')['checks'][POINT]
        common={k:sig[k] for k in ('boot','build','streams','revision')}
        if tuple(sig['order'])!=expected or sig['core']!=[c] or sig['boot']!=machine:raise ValueError('order or hardware')
        if shared is None:shared=common
        if shared!=common:raise ValueError('nonidentical streams or build')
        for rec in timing:
            if rec['core']==c and sig[rec['arm']]!=rec['receipt']:raise ValueError('changed stream receipt')
    samples=records(DEFAULT/machine/'samples.jsonl')
    overlap=[]
    processes=set()
    for wave in range(2):
        in_wave=[r for r in timing if r['wave']==wave]
        phase=phase_samples(samples,timing,wave)
        jobs=[]
        for rec in in_wave:
            job='/'.join((folder/f"cpu{rec['core']}"/POINT/rec['arm']).relative_to(ROOT/'runs').parts[:4])
            jobs.append(job)
            ids={pid for p in phase for pid,q in p['tasks'].items() if q['job']==job and q['kind']=='EncoderApp'}
            if len(ids)!=1 or processes&ids:raise ValueError('ambiguous load evidence')
            processes.update(ids)
            pid=next(iter(ids))
            group=[(p,p['tasks'][pid]) for p in phase if pid in p['tasks']]
            rec['process']=pid
            cpu=[q['cpu_pct'] for p,q in group if q.get('cpu_pct') is not None]
            if not cpu:raise ValueError('missing load samples')
            rec.update(samples=len(group),cpu_pct=statistics.median(cpu),
              peak_mib=max(q['peak_mib'] for p,q in group),min_available_mib=min(p['available_mib'] for p,q in group),
              max_encoders=max(p['encoders'] for p,q in group),compiler_samples=sum(p['compilers']>0 for p,q in group),
              decoder_samples=sum(p['decoders']>0 for p,q in group),image_samples=sum(bool(p['open_image_writers']) for p,q in group))
        together=[p for p in phase if set(jobs)<={q['job'] for q in p['tasks'].values() if q['kind']=='EncoderApp'}]
        if not together:raise ValueError('no simultaneous encoding samples')
        overlap.append(dict(wave=wave,paired_samples=len(together),launch_skew_ms=abs(in_wave[0]['launch_ns']-
            in_wave[1]['launch_ns'])/1e6,paired_cpu_ratio=100*next(x['cpu'] for x in in_wave if x['arm']=='candidate')/
            next(x['cpu'] for x in in_wave if x['arm']=='control')))
    result=pair_ratio(timing)
    witness=out/'exact.txt'
    inputs=[bounds(timing,metric) for metric in ('cpu','wall')]
    publish_text(witness,''.join(' '.join(map(str,r))+'\n' for r in inputs))
    cert=subprocess.check_output(['lake','env','lean','--run','CheckCrossedTime.lean',str(witness.resolve())],
                                 cwd=ROOT/'lean',text=True).strip()
    if cert!='metrics=2':raise ValueError('timing certificate')
    for metric,case in zip(('cpu','wall'),inputs,strict=True):
        if not case[5]-1e-6<=result[metric+'_geometric_pct']*10**6<=case[6]+1e-6:
            raise ValueError('floating point ratio')
        result[metric+'_under_101']=bool(case[7])
    write_csv(out/'pairs.csv',timing)
    report=dict(**shared,cores=cores,physical=[physical(c) for c in cores],case=POINT,overlap=overlap,**result,
        checked=cert,proof=sha(witness),checker=sha(ROOT/'lean/CheckCrossedTime.lean'),
        waves=[sha(folder/f'wave{i}.json') for i in (0,1)],reader=sha(Path(__file__)),
        launcher=sha(folder/'launcher.py') if (folder/'launcher.py').exists() else sha(Path(__file__)),
        scope='Current vs R142. Two simultaneous waves, roles swapped once. Constant multiplicative wave and core effects cancel in the geometric ratio. Not a statistical confidence interval.')
    publish_text(out/'identity.json',json.dumps(report,indent=2)+'\n')
    print(result,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--cores',nargs=2,type=int,required=True)
    p.add_argument('--reconcile',action='store_true',help='only verify both sealed waves, no new encodes')
    a=p.parse_args()
    (reconcile if a.reconcile else run)(a.work.resolve(),a.out.resolve(),a.cores)
