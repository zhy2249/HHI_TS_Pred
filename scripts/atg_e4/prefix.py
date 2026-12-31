"""Compare terminal selection and explicit selection on the same 16 candidates."""
from collections import Counter
from pathlib import Path
from statistics import mean
import subprocess,argparse
from evaluate import check,save,sha,RUN
from jcost import rows
from report import curves,ts

def price(a):
    dest=a.run/'e42/reports'
    out=[];variants=[];head=[]
    for sample in rows(a.index/'CE_points.csv'):
        key=sample['case']
        d=a.run/'e42/streams'/key
        if not (d/'result.json').is_file():
            check(a.partial,'missing E4.2 '+key)
            continue
        src=a.run/'windows'/key if sample['reuse']=='True' else (a.run/sample['test_source']).parent/'current'
        flag=d/'prefix.sha'
        token=sha(a.run/'prefix.exe')+sha(d/'test.bin')
        if not flag.exists() or flag.read_text()!=token:
            subprocess.run([a.run/'prefix.exe',src,d,'32'],check=True)
            flag.write_text(token)
        cur=rows(d/'data.csv')
        pref=rows(d/'prefix.csv')
        check(len(cur)==len(pref)==32,'count')
        for x,y in zip(cur,pref):
            check(x['index']==y['index'] and x['mask']==y['tail_mask'] and int(x['wire5'])==int(y['best_tail']),'match')
        bytes1=sum(int(y['best_prefix'])-int(y['best_tail']) for y in pref)
        bytes2=sum(int(y['matched_prefix'])-int(y['best_tail']) for y in pref)
        b0,b4,b5=[sum(int(v[k]) for v in cur) for k in ('bits0','bits4','bits5')]
        bp=b5+8*bytes1
        out.append(dict(case=key,cls=sample['cls'],window=sample['cohort'][-1],qp=sample['qp'],bits0=b0,bits4=b4,
                        bits_tail=b5,bits_prefix=bp,selector_saving=8*bytes1,matched_saving=8*bytes2,
                        same_mask_raw_extra=sum(int(y['raw_extra_bits']) for y in pref),
                        different_mask=sum(y['tail_mask']!=y['prefix_mask'] for y in pref),
                        prefix_better=sum(int(y['best_prefix'])<int(y['best_tail']) for y in pref),
                        prefix_equal=sum(int(y['best_prefix'])==int(y['best_tail']) for y in pref)))
        for target,numerator,denominator,offset,ref in [(variants,bp,b0,bp-b0,0),(head,b5,bp,b5-b0,bp-b0)]:
            z=dict(sample)
            z.update(qp=int(sample['qp']),depth='terminal_vs_prefix' if target is head else 'prefix_vs_current',
                     anchor_rate_kbps=denominator*int(z['fps'])/32000,
                     test_rate_kbps=numerator*int(z['fps'])/32000,file0=int(sample['file0'])+ref,filet=int(sample['file0'])+offset)
            for k in ts.METRICS[1:]:
                for s in ('anchor_','test_'):z[s+k]=float(z[s+k])
            target.append(z)
    check(bool(out),'no comparisons')
    save(dest/'prefix_cost.csv',out)
    grouped=[]
    for data in (variants,head):
        scores,qp,avg=curves(data)
        grouped.extend(scores)
    if grouped:save(dest/'prefix_curves.csv',grouped)
    if not a.partial:check(len(grouped)==56 and len(out)==56,'complete')
    print('prefix comparison',len(out),sum(v['selector_saving'] for v in out),'bits net',
          sum(v['prefix_better'] for v in out),'cheaper')
    for n in ('terminal_vs_prefix','prefix_vs_current'):
        v=[z for z in grouped if z['depth']==n and z['rate_basis']=='HHI']
        if v:print(n,len(v),mean(t['bd_611_pct'] for t in v))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--index',type=Path,required=True)
    p.add_argument('--partial',action='store_true')
    price(p.parse_args())
