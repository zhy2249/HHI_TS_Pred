"""Node-entry pricing, no extra update on coefficient or symbol visits."""
from scale3 import *
from tags6 import screen
names=['s3','s8','node64','node24','small','pressure','early','earlyTag','adaptive','reserve','tags']
def gen():
    s=(t/'union8run.cpp').read_text().replace('constexpr int N=9;',f'constexpr int N={len(names)};')
    i=s.index('const char *variants[]');j=s.index('int main(',i)
    s=s[:i]+'const char *variants[]='+json.dumps(names).replace('[','{').replace(']','}')+';\n'+r'''
// 0. No refinement. 1. S3. 2. S3 and label combined. 3. Full mixture.
// 4. Only geometry decisions get the full mixture. 5. Only these use S3.
struct Prices {
 unsigned site=~0u,visits=0,small=0,last=0,warps=0;
 int tier[N]{};
 Prices(){std::fill_n(tier,N,1);tier[1]=3;tier[10]=2;}
 unsigned cnt[N][6]{},ops[N]{},total=0,nCTU=0;
 void enter(const Packet &b){
   unsigned cell=(b.x>>7)+((b.y>>7)<<16);
   if(site!=cell){
     last=small;visits=0;warps=0;small=0;site=cell;nCTU++;
   }
   unsigned size=b.w*b.h;
   bool broad=size>=256;
   bool first=visits<16;
   const bool heavy=last>=48;
   const bool run=visits<64&&small<24;
   const bool coarse=first||broad;
   bool subset=coarse&&warps<32;
   tier[0]=1;
   tier[1]=3;
   tier[2]=visits<64?3:1;
   tier[3]=visits<24?3:1;
   tier[4]=broad?3:1;
   tier[5]=run?3:1;
   tier[6]=subset?3:1;
   tier[7]=subset?3:(broad?2:1);
   tier[8]=(run&&(!heavy||coarse))?3:5;
   tier[9]=subset?3:(broad?5:0);
   tier[10]=2;
   for(int z=0;z<N;z++)cnt[z][tier[z]]++;
   ++visits;small+=!broad;warps+=subset;
 }
};
'''+s[j:]
    s=s.replace('   ofstream log(path[0]', '''   ofstream actions(path[0]+"/nodes.csv");
   actions<<"case,frame,variant,ctus,none,raw,dual,full,select,low,charged,events\\n";
   ofstream log(path[0]''')
    s=s.replace('size_t j=0;Trace tr{};', 'size_t j=0;Trace tr{};Prices price{};')
    s=s.replace('             copy(q.f,q.f+106,land.u);','             price.enter(q);copy(q.f,q.f+106,land.u);')
    i=s.index('            S[0]=raw;');j=s.index('\n          }\n        }\n        for(int z=0;',i)
    s=s[:i]+'''            const int score=(tagH+warpH+big*2)/4;
            const int baseH=sum(1,12);
            bool focus=g<=3||g==10;
            const int output[]={0,raw,(tagH+baseH)/2,score,focus?score:raw,focus?raw:0};
            const int bill[]={0,small,24,36,focus?36:small,focus?small:0};
            price.total++;
            for(int z=0;z<N;z++){
               S[z]=output[price.tier[z]];
               price.ops[z]+=bill[price.tier[z]];
            }'''+s[j:]
    s=s.replace('if(z==0)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":"/s3_rich/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control");','''if(z<=1||z==2||z==10)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":z==1?"/s8_fused_hi/":z==2?"/cost9_only_nodes/":"/cost9_tags/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control "+v.key+" i="+to_string(i)+" z="+to_string(z));
         if(i){
           if(z==6||z==7||z==9)verify(price.cnt[z][3]<=32*price.nCTU,"expensive node upper bound");
           actions<<v.key<<','<<i<<','<<variants[z]<<','<<price.nCTU;
           for(int band=0;band<6;band++)actions<<','<<price.cnt[z][band];
           actions<<','<<price.ops[z]<<','<<price.total<<'\\n';
         }''')
    assert 'expensive node upper bound'in s and 'price.enter(q)'in s
    (t/'node9.cpp').write_text(s)
    compile_it('node9')
def test():
    load()
    subprocess.run([r/'node9',r,','.join(screen),'node9'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','node9_s3',0xe918),('s8_fused_hi','node9_s8',0xe91c)]+[('node9_'+h,'node9_'+h,0xe9b0+i)for i,h in enumerate(names[2:])]
    price9.rates9(plan,r/'node9dev',screen,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':gen();test()
