"""One or two co-located 4x4 stencils with no gradient halo or motion reads on the fallback."""
from scale3 import *
from tags6 import screen
variants=['s3','s8','s9pressure','s9adaptive','metadata','range','rangeFocus','pair','pairFocus','pairLite','pairOnly','rangeOnly']
def prepare():
    s=(t/'low10.cpp').read_text().replace('dst=root+"/coarse10"','dst=root+"/cheap10"+string(argv[2])')
    s=s.replace(' for(unsigned j=0;j<482;j++){',''' auto take5=[&](int k){
   if(k==0||k==1||k==12||k==32||k==36||k==44)return true;
   if(dst.back()=='A')return false;
   return k==4||k==6||(k>=19&&k<=24)||k==34||k==35||k==38||k==39||k==41||k==46||k==47||k==61;
 };
 for(unsigned j=0;j<482;j++){''')
    s=s.replace('||(j>=235+74&&j<235+end)','||take5(int(j)-235)||(j>=235+74&&j<235+end)')
    assert '||take5('in s
    (t/'learn10b.cpp').write_text(s)
    compile_it('learn10b')
    s=(t/'price10.cpp').read_text()
    i=s.index('const char *variants[]');j=s.index('struct Prices',i)
    s=s[:i]+'const char *variants[]='+json.dumps(variants).replace('[','{').replace(']','}')+';\n'+s[j:]
    s=s.replace('policy[6][20]','policy[8][20]').replace('family<6;','family<8;').replace('family==5?"/coarse10/":"/projection/"','family==5?"/coarse10/":family==6?"/cheap10A/":family==7?"/cheap10B/":"/projection/"')
    i=s.index('   tier[4]=');j=s.index('   for(int z=0;z<N;z++)cnt',i)
    s=s[:i]+'''   const bool normal=run&&!heavy, strict=run&&last<32;
   tier[4]=normal?3:2;
   tier[5]=normal?3:4;
   tier[6]=strict?3:6;
   tier[7]=normal?3:7;
   tier[8]=strict?3:8;
   tier[9]=strict?3:(broad?7:8);
   tier[10]=7;
   tier[11]=4;
'''+s[j:]
    s=s.replace('cnt[N][8]','cnt[N][9]').replace('band<7','band<9').replace('labels,full,sparse,geom,focus,charged','labels,full,range,geom,rangeFocus,pair,pairFocus,charged')
    i=s.index('            const int label=');j=s.index('            price.total++;',i)
    s=s[:i]+'''            const int labels=sum(5,small), range=sum(6,small), col=sum(7,small);
            const int output[]={0,raw,labels,score,range,focus?raw:0,focus?range:0,col,focus?col:0};
            const int bill[]={0,small,small,36,small,focus?small:0,focus?small:0,small,focus?small:0};
'''+s[j:]
    s=s.replace('if(z<=3)verify','if(z<=4)verify').replace('z==2?"/s9_pressure/":"/s9_adaptive/"','z==2?"/s9_pressure/":z==3?"/s9_adaptive/":"/fee10_forecast/"')
    s=s.replace('(z==5||z==6?32:64)*price.nCTU','64*price.nCTU')
    assert '/fee10_forecast/'in s and 'cnt[N][9]'in s and 'family==7?'in s
    (t/'price10b.cpp').write_text(s)
    compile_it('price10b')
def execute():
    load()
    for tier in 'AB':
        subprocess.run([r/'learn10b',r,tier],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        assert len(list((r/('cheap10'+tier)).glob('*.fit')))==18
        subprocess.run(['sync','-f',r],check=True)
    subprocess.run([r/'price10b',r,','.join(screen),'tap10'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','tap10_s3',0xe918),('s8_fused_hi','tap10_s8',0xe91c),('s9_pressure','tap10_s9pressure',0xe91e),('s9_adaptive','tap10_s9adaptive',0xe920)]+[('tap10_'+h,'tap10_'+h,0xe9d0+i)for i,h in enumerate(variants[4:])]
    price9.rates9(plan,r/'tap10dev',screen,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':prepare();execute()
