#!/usr/bin/env python3
"""Check the TQ5 discrete derivation and recompute per-title results. Python 3 only."""
from pathlib import Path
from statistics import mean, median
import math, csv, json, hashlib, random
R=Path(__file__).resolve().parent
D=R/'data'
def read(s):
 with (D/s).open(encoding='utf8') as f:return list(csv.DictReader(f))
def eq(x,y,margin=1e-8):
 if abs(float(x)-float(y))>margin:raise ValueError((x,y))
def verify_example():
 row=json.loads((D/'example.json').read_text())
 a=[[64]*4,[83,36,-36,-83],[64,-64,-64,64],[36,-83,83,-36]]
 def matrix(v):return [v[i*4:(i+1)*4]for i in range(4)]
 def transpose(v):return list(zip(*v))
 def mul(A,B,k):
    return [[(sum(x*y for x,y in zip(u,v))+(1<<(k-1)))>>k for v in transpose(B)]for u in A]
 d=matrix(row['filter_difference'])
 D0=mul(a,mul(d,transpose(a),3),8)
 assert sum(D0,[])==row['transformed']
 w=[2 if q else 1 if p>=128 else -1 for q,p in zip(row['q'],row['raw'])]
 assert w==row['weights']
 z=[x*y for x,y in zip(sum(D0,[]),w)]
 assert z==row['weighted']
 v=mul(mul(transpose(a),matrix(z),7),a,10)
 assert sum(v,[])==row['inverse']
 c=[(1 if x>0 else -1)*((abs(x)+4)>>3)for x in sum(v,[])]
 assert c==row['adjustment']
 assert row['deltaSSE']==sum((x-y)**2-x*x for x,y in zip(row['baseError'],c))==6
 print('Exact 4x4 example including increased distortion verified')
def proof():
 rng=random.Random(501)
 for _ in range(2048):
    a,b=(rng.randrange(-1000,1001)for i in range(2))
    h,k=(rng.randrange(1,1001)for i in range(2))
    eq(a*a/h+b*b/k-(a+b)**2/(h+k),h*k/(h+k)*(a/h-b/k)**2)
    vals=lambda g,t:[2*i*g-i*i*t for i in (-1,1)]
    f,s=vals(a,h),vals(b,k)
    assert max(f)+max(s)>=max(vals(a+b,h+k))
    assert (max(f)+max(s)==max(vals(a+b,h+k)))==(a*b>=0)
 print('2048 finite decision and risk identities verified')
def checks():
 for entry in (R/'SHA256SUMS').read_text().splitlines():
    h,name=entry.split('  ',1);assert hashlib.sha256((R/name).read_bytes()).hexdigest()==h
 proof();verify_example()
 src=read('local.csv')
 for t in src:
    assert int(t['out_sse'])-int(t['base_sse'])==int(t['dSSE'])
    eq(float(t['eqBits']),float(t['intra'])+float(t['inter']))
    for g in (2,3):
        ref=next(e for e in read('inputs.csv') if e['key']==t['key']and e['model']==('W1'if g==2 else 'J3-Add'))
        eq(100*float(t['eqBits'])/int(ref['bits']),t[f'vs_g{g}_eq_pct'])
 for s in ('dev','transfer'):
    print(s,'F1 equivalent vs J3-Add',mean(float(t['vs_g3_eq_pct'])for t in src if t['role']==s and t['method']=='F1'))
 for a in read('conditional.csv'):
    eq(float(a['split_dev'])-float(a['base_dev']),a['diff_dev'])
    eq(float(a['split_transfer'])-float(a['base_transfer']),a['diff_transfer'])
    assert float(a['diff_dev']) >= 0
 for a in read('mark.csv'):eq(float(a['Gmark'])/2,a['proxy_gain'])
 for stem in ('','short_','F4_','ablation_'):
    points=read(stem+'points.csv');curves=read(stem+'curves.csv');qp=read(stem+'qps.csv')
    for r in curves:
        match=lambda p:all(p[u]==r[u]for u in ('sequence','model','ref'))
        ps=[p for p in points if match(p)];qs=[p for p in qp if match(p)]
        assert sorted(int(p['qp'])for p in ps)==[22,27,32,37]==sorted(int(p['qp'])for p in qs)
        def recompute(row,partial=None):
            def axis(s,c):
                out=[]
                for p in ps:
                    use=s if partial is None or p['qp']==partial else 'anchor'
                    out.append((float(p[use+'_psnr_'+c+'_db']),float(p[use+'_rate_kbps'])))
                return out
            bd=[bd_rate(axis('anchor',i),axis('test',i))[0] for i in 'yuv']
            for c,z in zip('yuv',bd):eq(row['bd_'+c+'_pct'],z)
            eq(row['bd_611_pct'],(6*bd[0]+bd[1]+bd[2])/8)
        recompute(r)
        for q in qs:recompute(q,q['qp'])
    pairs=sorted({(r['model'],r['ref'])for r in curves})
    for a,b in pairs:
        a0=[r for r in curves if r['model']==a and r['ref']==b]
        assert len(a0)==2
        value=mean(float(r['bd_611_pct'])for r in a0)
        print(stem or 'LB32',a,'vs',b,round(value,6))
        if stem!='F4_':eq(next(r for r in read(stem+'results.csv')if r['model']==a and r['ref']==b)['bd_611_pct'],value)
 for t in read('cost.csv'):
    vals=[float(i['cpu'])for i in read('clock.csv')if all(t[v]==i[v]for v in ('key','group','rule'))]
    assert len(vals)==4
    eq(t['seconds'],median(vals))
 for a in read('extra_cost.csv'):
    values=[float(b['seconds'])for b in read('extra_clock.csv') if b['key']==a['key']and b['profile']==a['profile']]
    eq(median(values),a['median'])
 for z in read('control.csv'):
    assert z['firstVCL']=='True'and z['md5']=='3'
 for z in read('closed.csv'):
    assert z['firstMatch']=='True'and z['md5']=='3'
 print('PASS')

# Integration from HHI scripts/ts_fixed_analyze.py
def pchip_integral(x, y, lo, hi):
    h = [b - a for a, b in zip(x, x[1:])]
    delta = [(b - a) / dx for a, b, dx in zip(y, y[1:], h)]
    slopes = [0.0] * len(x)
    for k in range(1, len(x) - 1):
        if delta[k-1] * delta[k] > 0:
            w1, w2 = 2*h[k] + h[k-1], h[k] + 2*h[k-1]
            slopes[k] = (w1 + w2) / (w1/delta[k-1] + w2/delta[k])
    def edge(a, b, da, db):
        d = ((2*a + b)*da - a*db) / (a+b)
        if d*da <= 0:
            return 0.0
        if da*db < 0 and abs(d) > 3*abs(da):
            return 3*da
        return d
    slopes[0] = edge(h[0], h[1], delta[0], delta[1])
    slopes[-1] = edge(h[-1], h[-2], delta[-1], delta[-2])
    total = 0.0
    for k, width in enumerate(h):
        a, b = max(lo, x[k]), min(hi, x[k+1])
        if a >= b:
            continue
        c0, c1 = y[k], slopes[k]
        c2 = (3*delta[k] - 2*slopes[k] - slopes[k+1]) / width
        c3 = (slopes[k] + slopes[k+1] - 2*delta[k]) / width**2
        def primitive(t):
            return c0*t + c1*t*t/2 + c2*t**3/3 + c3*t**4/4
        total += primitive(b-x[k]) - primitive(a-x[k])
    return total


def cubic_integral(x, y, lo, hi):
    # Integrate the four-point Lagrange interpolant after centering x.
    center = (lo + hi)/2
    xs = [v-center for v in x]
    total = 0.0
    for i in range(len(xs)):
        poly, denominator = [1.0], 1.0
        for j in range(len(xs)):
            if i == j:
                continue
            new = [0.0] * (len(poly)+1)
            for k, value in enumerate(poly):
                new[k] -= value*xs[j]
                new[k+1] += value
            poly = new
            denominator *= xs[i]-xs[j]
        area = sum(c*((hi-center)**(k+1)-(lo-center)**(k+1))/(k+1) for k, c in enumerate(poly))
        total += y[i]*area/denominator
    return total


def bd_rate(anchor, test, method='pchip'):
    # Each point is (quality in dB, rate in kbps).
    a, b = sorted(anchor), sorted(test)
    for curve in (a, b):
        assert len(curve) == 4 and all(r > 0 and math.isfinite(q+r) for q, r in curve)
        assert all(q1 < q2 and r1 < r2 for (q1,r1),(q2,r2) in zip(curve,curve[1:])), curve
    lo, hi = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
    assert hi > lo, 'No overlapping quality interval'
    integrate = pchip_integral if method == 'pchip' else cubic_integral
    area = []
    for curve in (a,b):
        area.append(integrate([q for q,r in curve], [math.log(r) for q,r in curve], lo, hi))
    return 100*math.expm1((area[1]-area[0])/(hi-lo)), lo, hi



if __name__=="__main__":checks()
