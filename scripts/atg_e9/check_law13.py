"""Exact finite mixtures and an independent check of the pooled tail data."""
from fractions import Fraction as F
from math import log2,log
from common_report import *
part=outD/'part7'
def check():
    outcomes=[];nchecks=0
    for i in range(6):
        for j in range(i,8):
            for k in range(5):
                a=F(i,8);b=F(j,8);w=F(k,4)
                moment=lambda l:w*a**l+(1-w)*b**l
                for test in range(1,8):
                    m=moment(test-1)
                    if not m:continue
                    h=moment(test)/m
                    if not h:continue
                    h2=moment(test+1)/moment(test)
                    var=(w*a**(test-1)*(a-h)**2+(1-w)*b**(test-1)*(b-h)**2)/m
                    assert h2-h==var/h and h2>=h
                    nchecks+=1
    for i in range(2,12):
        e=F(1,2**i);a=F(1,2)-e;b=F(1,2)+e
        h1=(a+b)/2;h2=(a*a+b*b)/(a+b)
        # The sampling frequencies of the two risk sets are proportional to 1 and h1.
        w=1/(1+h1)
        p=w*h1+(1-w)*h2
        var=w*(1-w)*(h1-h2)**2
        import decimal as dd
        dd.getcontext().prec=70
        q=lambda x:dd.Decimal(x.numerator)/dd.Decimal(x.denominator)
        lg=lambda x:q(x).ln()/dd.Decimal(2).ln()
        d=lambda x:q(x)*lg(x/p)+q(1-x)*lg((1-x)/(1-p))
        diff=q(w)*d(h1)+q(1-w)*d(h2)
        quotient=diff/q(var)
        assert quotient>=2/dd.Decimal(2).ln()
        outcomes.append(dict(i=i,eps=str(e),first=str(h1),second=str(h2),ratio=str(quotient),limit=2/log(2)))
    assert abs(float(outcomes[-1]['ratio'])-2/log(2))<1.e-9
    save(part/'law/tight.csv',outcomes)
    evidence=rows(outD/'part3/diagnostic/risk.csv')
    assert all(int(a['ones'])==int(b['n'])for a,b in zip(evidence,evidence[1:]))
    save(part/'law/observed.csv',evidence)
    raw=evidence[3:]
    vals=[int(v['ones'])/int(v['n'])for v in raw]
    weights=[int(v['n'])for v in raw]
    common=sum(a*b for a,b in zip(vals,weights))/sum(weights)
    var=sum(c*(p-common)**2 for c,p in zip(weights,vals))/sum(weights)
    gap=sum(c*(p*log2(p/common)+(1-p)*log2((1-p)/(1-common))) for c,p in zip(weights,vals))/sum(weights)
    assert gap>=2*var/log(2)
    detail=dict(exact_tests=nchecks,sample_size=sum(weights),pooled=common,curvature_bits=2*var/log(2),loss_bits=gap,total_loss=sum(weights)*gap)
    write(part/'law/summary.json',json.dumps(detail,indent=2))
    print(detail)
if __name__=='__main__':check()
