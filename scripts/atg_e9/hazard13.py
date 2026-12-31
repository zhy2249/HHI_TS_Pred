"""Nested frequency controls. Evaluate on the same trace family, with no post-selection changes."""
from radius13 import *
opts=['base','basic','ellipse','occupancy','separate','mixed','primary','near','head','pair']
def prepare():
    s=(t/'fit13.cpp').read_text().replace('#include "radius13.hpp"','#include "hazard13.hpp"')
    i=s.index(' const auto cap=');j=s.index(' vector<Data> data;',i)
    s=s[:i]+''' const int level=dst.back()-'A';
 for(unsigned id=0;id<182;id++){
     if(id>=80&&id<116)continue;
     if(!level&&((id>=140&&id<155)||id==159||id==163||id==168||id==169))continue;
     features.push_back(Feature{id});
 }
'''+s[j:]
    s=s.replace('Detail13 z;z.make(x.data(),group,q);', '''if(level>=2&&unsigned(level-2)!=x[14])continue;
       Aligned13 z;z.measure(x.data(),group,q);''')
    s=s.replace('verify(data.size()==total,"feature alignment");','verify(data.size()<=total&&data.size()>0,"feature alignment");')
    s=s.replace('std::string("ABC")','std::string("ABCD")').replace('/radial13','/halo13')
    (t/'fit13b.cpp').write_text(s)
    compile_it('fit13b')
    s=(t/'price13.cpp').read_text().replace('#include "radius13.hpp"','#include "hazard13.hpp"')
    s=s.replace('restrict13[3][2]','restrict13[5][2]')
    i=s.index('static const char *comparison[]');j=s.index('\n',i)
    s=s[:i]+'static const char *comparison[]='+json.dumps(opts).replace('[','{').replace(']','}')+';'+s[j:]
    s=s.replace('for(int k=0;k<3;k++)for(int g=0;g<2;g++)','for(int k=0;k<5;k++)for(int g=0;g<2;g++)')
    s=s.replace('root+"/radial13"+char(\'A\'+k)+"/"','root+(k==0?string("/radial13B"):string("/halo13")+char(\'A\'+k-1))+"/"')
    s=s.replace('const int M=9','const int M=10').replace('/d13_','/h13_')
    i=s.index('          Detail13 f;');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+'''          Aligned13 f;f.measure(rec.u,g,base);
          int value[4]{},early[4]{};
          auto adjust=[&](int v){return v?row(base,(23*v+(v<0?-32:32))/64):base;};
          for(int k=0;k<4;k++){
            int nb=0;
            for(auto &test:restrict13[k<3?k:k+int(a.inter)][g-12]){
              int key=0;
              for(int b=0;b<test.depth;b++)key|=int(f.u[test.f[b]]>test.t[b])<<b;
              value[k]+=test.val[key];
              if(++nb<=2)early[k]=value[k];
            }
            choices[1+k]=adjust(value[k]);
          }
          int mix=(value[1]+value[2]+2*value[3])/4;
          choices[5]=adjust(mix);
          if(g==13)choices[6]=choices[5];
          if(a.ptr<=16 || a.edge)choices[7]=choices[5];
          if(!a.inter)choices[8]=choices[5];
          choices[9]=adjust(early[3]);
        }
'''+s[j:]
    key='        store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);'
    assert key in s
    s=s.replace(key,'''        if(z==1)verify(out[z].buf==take<uint8_t>(root+"/d13_radial/"+v.key+"/"+to_string(i)+".rbsp"),"initial projection control");
'''+key)
    assert '/halo13'in s and 'k<5;k++)for(int g='in s
    (t/'price13b.cpp').write_text(s)
    compile_it('price13b')
def execute13():
    load()
    subprocess.run([r/'price13b',r,','.join(screen),'halo'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plans=[('s10_pair','h13_base',0xe922)]+[('h13_'+k,'h13_'+k,0xea20+j)for j,k in enumerate(opts[1:])]
    price9.rates9(plans,r/'hazards13',screen,False,'s10_pair')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    prepare()
    subprocess.run([r/'fit13b',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    subprocess.run(['sync','-f',r],check=True)
    execute13()
