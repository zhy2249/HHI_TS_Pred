#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};
static vector<Term> policy[5][20];
constexpr int N=10;
int limit(int which,int g,bool inter){
 static const int medium[]={8,7,6,5,5,4,5,5,4,5,6,3,1,3,4,4,2,3,3,3};
 static const int low[]={5,4,4,3,3,2,2,2,1,2,3,2,0,0,1,1,0,1,1,0};
 if(which==0)return 12;
 if(which==1)return medium[g];
 if(which==2)return inter?low[g]:0;
 if(which==3)return inter?medium[g]:0;
 return inter?0:medium[g];
}
const char *variants[]={"s3", "s8", "only_tables", "only_nodes", "hard", "guard", "room", "coarse", "density", "tags"};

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
int main(int argc,char**argv){
 string root=argv[1],label=argv[3];auto list=split(root,argv[2]);
 for(int family=0;family<5;family++)for(int g=0;g<20;g++){
   if(family&&(g==12||g==13))continue;
   ifstream in(root+(family==1?"/scaleB/":family==2?"/taggedB/":family==3?"/move8/":family==4?"/union8/":"/projection/")+to_string(g)+".fit");
   verify(bool(in),"missing model");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
     verify(g==group&&pos==int(policy[family][g].size())&&a.depth<=6,"policy");
     for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
     for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
     verify(!in.fail(),"partial");policy[family][g].push_back(a);
   }
 }
 #pragma omp parallel for schedule(dynamic)
 for(unsigned k=0;k<list.size();k++){
   auto v=list[k];
   auto nodes=take<Packet>(root+"/land6/"+v.key+"/nodes.bin");size_t cur=0;
   auto aligned=take<Packet>(root+"/land5/"+v.key+"/nodes.bin");
   verify(nodes.size()==aligned.size(),"row count");
   string path[N];for(int q=0;q<N;q++){
     path[q]=root+"/"+label+"_"+variants[q]+"/"+v.key;fs::create_directories(path[q]);
   }
   ofstream actions(path[0]+"/usage.csv");
   actions<<"case,frame,variant,ctus,nodes,reads,events,charged,full\n";
   ofstream log(path[0]+"/contrib.csv");
   log<<"case,i,group,n";
   for(int z=0;z<N;z++)log<<","<<variants[z];
   log<<'\n'<<setprecision(14);
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      size_t j=0;Trace tr{};Grant credit[N]{};unsigned visits=0;unsigned long long charge[N]{};More land{};Out out[N],ref;
      double cost[20][N]{};unsigned n[20]{};
      for(auto x:f.events){
        if(x.ctx==65535)break;
        if(x.ctx==65534){ref.bypass(x.x);for(auto&y:out)y.bypass(x.x);continue;}
        while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=j){
          auto &q=nodes[cur++];if(q.kind==1){
             ++visits;
             for(int z=0;z<N;z++)credit[z].node(q,z,i==0);
             copy(q.f,q.f+106,land.u);
             auto &b=aligned[cur-1];
             verify(!memcmp(&q,&b,32+2*74),"unmatched temporal rows");
             copy(b.f+74,b.f+112,land.u+106);
             fill_n(land.u+44,8,0);fill_n(land.u+57,5,0);
             projectScale(land.u);
          }
        }
        auto &a=f.view[j];tr.begin(a);
        unsigned c=x.ctx,g=Atg82::families[c],r=x.st>>6,y=x.x,m=ms.at(j);
        Record rec;rec.make(c,g,r,m,f.sts[j],a,f.ev[j],tr);
        land.u[243]=f.sts[j].zero;land.u[244]=f.sts[j].one;
        land.u[245]=1024+int(f.sts[j].used[0]>>6)-int(m);
        land.u[246]=1024+int(f.sts[j].used[1]>>6)-int(m);
        double baseline=ref.regular(y,m,nullptr);n[g]++;
        int sparse[]={11,9,8,8,5,8,7,7,3,4,8,2,0,0,3,3,1,2,2,5};
        const bool temporal=a.inter&&g!=12&&g!=13;
        auto sum=[&](unsigned group,int cap){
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
            const int full=(tagH+warpH+big*2)/4, mix=(tag+warp+combined*2)/4;
            const int baseH=sum(1,12);
            for(int z=0;z<N;z++){
              auto&cash=credit[z];unsigned bal=cash.reserve;
              S[z]=cash.choose(z,g,small,raw,tag,full,mix,tagH,baseH);
              if(z==0)charge[z]+=small;
              else if(z==1)charge[z]+=36;
              else if(z==9)charge[z]+=24;
              else if(z==3)charge[z]+=cash.tier?36:small;
              else charge[z]+=bal-cash.reserve;
            }
          }
        }
        for(int z=0;z<N;z++){
          int step=(23*S[z]+(S[z]<0?-32:32))/64;
          unsigned v2=step?row(m,step):m;
          if(g==12&&a.inter)v2=r;
          cost[g][z]+=baseline-out[z].regular(y,v2,nullptr);
        }
        tr.update(c,g,r,y,a);++j;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==j,"tick");cur++;}
      finish(ref,f.events);verify(ref.buf==take<uint8_t>(keyfile(root,v,i)+".rbsp"),"reference");
      for(int z=0;z<N;z++){finish(out[z],f.events);
         if(z<=1)verify(out[z].buf==take<uint8_t>(root+(z==0?"/s3_synth/":"/s8_fused_hi/")+v.key+"/"+to_string(i)+".rbsp"),"arithmetic control");
         auto &wallet=credit[z];
         if(i){
            if(z>=4&&z<=8)verify(charge[z]<=wallet.trees*(z==6?49152u:z==7?16384u:z==8?32768u:24576u),"over cap");
            if(z>=3&&z<=8)verify(wallet.calls<=wallet.trees*(z==6?96u:z==7?40u:64u),"node cap");
            actions<<v.key<<','<<i<<','<<variants[z]<<','<<wallet.trees<<','<<wallet.calls<<','<<wallet.reads<<','<<wallet.ticks<<','<<charge[z]<<','<<visits<<'\n';
         }
         store(path[z]+"/"+to_string(i)+".rbsp",out[z].buf);}
      for(int g=0;g<20;g++){log<<v.key<<','<<i<<','<<names[g]<<','<<n[g];for(int z=0;z<N;z++)log<<','<<cost[g][z];log<<'\n';}
   }
   cout<<v.key<<endl;
 }
}
