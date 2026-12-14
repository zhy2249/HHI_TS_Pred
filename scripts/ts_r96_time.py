#!/usr/bin/env python3
"""Ordinary same-build paired timing against a confirmed Current picture and stream sequence."""
import argparse
import json
import os
from pathlib import Path
import statistics

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,git,sha
from ts_r82_speed import compare
from ts_r85_point import load,verify,require_profile
from ts_r85_verify import paired
from ts_r96_fixed import WORK
from ts_resource_watch import bootid


def inputs(name,programs,version):
    ref,original,sig,pics,rd=paired(name,'reference')
    root=WORK if version==92 else ROOT/f'runs/ts_r{max(102,version)}/fixed'
    fixed,path=verify(root/f'v{version}'/name)
    meta=load(programs/'identity.json')
    if (meta['audit'] or meta['tree']!=git('rev-parse',meta['revision']+':source') or
        any(sha(programs/k)!=meta['programs'][k] for k in ('EncoderApp','DecoderApp'))):
        raise ValueError('ordinary executables required')
    if (fixed['inputs']['reference_receipt']!=sha(original.parent/'ok.json') or
        fixed['inputs']['version']!=version or fixed['inputs']['source']!=ref['outputs']['stream.bin'] or
        check_log(path/'decode.log',sig['frames'],True,True)[0]!=pics):
        raise ValueError('inconsistent direct replay')
    return original,path,sig,pics,rd,meta


def benchmark(name,programs,work,encode,version=92):
    base,wire,sig,expected,rd,meta=inputs(name,programs,version)
    dest=work/name
    dest.mkdir(exist_ok=True,parents=True)
    ab=('control','candidate')
    ba=ab[::-1]
    paths=dict(control=base/'stream.bin',candidate=wire/'stream.bin')
    ids=dict(core=sorted(os.sched_getaffinity(0)),boot=bootid(),build=sha(programs/'identity.json'),
             streams={k:sha(v) for k,v in paths.items()},revision=meta['revision'])
    rows=[]
    if encode:
        for label in ab:
            m,p=verify(dest/label)
            s=m['signature']
            pics,test=check_log(p/'encode.log',sig['frames'],False,True)
            if (any(s[k]!=v for k,v in sig.items()) or m['affinity']!=ids['core'] or m['boot']!=ids['boot']
                or s['programs']!=meta['programs'] or s['tree']!=meta['tree'] or s['role']!=label
                or (p/'checkpoints').exists() or m['outputs']['stream.bin']!=ids['streams'][label]
                or pics!=expected or check_log(p/'decode.log',sig['frames'],True,True)[0]!=pics
                or any(test[i][1:]!=rd[i][1:] for i in rd)):
                raise ValueError('timing arms incompatible or bytes/trajectory differ')
            if label=='candidate':require_profile(p,'RA',version)
            if label=='control' and s.get('encoder_env')!={'TS_R82_MODE':'0'}:
                raise ValueError('wrong control')
            ids[label]=sha(dest/label/'ok.json')
            rows.append(dict(name=name,frames=len(pics),block=0,arm=label,
                             cpu=m['times']['encode']['cpu'],wall=m['times']['encode']['wall'],
                             boot=ids['boot'],start_ns=(p/'plan.json').stat().st_mtime_ns))
        rows.sort(key=lambda r:r['start_ns'])
        ids['order']=[r['arm'] for r in rows]
    else:
        orders=[ab,ab,ba,ba,ab,ba,ab,ab,ba]
        ids['order']=orders
        publish_text(dest/'identity.json',json.dumps(ids,indent=2)+'\n')
        arms={k:(programs/'DecoderApp',f,'r82' if k=='candidate' else 'current',True) for k,f in paths.items()}
        rows=compare(name,expected,arms,work,orders)
        for i,order in enumerate(orders):
            block=dest/str(i)
            m=load(block/'checked.json')
            if m['boot']!=ids['boot']:raise ValueError('cross-boot decoder comparison')
            for label in order:
                log=block/m['attempt']/(label+'.log')
                if f'TS R{version} decoder compiled=1 enabled={int(label=="candidate")}' not in log.read_text():
                    raise ValueError('wrong temporal profile')
    grouped={}
    for r in rows:grouped.setdefault(r['block'],{})[r['arm']]=r['cpu']
    ratios=[100*g['candidate']/g['control'] for g in grouped.values()]
    current=sum(g['control'] for g in grouped.values())
    test=sum(g['candidate'] for g in grouped.values())
    result=dict(name=name,frames=len(expected),pairs=len(grouped),control_s=current,candidate_s=test,
                ratio=100*test/current,median=statistics.median(ratios),wins=sum(t<100 for t in ratios))
    print(name,round(result['ratio'],3),result['wins'],flush=True)
    return ids,rows,result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--programs',type=Path,default=ROOT/'runs/ts_r95/native')
    p.add_argument('--version',type=int,default=92,choices=(92,100,102,109,114,122,123,126,131,136,142))
    p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--encode',action='store_true',help='verify prior normal ts_r85_point receipts')
    a=p.parse_args()
    if len(a.names)!=len(set(a.names)) or len(os.sched_getaffinity(0))!=1:
        p.error('pin a single CPU and use distinct cases')
    sources={};rows=[];points=[]
    for n in a.names:
        sources[n],data,point=benchmark(n,a.programs.resolve(),a.work.resolve(),a.encode,a.version)
        points.append(point);rows.extend(data)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',points)
    write_csv(a.out/'pairs.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(encode=a.encode,checks=sources),indent=2)+'\n')
