"""Derive compact reproduction tables. Check fixed training, timing and analysis boundaries."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import json
import re
import math
import argparse
from jcost import rows
from evaluate import ROOT,RUN,check,sha,save

def check_table():
    src=(ROOT/'source/Lib/CommonLib/Contexts.cpp').read_text()
    body=src.split('m_binFracBits[512] = {')[1].split('};')[0]
    prices=[tuple(map(int,b)) for b in re.findall(r'{\s*{\s*(\d+),\s*(\d+)\s*}\s*}',body)]
    ref=[tuple(round(-32768*math.log2(p/1024)) for p in (1023-2*i,2*i+1)) for i in range(512)]
    check(prices==ref,'Q15')
    s=(ROOT/'source/Lib/CommonLib/AtgE4Table.inc').read_text()
    odds=list(map(int,re.findall(r'\d+',s.split('odds[')[-1])))[1:]
    check(len(odds)==97*512 and odds[48*512:49*512]==list(range(512)),'odds')
    for width in (256,510):
        def split(r):
            lps=(width*min(r,511-r)>>9)+1
            return lps if r<256 else width-lps
        v=[split(odds[512*i+256]) for i in range(97)]
        check(all(a<b for a,b in zip(v,v[1:])),'width separation')
    for w in range(64,512):
        for i in range(256):
            lps=1+(w*i>>9)
            mps=w-lps
            small=lps<<min(6,9-lps.bit_length())
            big=mps*(1+(mps<256))
            check(64<=small<=511 and 64<=big<=511,'width closure')

def design(run,dest):
    out=[]
    for model in ('static','value','context','full'):
        for j in range(4):
            fold=run/'why'/model
            log=rows(fold/f'stage{j}.csv')
            table=fold/f'table{j}.txt'
            if model=='full':check(sha(table)==sha(run/'fit'/table.name),'table reproducibility')
            for k,g in enumerate(('fit','screen')):
                sample=[z for z in log if int(z['group'])==k]
                s=sum(float(z['saved']) for z in sample)
                b=sum(int(z['entropy_bits']) for z in sample)
                head=(run/'why'/(model+'.log')).read_text().splitlines()[j]
                v=float(re.search(r'\b'+('dev' if k==0 else 'screen')+r'=([.\d-]+)',head).group(1))
                check(abs(100*s/b-v)<2e-5,'fit consistency')
                out.append(dict(model=model,lag=j+1,sample=g,streams=len(sample),cells=len(table.read_text().splitlines()),
                                current_payload=b,ideal_saved_pct=v,table_sha=sha(table)))
    save(dest/'training.csv',out)
    ctx={}
    for record in (run/'ctx.txt').read_text().splitlines():
        start,n,label=record.split()
        for j in range(int(n)):ctx.setdefault(int(start)+j,label.split('[')[0])
    check(set(ctx)==set(range(1362)),('unmapped IDs',set(range(1362))-set(ctx)))
    check([i for i in sorted(ctx) if ctx[i]=='SignPredFlag']==list(range(1299,1307)),'sign mapping')
    chosen=rows(run/'why/ablate.csv')
    a=defaultdict(Counter)
    by=defaultdict(Counter)
    for z in rows(run/'why/attribution.csv'):
        key=(int(z['group']),ctx[int(z['target'])])
        counts={k:int(x) for k,x in z.items() if k not in ['case','group','target']}
        a[key].update(counts)
        by[z['case']].update(counts)
    out=[]
    for z in chosen:
        k=z['case']
        check(by[k]['all24']==24*int(z['full']),'attribution '+k)
        check(int(z['full'])-int(z['removeTargetSign'])==by[k]['signTarget24']/24,'sign marginal')
        out.append(dict(case=k,sample=('fit','screen')[int(z['group'])],
                        **{x:int(v)/32768 for x,v in z.items() if x not in ('case','group')}))
    save(dest/'ablation.csv',out)
    save(dest/'contributions.csv',
         [dict(sample=('fit','screen')[i],family=f,bins=u['bins'],
               **{k.removesuffix('24'):v/(24*32768) for k,v in u.items() if k!='bins'})
          for (i,f),u in sorted(a.items())])
    vals=Counter()
    for (i,f),v in a.items():
        if i:vals.update(v)
    print('Q15 screen', {k:round(v/(24*32768),2) for k,v in vals.items() if k!='bins'})
    print('sign bins',a[1,'SignPredFlag']['bins'])

def retention(run,dest):
    path=run/'retention'
    cap={z['rule']:z for z in rows(path/'capacity.csv')}
    opt={(z['budget'],z['bound']):z for z in rows(path/'optimum.csv')}
    scores=rows(path/'compact.csv')
    intervals={(z['case'],z['rule']):z for z in rows(path/'bounds.csv')}
    check(len(intervals)==168 and len(scores)==192,'retention')
    result=[]
    for rule,meta in cap.items():
        check(math.prod(int(meta['n'+str(j)]) for j in range(1,5))==int(meta['capacity'])
              and (int(meta['capacity'])-1).bit_length()==int(meta['bits']),'capacity')
        for i,g in enumerate(['fit','screen']):
            subset=[z for z in scores if z['rule']==rule and z['group']==str(i)]
            q0=qt=qfull=b0=bt=bfull=lo=hi=0
            for z in subset:
                key=z['case']
                m=intervals[key,'8888' if rule=='exact' else rule]
                n=next(w for w in scores if w['case']==key and w['rule']=='exact')
                check(int(m['full_q15'])==int(n['q15']) and
                      int(z['q15'])-int(n['q15'])==(0 if rule=='exact' else int(m['loss_q15'])),'prices')
                flow=rows(run/'verified/archive/d4'/key/'detail.csv')
                check(int(n['q15'])==sum(int(y['q15_t']) for y in flow) and int(m['raw_q15'])==sum(int(y['q15_0']) for y in flow),'original')
                q0+=int(m['raw_q15']);qt+=int(z['q15']);qfull+=int(n['q15'])
                b0+=8*int(z['bytes0']);bt+=8*int(z['bytes_t']);bfull+=8*int(n['bytes_t'])
                if rule!='exact':
                    lo+=int(m['lo_24q15'])
                    hi+=int(m['hi_24q15'])
            check(lo<=24*(qt-qfull)<=hi,'policy interval')
            lower=upper=''
            if i==0 and rule!='exact':
                lower=float(opt[rule,'lower']['drop_bits'])
                upper=float(opt[rule,'upper']['drop_bits'])
                check(hi==int(opt[rule,'upper']['drop_24q15']) and lo>=int(opt[rule,'lower']['drop_24q15']),'dual')
            result.append(dict(**meta,sample=g,streams=len(subset),payload0=b0,saved=b0-bt,
                               keptPct=100*(b0-bt)/(b0-bfull),estimatedSaved=(q0-qt)/32768,
                               estimatedKeptPct=100*(q0-qt)/(q0-qfull),lossLo=lo/24/32768,loss=(qt-qfull)/32768,
                               lossHi=hi/24/32768,optimalLower=lower,optimalUpper=upper))
    save(dest/'retention.csv',result)
    save(dest/'dual.csv',list(opt.values()))
    count=(run/'memory12.log').read_text().splitlines()
    base=int(count[4].split()[-1])
    r=[]
    for s in count[5:9]:
        z=s.split()
        d=dict(zip(z[::2],map(int,z[1::2])))
        check(base-d['skipped']-d['collisions']==d['retained'],'history count')
        base=d['retained'];r.append(d)
    check(2**37<base==143427723149<int(cap['exact']['capacity'])<2**38,'width certificate')
    save(dest/'separation.csv',r)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    p.add_argument('--dest',type=Path,required=True)
    a=p.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    check_table()
    design(a.run,a.dest)
    retention(a.run,a.dest)
    print('E4 verified estimates and finite memory')
