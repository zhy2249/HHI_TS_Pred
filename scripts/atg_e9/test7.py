from scale3 import *
names=['s3','tail_only','depth','occupancy','shape','coupled','replace','all_raw']
def prepare():
    s=(t/'tilt4.cpp').read_text().replace('#include "score4.hpp"','#include "survival7.hpp"').replace('constexpr int N=7;','constexpr int N=8;')
    i=s.index('const char *variants[]');j=s.index('int main(',i)
    s=s[:i]+'const char *variants[]='+json.dumps(names).replace('[','{').replace(']','}')+';\n'+s[j:]
    s=s.replace(' tilted::fit(root);',' alive::init(root);').replace('tilted::Phase phase{};','')
    i=s.index('        int update[N]');j=s.index('        tr.update',i)
    s=s[:i]+'''        unsigned v[N];fill_n(v,N,v2);
        if(g==12||g==13){
          alive::Entry pt;pt.r=r;pt.q=v2;pt.address(rec.u,g);
          if(g==13){
            v[2]=alive::read(pt,g,0,0);
            if(a.kind>=4)v[1]=v[2];
            v[3]=alive::read(pt,g,0,1);
            v[4]=v[5]=alive::read(pt,g,0,2);
            v[6]=v[7]=alive::read(pt,g,1,2);
          }else{
            v[5]=alive::read(pt,g,0,2);
            v[7]=alive::read(pt,g,1,2);
          }
        }
        for(int z=0;z<N;z++)cost[g][z]+=baseline-out[z].regular(y,v[z],nullptr);
'''+s[j:]
    assert 'alive::init'in s and not 'tilted'in s
    (t/'survival7.cpp').write_text(s)
    compile_it('survival7')
def test():
    load();tags=['main','classB','history','dev32']
    subprocess.run([r/'survival7',r,','.join(tags),'surv'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','surv_s3',0xe918)]+[('surv_'+h,'surv_'+h,0xe980+i)for i,h in enumerate(names[1:])]
    price9.rates9(plan,r/'frequency7',tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':prepare();test()
