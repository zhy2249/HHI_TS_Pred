#!/usr/bin/env python3
"""Verify the signalled R142 reader and its picture-local integer transitions against an independent R136 trial."""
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
from ts_r113_bet import MANTISSA
from ts_r122_report import PRIOR,RESULTS,read_packets
from ts_r136_observe import WORK as R136
from ts_r139_breaks import PRICE,read
from ts_r142_build import WORK as PROBE
from ts_r142_wire import freeze,replay,verify_prior
from ts_r142_mix import measure,ARMS
from ts_r142_observe import WORK,REV
from ts_target_scope import role

SOURCE=RESULTS/'r142_mix'
COHORT=SOURCE/'wire16'


def compare(name,signed,totals,fp,tab,expected):
    prior,origin=verify(R136/'fixed/v136'/name)
    repeat,control=verify(WORK/'fixed/v136'/name)
    live,body=verify(WORK/'fixed/v142'/name)
    if (signed[136]['bitstream']!=prior['outputs']['stream.bin'] or
        any(t['inputs']['source']!=prior['inputs']['source'] for t in (repeat,live))):
        raise ValueError('prior stream or reference changed')
    for filename in ('events.gz','survival.gz','neighbours.gz','footprint.gz','borders.gz'):
        original=gzip.decompress((origin/filename).read_bytes())
        if any(gzip.decompress((d/filename).read_bytes())!=original for d in (control,body)):
            raise ValueError('unexpected prior state '+filename)
    pt,raw,obs=replay(name,'base_pool',tab)
    if name in expected and pt['receipt']!=expected[name]:raise ValueError('wrong prior data')
    verify_prior(name,obs)
    price,_=measure(name,read(name)[0],tab,fp)
    if (price['base_pool']!=pt['delta_q15'] or live['delta_q15']-prior['delta_q15']!=pt['delta_q15']):
        raise ValueError('arithmetic price mismatch')
    signed[142].update(prior=sha(origin.parent/'ok.json'),oracle=pt['receipt'])
    stats=Counter()
    states=records(gzip.decompress((body/'mixture.gz').read_bytes()).decode())
    for rec,old in zip(states,records(raw),strict=True):
        # The R141 compromise is an unselected diagnostic expert at
        # field 12 of the raw trace. All active fields must be identical.
        if rec!=old[:12]+old[13:]:raise ValueError('different score, mask, row or price')
        poc,i,x,y,w,h,l,t,k,j,m,b,s,s2,out,q,fee=rec
        if not m and (j!=q or b!=j or s!=s2):raise ValueError('non-causal bypass')
        stats.update(events=1,selected=int(m>0),changed=int(j!=q),good=int(fee<0),bad=int(fee>0),
                     delta=fee,**{('none','one','two')[m]:fee})
    if stats['delta']!=pt['delta_q15'] or stats['events']!=pt['events'] or stats['selected']!=price['active']:
        raise ValueError('aggregate replay mismatch')
    _,test=verify(PROBE/'base_pool'/name)
    with (test/'pictures.csv').open() as f:packet={int(t['poc']):t for t in csv.DictReader(f)}
    old=read_packets(R136,136,name)
    actual=read_packets(WORK,142,name)
    if list(old)!=list(actual) or list(old)!=list(packet):raise ValueError('picture order')
    pics=[]
    for poc,row in actual.items():
        d={k:row[k]-old[poc][k] for k in ('frac_q15','renorm','flush','escape','sps','total')}
        if (any(d[k]!=int(packet[poc][k]) for k in ('renorm','flush','escape')) or
            d['total']!=int(packet[poc]['total'])+d['sps']):raise ValueError('packet transfer')
        pics.append(dict(name=name,poc=poc,**d))
    for k in ('renorm','flush','escape','sps','total'):
        stats[k]=totals[142][k]-totals[136][k]
        if stats[k]!=sum(r[k] for r in pics):raise ValueError('packet totals')
    return dict(name=name,known=int(name in expected),source=pt['receipt'],
          **{k:stats[k] for k in ('events','selected','changed','good','bad','delta','none','one','two',
                                  'renorm','flush','escape','sps','total')}),pics,price


def report(names,out):
    if not names or len(set(names))!=len(names):raise ValueError('missing or duplicate windows')
    programs=load(WORK/'native/identity.json')
    mirror=load(WORK/'fixed/mirror/build.json')
    if (programs['revision']!=REV or programs['tree']!=mirror['tree'] or
        mirror['tree']!=git('rev-parse',REV+':source') or any(sha(Path(k))!=h for k,h in mirror['hashes'].items())):
        raise ValueError('program identity')
    with (COHORT/'points.csv').open() as f:
        expected={r['name']:r['receipt'] for r in csv.DictReader(f) if r['arm']=='base_pool'}
    model,tab,rows=freeze()
    receipts={};knots=[];points=[];pairs=[];pictures=[];models=[];witness=[];windows=set()
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'states'
        with trace.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            print(1,*MANTISSA,file=fp)
            print(2,*model['model'],file=fp)
            for r in rows:print(3,*(r[k] for k in ('votes','j','alternative','choice')),file=fp)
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
                for v,root in ((82,PRIOR),(136,WORK),(142,WORK)):
                    r,_,proof=audit(name,v,root/'fixed',root/'native/DecoderApp')
                    signed[v]=proof;totals[v]=r
                    points.append(dict(**r,scope=role('RA',s['sequence'])))
                    knot[f'R{v}']=current+scale*r['total']
                    knot[f'R{v}pred']=current+scale*r['predicted_bits']
                pair,packets,prices=compare(name,signed,totals,fp,tab,expected)
                pairs.append(pair);pictures+=packets;models.append(prices)
                knots.append(knot);receipts[name]=signed
                print(name,'vs R136',round(pair['delta']/32768,2),pair['total'],flush=True)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckBorderMix.lean',str(trace)],
                                         cwd=ROOT/'lean',text=True).strip()
        n=sum(r['pictures'] for r in models);active=sum(r['active'] for r in models)
        if checked!=f'pictures={n} active={active} fees='+' '.join(str(sum(r[k] for r in models)) for k in ARMS):
            raise ValueError('state check')
        meta=dict(checked=checked,proof=sha(trace),checker=sha(ROOT/'lean/CheckBorderMix.lean'))
    groups=list(curves(knots,witness,tuple(f'R{v}{x}' for v in (82,136,142) for x in ('pred',''))))
    errors=[abs(r['error_pp']) for r in points if r['version']==142]
    meta.update(receipts=receipts,precheck=sha(COHORT/'identity.json'),native=sha(WORK/'native/identity.json'),
              mirror=sha(WORK/'fixed/mirror/build.json'),mean_abs_error_pp=statistics.mean(errors),
              max_abs_error_pp=max(errors),scope='Independent R142 receiver on fixed Current decisions. Normal search only for normal=1.')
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
