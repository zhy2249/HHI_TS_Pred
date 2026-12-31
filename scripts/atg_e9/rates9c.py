"""Finite budgets for optional S8 calls. Developed without the new Class B window."""
from scale3 import *
variants=['s3','s8','only_tables','only_nodes','hard','guard','room','coarse','density','tags']
scopes=['main','classB','history','dev32']
def make9():
    s=(t/'union8run.cpp').read_text().replace('constexpr int N=9;',f'constexpr int N={len(variants)};')
    i=s.index('const char *variants[]');j=s.index('int main(',i)
    s=s[:i]+'const char *variants[]='+json.dumps(variants).replace('[','{').replace(']','}')+';\n'+r'''
struct Grant{
 unsigned prev=~0u,unrestricted=0,prior=0,seen=0,reserve=0,leaves=0;
 unsigned long long ticks=0,calls=0,reads=0,trees=0;
 int tier=0;
 void node(const Packet&q,int v,bool start){
   const unsigned cell=unsigned(q.x>>7)+(unsigned(q.y>>7)<<16);
   if(prev!=cell){
      if(prev!=~0u)prior=unrestricted;
      prev=cell;++trees;
      unrestricted=0;seen=0;reserve=(v==6?49152u:v==7?16384u:24576u);
      if(v==8)reserve=prior>49152?8192:(prior>24576?16384:32768);
   }
   const unsigned area=q.w*q.h,limit=v==6?96:v==7?40:v==8?(prior>49152?24:64):64;
   unsigned used=seen++;
   tier=0;
   if(v==0||v==9||start)return;
   if(v==1 || v==2)tier=2;
   else if(used<limit){
      // Spend first on larger regions. In the second half admit only coarse geometry.
      if(v<=4||used<limit/2||area>=256)tier=2;
      else if(area>=64)tier=1;
      if(v>=4 && reserve<512)tier=0;
   }
   // Queries are charged on node entry, including visits with no subsequent regular symbol.
   if(tier){calls++;if(!q.channel)reads++;}
 }
 int choose(int v,int g,int small,int raw,int tag,int full,int mix,int tagH,int baseH){
    ++ticks;unrestricted+=36;
    if(v==0)return raw;
    if(v==1)return full;
    if(v==9)return (tagH+baseH)/2;
    if(v==3)return tier?full:raw;
    const bool focus=g<=3||g==10;
    int pick=0;
    if(tier==2&&reserve>=36){
       if(v==2||v==4||focus||reserve>12288){reserve-=36;pick=full;}
       else if(reserve>=unsigned(3*small)){reserve-=3*small;pick=mix;}
    }else if(tier==1&&reserve>=unsigned(3*small)&&focus){reserve-=3*small;pick=mix;}
    else if(reserve>=unsigned(small)&&focus){reserve-=small;pick=raw;}
    if(v>=4&&reserve<128)reserve=0;
    return pick;
 }
};
'''+s[j:]
    s=s.replace('   ofstream log(path[0]', '''   ofstream actions(path[0]+"/usage.csv");
   actions<<"case,frame,variant,ctus,nodes,reads,events,charged,full\\n";
   ofstream log(path[0]''')
    s=s.replace('size_t j=0;Trace tr{};', 'size_t j=0;Trace tr{};Grant credit[N]{};unsigned visits=0;unsigned long long charge[N]{};')
    s=s.replace('             copy(q.f,q.f+106,land.u);','''             ++visits;
             for(int z=0;z<N;z++)credit[z].node(q,z,i==0);
             copy(q.f,q.f+106,land.u);''')
    i=s.index('            S[0]=raw;');j=s.index('\n          }\n        }\n        for(int z=0;',i)
    s=s[:i]+'''            const int full=(tagH+warpH+big*2)/4, mix=(tag+warp+combined*2)/4;
            const int baseH=sum(1,12);
            for(int z=0;z<N;z++){
              auto&cash=credit[z];unsigned bal=cash.reserve;
              S[z]=cash.choose(z,g,small,raw,tag,full,mix,tagH,baseH);
              if(z==0)charge[z]+=small;
              else if(z==1)charge[z]+=36;
              else if(z==9)charge[z]+=24;
              else if(z==3)charge[z]+=cash.tier?36:small;
              else charge[z]+=bal-cash.reserve;
            }'''+s[j:]
    s=s.replace('if(z==0)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":"/s3_rich/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control");','''if(z<=1)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":"/s8_fused_hi/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control");
         auto &wallet=credit[z];
         if(i){
            if(z>=4&&z<=8)verify(charge[z]<=wallet.trees*(z==6?49152u:z==7?16384u:z==8?32768u:24576u),"over cap");
            if(z>=3&&z<=8)verify(wallet.calls<=wallet.trees*(z==6?96u:z==7?40u:64u),"node cap");
            actions<<v.key<<','<<i<<','<<variants[z]<<','<<wallet.trees<<','<<wallet.calls<<','<<wallet.reads<<','<<wallet.ticks<<','<<charge[z]<<','<<visits<<'\\n';
         }''')
    assert 'over cap'in s and '++visits' in s and 's8_fused_hi/'in s
    (t/'rates9c.cpp').write_text(s)
    compile_it('rates9c')
def calculate(tags):
    load()
    subprocess.run([r/'rates9c',r,','.join(tags),'cost9'],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    plan=[('s3_synth','cost9_s3',0xe918),('s8_fused_hi','cost9_s8',0xe91c)]+[('cost9_'+h,'cost9_'+h,0xe9a0+i)for i,h in enumerate(variants[2:])]
    price9.rates9(plan,r/('budget9_'+tags[0]),tags,False,'s3_synth')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':make9();calculate(scopes)
