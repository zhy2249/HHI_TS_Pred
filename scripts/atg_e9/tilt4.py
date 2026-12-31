from scale3 import *
def build():
    s=(t/'mix3.cpp').read_text().replace('#include "spatial.hpp"','#include "spatial.hpp"\n#include "score4.hpp"')
    i=s.index('const char *variants[]');j=s.index('int main(',i)
    s=s[:i]+'''const char *variants[]={"S3","calibration","current","past","joint","independent","previous"};
'''+s[j:]
    s=s.replace('constexpr int N=6;', 'constexpr int N=7;')
    s=s.replace(' #pragma omp parallel for schedule(dynamic)',' tilted::fit(root);\n #pragma omp parallel for schedule(dynamic)')
    s=s.replace('size_t j=0;Trace tr{};', 'size_t j=0;Trace tr{};tilted::Phase phase{};')
    i=s.index('        for(int z=0;z<N;z++){\n          bool skip=')
    j=s.index('        tr.update',i)
    s=s[:i]+'''        const auto&features=policy[temporal?2:0][g];
        int cap=(g==12||g==13)?0:a.inter?sparse[g]:limit(1,g,true);
        int s=0;for(int h=0;h<min(int(features.size()),cap);h++){
          auto &u=features[h];s+=u.val[u.address(rec,land)];
        }
        int step=(23*s+(s<0?-32:32))/64;
        unsigned v2=step?row(m,step):m;
        if(g==12&&a.inter)v2=r;
        int update[N]{};
        if(g==12||g==13){
          phase.enter(a);
          auto id=phase.bins(g-12);
          auto key=tilted::category(g-12,a,v2);
          for(int h=1;h<N;h++)update[h]=tilted::shift[key][h-1][id[h-1]];
          phase.now[g-12].add(v2,y);
        }
        for(int z=0;z<N;z++){
          unsigned pred=update[z]?row(v2,update[z]):v2;
          cost[g][z]+=baseline-out[z].regular(y,pred,nullptr);
        }
'''+s[j:]
    s=s.replace('for(int z=0;z<N;z++){finish(out[z],f.events);store(', 'for(int z=0;z<N;z++){finish(out[z],f.events);if(!z)verify(out[z].buf==take<uint8_t>(root+"/s3_synth/"+v.key+"/"+to_string(i)+".rbsp"),"S3 reference mismatch");store(')
    assert 'tilted::fit(root)' in s and 'S3 reference mismatch' in s
    (t/'tilt4.cpp').write_text(s)
    compile_it('tilt4')
def start():
    load()
    tags=['main','classB','history','dev32']
    subprocess.run([r/'tilt4',r,','.join(tags),'test4'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plans=[('s3_synth','test4_S3',0xe918)]+[('test4_'+k,'test4_'+k,0xe950+i)for i,k in enumerate(['calibration','current','past','joint','independent','previous'])]
    price9.rates9(plans,r/'test4',tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build();start()
