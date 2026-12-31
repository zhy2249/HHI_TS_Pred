"""Evaluate before release. The last two alternatives are budget-matched with D."""
from scale3 import *
modes=['nod','rel','plain','synth','rich','upper']
tags=['history','dev32','main','classB']
def generate3():
    s=(t/'temporal9.cpp').read_text()
    s='#include "scale3.hpp"\n'+s
    s=s.replace('policy[2][20]','policy[3][20]').replace('family<2;','family<3;').replace('constexpr int N=5','constexpr int N=6')
    s=s.replace('{"high","med","lite","base","static"}',json.dumps(modes).replace('[','{').replace(']','}'))
    s=s.replace('root+(family?"/temporal/":"/projection/")','root+(family==2?"/scaleB/":family?"/scaleA/":"/projection/")')
    s=s.replace('if(q.kind==1)copy(q.f,q.f+74,land.u);','''if(q.kind==1){
             copy(q.f,q.f+74,land.u);
             fill_n(land.u+44,8,0);fill_n(land.u+57,5,0);
             projectScale(land.u);
          }''')
    i=s.index('        const auto&features=policy');j=s.index('          cost[g][z]',i)
    s=s[:i]+'''        int sparse[]={11,9,8,8,5,8,7,7,3,4,8,2,0,0,3,3,1,2,2,5};
        const bool temporal=a.inter&&g!=12&&g!=13;
        for(int z=0;z<N;z++){
          bool skip=z==2||z==3||z==4;
          const auto&features=policy[temporal?(z==0||z==2?1:2):0][g];
          int cap=g==12?0:g==13?(skip?0:z==5?6:2):z==5?12:!a.inter?limit(1,g,true):z==4?12:skip?sparse[g]:limit(1,g,true);
          int s=0;for(int h=0;h<min(int(features.size()),cap);h++){
             auto &u=features[h];s+=u.val[u.address(rec,land)];
          }
          int step=(23*s+(s<0?-32:32))/64;
          unsigned v2=step?row(m,step):m;
          if(g==12&&skip&&a.inter)v2=r;
'''+s[j:]
    assert '/scaleB/'in s and 'projectScale' in s
    (t/'mix3.cpp').write_text(s)
    compile_it('mix3')
def trial(scopes):
    load()
    for key in ['A','B']:
        assert len(list((r/('scale'+key)).glob('*.fit')))==18
        for f in (r/('scale'+key)).glob('*.fit'):
            assert f.stat().st_size>0 and b'\x00'not in f.read_bytes()
    for sc in scopes:
        complete=all((r/('s3_'+model)/k/f'{i}.rbsp').exists()and (r/('s3_'+model)/k/f'{i}.rbsp').stat().st_size>0 for name,k,n,p in inventory()if name==sc for i in range(n)for model in modes)
        if not complete:
            subprocess.run([r/'mix3',r,sc,'s3'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
            subprocess.run(['sync','-f',r],check=True)
    plans=[('s2_med','s2_med',0xe916),('s2_high','s2_high',0xe915)]+[('s3_'+name,'s3_'+name,0xe940+i)for i,name in enumerate(modes)]
    if scopes==tags:plans.append(('cut_D','cut_D',0xe923))
    price9.rates9(plans,r/('mix3_'+scopes[0]),scopes,False,'s2_med')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    generate3()
    trial(tags if len(sys.argv)==1 else sys.argv[1:])
