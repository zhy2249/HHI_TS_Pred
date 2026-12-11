#!/usr/bin/env python3
"""Certify conditional four-knot PCHIP sensitivity to errors measured on independent time intervals."""
import argparse
import csv
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path
from ts_fixed_analyze import bd_rate
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_rd_panel import PANEL


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--curve',action='append',required=True,help='sequence=validated four-QP bridge directory')
    p.add_argument('--transfers',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    named={n:Path(v) for n,v in (x.split('=',1) for x in a.curve)}
    errors=[];src=a.transfers/'time_transfers.csv'
    origins={'BQMall':'BQMall_s256_q32','FourPeople':'FourPeople_s352_q37'}
    for item in csv.DictReader(src.open()):
        n=item['calibration'].split('_s')[0]
        if origins.get(n)!=item['calibration']:continue
        lg=abs(math.log1p(float(item['predicted_pct'])/100)-math.log1p(float(item['actual_pct'])/100))
        errors.append(dict(calibration=item['calibration'],test=item['test'],group=PANEL[n][0],absolute_log_error=lg))
    if not errors:raise ValueError('no registered forward validation errors')
    rows=[];witness=[];sources={}
    for n,dr in named.items():
        if n not in PANEL:raise ValueError('not a target sequence')
        sources[n]=dict(knots=sha(dr/'knots.csv'),curve=sha(dr/'identity.json'))
        data=list(csv.DictReader((dr/'knots.csv').open()));grp=PANEL[n][0]
        margins={'same_class':max(v['absolute_log_error'] for v in errors if v['group']==grp),'across_classes':max(v['absolute_log_error'] for v in errors)}
        for horizon in ('observed','stratified_projection'):
            knots=[v for v in data if v['horizon']==horizon]
            if len(knots)!=4:raise ValueError('missing curve')
            for c in 'YUV':
                seq=sorted((float(k[c]),float(k['anchor_bits']),float(k['test_bits'])) for k in knots)
                x,raw,active=zip(*seq);base=list(map(math.log,raw));test=list(map(math.log,active))
                nominal=bd_rate(list(zip(x,raw)),list(zip(x,active)))[0]
                for label,g in margins.items():
                    witness.append(' '.join(str(u) for z in (*x,*base,*test,g) for u in z.as_integer_ratio()))
                    rows.append(dict(name=n,horizon=horizon,component=c,calibration=label,log_cap=g,nominal=nominal))
    file=out/'inputs.txt';publish(file,'\n'.join(witness)+'\n')
    result=subprocess.check_output(['lake','env','lean','--run','CheckCurveEnvelope.lean',str(file)],cwd=ROOT/'lean',text=True).splitlines()
    if len(result)!=len(rows):raise ValueError('incomplete exact enclosure')
    for r,line in zip(rows,result):
        n,*v=map(int,line.split());mid,low,high=[float(Fraction(a,b)) for a,b in zip(v[::2],v[1::2])]
        if n!=256 or not low<=mid<=high or abs(100*math.expm1(mid)-r['nominal'])>1e-8:raise ValueError('different nominal curve or missing rectangle')
        r.update(conditional_low=100*math.expm1(low),conditional_high=100*math.expm1(high),boxes=n)
    weighted=[]
    for n in named:
        for h in ('observed','stratified_projection'):
            for mode in ('same_class','across_classes'):
                p={r['component']:r for r in rows if (r['name'],r['horizon'],r['calibration'])==(n,h,mode)}
                weighted.append(dict(name=n,horizon=h,component='6:1:1',calibration=mode,log_cap=p['Y']['log_cap'],**{
                    k:(6*p['Y'][k]+p['U'][k]+p['V'][k])/8 for k in ('nominal','conditional_low','conditional_high')},boxes=3*256))
    write_csv(out/'curve_bounds.csv',rows+weighted);write_csv(out/'forward_errors.csv',errors)
    publish(out/'identity.json',json.dumps(dict(scope='conditional on the stated anchor and quality knots and a log error cap at every QP; sampled errors are not population confidence limits',
        transfer=sha(src),registered_sources=sources,inputs=sha(file),checked_boxes=len(rows)*256),indent=2)+'\n')


if __name__=='__main__':main()
