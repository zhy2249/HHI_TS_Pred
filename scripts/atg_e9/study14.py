"""First S14 ablations. Use the same S10-20 non-coefficient path in every new alternative."""
from scale3 import *
from tags6 import screen
labels=['parent','six','four','two','raw','pure','level','intra','inter','intraLev','skip','first','bypass','long']
def fitpath():
    s=(t/'price13c.cpp').read_text().replace('restrict13[5]','restrict13[4]')
    s=s[:s.index('static const char *comparison')]+'''static const char *comparison[]={'''+','.join('"'+x+'"'for x in labels)+'};\n'+s[s.index('constexpr int N=12;'):]
    s=s.replace('for(int k=0;k<5;k++)for(int g=0;g<2;g++){','for(int k=0;k<4;k++)for(int g=0;g<2;g++){')
    s=s.replace('root+(k==0?string("/radial13B"):string("/halo13")+char(\'A\'+k-1))','root+"/compact14"+char(\'A\'+k)')
    s=s.replace('"/where13_"','"/front14_"')
    i=s.index('        int level=(23*S[7]');j=s.index('        for(int z=0;z<M;z++)cost',i)
    s=s[:i]+'''        const int level=(23*S[9]+(S[9]<0?-32:32))/64;
        unsigned base=level?row(m,level):m;
        if(g==12&&a.inter)base=r;
        unsigned choices[M];fill_n(choices,M,base);
        if(g==12||g==13){
           verify(a.inter<=1,"inter flag");
           Aligned13 f;f.measure(rec.u,g,base);
           uint64_t h=0;
           for(int u=155;u>=152;u--)h=(h<<16)|rec.u[u];
           int seed=AtgE4::delta(c,h,4);
           unsigned q[2][7]{};
           for(int k=0;k<2;k++){
              int depth=0,total=k?0:seed;
              q[k][0]=row(r,total);
              for(auto &test:restrict13[2*k+int(a.inter)][g-12]){
                 int slot=0;
                 for(int b=0;b<test.depth;b++)slot|=int(f.u[test.f[b]]>test.t[b])<<b;
                 total+=test.val[slot];q[k][++depth]=row(r,total);
              }
              verify(depth==6,"incomplete learner");
           }
           auto apply=[&](int z,int type,int depth){choices[z]=q[type][depth];calls[g][z]+=depth;};
           apply(1,0,6);apply(2,0,4);apply(3,0,2);apply(4,1,6);apply(5,0,0);
           if(g==13)apply(6,0,6);
           if(!a.inter)apply(7,0,6);
           if(a.inter)apply(8,0,6);
           if(!a.inter&&g==13)apply(9,0,6);
           if(!a.inter||g==13)apply(10,0,6);
           if(g==13||!a.inter)apply(11,0,a.inter?2:4);
           choices[12]=r;
           if(a.inter&&g==13)choices[13]=r;
        }
''' +s[j:]
    i=s.index('        if(z<4)');j=s.index('        store(path[z]',i)
    s=s[:i]+'''        if(!z)verify(out[z].buf==take<uint8_t>(root+"/s10_pairLite/"+v.key+"/"+to_string(i)+".rbsp"),"reference mismatch "+v.key);
'''+s[j:]
    assert len(labels)==14 and 'k<4' in s and 'compact14' in s
    (t/'price14.cpp').write_text(s)
    compile_it('price14')
def screen14():
    load()
    subprocess.run([r/'price14',r,','.join(screen),'0'],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    p=[('s10_pairLite','front14_parent',0xe924),('s13_lite','s13_lite',0xe928)]+[('front14_'+k,'front14_'+k,0xea50+j)for j,k in enumerate(labels[1:])]
    price9.rates9(p,r/'frontier14',screen,False,'s10_pairLite')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':fitpath();screen14()
