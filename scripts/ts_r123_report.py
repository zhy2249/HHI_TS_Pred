#!/usr/bin/env python3
"""Require the actual R123 rows, prices and bytes to match the independent intervention on top of R122."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import re
import statistics
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_report import audit
from ts_r99_prefix import records
from ts_r122_report import PRIOR,RESULTS,read_packets
from ts_r122_observe import WORK as R122
from ts_r123_build import WORK as DIAG
from ts_r123_observe import WORK
from ts_r123_survival import PRICE,TRAIN
from ts_target_scope import role
from ts_observer_sources import original_inputs


def events(path,file='events.gz'):
    return records(gzip.decompress((path/file).read_bytes()).decode())


def compare(name,signed,totals,diagnostics):
    original,base=verify(R122/'fixed/v122'/name)
    m,live=verify(WORK/'fixed/v123'/name)
    oracle,path=verify(DIAG/'strong'/name)
    source=sha(path.parent/'ok.json')
    old=sha(base.parent/'ok.json')
    if (signed[122]['bitstream']!=original['outputs']['stream.bin'] or
        original['inputs']['source']!=m['inputs']['source'] or oracle['inputs']['source']!=old or
        oracle['inputs']['arm']!='strong' or diagnostics[name]!=source):
        raise ValueError('unmatched prior or shadow')
    stats=Counter()
    for before,after in zip(events(base),events(live),strict=True):
        if before[:8]!=after[:8] or before[9:]!=after[9:] or (before[3]<11 and before[8]!=after[8]):
            raise ValueError('unexpected support change')
    selected=(e for e in events(live) if e[3]>=11)
    for e,p,s in zip(events(path),selected,events(live,'survival.gz'),strict=True):
        poc,c,seen,x,y,w,h,pw,ph,sx,sy,ex,ey,n,a,b,weight,first,second=e[:19]
        j,bit,q,delta=e[-4:];g=10+c+(seen if c==2 else 0);k=(w*h).bit_length()-1
        if (p[:5]!=(poc,c,seen,g,64*k) or p[8:10]!=(q,bit) or p[-2:]!=(w,h) or
            s!=(poc,g,k,j,q,bit,seen,weight,second) or delta!=PRICE[q][bit]-PRICE[j][bit]):
            raise ValueError(f'nonmatching R123 state {s}')
        stats.update(events=1,sites=n,changed=int(j!=q),good=int(delta<0),bad=int(delta>0),
                     delta=delta,**{('cb','cr0','cr1')[g-11]:delta})
    if (stats['delta']!=oracle['amount'] or m['delta_q15']-original['delta_q15']!=oracle['amount'] or
        not stats['events']):raise ValueError('incorrect production charge')
    signed[123]['strong']=source
    offset=totals[123]['sps']-totals[122]['sps']
    for key in ('renorm','flush','escape','total'):
        d=totals[123][key]-totals[122][key]
        if d!=oracle['fee'][key]+(offset if key=='total' else 0):raise ValueError('arithmetic mismatch '+key)
        stats[key]=d
    stats['sps']=offset
    earlier=read_packets(R122,122,name)
    current=read_packets(WORK,123,name)
    with (path/'pictures.csv').open() as fp:
        ref={int(r['poc']):r for r in csv.DictReader(fp)}
    if list(earlier)!=list(current) or list(ref)!=list(current):raise ValueError('wrong picture order')
    pics=[]
    for poc,row in current.items():
        d={k:row[k]-earlier[poc][k] for k in ('frac_q15','renorm','flush','escape','sps','total')}
        if any(d[k]!=int(ref[poc][k]) for k in ('renorm','flush','escape')) or d['total']-d['sps']!=int(ref[poc]['total']):
            raise ValueError('picture match')
        pics.append(dict(name=name,poc=poc,**d))
    return dict(name=name,development=int(name in TRAIN),source=source,**stats),pics


def report(names,source,out):
    if len(names)!=len(set(names)):raise ValueError('duplicate case')
    native=load(WORK/'native/identity.json');shadow=load(source/'identity.json')
    build=load(WORK/'fixed/mirror/build.json')
    initial=load(RESULTS/'r123_survival/c9/identity.json')
    if (shadow['models']!=initial['models'] or shadow['training']!=list(TRAIN) or
        shadow['mirror']!=initial['mirror'] or shadow['checker']!=initial['checker'] or
        native['tree']!=build['tree']):
        raise ValueError('changed profile or model')
    original_inputs(build['hashes'],'a49bab6',
        ['source/Lib/CommonLib/TsTemporal.h','source/Lib/CommonLib/TsExposure.h','scripts/ts_r96_fixed.py'])
    with (source/'points.csv').open() as f:
        checked={r['name']:r['receipt'] for r in csv.DictReader(f) if r['arm']=='strong'}
    receipts={};points=[];knots=[];pairs=[];pics=[];witness=[]
    for name in names:
        ref,origin=verify(AREA/'points'/name/'reference')
        s=ref['signature'];n=s['frames']
        if s['configuration']!='RA' or n not in (33,65) or role('RA',s['sequence']) not in ('primary','supplementary'):
            raise ValueError('local RA B/C only')
        cfg=next(Path(k) for k in s['inputs'] if k.endswith('/'+s['sequence']+'.cfg'))
        fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cfg.read_text(),re.M)[1])
        _,obs=check_log(origin/'encode.log',n,False,False)
        actual,yuv=quality(origin,n,obs);scale=fps/(1000*n);current=ref['vcl_log_bits']*scale
        if abs(actual-current)>0.000051:raise ValueError('wrong anchor rate')
        knot=dict(sequence=s['sequence'],start=s['start'],frames=n,qp=s['qp'],**yuv,Current=current)
        signed={};totals={}
        for v,root in ((82,PRIOR),(114,R122),(122,WORK),(123,WORK)):
            r,detail,proof=audit(name,v,root/'fixed',root/'native/DecoderApp')
            signed[v]=proof;totals[v]=r
            points.append(dict(**r,scope=role('RA',s['sequence'])))
            knot[f'R{v}']=current+scale*r['total']
            knot[f'R{v}pred']=current+scale*r['predicted_bits']
        match,pictures=compare(name,signed,totals,checked)
        pairs.append(match);pics+=pictures;knots.append(knot);receipts[name]=signed
        print(name,'vs R122',round(match['delta']/32768,2),match['total'],flush=True)
    groups=list(curves(knots,witness,tuple(f'R{v}{x}' for v in (82,114,122,123) for x in ('pred',''))))
    errors=[abs(r['error_pp']) for r in points if r['version']==123]
    meta=dict(receipts=receipts,proof=sha(source/'identity.json'),proof_points=sha(source/'points.csv'),
              matches=sum(r['events'] for r in pairs),sites=sum(r['sites'] for r in pairs),
              rolling_q15=sum(r['delta'] for r in pairs),bytes_delta=sum(r['total'] for r in pairs)//8,
              native=sha(WORK/'native/identity.json'),mirror=sha(WORK/'fixed/mirror/build.json'),
              mean_abs_error_pp=statistics.mean(errors),max_abs_error_pp=max(errors),
              scope='Independent R123 production arithmetic vs signed strong-only intervention. Fixed Current decisions unless normal=1.')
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
    print(meta['matches'],meta['sites'],meta['rolling_q15'],meta['bytes_delta'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--diagnostic',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    report(a.names,a.diagnostic.resolve(),a.out.resolve())
