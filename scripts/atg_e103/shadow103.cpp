#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;
struct Block{int f[8],t[8],score[256];};
struct Learner{
 int prefix[20];int gain=4;
 string name;vector<Block> p[20];int model[20]{},width[20]{};unsigned route;
 int ask(const array<uint16_t,336>&x,int g,int&tests,int qp)const{
   int s=0;
   int top=qp==0?0:(qp<=94?prefix[g]:int(p[g].size()));for(auto&b:p[g]){
     if(top--<=0)break;
     int j=0;
     for(int i=0;i<width[g];i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=width[g];
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned k){route=k;
   name=n;ifstream rules(base+"/"+name+"/rules");for(int&i:prefix)rules>>i;verify(rules.good(),"prefix");
   for(int g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".code");int cnt=0,bits;f>>model[g]>>cnt>>width[g]>>bits;verify(width[g]>=2&&width[g]<=8,"arity");
     verify(f.good()&&cnt>=0&&cnt<=48&&model[g]>=0&&model[g]<5,"depth");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       int low,shift;f>>low>>shift;for(int i=0;i<width[g];i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<336&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(int j=0;j<(1<<width[g]);j++){int &t=a.score[j];f>>t;verify(!f.fail()&&abs(t)<=96,"score");}
     }
   }
 }
};
#include "cell.h"
#include "basis102.h"


#include "chord.h"
int main(int argc,char**argv){
 verify(argc==3,"args");string root=argv[1];
 Learner net[2];net[0].open(root+"/Strict","s5",4);net[1].open(root+"/Selective","a302k15",4);
 ifstream input(root+"/maths/tariff.txt");int frac[512][2];
 for(auto &q:frac)input>>q[0]>>q[1];verify(input.good(),"prices");
 ofstream f(root+"/maths/shadow.csv");f<<"case,poc,method,regular,frac_raw,frac_new,integer_raw,integer_new,full64,sum_signed64,sum_abs64,positive64,negative64,zero64,opposite64,abs_error64\n"<<setprecision(16);
 for(auto&job:pick(root,argv[2])){
  for(int i=0;i<job.n;++i){
    Trace tr(root,job,i);Memory m{};Trail h;Out ref;Out alt[2];e103::Cell ctrl[2][20]{};
    double raw=0,price=0,nom[2]{},real[2]{},df[2]{},di[2]{},tot[2]{},ae[2]{},sd[2]{};
    int n=0,pos[2]{},neg[2]{},zero[2]{},dis[2]{};
    for(unsigned j=0;j<tr.events.size();j++){
       auto &a=tr.events[j];
       if(a.c==65534){ep(a,[&](unsigned v){ref.bypass(v);for(auto&u:alt)u.bypass(v);});continue;}
       auto &node=tr.metadata(j);unsigned g=families[a.c];Input base;materialise(base,a,node,m);auto gap=h.read(a,m.tick);
       array<uint16_t,336>x;copy(base.begin(),base.end(),x.begin());copy(gap.begin(),gap.end(),x.begin()+240);
       double raw1=frac[a.r][a.truth]/32768.0,raw2=ref.regular(a.truth,a.r,nullptr);raw+=raw1;price+=raw2;n++;
       for(int t=0;t<2;t++){
         int cnt=0;int z=net[t].ask(x,g,cnt,node.size[0]);auto&c=ctrl[t][g];
         int s=e103::live(g)?c.updateScore(z,4):z;
         int q=cnt?(t?e103::emit<2>(a.r,s):e102::parallel(a.r,s)):a.r;
         if(cnt&&e103::live(g))c.arrive(clamp(z,-24,24),q,a.truth);
         double vf=frac[q][a.truth]/32768.0,vi=alt[t].regular(a.truth,q,nullptr);
         nom[t]+=vf;real[t]+=vi;df[t]+=raw1-vf;di[t]+=raw2-vi;
         if(!(n&63)){
           pos[t]+=df[t]>0;neg[t]+=df[t]<0;zero[t]+=df[t]==0;dis[t]+=df[t]*di[t]<0;
           tot[t]+=abs(df[t]);ae[t]+=abs(df[t]-di[t]);sd[t]+=df[t];df[t]=di[t]=0;
         }
       }
       h.see(a.c,a.r,a.truth,m.tick);m.observe(a.c,a.r,a.truth);
    }
    ref.finish();verify(ref.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"raw mismatch");
    for(int t=0;t<2;t++){
       alt[t].finish();verify(alt[t].buf==readall<uint8_t>(root+(t?"/Selective/streams/a302k15/":"/Strict/streams/s5/")+job.key+"/"+to_string(i)+".rbsp"),"emission");
       f<<job.key<<','<<i<<','<<(t?"D1":"C1")<<','<<n<<','<<raw<<','<<nom[t]<<','<<price<<','<<real[t]<<','<<n/64<<','<<sd[t]<<','<<tot[t]<<','<<pos[t]<<','<<neg[t]<<','<<zero[t]<<','<<dis[t]<<','<<ae[t]<<'\n';
    }
  }
 }
}
