"""Compare active score calibration against static tables and executable control rows."""
from study14 import *
labels=['parent','plain','joint','small','amp','intra','raw','level','lite','delta','short','sparse','anchor','shorter','deltaOnly','shortOnly']
def build():
    s=(t/'price14.cpp').read_text()
    s='#include "coherence14.h"\n'+s
    s=s[:s.index('static const char *comparison')]+'''static const char *comparison[]={'''+','.join('"'+x+'"'for x in labels)+'};\n'+s[s.index('constexpr int N=12;'):]
    s=s.replace('"/front14_"','"/joint14_"').replace('const int M=14;',f'const int M={len(labels)};')
    s=s.replace('double cost[20][M]{};', 'AtgJoint14::Calibrator cal[M][2];double cost[20][M]{};')
    s=s.replace('unsigned q[2][7]{};','int q[2][7]{};').replace('q[k][0]=row(r,total);','q[k][0]=total;').replace('q[k][++depth]=row(r,total);','q[k][++depth]=total;')
    i=s.index('           auto apply=');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+'''           auto apply=[&](int z,int type,int depth,bool update=true){
              auto &state=cal[z][g-12];int request=q[type][depth];
              choices[z]=row(r,update?state.output(request):request);
              if(update)state.commit(r,y,request);
              calls[g][z]++;
           };
           bool sigB=a.inter&&g==12;
           bool reduced=rec.u[65]<=16;
           apply(1,0,6,false);apply(2,0,6); apply(3,0,2);
           if(g==13)apply(4,0,6);
           if(!a.inter)apply(5,0,6);
           apply(6,1,6);
           if(!sigB)apply(7,0,6);
           if(!sigB)apply(8,0,a.inter?2:4);
           if(sigB)apply(9,0,0,false);else apply(9,0,6);
           if(sigB&&reduced)apply(10,0,0,false);else if(!sigB)apply(10,0,6);
           if(sigB&&reduced)apply(11,0,2,false);else if(!sigB)apply(11,0,a.inter?2:4);
           if(!sigB)apply(12,0,0);
           if(sigB&&reduced)apply(13,0,0,false);else if(!sigB)apply(13,0,a.inter?2:4);
           if(sigB)apply(14,0,0,false);
           if(sigB&&reduced)apply(15,0,0,false);
        }
''' +s[j:]
    i=s.index('        if(!z)verify')
    s=s[:i]+'''        if(z==1)verify(out[z].buf==take<uint8_t>(root+"/front14_six/"+v.key+"/"+to_string(i)+".rbsp"),"static mismatch "+v.key);
'''+s[i:]
    (t/'price14b.cpp').write_text(s)
    compile_it('price14b')
def study():
    load()
    subprocess.run([r/'price14b',r,','.join(screen),'0'],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    p=[('s10_pairLite','joint14_parent',0xe924),('s13_lite','s13_lite',0xe928)]+[('joint14_'+k,'joint14_'+k,0xea70+j)for j,k in enumerate(labels[1:])]
    price9.rates9(p,r/'coherence14',screen,False,'s10_pairLite')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build();study()
