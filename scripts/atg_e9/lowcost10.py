from scale3 import *
from tags6 import screen
profiles=['s3','s8','s9pressure','s9adaptive','metadata','mixed','thin','forecast','protected','curve','separate','almost']
def make10():
    s=(t/'node9.cpp').read_text().replace('constexpr int N=11;',f'constexpr int N={len(profiles)};')
    i=s.index('const char *variants[]');j=s.index('struct Prices',i)
    s=s[:i]+'const char *variants[]='+json.dumps(profiles).replace('[','{').replace(']','}')+';\n'+s[j:]
    s=s.replace('policy[5][20]','policy[6][20]').replace('family<5;','family<6;').replace('family==4?"/union8/":"/projection/"','family==4?"/union8/":family==5?"/coarse10/":"/projection/"')
    s=s.replace('Prices(){std::fill_n(tier,N,1);tier[1]=3;tier[10]=2;}','Prices(){std::fill_n(tier,N,1);tier[1]=3;}')
    s=s.replace('cnt[N][6]','cnt[N][8]')
    i=s.index('   tier[2]=');j=s.index('   for(int z=0;z<N;z++)cnt',i)
    s=s[:i]+'''   tier[2]=run?3:1;
   tier[3]=(run&&(!heavy||coarse))?3:5;
   // 2: pure labels with 12 terms; 4: short label tables; 6: restricted to structural syntax.
   tier[4]=2;
   tier[5]=subset?3:4;
   tier[6]=subset?3:6;
   tier[7]=(run&&!heavy)?3:4;
   tier[8]=run?3:4;
   tier[9]=(run&&last<32)?3:(broad?4:6);
   tier[10]=(run&&last<32)?3:6;
   tier[11]=(run&&last<32)?3:(broad?6:0);
'''+s[j:]
    i=s.index('            const int output[]=');j=s.index('            price.total++;',i)
    s=s[:i]+'''            const int label=sum(5,12), fast=sum(5,small);
            const int output[]={0,raw,label,score,fast,focus?raw:0,focus?fast:0};
            const int bill[]={0,small,12,36,small,focus?small:0,focus?small:0};
'''+s[j:]
    i=s.index('         if(z<=1||');j=s.index('         store(path[z]',i)
    s=s[:i]+'''         if(z<=3)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":z==1?"/s8_fused_hi/":z==2?"/s9_pressure/":"/s9_adaptive/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control "+v.key+" i="+to_string(i)+" z="+to_string(z));
         if(i){
           if(z>=4)verify(price.cnt[z][3]<=(z==5||z==6?32:64)*price.nCTU,"node budget");
           actions<<v.key<<','<<i<<','<<variants[z]<<','<<price.nCTU;
           for(int band=0;band<7;band++)actions<<','<<price.cnt[z][band];
           actions<<','<<price.ops[z]<<','<<price.total<<'\\n';
         }
'''+s[j:]
    s=s.replace('none,raw,dual,full,select,low,charged','none,raw,labels,full,sparse,geom,focus,charged')
    assert '/coarse10/' in s and 'price.cnt[z][3]'in s and 'cnt[N][8]'in s
    (t/'price10.cpp').write_text(s)
    compile_it('price10')
def evaluate(tags):
    load()
    subprocess.run([r/'price10',r,','.join(tags),'fee10'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','fee10_s3',0xe918),('s8_fused_hi','fee10_s8',0xe91c),('s9_pressure','fee10_s9pressure',0xe91e),('s9_adaptive','fee10_s9adaptive',0xe920)]+[('fee10_'+h,'fee10_'+h,0xe9c0+i)for i,h in enumerate(profiles[4:])]
    price9.rates9(plan,r/('grid10_'+tags[0]),tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':make10();evaluate(screen)
