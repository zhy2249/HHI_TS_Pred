from hazard13 import *
modes=['base','s8','s20','full','start','shell','edge','level1','compact','intra_level','high','high_intra','lite','cap']
def generate():
    s=(t/'price13b.cpp').read_text()
    i=s.index('static const char *comparison[]');j=s.index('\n',i)
    s=s[:i]+'static const char *comparison[]='+json.dumps(modes).replace('[','{').replace(']','}')+';'+s[j:]
    s=s.replace('const int M=10;',f'const int M={len(modes)};')
    s=s.replace('double cost[20][N]{};unsigned n[20]{};', 'double cost[20][M]{};unsigned n[20]{},calls[20][M]{};')
    s=s.replace('"/h13_"','"/where13_"')
    s=s.replace('<<comparison[k];','<<comparison[k]<<","<<comparison[k]<<"_n";')
    s=s.replace('unsigned choices[M];fill_n(choices,M,base);','''unsigned choices[M];fill_n(choices,M,base);
        auto parent=[&](int j){
           int h=(23*S[j]+(S[j]<0?-32:32))/64;
           return (g==12&&a.inter)?r:h?row(m,h):m;
        };
        choices[1]=choices[10]=choices[11]=parent(1);
        choices[2]=choices[12]=choices[13]=parent(9);''')
    s=s.replace('            choices[1+k]=adjust(value[k]);','')
    i=s.index('          choices[5]=adjust(mix);');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+'''          auto apply=[&](int z,int q){
            if(choices[z]!=base)throw std::runtime_error("coefficient anchor");
            choices[z]=adjust(q);++calls[g][z];
          };
          int end=rec.u[65];
          bool frontier=end-a.ptr<3;
          bool urgent=g==12? a.sub>1&&a.group==1&&a.nz==1&&a.step<=4 : (a.kind==1&&a.edge);
          bool dc=g==13&&a.ptr<=4;
          apply(3,mix);
          if(frontier)apply(4,mix);
          if(frontier||dc||urgent)apply(5,mix);
          if(urgent)apply(6,mix);
          if(g==13&&a.kind==1)apply(7,mix);
          if(frontier||dc||urgent)apply(8,(early[1]+early[2]+2*early[3])/4);
          if(!a.inter&&g==13)apply(9,mix);
          apply(10,mix);
          if(!a.inter)apply(11,mix);
          if(!a.inter&&g==13)apply(12,mix);
          if(urgent||(!a.inter&&dc))apply(13,(early[1]+early[2]+2*early[3])/4);
        }
'''+s[j:]
    i=s.index('         if(!z)verify') if '         if(!z)verify' in s else s.index('        if(!z)verify')
    j=s.index('        store(path[z]',i)
    s=s[:i]+'''        if(z<4){
            const char* controls[]={"s10_pair","s8_fused_hi","s10_pairLite","h13_mixed"};
            verify(out[z].buf==take<uint8_t>(root+"/"+controls[z]+"/"+v.key+"/"+to_string(i)+".rbsp"),"reference mismatch "+v.key);
        }
'''+s[j:]
    s=s.replace("log<<','<<cost[g][z];","log<<','<<cost[g][z]<<','<<calls[g][z];")
    assert 'calls[20][M]' in s and '<<calls[g][z]' in s and '<<"_n"' in s
    (t/'price13c.cpp').write_text(s)
    compile_it('price13c')
def compare():
    load()
    subprocess.run([r/'price13c',r,','.join(screen),'tag'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    seq=[('s10_pair','where13_base',0xe922),('s8_fused_hi','where13_s8',0xe91c),('s10_pairLite','where13_s20',0xe924)]+[('where13_'+z,'where13_'+z,0xea30+j) for j,z in enumerate(modes[3:])]
    price9.rates9(seq,r/'events13',screen,False,'s10_pair')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':generate();compare()
