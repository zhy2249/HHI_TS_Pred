#!/usr/bin/env python3
"""Verify signalled R136 with the independent receiver, prior profile and precomputed border-mask control."""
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
from ts_r20_window import ROOT,sha,git
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_report import audit
from ts_r99_prefix import records
from ts_r122_report import PRIOR,RESULTS,read_packets
from ts_r131_observe import WORK as R131
from ts_r134_build import WORK as PROBE
from ts_r135_wire import frozen,replay,match
from ts_r136_observe import WORK,REV
from ts_r136_symmetric import header,measure,verify as check
from ts_target_scope import role
from ts_observer_sources import original_inputs

SOURCE=RESULTS/'r136_symmetric'
COHORT=SOURCE/'wire14'


def compare(name,signed,totals,fp,m,table,expected):
    prior,origin=verify(R131/'fixed/v131'/name)
    repeat,control=verify(WORK/'fixed/v131'/name)
    live,body=verify(WORK/'fixed/v136'/name)
    if (signed[131]['bitstream']!=prior['outputs']['stream.bin'] or
        any(t['inputs']['source']!=prior['inputs']['source'] for t in (repeat,live))):
        raise ValueError('prior stream or reference changed')
    for filename in ('events.gz','survival.gz','neighbours.gz','footprint.gz'):
        original=gzip.decompress((origin/filename).read_bytes())
        if any(gzip.decompress((d/filename).read_bytes())!=original for d in (control,body)):
            raise ValueError('changed prior rows '+filename)
    pt,raw,runs=replay(name,'symmetric_joint',table)
    if name in expected and pt['receipt']!=expected[name]:raise ValueError('prior pricing evidence')
    if gzip.decompress((body/'borders.gz').read_bytes())!=raw.encode():raise ValueError('production mask mismatch')
    events=match(name,runs)
    model=measure(fp,name,events,m)
    if (model['symmetric_joint']!=pt['delta_q15'] or live['delta_q15']-prior['delta_q15']!=pt['delta_q15']):
        raise ValueError('arithmetic price changed')
    signed[136].update(prior=sha(origin.parent/'ok.json'),oracle=pt['receipt'])
    stats=Counter()
    for poc,i,x,y,w,h,l,t,k,j,b,q,fee in records(raw):
        if k==2 and j!=q:raise ValueError('invalid no-trial correction')
        stats.update(events=1,changed=int(j!=q),good=int(fee<0),bad=int(fee>0),delta=fee,**{f'skip{k}':fee})
    if stats['delta']!=pt['delta_q15'] or stats['events']!=pt['events']:raise ValueError('signature count')
    _,test=verify(PROBE/'symmetric_joint'/name)
    with (test/'pictures.csv').open() as f:
        packet={int(t['poc']):t for t in csv.DictReader(f)}
    old=read_packets(R131,131,name)
    actual=read_packets(WORK,136,name)
    if list(old)!=list(actual) or list(old)!=list(packet):raise ValueError('picture order')
    pics=[]
    for poc,row in actual.items():
        d={k:row[k]-old[poc][k] for k in ('frac_q15','renorm','flush','escape','sps','total')}
        if (any(d[k]!=int(packet[poc][k]) for k in ('renorm','flush','escape')) or
            d['total']!=int(packet[poc]['total'])+d['sps']):raise ValueError('packet transfer')
        pics.append(dict(name=name,poc=poc,**d))
    for k in ('renorm','flush','escape','sps','total'):
        stats[k]=totals[136][k]-totals[131][k]
        if stats[k]!=sum(r[k] for r in pics):raise ValueError('file cost')
    return dict(name=name,known=int(name in expected),source=pt['receipt'],
         **{k:stats[k] for k in ('events','changed','good','bad','delta','skip0','skip1','skip2',
                                 'renorm','flush','escape','sps','total')}),pics,model


def report(names,out):
    if not names or len(set(names))!=len(names):raise ValueError('missing or duplicate windows')
    programs=load(WORK/'native/identity.json')
    mirror=load(WORK/'fixed/mirror/build.json')
    if (programs['revision']!=REV or programs['tree']!=mirror['tree'] or
        mirror['tree']!=git('rev-parse',REV+':source')):
        raise ValueError('program identity')
    original_inputs(mirror['hashes'],'cf3a492',
        ['scripts/ts_r96_fixed.py','source/Lib/CommonLib/TsTemporal.h','source/Lib/CommonLib/TsTemporalHistory.h',
         'source/Lib/CommonLib/TsBorderOdds.h','source/Lib/CommonLib/TsBracketOdds.h','source/Lib/CommonLib/TsExposure.h'])
    with (COHORT/'points.csv').open() as f:
        expected={r['name']:r['receipt'] for r in csv.DictReader(f) if r['arm']=='symmetric_joint'}
    _,m=frozen()
    receipts={};knots=[];points=[];pairs=[];pictures=[];models=[];witness=[];windows=set()
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'states'
        with trace.open('x') as fp:
            tabs=header(fp,m['tables'])
            if tabs!=load(SOURCE/'c9/identity.json')['equivalent']:raise ValueError('unexpected model')
            for name in names:
                ref,origin=verify(AREA/'points'/name/'reference')
                s=ref['signature'];n=s['frames']
                windows.add(n)
                if (s['configuration']!='RA' or n not in (33,65) or len(windows)!=1 or
                    role('RA',s['sequence']) not in ('primary','supplementary')):
                    raise ValueError('one length, local RA B/C only')
                cfg=next(Path(k) for k in s['inputs'] if k.endswith('/'+s['sequence']+'.cfg'))
                fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cfg.read_text(),re.M)[1])
                _,rd=check_log(origin/'encode.log',n,False,False)
                rate,yuv=quality(origin,n,rd);scale=fps/(1000*n);current=ref['vcl_log_bits']*scale
                if abs(rate-current)>0.000051:raise ValueError('anchor rate')
                knot=dict(sequence=s['sequence'],start=s['start'],frames=n,qp=s['qp'],**yuv,Current=current)
                signed={};totals={}
                for v,root in ((82,PRIOR),(131,WORK),(136,WORK)):
                    r,_,proof=audit(name,v,root/'fixed',root/'native/DecoderApp')
                    signed[v]=proof;totals[v]=r
                    points.append(dict(**r,scope=role('RA',s['sequence'])))
                    knot[f'R{v}']=current+scale*r['total']
                    knot[f'R{v}pred']=current+scale*r['predicted_bits']
                pair,packets,model=compare(name,signed,totals,fp,m,tabs['joint'],expected)
                pairs.append(pair);pictures+=packets;models.append(model)
                knots.append(knot);receipts[name]=signed
                print(name,'vs R131',round(pair['delta']/32768,2),pair['total'],flush=True)
        meta=check(trace,models)
    groups=list(curves(knots,witness,tuple(f'R{v}{x}' for v in (82,131,136) for x in ('pred',''))))
    errors=[abs(r['error_pp']) for r in points if r['version']==136]
    meta.update(receipts=receipts,precheck=sha(COHORT/'identity.json'),native=sha(WORK/'native/identity.json'),
              mirror=sha(WORK/'fixed/mirror/build.json'),mean_abs_error_pp=statistics.mean(errors),
              max_abs_error_pp=max(errors),scope='Independent R136 receiver on fixed Current decisions. Normal search only for normal=1.')
    out.mkdir(parents=True,exist_ok=True)
    if groups:
        exact=out/'exact.txt';publish_text(exact,'\n'.join(witness)+'\n')
        result=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(exact.resolve())],
                                       cwd=ROOT/'lean',text=True).strip()
        if result!=f'shared_quality_PCHIP_curves={3*len(groups)}':raise ValueError(result)
        write_csv(out/'curves.csv',groups)
        meta.update(integrals=result,exact=sha(exact))
    for key,values in [('points',points),('knots',knots),('paired',pairs),('pictures',pictures)]:
        write_csv(out/(key+'.csv'),values)
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(meta['checked'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    report(a.names,a.out.resolve())
