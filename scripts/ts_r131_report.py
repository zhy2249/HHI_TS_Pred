#!/usr/bin/env python3
"""Check the new signalled R131 syntax, conditional state sequence, matched raw R126 and arithmetic ledger."""
import argparse
from collections import Counter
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
from ts_r85_fit import PRICE
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_report import audit
from ts_r99_prefix import records
from ts_r122_report import PRIOR,RESULTS,read_packets
from ts_r123_observe import WORK as R123
from ts_r126_observe import WORK as R126
from ts_r131_build import WORK as PROBE
from ts_r131_observe import WORK
from ts_r131_wire import frozen,measure
from ts_target_scope import role
from ts_observer_sources import original_inputs

COHORT=RESULTS/'r131_scale/wire_13'
MODEL=RESULTS/'r131_scale/phase/identity.json'


def compare(name,signed,totals,fp,models,registered):
    old,base=verify(R126/'fixed/v126'/name)
    back,again=verify(WORK/'fixed/v126'/name)
    live,body=verify(WORK/'fixed/v131'/name)
    if (signed[126]['bitstream']!=old['outputs']['stream.bin'] or
        any(t['inputs']['source']!=old['inputs']['source'] for t in (live,back))):
        raise ValueError('different Current or R126 stream')
    for f in ('events.gz','survival.gz','neighbours.gz'):
        expected=gzip.decompress((base/f).read_bytes())
        if any(gzip.decompress((a/f).read_bytes())!=expected for a in (again,body)):
            raise ValueError('prior support states changed')
    point,text,_=measure(name,PROBE,*models,'per_quiet')
    receipt=point['receipt']
    if name in registered and registered[name]!=receipt:raise ValueError('different signed intervention')
    oracle,path=verify(PROBE/'per_quiet'/name)
    if oracle['inputs']['source']!=sha(base.parent/'ok.json'):raise ValueError('wrong R126 input')
    if gzip.decompress((body/'footprint.gz').read_bytes())!=text.encode():
        raise ValueError('different endpoint state or charge')
    signed[131]['prior']=sha(base.parent/'ok.json')
    signed[131]['oracle']=receipt
    stats=Counter();per=Counter()
    print(2,file=fp)
    for row in records(text):
        poc,tid,ctx,x,y,w,h,d,l,r,g,k,b,weight,moment,j,bit,q,fee=row
        print(3,*row,file=fp)
        count=2-l-r if d else 0
        stats.update(events=1,changed=int(q!=j),good=int(fee<0),bad=int(fee>0),
                     delta=fee,**{('other','one_quiet','two_quiet')[count]:fee})
        per[poc]+=fee
    if stats['delta']!=oracle['amount'] or live['delta_q15']-old['delta_q15']!=oracle['amount']:
        raise ValueError('unexplained prices')
    previous=read_packets(R126,126,name)
    active=read_packets(WORK,131,name)
    with (path/'pictures.csv').open() as f:
        actual={int(r['poc']):r for r in csv.DictReader(f)}
    if list(previous)!=list(active) or list(active)!=list(actual) or set(per)-set(active):
        raise ValueError('picture order')
    pictures=[]
    for poc,row in active.items():
        d={k:row[k]-previous[poc][k] for k in ('frac_q15','renorm','flush','escape','sps','total')}
        if (d['frac_q15']!=per[poc] or any(d[k]!=int(actual[poc][k]) for k in ('renorm','flush','escape'))
            or d['total']!=int(actual[poc]['total'])+d['sps']):
            raise ValueError('per-picture comparison')
        pictures.append(dict(name=name,poc=poc,**d))
    for k in ('renorm','flush','escape','sps','total'):
        stats[k]=totals[131][k]-totals[126][k]
        if stats[k]!=sum(p[k] for p in pictures):raise ValueError('file total')
    return dict(name=name,known=int(name in registered),source=receipt,
          **{k:stats[k] for k in ('events','changed','good','bad','delta','other','one_quiet','two_quiet',
                                   'renorm','flush','escape','sps','total')}),pictures


def report(names,out):
    if len(names)!=len(set(names)):raise ValueError('duplicate case')
    native=load(WORK/'native/identity.json')
    build=load(WORK/'fixed/mirror/build.json')
    if native['tree']!=build['tree']:
        raise ValueError('source or build changed')
    original_inputs(build['hashes'],'3ca7d67',
        ['scripts/ts_r96_fixed.py','source/Lib/CommonLib/TsTemporal.h','source/Lib/CommonLib/TsExposure.h',
         'source/Lib/CommonLib/TsBracketOdds.h','source/Lib/CommonLib/TsTemporalHistory.h'])
    with (COHORT/'points.csv').open() as f:
        registered={r['name']:r['receipt'] for r in csv.DictReader(f) if r['arm']=='per_quiet'}
    models=frozen()
    if (models[1]!=load(COHORT/'identity.json')['params'] or
        load(MODEL)['checker']!=sha(ROOT/'lean/CheckEndpointScale.lean')):
        raise ValueError('different parameters')
    receipts={};points=[];knots=[];pairs=[];pics=[];witness=[]
    windows=set()
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'states'
        with trace.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            print(1,*load(MODEL)['parameters'][3],file=fp)
            for name in names:
                ref,origin=verify(AREA/'points'/name/'reference')
                s=ref['signature'];n=s['frames']
                windows.add(n)
                if (s['configuration']!='RA' or n not in (33,65) or len(windows)!=1 or
                    role('RA',s['sequence']) not in ('primary','supplementary')):
                    raise ValueError('one length at a time, local RA B/C only')
                cfg=next(Path(k) for k in s['inputs'] if k.endswith('/'+s['sequence']+'.cfg'))
                fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cfg.read_text(),re.M)[1])
                _,rd=check_log(origin/'encode.log',n,False,False)
                rate,yuv=quality(origin,n,rd);scale=fps/(1000*n);current=ref['vcl_log_bits']*scale
                if abs(rate-current)>0.000051:raise ValueError('anchor rate')
                knot=dict(sequence=s['sequence'],start=s['start'],frames=n,qp=s['qp'],**yuv,Current=current)
                signed={};totals={}
                for v,root in ((82,PRIOR),(122,R123),(123,R126),(126,WORK),(131,WORK)):
                    r,_,proof=audit(name,v,root/'fixed',root/'native/DecoderApp')
                    signed[v]=proof;totals[v]=r
                    points.append(dict(**r,scope=role('RA',s['sequence'])))
                    knot[f'R{v}']=current+scale*r['total']
                    knot[f'R{v}pred']=current+scale*r['predicted_bits']
                pair,packets=compare(name,signed,totals,fp,models,registered)
                pairs.append(pair);pics+=packets;knots.append(knot);receipts[name]=signed
                print(name,'vs R126',round(pair['delta']/32768,2),pair['total'],flush=True)
        status=subprocess.check_output(['lake','env','lean','--run','CheckEndpointLive.lean',str(trace)],
                                      cwd=ROOT/'lean',text=True).strip()
        count,changed,charge=[sum(r[key] for r in pairs) for key in ('events','changed','delta')]
        if status!=f'n={count} changed={changed} delta={charge}':raise ValueError(status)
        digest=sha(trace)
    groups=list(curves(knots,witness,tuple(f'R{v}{x}' for v in (82,122,123,126,131) for x in ('pred',''))))
    errors=[abs(r['error_pp']) for r in points if r['version']==131]
    meta=dict(receipts=receipts,model=sha(MODEL),checked=status,proof=digest,
              checker=sha(ROOT/'lean/CheckEndpointLive.lean'),precheck=sha(COHORT/'identity.json'),
              native=sha(WORK/'native/identity.json'),mirror=sha(WORK/'fixed/mirror/build.json'),
              mean_abs_error_pp=statistics.mean(errors),max_abs_error_pp=max(errors),
              scope='Independent decoder on frozen Current decisions vs separate R126 arithmetic. Normal search tested only for normal=1.')
    out.mkdir(parents=True,exist_ok=True)
    if groups:
        exact=out/'exact.txt';publish_text(exact,'\n'.join(witness)+'\n')
        result=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(exact.resolve())],
                                       cwd=ROOT/'lean',text=True).strip()
        if result!=f'shared_quality_PCHIP_curves={3*len(groups)}':raise ValueError(result)
        write_csv(out/'curves.csv',groups)
        meta.update(integrals=result,exact=sha(exact))
    for key,values in [('points',points),('knots',knots),('paired',pairs),('pictures',pics)]:
        write_csv(out/(key+'.csv'),values)
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    report(a.names,a.out.resolve())
