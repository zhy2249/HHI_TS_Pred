#!/usr/bin/env python3
"""Audit fixed decisions against the primary Current stream; retain stage, point and curve results separately."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
import statistics
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r96_fixed import WORK,replay
from ts_target_scope import eligible,role

FAMILIES=('signs','ts_amplitude','luma','chroma','cbf','skip','other','bypass','termination','alignment')


def audit(name,version,work,decoder):
    source,base=verify(AREA/'points'/name/'reference')
    sig=source['signature']
    n=sig['frames']
    expected,obs=check_log(base/'encode.log',n,False,False)
    packet,path=replay(name,version,decoder,work,False)
    if (check_log(path/'decode.log',n,True,True)[0]!=expected or
        check_log(path/'current.log',n,True,True)[0]!=expected):
        raise ValueError('evidence changed')
    normal=AREA/'points'/name/'r82' if version==82 else ROOT/f'runs/ts_r{version}/points'/name/'candidate'
    proof=dict(mirror=sha(path.parent/'ok.json'),anchor=sha(base.parent/'ok.json'),
               bitstream=packet['outputs']['stream.bin'],receiver=packet['outputs']['decode.log'])
    if (normal/'ok.json').exists():
        m,original=verify(normal)
        if any(sig[k]!=m['signature'][k] for k in ('flags','inputs','frames','sequence','start','qp','configuration')):
            raise ValueError('normal encoder used a different recipe')
        same,values=check_log(original/'encode.log',n,False,True)
        if (same!=expected or any(values[i][1:]!=obs[i][1:] for i in obs) or
            check_log(original/'decode.log',n,True,True)[0]!=same or
            m['outputs']['stream.bin']!=packet['outputs']['stream.bin'] or
            m['vcl_log_bits']-source['vcl_log_bits']!=packet['delta']):
            raise ValueError('different normal encoding')
        proof['normal_encoder']=sha(normal/'ok.json')
    if version!=82 and (ROOT/f'runs/ts_r{version}/wire'/name/'ok.json').exists():
        proof['multi_step_replay']=sha(ROOT/f'runs/ts_r{version}/wire'/name/'ok.json')
    with (path/'pictures.csv').open() as fp:
        pics=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(fp)]
    if list(obs)!=[v['poc'] for v in pics] or any(int(obs[v['poc']][0])!=v['base_bits'] for v in pics):
        raise ValueError('POC association changed')
    families=[Counter(events=0,baseline=0,candidate=0,interval=0) for _ in FAMILIES]
    trace=(path/'account.log').read_text().splitlines()
    for line in trace:
        if line.startswith('R78_P '):
            i,arm,kind,events,k,fraction,interval,low,small=map(int,line.split()[1:])
            f=families[kind]
            if arm==0:
                f['events']+=events
                f['baseline']+=fraction
                f['interval']-=interval
            elif arm==28:
                f['candidate']+=fraction
                f['interval']+=interval
            else:
                raise ValueError('unexpected arithmetic arm')
    signs=[int(line.split()[1]) for line in trace if line.startswith('R76_SIGNS ')]
    if len(signs)!=1 or signs[0]!=families[0]['events']:
        raise ValueError('sign count mismatch')
    result=dict(name=name,version=version,frames=n,bits=source['vcl_log_bits'],signs=signs[0],
                normal=int('normal_encoder' in proof),same_reconstruction=n)
    for k in ['frac_q15','interval_q15','renorm','flush','escape','sps','total']:
        result[k]=sum(t[k] for t in pics)
    if (sum(f['candidate']-f['baseline'] for f in families)!=result['frac_q15'] or
            sum(f['interval'] for f in families)!=result['interval_q15'] or
            result['total']!=packet['delta'] or result['total']!=sum(result[k] for k in ('renorm','flush','escape','sps'))):
        raise ValueError('grouped accounting failed')
    result['predicted_bits']=result['frac_q15']/32768+result['sps']
    result['predicted_pct']=100*result['predicted_bits']/result['bits']
    result['actual_pct']=100*result['total']/result['bits']
    result['error_pp']=result['actual_pct']-result['predicted_pct']
    detail=[dict(name=name,version=version,family=k,**v) for k,v in zip(FAMILIES,families)]
    return result,detail,proof


def prefix_contrast(name,work,rows,receipts):
    # Check both independent interventions before charging the actual SPS.
    for version in (82,92):
        if work!=WORK:
            previous,_=verify(WORK/f'v{version}'/name)
            if receipts[version]['bitstream']!=previous['outputs']['stream.bin']:
                raise ValueError('old profile no longer bit exact')
    arm=ROOT/'runs/ts_r101/checks'/name
    prior,_=verify(arm)
    anchor=sha(WORK/'v92'/name/'ok.json')
    if prior['inputs']['fixed']!=anchor:raise ValueError('wrong scalar evidence')
    summary=prior['summary']
    base=rows[92]
    for version,tag in [(100,'full'),(102,'mid')]:
        v=rows[version]
        if (v['frac_q15']-base['frac_q15']!=summary[tag] or
            v['total']-base['total']!=summary[tag+'_total']+v['sps']-base['sps']):
            raise ValueError(f'R{version} differs from the independent fixed-header intervention')
        receipts[version]['prefix_control']=sha(arm/'ok.json')


def rank_contrast(name,rows,receipts):
    reference=ROOT/'runs/ts_r102/fixed'
    for version in (82,92,100,102):
        old,_=verify(reference/f'v{version}'/name)
        if receipts[version]['bitstream']!=old['outputs']['stream.bin']:
            raise ValueError('R109 build altered the old profile')
    area=ROOT/'runs/ts_r109'
    model=load(ROOT/'docs/experiments/results/r109_contrast/first/identity.json')
    h,l=model['high'],model['low']
    record=area/f'fit_{h[0]}_{h[1]}_low_{l[0]}_{l[1]}'/name
    shadow,_=verify(record)
    if (shadow['inputs']['r100']!=sha(reference/'v100'/name/'ok.json') or
        shadow['inputs']['exe']!=model['observer'] or shadow['inputs']['model']!=h or shadow['inputs']['low']!=l):
        raise ValueError('changed rank intervention')
    for k in ('renorm','escape','flush'):
        if rows[109][k]-rows[100][k]!=shadow['fee'][k]:raise ValueError('R109 arithmetic mismatch')
    if (rows[109]['frac_q15']-rows[100]['frac_q15']!=shadow['stats']['delta_q15'] or
        rows[109]['total']-rows[100]['total']!=shadow['fee']['total']+rows[109]['sps']-rows[100]['sps']):
        raise ValueError('R109 physical or fractional discrepancy')
    receipts[109]['rank_shadow']=sha(record/'ok.json')


def budget_contrast(name,rows,receipts):
    base=ROOT/'runs/ts_r109/fixed/v109'/name
    old,_=verify(base)
    if old['outputs']['stream.bin']!=receipts[109]['bitstream']:
        raise ValueError('R114 altered R109')
    prior=ROOT/'runs/ts_r114/wire/budget'/name
    intervention,_=verify(prior)
    program=load(ROOT/'docs/experiments/results/r114_budget/wire17/identity.json')['observer']
    meta=intervention['inputs']
    if meta['branch']!=3 or meta['r109']!=sha(base/'ok.json') or meta['program']!=program:
        raise ValueError('missing independent intervention')
    for key in ('renorm','flush','escape','interval_q15'):
        if rows[114][key]-rows[109][key]!=intervention['fee'][key]:
            raise ValueError(f'R114 {key} differs from the observer')
    if (rows[114]['frac_q15']-rows[109]['frac_q15']!=intervention['cost'] or
        rows[114]['total']-rows[109]['total']!=intervention['fee']['total']+rows[114]['sps']-rows[109]['sps']):
        raise ValueError('R114 price discrepancy')
    receipts[114]['skip_shadow']=sha(prior/'ok.json')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--decoder',type=Path,default=ROOT/'runs/ts_r92/native/DecoderApp')
    p.add_argument('--prefix',action='store_true',help='include R100 and R102 after independent R101 pricing')
    p.add_argument('--rank',action='store_true',help='include R109 after the dual rank control and R102 validation')
    p.add_argument('--budget',action='store_true',help='verify the new R114 writer against the independent R109 intervention')
    a=p.parse_args()
    if a.budget:a.rank=True
    if len(set(a.names))!=len(a.names):
        p.error('duplicate case')
    agg=[];families=[];knots=[];receipts={};witness=[];panel=set()
    versions=(82,92,100,102,109) if a.rank else (82,92,100,102) if a.prefix else (82,92)
    if a.budget:versions=(*versions,114)
    for name in a.names:
        src,origin=verify(AREA/'points'/name/'reference')
        m=src['signature']
        frames=m['frames']
        if m['configuration']!='RA':raise ValueError('RA-only report')
        if eligible('RA',m['sequence']):panel.add(name)
        fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',next(Path(k) for k in m['inputs']
                if k.endswith('/'+m['sequence']+'.cfg')).read_text(),re.M)[1])
        _,obs=check_log(origin/'encode.log',frames,False,False)
        actual,yuv=quality(origin,frames,obs)
        unit=fps/(1000*frames)
        current=src['vcl_log_bits']*unit
        if abs(actual-current)>0.000051:raise ValueError('bit denominator')
        knot=dict(sequence=m['sequence'],start=m['start'],frames=frames,qp=m['qp'],**yuv,Current=current)
        receipts[name]={}
        by_version={}
        for version in versions:
            result,detail,signed=audit(name,version,a.work.resolve(),a.decoder.resolve())
            result['scope']=role('RA',m['sequence'])
            by_version[version]=result
            receipts[name][version]=signed
            agg.append(result);families.extend(detail)
            key='R'+str(version)
            knot[key]=current+unit*result['total']
            knot[key+'pred']=current+unit*result['predicted_bits']
        if a.prefix or a.rank:prefix_contrast(name,a.work.resolve(),by_version,receipts[name])
        if a.rank:rank_contrast(name,by_version,receipts[name])
        if a.budget:budget_contrast(name,by_version,receipts[name])
        knots.append(knot)
    out=a.out
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'points.csv',agg)
    write_csv(out/'families.csv',families)
    write_csv(out/'knots.csv',knots)
    errors=[abs(v['error_pp']) for v in agg if v['version']==versions[-1] and v['name'] in panel]
    registered=dict(receipts=receipts,mean_abs_error_pp=statistics.mean(errors) if errors else None,
                    max_abs_error_pp=max(errors,default=None),error_points=len(errors),
                    reference_only=sorted(set(a.names)-panel),
                    verified_frames=sum(x['frames'] for x in knots),direct_normal_matches=sum(x['normal'] for x in agg),
                    scope='independent arithmetic emission from normal Current decisions; no encoder timing inferred')
    if a.prefix or a.rank:registered['error_version']=versions[-1]
    groups=list(curves([k for k in knots if eligible('RA',k['sequence'])],witness,
                       [f'R{v}{suffix}' for v in versions for suffix in ('pred','')]))
    if groups:
        exact=out/'exact.txt'
        publish_text(exact,'\n'.join(witness)+'\n')
        verified=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(exact.resolve())],
                                         cwd=ROOT/'lean',text=True).strip()
        if verified!=f'shared_quality_PCHIP_curves={3*len(groups)}':
            raise ValueError(verified)
        registered.update(checked=verified,exact=sha(exact))
        write_csv(out/'curves.csv',groups)
    publish_text(out/'identity.json',json.dumps(registered,indent=2)+'\n')
    print(registered['verified_frames'],'frames',registered['direct_normal_matches'],'normal encoder matches')
    print(f'R{versions[-1]} mean absolute rate error',registered['mean_abs_error_pp'])


if __name__=='__main__':
    main()
