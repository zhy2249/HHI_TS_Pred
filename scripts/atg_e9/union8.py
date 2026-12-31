from scale3 import *
from tags6 import train,screen
import numpy as np
prefixes=['s3','joint','joint_hi','average','independent','fused','fused_hi','gated','gated_hi']
def tables():
    s=(t/'learn6.cpp').read_text().replace('root+"/tagged"+string(argv[2])','root+"/union8"')
    s=s.replace("unsigned end=dst.back()=='B'?106:89;","unsigned end=144;")
    s=s.replace('    if(enhance) for(auto &p:seq){','''    auto aligned=take<NodeData>(root+"/land5/"+v.key+"/nodes.bin");
    verify(seq.size()==aligned.size(),"match input");
    if(enhance) for(auto &p:seq){''')
    s=s.replace('f.id>=267&&f.id<347?seq[z-1].vec[f.id-235]:reader(f.id)','f.id>=341&&f.id<379?aligned[z-1].vec[f.id-341+74]:f.id>=267&&f.id<341?seq[z-1].vec[f.id-235]:reader(f.id)')
    assert 'aligned[z-1]' in s and 'end=144;'in s
    (t/'learn8.cpp').write_text(s)
    compile_it('learn8')
    s=(t/'leaf6.cpp').read_text().replace('constexpr int N=6;',f'constexpr int N={len(prefixes)};')
    i=s.index('const char *variants[]');j=s.index('int main(',i)
    s=s[:i]+'const char *variants[]='+json.dumps(prefixes).replace('[','{').replace(']','}')+';\n'+s[j:]
    s=s.replace('policy[4][20]','policy[5][20]').replace('family<4;','family<5;')
    s=s.replace('family==2?"/taggedA/":family==3?"/taggedB/":"/projection/"','family==2?"/taggedB/":family==3?"/motionB/":family==4?"/union8/":"/projection/"')
    s=s.replace('     path[q]=','     path[q]=').replace('size_t cur=0;', '''size_t cur=0;
   auto aligned=take<Packet>(root+"/land5/"+v.key+"/nodes.bin");
   verify(nodes.size()==aligned.size(),"row count");''')
    s=s.replace('copy(q.f,q.f+112,land.u);','''copy(q.f,q.f+106,land.u);
             auto &b=aligned[cur-1];
             verify(!memcmp(&q,&b,32+2*74),"unmatched temporal rows");
             copy(b.f+74,b.f+112,land.u+106);''')
    i=s.index('        for(int z=0;z<N;z++){\n          const bool skip=true;')
    j=s.index('        tr.update',i)
    s=s[:i]+'''        auto sum=[&](unsigned group,int cap){
          auto &features=policy[group][g];
          int score=0;
          for(int h=0;h<min(int(features.size()),cap);h++){
             auto &u=features[h];score+=u.val[u.address(rec,land)];
          }
          return score;
        };
        int S[N]{};
        if(g!=12&&g!=13){
          if(!temporal)fill_n(S,N,sum(0,limit(1,g,true)));
          else{
            int small=sparse[g];
            const int raw=sum(1,small), tag=sum(2,small), warp=sum(3,small), combined=sum(4,small);
            const int big=sum(4,12),tagH=sum(2,12),warpH=sum(3,12);
            S[0]=raw;
            S[1]=combined;S[2]=big;
            S[3]=(tag+warp)/2;S[4]=tag+warp-raw;
            S[5]=(tag+warp+combined*2)/4;
            S[6]=(tagH+warpH+big*2)/4;
            bool split=g==1,transport=g==0||g==2||g==10;
            S[7]=split?tag:transport?combined:raw;
            S[8]=split?tagH:transport?big:sum(1,12);
          }
        }
        for(int z=0;z<N;z++){
          int step=(23*S[z]+(S[z]<0?-32:32))/64;
          unsigned v2=step?row(m,step):m;
          if(g==12&&a.inter)v2=r;
          cost[g][z]+=baseline-out[z].regular(y,v2,nullptr);
        }
'''+s[j:]
    s=s.replace('if(z==0||z==3)verify','if(z==0)verify')
    assert 'copy(b.f+74' in s and 'auto aligned='in s
    for folder,offset in [('motionB',32)]:
        for p in (r/folder).glob('*.fit'):
            lines=[]
            for rec in p.read_text().splitlines():
                a=list(map(int,rec.split()))
                for j in range(3,3+2*a[2],2):
                    if 309<=a[j]<347:a[j]+=offset
                lines.append(' '.join(map(str,a)))
            pp=r/'move8'/p.name;pp.parent.mkdir(exist_ok=True)
            pp.write_text('\n'.join(lines)+'\n')
    s=s.replace('/motionB/','/move8/')
    (t/'union8run.cpp').write_text(s)
    compile_it('union8run')
def execute():
    load()
    subprocess.run([r/'learn8',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    subprocess.run(['sync','-f',r],check=True)
    subprocess.run([r/'union8run',r,','.join(screen),'u8'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','u8_s3',0xe918)]+[('u8_'+h,'u8_'+h,0xe990+i)for i,h in enumerate(prefixes[1:])]
    price9.rates9(plan,r/'unified8',screen,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':tables();execute()
