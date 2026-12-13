#!/usr/bin/env python3
"""Freeze a 33-to-65 RA forecast, then audit role changes, syntax exposure and actual short-window fees."""
import argparse
from collections import Counter,defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_verify import paired
from ts_r96_report import FAMILIES

BASE=ROOT/'runs/ts_r102/fixed'
VERSIONS=(82,92,100,102)
UNIT=32768


def read(name,length,exposure=False):
    ref,path,sig,pics,rd=paired(name,'reference')
    s=ref['signature']
    if s['frames']!=length or length not in (33,65) or '--IntraPeriod=64' not in s['flags']:
        raise ValueError('expected RA IP64 short window')
    kind={int(poc):(int(layer),type_) for poc,layer,type_ in re.findall(
          r'^POC\s+(\d+).*?TId:\s*(\d+)\s*\(\s*(\w+),', (path/'encode.log').read_text(),re.M)}
    if (list(kind)!=list(rd) or not kind[0][1].startswith('IDR') or kind[32]!=(0,'TRAIL')
        or (length==65 and kind[64]!=(0,'CRA'))):raise ValueError('unexpected endpoint role')
    sig2={k:v for k,v in sig.items() if k not in ('frames','flags')}
    opts=list(s['flags']);opts[opts.index('-f')+1]='LENGTH'
    sig2['flags']=opts
    receipts={'reference':sha(path.parent/'ok.json')}
    stages={}
    if exposure:
        from ts_target_scope import role
        if role('RA',sig['sequence']) not in ('primary','supplementary'):raise ValueError('R122 panel')
    for version in ((82,109,114,122) if exposure else VERSIONS):
        base=ROOT/f'runs/ts_r{122 if version>=114 else 114}/fixed' if exposure else BASE
        d=base/f'v{version}'/name
        m,folder=verify(d)
        if (m['inputs']['reference_receipt']!=receipts['reference'] or m['inputs']['version']!=version or
                m['inputs']['source']!=ref['outputs']['stream.bin'] or
                check_log(folder/'decode.log',length,True,True)[0]!=pics):
            raise ValueError('not the same trajectory')
        with (folder/'pictures.csv').open() as f:
            table=[{k:int(v) for k,v in x.items()} for x in csv.DictReader(f)]
        if [r['poc'] for r in table]!=list(rd) or sum(r['total'] for r in table)!=m['delta']:
            raise ValueError('physical or display mismatch')
        samples=defaultdict(Counter)
        for line in (folder/'account.log').read_text().splitlines():
            if not line.startswith('R78_P '):continue
            i,arm,f,n,_,v,*_=map(int,line.split()[1:])
            if arm not in (0,28) or not 0<=f<len(FAMILIES):raise ValueError('wrong branch')
            rec=samples[i,f]
            rec[arm]+=n
            rec['q15']+=v if arm else -v
        result={}
        for ix,r in enumerate(table):
            p=r['poc']
            if r['base_bits']!=int(rd[p][0]) or r['index']!=ix:
                raise ValueError('anchor rate or order changed')
            for f,label in enumerate(FAMILIES):
                rec=samples[ix,f]
                if rec[0]!=rec[28]:raise ValueError('event feedback in '+label)
                r[label+'_count']=rec[0];r[label+'_q15']=rec['q15']
            if sum(r[x+'_q15'] for x in FAMILIES)!=r['frac_q15']:raise ValueError('cost ledger broken')
            result[p]=r
        stages[version]=result
        receipts[str(version)]=sha(d/'ok.json')
    return stages,receipts,sig2,pics,rd,kind


def aggregate(table,positions):
    out=Counter()
    for p in positions:out.update(table[p])
    return out


def templates(t):
    forecast={}
    r=list(range(33))
    for label,indices in [('phase',r+[0]+list(range(1,32))),('repeat',r+list(range(1,33)))]:
        forecast[label]=aggregate(t,indices)
    return forecast


def predict(rows,fp):
    out=[]
    for version,table in rows.items():
        i=table[0];b=table[32];u=aggregate(table,range(1,32))
        model=templates(table)
        for field in ('base_bits','frac_q15','sps'):
            print(0,i[field],b[field],u[field],model['phase'][field],model['repeat'][field],file=fp)
        for role,data in model.items():
            bits=data['frac_q15']/UNIT+data['sps']
            out.append(dict(version=version,assumption=role,anchor_bits=data['base_bits'],
                fractional_q15=data['frac_q15'],sps_bits=data['sps'],forecast_delta_bits=bits,
                forecast_pct=100*bits/data['base_bits']))
    return out


def compare(early,actual,fp):
    outputs=[];parts=[]
    for v,table in early.items():
        source=aggregate(table,range(33))
        real=actual[v]
        first=aggregate(real,range(33))
        following=aggregate(real,range(33,65))
        target=aggregate(real,range(65))
        for label,forecast in templates(table).items():
            sums=[Fraction(),Fraction()]
            for segment,original,measured in [('prefix',source,first),('second',forecast.copy(),following)]:
                if segment=='second':original.subtract(source)
                for f in FAMILIES:
                    n=measured[f+'_count'];m=original[f+'_count']
                    d=measured[f+'_q15'];e=original[f+'_q15']
                    a=Fraction(d,n) if n else Fraction()
                    b=Fraction(e,m) if m else Fraction()
                    cov=(n-m)*(a+b)/2
                    response=(n+m)*(a-b)/2
                    if cov+response!=d-e:raise ValueError('family partition')
                    print(1,n,m,d,e,cov.numerator,cov.denominator,response.numerator,response.denominator,file=fp)
                    sums[0]+=cov;sums[1]+=response
                    parts.append(dict(version=v,assumption=label,segment=segment,family=f,
                        expected_events=m,observed_events=n,predicted_q15=e,actual_q15=d,
                        count_error_bits=float(cov/UNIT),price_error_bits=float(response/UNIT)))
            a=target['base_bits'];b=forecast['base_bits']
            d=target['frac_q15'];e=forecast['frac_q15']
            h=target['sps'];g=forecast['sps']
            paid=UNIT*target['total'];pred=e+UNIT*g
            cross=paid*b-pred*a
            print(2,a,b,d,e,h,g,target['renorm'],target['flush'],target['escape'],target['total'],cross,file=fp)
            terms=dict(count=sums[0],price=sums[1],interval=target['interval_q15']-d,
                       renorm=UNIT*target['renorm']-target['interval_q15'],flush=UNIT*target['flush'],
                       escape=UNIT*target['escape'],header=UNIT*(h-g),anchor=Fraction(-pred*(a-b),b))
            if sum(terms.values())*b!=cross:raise ValueError('rate ratio discrepancy')
            row=dict(version=v,assumption=label,anchor_bits=a,forecast_anchor=b,actual_delta_bits=target['total'],
                actual_pct=100*paid/(UNIT*a),forecast_pct=100*pred/(UNIT*b),error_pp=100*cross/(a*b*UNIT),
                prefix_charge_error_bits=(first['frac_q15']-source['frac_q15'])/UNIT,
                next_charge_error_bits=(following['frac_q15']-e+source['frac_q15'])/UNIT,
                **{k+'_pp':float(t*100/(a*UNIT)) for k,t in terms.items()})
            outputs.append(row)
    return outputs,parts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',help='signed 33-picture source')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--retrospective',action='store_true',help='already observed the 65-frame target')
    p.add_argument('--validate',type=Path,help='folder with previously sealed prediction')
    p.add_argument('--exposure',action='store_true',help='compare R82, R109, R114 and R122 on signed B/C windows')
    a=p.parse_args()
    new=a.name.replace('_n33_','_n65_')
    if a.name==new or not a.name.startswith('RA_'):p.error('source identity')
    if not a.validate and not a.retrospective and (AREA/'points'/new).exists():
        raise ValueError('target already started, use retrospective')
    src=read(a.name,33,a.exposure)
    a.out.mkdir(parents=True,exist_ok=True)
    signed=dict(source=a.name,target=new,source_receipts=src[1],algorithm=sha(Path(__file__)),
                model=sha(ROOT/'lean/TSPred/PhaseForecast.lean'),checker=sha(ROOT/'lean/CheckPhaseForecast.lean'))
    import io
    proof=io.StringIO()
    pred=predict(src[0],proof)
    if a.validate:
        orig=load(a.validate/'identity.json')
        if (any(orig[k]!=v for k,v in signed.items()) or orig['prediction']!=sha(a.validate/'forecast.csv')
             or orig['witness']!=sha(a.validate/'exact.txt')):raise ValueError('changed prediction or source')
        dst=read(new,65,a.exposure)
        if src[2]!=dst[2] or list(dst[4])[:33]!=list(src[4]):raise ValueError('different operating conditions')
        if any(dst[5][p][0]!=src[5][p][0] for p in range(33)):raise ValueError('layer mismatch')
        signed.update(target_receipts=dst[1],prior=sha(a.validate/'identity.json'),
            retrospective=orig['retrospective'],shared_prefix_md5=sum(src[3][i]==dst[3][i] for i in range(33)),
            shared_prefix_hex_quality=sum(src[4][i][1:]==dst[4][i][1:] for i in range(33)),
            shared_prefix_rate=sum(src[4][i][0]==dst[4][i][0] for i in range(33)))
        summary,parts=compare(src[0],dst[0],proof)
        write_csv(a.out/'error.csv',summary)
        write_csv(a.out/'families.csv',parts)
    else:
        signed.update(retrospective=a.retrospective)
    checkpoint=a.out/'exact.txt'
    publish_text(checkpoint,proof.getvalue())
    result=subprocess.check_output(['lake','env','lean','--run','CheckPhaseForecast.lean',str(checkpoint.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    if result!=f'forecasts=12 splits={160 if a.validate else 0} verified={8 if a.validate else 0}':
        raise ValueError(result)
    write_csv(a.out/'forecast.csv',pred)
    digest=sha(a.out/'forecast.csv')
    if a.validate and digest!=orig['prediction']:raise ValueError('forecast changed')
    signed.update(lean=result,witness=sha(checkpoint),prediction=digest)
    publish_text(a.out/'identity.json',json.dumps(signed,indent=2)+'\n')
    print(result,[(r['version'],round(r['forecast_pct'],5)) for r in pred if r['assumption']=='phase'])


if __name__=='__main__':main()
