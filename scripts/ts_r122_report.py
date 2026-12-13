#!/usr/bin/env python3
"""Audit R122 against actual R114 support states. Verify the receiver, full rate accounting and shared-quality curves."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
import statistics
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_report import audit
from ts_r122_shift import raw,events,records,INPUT,TRAIN,PRICE,MANTISSA,group
from ts_r122_observe import WORK
from ts_target_scope import role
from ts_observer_sources import original_inputs

RESULTS=ROOT/'docs/experiments/results'
PRIOR=ROOT/'runs/ts_r114'
SHAPE=RESULTS/'r121_shape/c9'
SHIFT=RESULTS/'r122_shift/c9'


def parameters(fp):
    a=load(SHAPE/'identity.json');b=load(SHIFT/'identity.json')
    if a['training']!=b['training'] or a['training']!=list(TRAIN):
        raise ValueError('wrong development cohort')
    for i in MANTISSA:print(0,i,file=fp)
    for x,y in PRICE:print(1,x,y,file=fp)
    for m in a['models']:print(2,*m['constant'],file=fp)
    for k in b['slopes']:print(3,k,file=fp)


def compare(name,fp):
    old,_=verify(PRIOR/'fixed/v114'/name)
    before=PRIOR/'fixed/v114'/name/'ok.json'
    signed,folder=verify(WORK/'fixed/v122'/name)
    original,_=verify(INPUT/'level_mix'/name)
    if signed['inputs']['source']!=old['inputs']['source'] or original['inputs']['source']!=sha(before):
        raise ValueError('incompatible R114 source')
    data,receipt=raw(name)
    stream=records(gzip.decompress((folder/'events.gz').read_bytes()).decode())
    sums=Counter();pics=defaultdict(Counter)
    print(4,file=fp)
    for (e,i,exposure,_,_),live in zip(events(data),stream,strict=True):
        poc,serial,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,prev,ci,tid,merge,f,k,j,y,b,d=e
        pp,cc,seen,g,x,base,child,level,row,symbol,score,sw,sh,ww,hh=live
        if (pp,cc,seen,g,x,base,level,symbol,ww,hh)!=(poc,c,prior,i,exposure,j,b,y,w,h):
            raise ValueError(f'R122 input {live} disagrees with {e}')
        print(5,poc,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,f,k,j,y,b,g,x,child,row,score+2**63,sw,sh,file=fp)
        change=PRICE[row][y]-PRICE[j][y]
        metrics=dict(events=1,changed=int(row!=j),good=int(change<0),bad=int(change>0),base=PRICE[j][y],
                    level=d,area=change-d,delta=change,**{('I' if g>=10 else 'other' if g>=5 else 'intra'):change})
        pics[poc].update(metrics);sums.update(metrics)
    if not sums['events'] or sums['level']!=original['amount'] or signed['delta_q15']-old['delta_q15']!=sums['delta']:
        raise ValueError('incomplete Q15 coverage')
    with (SHIFT/'points.csv').open() as f:
        trained=next((x for x in csv.DictReader(f) if x['name']==name),None)
    if trained and (trained['receipt']!=receipt or int(trained['fixed'])!=sums['delta']):
        raise ValueError('R122 differs from the preimplementation estimate')
    return sums,pics,receipt


def read_packets(work,version,name):
    _,path=verify(work/'fixed'/f'v{version}'/name)
    with (path/'pictures.csv').open() as fp:
        return {int(r['poc']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)}


def report(names,out):
    if len(names)!=len(set(names)):raise ValueError('duplicate point')
    native=load(WORK/'native/identity.json')
    mirror=load(WORK/'fixed/mirror/build.json')
    if native['tree']!=mirror['tree']:raise ValueError('build mismatch')
    original_inputs(mirror['hashes'],'ecbe10445ebea31573f6bb12b17b5144e33f44cc',
             ['source/Lib/CommonLib/TsExposure.h','source/Lib/CommonLib/TsTemporal.h','scripts/ts_r96_fixed.py'])
    points=[];families=[];knots=[];receipts={};comparisons=[];pictures=[];witness=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'events'
        with trace.open('x') as fp:
            parameters(fp)
            for name in names:
                ref,origin=verify(AREA/'points'/name/'reference')
                s=ref['signature'];n=s['frames']
                if s['configuration']!='RA' or n not in (33,65) or role('RA',s['sequence']) not in ('primary','supplementary'):
                    raise ValueError('local B and C only')
                fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',next(Path(k) for k in s['inputs']
                    if k.endswith('/'+s['sequence']+'.cfg')).read_text(),re.M)[1])
                _,obs=check_log(origin/'encode.log',n,False,False)
                actual,yuv=quality(origin,n,obs)
                scale=fps/(1000*n);current=ref['vcl_log_bits']*scale
                if abs(actual-current)>0.000051:raise ValueError('anchor rate')
                knot=dict(sequence=s['sequence'],start=s['start'],frames=n,qp=s['qp'],**yuv,Current=current)
                receipts[name]={}
                for v in (82,114,122):
                    use=PRIOR if v==82 else WORK
                    r,lines,meta=audit(name,v,use/'fixed',use/'native/DecoderApp')
                    if v==114:
                        old,_=verify(PRIOR/'fixed/v114'/name)
                        if meta['bitstream']!=old['outputs']['stream.bin']:raise ValueError('R114 compatibility')
                    points.append(dict(**r,scope=role('RA',s['sequence'])))
                    families+=lines;receipts[name][v]=meta
                    knot[f'R{v}']=current+r['total']*scale
                    knot[f'R{v}pred']=current+r['predicted_bits']*scale
                knots.append(knot)
                sums,pics,receipt=compare(name,fp)
                a=read_packets(WORK,114,name);b=read_packets(WORK,122,name)
                if list(a)!=list(b) or len(a)!=n or set(pics)-set(a):raise ValueError('POC mismatch')
                diff=Counter()
                for poc,base in a.items():
                    delta={k:b[poc][k]-base[k] for k in ('renorm','flush','escape','sps','total')}
                    if (b[poc]['frac_q15']-base['frac_q15']!=pics[poc]['delta'] or
                        delta['total']!=sum(delta[k] for k in ('renorm','flush','escape','sps'))):
                        raise ValueError('nonlocal cost drift')
                    diff.update(delta)
                    pictures.append(dict(name=name,poc=poc,events=pics[poc]['events'],q15=pics[poc]['delta'],**delta))
                comparisons.append(dict(name=name,training=int(name in TRAIN),source=receipt,
                        **{k:sums[k] for k in ('events','changed','good','bad','base','level','area','delta','I','intra','other')},**diff))
                print(name,'vs R114',round(sums['delta']/32768,2),diff['total'],flush=True)
        proof=sha(trace)
        status=subprocess.check_output(['lake','env','lean','--run','CheckExposureLive.lean',str(trace)],
                                      cwd=ROOT/'lean',text=True).strip()
        events_n,level,total=(sum(r[k] for r in comparisons) for k in ('events','level','delta'))
        if status!=f'events={events_n} level={level} total={total}':raise ValueError(status)
    groups=list(curves(knots,witness,tuple(f'R{v}{s}' for v in (82,114,122) for s in ('pred',''))))
    errors=[abs(x['error_pp']) for x in points if x['version']==122]
    meta=dict(receipts=receipts,checked=status,proof=proof,checker=sha(ROOT/'lean/CheckExposureLive.lean'),
          native=sha(WORK/'native/identity.json'),observer=sha(WORK/'fixed/mirror/build.json'),
          preimplementation=[sha(p/'identity.json') for p in (SHAPE,SHIFT)],
          mean_abs_error_pp=statistics.mean(errors),max_abs_error_pp=max(errors),
          scope='Recoded Current at fixed decisions and validated decodes. Normal encoder matches marked explicitly.')
    out.mkdir(parents=True,exist_ok=True)
    if groups:
        exact=out/'exact.txt'
        publish_text(exact,'\n'.join(witness)+'\n')
        result=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(exact.resolve())],
                                       cwd=ROOT/'lean',text=True).strip()
        if result!=f'shared_quality_PCHIP_curves={3*len(groups)}':raise ValueError(result)
        write_csv(out/'curves.csv',groups)
        meta.update(integrals=result,exact=sha(exact))
    for key,values in [('points',points),('knots',knots),('families',families),('paired',comparisons),('pictures',pictures)]:
        write_csv(out/(key+'.csv'),values)
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    report(a.names,a.out.resolve())
