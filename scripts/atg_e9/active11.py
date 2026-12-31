from scale3 import *
from tags6 import screen
def build():
    s=(t/'price10b.cpp').read_text().replace('#include "spatial.hpp"','#include "spatial.hpp"\n#include "signalling11.hpp"')
    a=s.index('   string path[N]');b=s.index('   for(int i=0;i<v.count;i++){',a)
    s=s[:a]+'''   string location=root+"/active11diag/"+v.key;
   fs::create_directories(location);
   ofstream log(location+"/diagnostic.csv");
   log<<"case,frame,rule,chosen,signal,estimated,nominal,raw_before,raw_after"<<endl<<setprecision(14);
'''+s[b:]
    s=s.replace('Out out[N],ref;','vector<slice11::Event> bins;bins.reserve(f.events.size());')
    s=s.replace('if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}','if(x.ctx==65534){bins.push_back({65534,0,0,x.x,0});continue;}')
    s=s.replace('double baseline=ref.regular(y,m,nullptr);n[g]++;','')
    a=s.index('        for(int z=0;z<N;z++){\n          int step=')
    b=s.index('        tr.update',a)
    s=s[:a]+'''        const int z=7;
        const int step=(23*S[z]+(S[z]<0?-32:32))/64;
        unsigned v2=step?row(m,step):m;
        if(g==12&&a.inter)v2=r;
        bins.push_back({uint16_t(c),uint16_t(v2),uint16_t(r),uint8_t(y),uint8_t(g)});
'''+s[b:]
    a=s.index('      finish(ref,f.events)')
    s=s[:a]+'''      slice11::eval(bins,root,v.key,i,log);
   }
   cout<<v.key<<endl;
 }
}
'''
    assert 'out[z]' not in s and 'ref.regular('not in s and 'bins.push_back({65534' in s
    (t/'active11.cpp').write_text(s)
    compile_it('active11')
def execute():
    load()
    subprocess.run([r/'active11',r,','.join(screen),'act'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    s=['empty','bias','syntax','width','context','checked']
    plans=[('s10_pair','s10_pair',0xe922)]+[('active11_'+k,'active11_'+k,0xe9e0+j)for j,k in enumerate(s)]
    price9.rates9(plans,r/'price11',screen,False,'s10_pair')
    stats=[]
    for tag,k,n,p in inventory():
        if tag not in screen:continue
        inp=rows(r/'active11diag'/k/'diagnostic.csv')
        assert len(inp)==n*len(s)
        for x in inp:
            assert int(x['signal'])==1+int(x['chosen'])*({'bias':9,'context':16}.get(x['rule'],10))
            if x['rule']=='checked':assert int(x['raw_after'])<=int(x['raw_before'])+8
            stats.append(dict(scope=tag,**x))
    save(r/'price11/signal.csv',stats)
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build();execute()
