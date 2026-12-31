"""Independent analytic checks of the terminal range bound, with true discrete payload lengths."""
from data9 import *
from combine import inventory
def verify_range():
    # All rows are supported by the experiment's integer price evaluator.
    for v in range(64,511):
        for q in range(256):
            lps=1+((v*q)>>9)
            u=v-lps
            assert 64<=(u<<(u<256))<=510
            assert 64<=(lps<<min(6,9-lps.bit_length()))<=510
    n=7+math.log2(510/64)
    drift=[];stability=[]
    for tag,k,m,p in inventory():
        if tag not in ['market','unseen32','main','classB','history','dev32']:continue
        v=rows(r/'node9_s3'/k/'contrib.csv')
        assert len(v)==m*20
        for q in ['pressure','early','adaptive','node64']:
            for i in range(m):
                a=v[i*20:(i+1)*20];assert all(x['case']==k and int(x['i'])==i for x in a)
                change=sum(float(x['s8'])-float(x[q])for x in a)
                raw=8*((r/('s9_'+q)/k/f'{i}.rbsp').stat().st_size-(r/'s8_fused_hi'/k/f'{i}.rbsp').stat().st_size)
                drift.append(dict(cohort=tag,case=k,frame=i,method=q,interval_delta=change,payload_delta=raw,loss_difference=raw-change))
                assert abs(raw-change)<=n+1.e-6
    assert len(drift)==3788
    save(part/'node/interval.csv',drift)
    best=max(drift,key=lambda x:abs(x['loss_difference']))
    print('interval limit',n,'largest absolute discrepancy',best)
    srcCode='''#include "lab.hpp"
int main(){
 for(int q:{255,511}){
    Out w;
    double cost=0;
    for(int j=0;j<3;j++)cost+=w.regular(0,q,nullptr);
    for(int j=0;j<5;j++){w.bypass(0);cost+=1;}
    auto k=w.k;auto r=w.v;
    w.finish();cout<<q<<' '<<k<<' '<<r<<' '<<w.buf.size()*8<<' '<<setprecision(15)<<cost<<endl;
 }
}'''
    file=t/'sharp9.cpp';file.write_text(srcCode)
    exe=r/'sharp9'
    subprocess.run(['g++','-O2','-std=c++17','-I'+str(w/'scripts/atg_e85'),'-I'+str(w/'source/Lib/CommonLib'),file,'-o',exe],check=True)
    vals=subprocess.check_output([exe],text=True).strip().splitlines()
    for line in vals:
        q,ticks,remaining,length,cost=map(float,line.split())
        assert length==ticks+16-int(ticks)%8 and abs(cost-ticks-math.log2(510/remaining))<1.e-9
        stability.append(dict(row=int(q),shifts=int(ticks),remaining=int(remaining),bits=int(length),interval_bits=cost))
    assert len(stability)==2
    assert abs(abs((stability[0]['bits']-stability[0]['interval_bits'])-(stability[1]['bits']-stability[1]['interval_bits']))-n)<1.e-8
    save(part/'node/sharp.csv',stability)
    print('sharp',vals)
if __name__=='__main__':verify_range()
