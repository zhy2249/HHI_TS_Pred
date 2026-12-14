#!/usr/bin/env python3
"""Price the nested endpoint ablations in arithmetic, holding the complete R126 syntax and reconstruction fixed."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE,group
from ts_r85_point import load,verify
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r118_selection import sample
from ts_r126_observe import WORK as R126
from ts_r129_silence import row_set
from ts_r130_centre import update,base
from ts_r131_scale import weights
from ts_r131_build import WORK
from ts_observer_sources import original_inputs

SOURCE=ROOT/'docs/experiments/results'
ARMS=('raw','pooled','centre','residual','one_quiet','any_quiet','unseen','per_quiet')


def frozen():
    a,b,c=[load(SOURCE/f'r{tag}/phase/identity.json') for tag in ('129_silence','130_centre','131_scale')]
    if any(m['training']!=list(TRAIN) for m in (a,b,c)):raise ValueError('source selection')
    k=[q[-1] for q in c['parameters']]
    if b['params'][0][-1]!=k[0]:raise ValueError('baseline slope')
    tables={tag:[] for tag in ARMS}
    for g in range(7):
        multi=weights(g)
        vals=(0,0,k[0]*multi[0],b['params'][1][-1]*multi[0],k[1]*multi[1],
              k[0]*multi[0]+k[1]*multi[1],k[4]*multi[4],k[3]*multi[3])
        for arm,v in zip(ARMS,vals,strict=True):tables[arm].append(v)
    return a['models'][0],tables


def histogram(data,_):
    result=Counter()
    for e in records(data):
        poc,tid,ctx,x,y,w,h,d,l,r,g,k,b,m,t,j,bit,q,cost=e
        expected=7 if not d else 2*l+r if d==1 else 4+l+r
        if (not 0<=poc<=64 or tid not in range(6) or min(x,y,d)<0 or min(w,h)<1 or w*h>1024 or
            k!=(w*h).bit_length()-1 or g!=expected or l not in (0,1) or r not in (0,1) or
            (not d and (l or r)) or j not in range(512) or q not in range(512) or bit not in (0,1) or
            cost!=PRICE[q][bit]-PRICE[j][bit]):raise ValueError('invalid raw decision')
        result[poc,tid,ctx,x,y,w,h,d,l,r,g,k,j,bit]+=1
    return result


def counters(data,model,params,arm):
    bank={};out=Counter()
    for e in records(data):
        poc,tid,ctx,x,y,w,h,d,l,r,g,k,b,m,t,j,bit,q,cost=e
        v=base(model,int(g in (0,4)),k,j) if arm in ('pooled','residual') else j
        dest=j if g==7 else update(bank,(poc,g),k,v,params[arm][g])
        if (v!=b or dest!=q or bank.get((poc,g),(0,0))!=(m,t)):raise ValueError('wrong exposure row')
        out.update(events=1,hits=bit,changed=int(q!=j),base_q15=PRICE[j][bit],
                   delta_q15=cost,good=int(cost<0),bad=int(cost>0))
    return out


def measure(name,work,model,params,arm):
    first=arm in ('pooled','residual')
    table=' '.join(map(str,params[arm]))+'\n'+''.join(' '.join(str(base(model,1,k,j) if first else j)
         for j in range(512))+'\n' for k in range(11))
    return sample(name,work,arm,version=126,label='R131 ',serialized=table,parse=histogram,
                  counter=lambda data:counters(data,model,params,arm))


def audit(names,work,out):
    if len(names)!=len(set(names)):raise ValueError('repeated window')
    original_inputs(load(work/'mirror/build.json'),'c68b269',
        ['source/Lib/CommonLib/TsBracketOdds.h','source/Lib/CommonLib/TsExposure.h',
         'source/Lib/DecoderLib/CABACReader.cpp','source/Lib/CommonLib/TsTemporal.h'])
    model,params=frozen()
    expected={}
    for tag in ('130_centre','131_scale'):
        with (SOURCE/f'r{tag}/phase/points.csv').open() as fp:
            for row in csv.DictReader(fp):
                key=row['name'];m=expected.setdefault(key,{})
                for arm in ARMS[1:]:
                    if arm in row:m[arm]=int(row[arm])
    results=[];classes=[]
    with tempfile.TemporaryDirectory(dir=work) as directory:
        witness=Path(directory)/'events'
        with witness.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            for u,v in model['pools']:print(1,u,v,file=fp)
            for arm in ARMS:print(2,*params[arm],file=fp)
            for name in names:
                data=[]
                for arm in ARMS:
                    p,txt,h=measure(name,work,model,params,arm)
                    if arm=='raw':baseline=h
                    if h!=baseline:raise ValueError('changed skip decisions')
                    if name in expected and expected[name].get(arm,0)!=p['delta_q15']:
                        raise ValueError(f'changed price {name} {arm}')
                    p['calibration_panel']=int(name in expected)
                    results.append(p);data.append(records(txt))
                pre=iter(row_set(name)[0]) if name in expected else None
                print(3,file=fp)
                phase=Counter();basecost=Counter();population=Counter()
                for row in zip(*data,strict=True):
                    e=row[0];poc,tid,ctx,x,y,w,h,d,l,r,g,k,b,m,t,j,bit,q,cost=e
                    if pre is not None:
                        u,_,band,_,_,actual=next(pre)
                        if ((u.poc,u.tid,u.ctx,u.x,u.y,u.w,u.h,group(u),band,actual,u.bit)!=
                           (poc,tid,ctx,x,y,w,h,g,k,j,bit) or
                           (g<7 and (u.dl!=d or u.dr!=d or int(u.left>0)!=l or int(u.right>0)!=r))):
                            raise ValueError(f'R112 vs R126 {e}')
                    if any(v[:12]!=e[:12] or v[15:17]!=e[15:17] for v in row):raise ValueError('order')
                    band='first' if poc<=32 else 'second'
                    population[poc]+=1
                    basecost[poc]+=PRICE[j][bit]
                    phase[band,g,'events']+=1
                    phase[band,g,'ones']+=bit
                    for arm,v in zip(ARMS,row,strict=True):
                        phase[band,g,arm]+=v[-1]
                    print(4,poc,w,h,d,l,r,g,k,j,bit,*(a for z in row for a in (*z[12:15],z[17])),file=fp)
                if pre is not None and next(pre,None) is not None:raise ValueError('truncated observation')
                for band,g in sorted({(b,g) for b,g,k in phase}):
                    classes.append(dict(name=name,gop=band,group=g,**{k:phase[band,g,k] for k in ('events','ones',*ARMS)}))
                signed,folder=verify(R126/'fixed/v126'/name)
                with (folder/'pictures.csv').open() as f:
                    order={int(t['index']):int(t['poc']) for t in csv.DictReader(f)}
                costs=Counter()
                for line in (folder/'account.log').read_text().splitlines():
                    if not line.startswith('R78_P '):continue
                    i,b,f,n,_,fee,*_=map(int,line.split()[1:])
                    if f==5 and b==28:
                        if population[order[i]]!=n or basecost[order[i]]!=fee:raise ValueError('picture baseline')
                        costs.update(events=n,base=fee)
                if costs!=Counter(events=sum(baseline.values()),base=results[-1]['base_q15']) or not order:
                    raise ValueError('wrong R126 charge')
        status=subprocess.check_output(['lake','env','lean','--run','CheckLiveScale.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(p['events'] for p in results if p['arm']=='raw')
        fees=[sum(p['delta_q15'] for p in results if p['arm']==a) for a in ARMS]
        if status!=f'n={n} charges='+' '.join(map(str,fees)):raise ValueError(status)
        proof=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',results);write_csv(out/'classes.csv',classes)
    meta=dict(training=TRAIN,params=params,checked=status,proof=proof,checker=sha(ROOT/'lean/CheckLiveScale.lean'),
              observer=sha(work/'mirror/DecoderApp'),scope='R126 fixed headers and decisions. Rewritten bytes only. Separate 33 from 65.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    audit(a.names,a.work.resolve(),a.out.resolve())
