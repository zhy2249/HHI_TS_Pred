from core104 import *
import math
def emit(r,d):
    k=min(2*r+1,1023-2*r);h=(1 if r<256 else -1)*(max(0,abs(d)-16)+max(0,abs(d)-48))
    if k<128:a,j,c=56*d+21*h,k,0
    elif k<256:a,j,c=40*d+3*h,k-128,7168*d+2688*h
    else:a,j,c=12*h-16*d,512-k,16384*d
    return r+((a*j+c+4096-(d>0))>>13)
def run():
    err=0
    for r in range(512):
        for u in range(-96,97):
            y=emit(r,u)
            assert 0<=y<=511 and (u!=0 or y==r)and y+emit(511-r,-u)==511
            assert (r==0 or y>=emit(r-1,u))and (u==-96 or y>=emit(r,u-1))
            ideal=512/(1+(511.5-r)/(r+.5)*math.exp(-u/64))-.5
            err=max(err,abs(y-ideal))
    for h in range(1,257):
        cost=[sum(abs(i-t)for i in range(h))for t in range(h)]
        assert cost[(h-1)//2]==min(cost)==(h*h)//4
    menu=rows(top/'menu_options.csv')
    for x in rows(trial/'Price/bounds.csv'):
        e=float(x['charge']);cap=int(x['cap'])
        best=[0.]*(cap+1)
        for i in range(20):
            opts=[q for q in menu if int(q['g'])==i and int(q['clock'])<=int(x['clock'])]
            best=[max(best[j-int(y['n'])]+float(y['reward'])-e*float(y['cost']) for y in opts if int(y['n'])<=j) for j in range(cap+1)]
        chosen=rows(top/'choices'/(x['method']+'.csv'))
        assert len(chosen)==20 and all(y in menu for y in chosen)
        assert abs(best[-1]-float(x['dual']))<1.e-10 and sum(int(y['n'])for y in chosen)<=cap
        assert abs(sum(float(y['reward'])-e*float(y['cost'])for y in chosen)-best[-1])<1.e-10
    write(M/'RDO/numerical.json',json.dumps(dict(grid=512*193,max_row_deviation=err,median_lengths=256,menu=7),indent=1))
    seal(M/'RDO',dict(source=sha(R/'versions/J1/identity.json'),sample=sha(R/'cases.csv')))
    print('integer grid, median costs and independent DP checks OK',err)
if __name__=='__main__':run()
