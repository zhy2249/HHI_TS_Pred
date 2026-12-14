#!/usr/bin/env python3
"""Validate packed R126 rows against signed R123 states, a separately emitted arithmetic stream and Lean."""
import argparse
from collections import Counter
import csv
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
from ts_r122_report import PRIOR,RESULTS,read_packets
from ts_r123_report import events,R122
from ts_r123_observe import WORK as R123
from ts_r125_neighbour import evaluate
from ts_r126_freeze import HEADER,MODE,WIRE,PREV
from ts_r126_observe import WORK
from ts_target_scope import role
from ts_observer_sources import original_inputs

REG=RESULTS/'r126_envelope'


def lookup(fp):
    spec=load(REG/'table.json')
    full=WORK/'d14-rows.txt'
    if (spec['arm']!=MODE or spec['digest']!=sha(full) or spec['header']!=sha(HEADER) or
        spec['source']!=sha(WIRE/'points.csv') or spec['checker']!=sha(ROOT/'lean/CheckStrengthEnvelope.lean')):
        raise ValueError('changed original R126 table')
    if (WORK/'d14-check.log').read_text().strip()!='rows=43008 neighbourhoods=196608 excluded=589824':
        raise ValueError('missing C++ table check')
    for x,y in PRICE:print(0,x,y,file=fp)
    data=[list(map(int,t.split())) for t in full.read_text().splitlines()]
    if len(data)!=84 or any(len(t)!=512 for t in data):raise ValueError('table dimensions')
    for z,row in enumerate(data):
        for j,q in enumerate(row):print(1,z//6,z%6,j,q,file=fp)
    return [data[i:i+6] for i in range(0,84,6)]


def compare(name,table,signed,totals,fp):
    m,origin=verify(R123/'fixed/v123'/name)
    _,previous=verify(WORK/'fixed/v123'/name)
    live,body=verify(WORK/'fixed/v126'/name)
    if signed[123]['bitstream']!=m['outputs']['stream.bin'] or m['inputs']['source']!=live['inputs']['source']:
        raise ValueError('R123 bitstream or anchor mismatch')
    pt,_,_=evaluate(name,PREV,MODE,table)
    oracle,path=verify(PREV/MODE/name)
    if (oracle['inputs']['source']!=sha(origin.parent/'ok.json') or
        oracle['inputs']['table']!=sha(WORK/'d14-rows.txt') or pt['receipt']!=sha(path.parent/'ok.json')):
        raise ValueError('wrong shadow inputs')
    with (WIRE/'points.csv').open() as f:
        registered=next((r for r in csv.DictReader(f) if r['name']==name and r['arm']==MODE),None)
    if registered and registered['receipt']!=pt['receipt']:raise ValueError('changed development receipt')
    signed[126]['oracle']=pt['receipt']
    signed[126]['prior']=sha(origin.parent/'ok.json')
    stats=Counter()
    print(2,file=fp)
    for raw,old,base,new,edge in zip(events(path),events(origin),events(body,'events.gz'),events(body,'neighbours.gz'),
                                    events(previous),strict=True):
        if (edge!=old or old[:8]!=base[:8] or old[9:]!=base[9:] or old[:4]!=raw[:4] or
            old[13:15]!=raw[6:8] or old[8:10]!=raw[-4:-2] or base[8]!=raw[-2] or new!=raw[:16]+raw[18:-1]):
            raise ValueError(f'R126 state disagreement at {name} event {stats["events"]}')
        print(3,*new,file=fp)
        g=old[3];j,y,q,cost=raw[-4:]
        stats.update(events=1,active=int(raw[16]>0),changed=int(q!=j),good=int(cost<0),bad=int(cost>0),
                     delta=cost,**{('I' if g>=10 else 'other_pb' if g>=5 else 'intra_pb'):cost})
    for a,b in zip(events(origin,'survival.gz'),events(body,'survival.gz'),strict=True):
        if a[:4]!=b[:4] or a[5:]!=b[5:]:raise ValueError('R123 state or exposure drift')
    if stats['delta']!=oracle['amount'] or live['delta_q15']-m['delta_q15']!=oracle['amount']:
        raise ValueError('missing production prices')
    extra=totals[126]['sps']-totals[123]['sps']
    for k in ('renorm','flush','escape','total'):
        delta=totals[126][k]-totals[123][k]
        if delta!=oracle['fee'][k]+(extra if k=='total' else 0):raise ValueError('unexplained arithmetic difference')
        stats[k]=delta
    stats['sps']=extra
    oldpic=read_packets(R123,123,name)
    actual=read_packets(WORK,126,name)
    with (path/'pictures.csv').open() as f:
        check={int(r['poc']):r for r in csv.DictReader(f)}
    if list(oldpic)!=list(actual) or list(check)!=list(actual):raise ValueError('order')
    pics=[]
    for poc,row in actual.items():
        diff={k:row[k]-oldpic[poc][k] for k in ('frac_q15','renorm','flush','escape','sps','total')}
        if (any(diff[k]!=int(check[poc][k]) for k in ('renorm','flush','escape')) or
            diff['total']-diff['sps']!=int(check[poc]['total'])):
            raise ValueError('packet mismatch')
        pics.append(dict(name=name,poc=poc,**diff))
    return dict(name=name,known=int(registered is not None),source=pt['receipt'],
          **{k:stats[k] for k in ('events','active','changed','good','bad','delta','I','intra_pb','other_pb',
                                   'renorm','flush','escape','sps','total')}),pics


def report(names,out):
    if len(names)!=len(set(names)):raise ValueError('duplicate case')
    native=load(WORK/'native/identity.json')
    build=load(WORK/'fixed/mirror/build.json')
    if native['tree']!=build['tree']:raise ValueError('source or build changed')
    original_inputs(build['hashes'],'3257ed1',['scripts/ts_r96_fixed.py','source/Lib/CommonLib/TsTemporal.h',
                 'source/Lib/CommonLib/TsStrongDelta.h','source/Lib/CommonLib/TsStrongNeighbour.h'])
    receipts={};points=[];knots=[];pairs=[];pics=[];witness=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        trace=Path(tmp)/'trace'
        with trace.open('x') as fp:
            table=lookup(fp)
            for name in names:
                ref,origin=verify(AREA/'points'/name/'reference')
                s=ref['signature'];n=s['frames']
                if s['configuration']!='RA' or n not in (33,65) or role('RA',s['sequence']) not in ('primary','supplementary'):
                    raise ValueError('local RA B/C only')
                cfg=next(Path(k) for k in s['inputs'] if k.endswith('/'+s['sequence']+'.cfg'))
                fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cfg.read_text(),re.M)[1])
                _,rd=check_log(origin/'encode.log',n,False,False)
                rate,yuv=quality(origin,n,rd);scale=fps/(1000*n);current=ref['vcl_log_bits']*scale
                if abs(rate-current)>0.000051:raise ValueError('anchor rate')
                knot=dict(sequence=s['sequence'],start=s['start'],frames=n,qp=s['qp'],**yuv,Current=current)
                signed={};totals={}
                for v,root in ((82,PRIOR),(114,R122),(122,R123),(123,WORK),(126,WORK)):
                    r,_,proof=audit(name,v,root/'fixed',root/'native/DecoderApp')
                    signed[v]=proof;totals[v]=r
                    points.append(dict(**r,scope=role('RA',s['sequence'])))
                    knot[f'R{v}']=current+scale*r['total']
                    knot[f'R{v}pred']=current+scale*r['predicted_bits']
                match,pictures=compare(name,table,signed,totals,fp)
                pairs.append(match);pics+=pictures;knots.append(knot);receipts[name]=signed
                print(name,'vs R123',round(match['delta']/32768,2),match['total'],flush=True)
        status=subprocess.check_output(['lake','env','lean','--run','CheckStrengthLive.lean',str(trace)],
                                      cwd=ROOT/'lean',text=True).strip()
        count,changed,charge=[sum(r[key] for r in pairs) for key in ('events','changed','delta')]
        if status!=f'events={count} changed={changed} charges={charge}':raise ValueError(status)
        digest=sha(trace)
    groups=list(curves(knots,witness,tuple(f'R{v}{x}' for v in (82,114,122,123,126) for x in ('pred',''))))
    errors=[abs(r['error_pp']) for r in points if r['version']==126]
    meta=dict(receipts=receipts,table=sha(REG/'table.json'),checked=status,proof=digest,
              checker=sha(ROOT/'lean/CheckStrengthLive.lean'),
              native=sha(WORK/'native/identity.json'),mirror=sha(WORK/'fixed/mirror/build.json'),
              mean_abs_error_pp=statistics.mean(errors),max_abs_error_pp=max(errors),
              scope='R126 direct fixed-decision production vs independent R123 conditional model. Only normal=1 verifies an encoder search.')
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
