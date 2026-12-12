#!/usr/bin/env python3
"""Rebuild shared-quality R69/R82 RD curves from normally received streams and named official windows."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import statistics
import subprocess

from check_bugfix_anchor import check_log
from ts_fixed_analyze import bd_rate,pchip_integral
from ts_fixed_quality_bridge import groups,value
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_rd_panel import PANEL
from ts_r82_target import inputs


def read(path):
    with path.open() as fp:return list(csv.DictReader(fp))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--check-against',type=Path,help='audit all numeric archived curves')
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    result=ROOT/'docs/experiments/results';dr=result/'r82_target/normal_receiver';old=result/'r69_joint/panel_four_curves'
    upstream=ROOT/'runs/ts_r69_full_validation/plan.json';plan=json.loads(upstream.read_text())
    corpus={};points=[];knots=[];curves=[];witness=[];complete=[]
    signed=json.loads((dr/'identity.json').read_text())
    for registration in signed['points']:
        name=registration['name'];d=ROOT/'runs/ts_r82/wire'/name;source,_,n,_=inputs(name)
        if registration['wire']!=sha(d/'wire.json') or registration['independent_receiver']!=sha(d/'received.json'):
            raise ValueError('different wire/normal receiver point')
        m=json.loads((d/'wire.json').read_text());receiver=json.loads((d/'received.json').read_text())
        path=Path(m['active_stream']).parent/'pictures.csv'
        if (sha(d/path)!=m['files'][str(path)] or sha(d/m['active_stream'])!=m['files'][m['active_stream']] or
                sha(d/'r82_decode.log')!=receiver['decode_log']):raise ValueError('changed signed physical output')
        md,rd=check_log(source/'encode.log',n,False,False)
        if check_log(d/'r82_decode.log',n,True,True)[0]!=md:raise ValueError('normal decoded image differs')
        data=read(d/path)
        if [int(r['poc']) for r in data]!=list(range(n)) or any([r['xY'],r['xU'],r['xV']]!=list(rd[i][1:]) or int(r['anchor_bits'])!=int(rd[i][0]) for i,r in enumerate(data)):
            raise ValueError('different native per-picture operating point')
        corpus[name]=data;bits=m['anchor_bits'];total=m['r82_total_delta_bits'];inc=m['r82_minus_r69_bits']
        points.append(dict(name=name,frames=n,anchor_bits=bits,r69_delta_bits=m['r69_delta_bits'],r82_total_delta_bits=total,r82_increment_bits=inc,
            normalized_R82_delta_pct=100*total/bits,normalized_increment_pct=100*inc/bits,
            **{c:sum(value(r['x'+c]) for r in data)/n for c in 'YUV'}))
    for name,(group,start) in sorted(PANEL.items()):
        cfg=plan['sequences'][name];qps=(22,27,32,37);names=[f'{name}_s{start}_q{qp}' for qp in qps]
        if not all(k in corpus for k in names):continue
        complete.append(name)
        for label,n in [('observed',32),('stratified_projection',cfg['frames'])]:
            rows=[]
            for qp,key in zip(qps,names):
                data=corpus[key];prior=Counter(groups(i) for i in range(len(data)));target=Counter(groups(i) for i in range(n))
                if len(data)!=32 or target.keys()!=prior.keys():raise ValueError('incompatible RD phase strata')
                weight=[target[groups(i)]/prior[groups(i)] for i in range(len(data))]
                point=dict(name=name,horizon=label,qp=qp,**{c:sum(w*value(r['x'+c]) for w,r in zip(weight,data))/n for c in 'YUV'},
                    **{c+'_kbps':sum(w*int(r[c+'_bits']) for w,r in zip(weight,data))*cfg['frame_rate']/n/1000 for c in ('anchor','r69','r82')})
                rows.append(point);knots.append(point)
            for tag,ref,new in [('R69-Current','anchor','r69'),('R82-Current','anchor','r82'),('R82-R69','r69','r82')]:
                rates={}
                for c in 'YUV':
                    vals=sorted((r[c],r[ref+'_kbps'],r[new+'_kbps']) for r in rows);x,y,z=zip(*vals);aa=list(map(math.log,y));bb=list(map(math.log,z))
                    rates[c]=bd_rate(list(zip(x,y)),list(zip(x,z)))[0]
                    change=(pchip_integral(x,bb,x[0],x[-1])-pchip_integral(x,aa,x[0],x[-1]))/(x[-1]-x[0])
                    if abs(100*math.expm1(change)-rates[c])>1e-8:raise ValueError('project BD implementation disagrees with shared-quality integral')
                    witness.append(' '.join(str(v) for f in (*x,*aa,*bb,change) for v in f.as_integer_ratio()))
                rates['weighted']=(6*rates['Y']+rates['U']+rates['V'])/8;curves.append(dict(name=name,horizon=label,comparison=tag,**rates))
    file=out/'rational_inputs.txt';publish(file,'\n'.join(witness)+'\n')
    checked=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
    if a.check_against:
        expected={(r['name'],r['horizon'],r['comparison']):r for r in read(a.check_against/'curves.csv')}
        if len(expected)!=len(curves) or any(abs(r[k]-float(expected[r['name'],r['horizon'],r['comparison']][k]))>1e-8 for r in curves for k in ('Y','U','V','weighted')):
            raise ValueError('archived component or weighted curve differs')
    write_csv(out/'points.csv',points);write_csv(out/'knots.csv',knots);write_csv(out/'curves.csv',curves)
    means={h:{c:statistics.mean(r[c] for r in curves if r['horizon']==h and r['comparison']=='R82-Current') for c in ('Y','U','V','weighted')}
           for h in ('observed','stratified_projection')}
    publish(out/'identity.json',json.dumps(dict(scope='measured 32-frame four-QP curves and separate GOP-frequency scenarios',measured_pictures=sum(r['frames'] for r in points),
        registered_windows=len(points),complete_sequences=complete,subset_means=means,normal_receiver=sha(dr/'identity.json'),R69_panel=sha(old/'identity.json'),
        lean=checked,formal_full_points=0),indent=2)+'\n')


if __name__=='__main__':
    main()
