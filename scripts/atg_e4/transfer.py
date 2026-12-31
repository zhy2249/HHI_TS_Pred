"""An exact finite-change attribution for this project's same-quality PCHIP integral."""
import argparse
from collections import defaultdict
import math
import random
import sys
from pathlib import Path

from jcost import rows
from evaluate import QPS,check,save,RUN,ROOT
sys.path.insert(0,str(ROOT/'scripts'))
from ts_fixed_analyze import bd_rate

def weights(x,y,z):
    # x: identical PSNR samples in increasing order, y,z: natural log-rates.
    n=len(x)
    assert n>=3 and len(y)==len(z)==n
    h=[b-a for a,b in zip(x,x[1:])]
    check(min(h)>0,'quality order')
    p,q=([ (b-a)/l for a,b,l in zip(r,r[1:],h)] for r in [y,z])
    check(min(p)>0 and min(q)>0,'rate order')
    # Integral coefficients of the ordinates and the endpoint tangents.
    left=[0.]+h
    right=h+[0.]
    t=[(a+b)/2 for a,b in zip(left,right)]
    k=[(b*b-a*a)/12 for a,b in zip(left,right)]
    r=[0.]*(n-1)
    def edge(i,j,m):
        f=1+h[i]/(h[i]+h[j])
        g=-h[i]/(h[i]+h[j])
        d,D=(f*v[i]+g*v[j] for v in [p,q])
        if min(d,D)>=0:
            beta=1.
        elif max(d,D)<=0:
            beta=0.
        else:
            beta=(max(D,0)-max(d,0))/(D-d)
        r[i]+=beta*k[m]*f/h[i]
        r[j]+=beta*k[m]*g/h[j]
    edge(0,1,0)
    edge(n-2,n-3,n-1)
    for i in range(1,n-1):
        u=2*h[i]+h[i-1];v=2*h[i-1]+h[i]
        a,b=p[i-1:i+1];A,B=q[i-1:i+1]
        scale=(u+v)/((u*b+v*a)*(u*B+v*A))
        r[i-1]+=k[i]*scale*u*b*B/h[i-1]
        r[i]+=k[i]*scale*v*a*A/h[i]
    w=[(f+a-b)/(x[-1]-x[0]) for f,a,b in zip(t,[0.]+r,r+[0.])]
    d=[b-a for a,b in zip(y,z)]
    s=math.fsum(a*b for a,b in zip(w,d))
    neg=sum(max(0,-v) for v in w)
    lo=min(d)-neg*(max(d)-min(d))
    hi=max(d)+neg*(max(d)-min(d))
    check(abs(math.fsum(w)-1)<1.e-11 and lo-1.e-11<=s<=hi+1.e-11,'bound')
    return w,s,lo,hi

def logmean(x,y):
    return x if x==y else (y-x)/math.log1p((y-x)/x)

def curve(x,a,b):
    w,s,lo,hi=weights(x,list(map(math.log,a)),list(map(math.log,b)))
    ref=bd_rate(list(zip(x,a)),list(zip(x,b)))[0]
    check(abs(100*math.expm1(s)-ref)<1.e-8,'independent PCHIP')
    factor=100*(math.expm1(s)/s if s else 1.)
    coeff=[factor*u/logmean(v,z) for u,v,z in zip(w,a,b)]
    calc=math.fsum(k*(R-r) for k,R,r in zip(coeff,b,a))
    check(abs(calc-ref)<1.e-8,'finite transfer')
    return w,coeff,ref,100*math.expm1(lo),100*math.expm1(hi),abs(calc-ref)

def test():
    rng=random.Random(4103)
    for _ in range(2000):
        x=[20.]
        y=[1.]
        z=[1.]
        for j in range(3):
            x.append(x[-1]+10**rng.uniform(-1,1))
            y.append(y[-1]*math.exp(rng.uniform(.01,1.25)))
            z.append(z[-1]*math.exp(rng.uniform(.01,1.25)))
        u=curve(x,y,z)
        v=curve(x,z,y)
        check(max(abs(a-b) for a,b in zip(u[0],v[0]))<1.e-11,'symmetry')
    x=[30,31,34,35]
    a=[10000,20000,50000,60000]
    b=[9999,19998,49995,59400]
    w,k,u,_,_,_=curve(x,a,b)
    check(w[3]<0 and abs(u-0.02486930167668)<1.e-10,'strictly better rates, worse PCHIP')
    import ts_fixed_analyze as book
    check(abs(book.workbook_bdrate(list(zip(x,a)),list(zip(x,b)))-u)<1.e-9,'workbook counterexample')
    print('matched abscissa example',x,a,b,w,u)

def run(args):
    pts=rows(args.report/('CE_points.csv' if args.ce else 'points.csv'))
    grouped=defaultdict(list)
    for r in pts:
        if not args.ce and r['cohort'] not in ('fit','screen'):continue
        grouped[r['cohort'],r['sequence'],int(r['depth'])].append(r)
    report=[];margins=[];shares=[]
    for (g,seq,depth),sample in sorted(grouped.items()):
        if len(sample)!=4:continue
        check(sorted(int(x['qp']) for x in sample)==list(QPS),'group')
        sample=sorted(sample,key=lambda x:int(x['qp']),reverse=True)
        flows=[rows((args.run/x['test_source']).parent/'detail.csv') for x in sample]
        jcost=[]
        for x,flow in zip(sample,flows):
            path=(args.run/x['test_source']).parent/'J.csv'
            if not path.exists():
                jcost.append(None)
                continue
            audit=rows(path)
            check(len(flow)==len(audit) and all(int(r['poc'])==int(z['poc']) and
                abs(float(z['dJfinal'])/float(z['lambda_pic'])-(int(r['bitst'])-int(r['bits0'])))<1.e-7
                for r,z in zip(flow,audit)),'J normalization')
            jcost.append(audit)
        a=[sum(int(r['bits0']) for r in flow) for flow in flows]
        b=[sum(int(r['bitst']) for r in flow) for flow in flows]
        results=[]
        common=dict(cohort=g,sequence=seq,depth=depth)
        for component in 'yuv':
            field='psnr_'+component+'_db'
            check(all(row['anchor_'+field]==row['test_'+field] for row in sample),'unmatched PSNR')
            x=[float(row['anchor_'+field]) for row in sample]
            results.append(curve(x,a,b))
        def avg(X):
            y,u,v=X
            return (6*y+u+v)/8
        ref=avg([r[2] for r in results])
        total=0
        for i,(p,q) in enumerate(zip(a,b)):
            c=avg([v[1][i] for v in results])
            z=math.fsum(c*(int(r['bitst'])-int(r['bits0'])) for r in flows[i])
            if jcost[i]:
                j=math.fsum(c*float(u['dJfinal'])/float(u['lambda_pic']) for u in jcost[i])
                check(abs(z-j)<1.e-10,'J contribution')
            total+=z
            one=dict(**common,case=sample[i]['case'],qp=sample[i]['qp'],bits0=p,bitst=q,has_price=bool(jcost[i]),
                     wY=results[0][0][i],wU=results[1][0][i],wV=results[2][0][i],pp_per_bit=c,pp611=z)
            report.append(one)
            if args.ce:
                for start in (0,1,8,16,24):
                    stop=1 if start==0 else start+8 if start!=1 else 8
                    delta=sum(int(v['bitst'])-int(v['bits0']) for v in flows[i][start:stop])
                    shares.append(dict(**common,case=sample[i]['case'],qp=sample[i]['qp'],start=start,end=stop-1,delta=delta,pp611=c*delta))
        check(abs(total-ref)<1.e-8,'overall finite transfer')
        margins.append(dict(**common,actual611=ref,from_frames=total,abs_gap=abs(total-ref),min_weight=min(min(r[0]) for r in results),
                            negative_mass_max=max(sum(max(0,-w) for w in r[0]) for r in results),
                            lower611=avg([r[3] for r in results]),upper611=avg([r[4] for r in results]),
                            all_prices=all(bool(x) for x in jcost)))
    check(margins,'empty')
    stem='CE_' if args.ce else ''
    save(args.report/(stem+'transfer.csv'),report)
    save(args.report/(stem+'certificate.csv'),margins)
    if args.ce:save(args.report/'CE_segments.csv',shares)
    print(len(margins),'curves, max error',max(v['abs_gap'] for v in margins),'minimum weight',min(v['min_weight'] for v in margins))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',default=RUN,type=Path)
    p.add_argument('--report',required=True,type=Path)
    p.add_argument('--ce',action='store_true')
    args=p.parse_args()
    test()
    run(args)
