#include <bits/stdc++.h>
#include "family.h"
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*s){if(!ok)throw runtime_error(s);}
#include "read.inc"
#include "EROdds.h"
struct Ev {int j;unsigned row,bin;int index;int axis;};
struct Rule{unsigned short f[6],v[6];int8_t tab[64];};
struct Bank{int num,den,prec;vector<Rule> tables;};
struct Trial {unsigned code;array<int,14> b;};
int main(int argc,char**argv){
 verify(argc==6,"event input models packed costs");
 ifstream ev(argv[1],ios::binary|ios::ate),features(argv[2],ios::binary),settings(argv[3]);
 verify(ev&&features&&settings&&ev.tellg()<180*1024*1024,"input");
 vector<unsigned char> mem(ev.tellg());ev.seekg(0);ev.read((char*)mem.data(),mem.size());
 unsigned nb,ns;settings>>nb>>ns;
 vector<Bank> bank(nb);vector<Trial> stages(ns+1);stages[0].code=255;stages[0].b.fill(-1);
 for(auto&b:bank){
  int n;settings>>n>>b.num>>b.den>>b.prec;verify(b.num>0&&b.num<=32&&b.den>=1&&b.den<=64,"scale");verify(n>=0&&n<4096,"nt");b.tables.resize(n);
  for(auto&t:b.tables){
   int v;for(int k=0;k<6;k++){settings>>t.f[k]>>t.v[k];verify(t.f[k]<462,"idx");}
   for(auto&z:t.tab){settings>>v;verify(-128<=v&&v<=127,"weight");z=v;}
  }
 }
 for(unsigned i=1;i<=ns;i++){
  auto &m=stages[i];settings>>m.code;
  for(auto&j:m.b){settings>>j;verify(j>=-1&&j<int(nb),"head");}
 }
 verify(bool(settings),"bad models");
 ofstream out(argv[4],ios::binary),audit(argv[5]);size_t pos=0;
 auto take=[&](unsigned n){uint32_t v=0;verify(n<=4&&pos+n<=mem.size(),"truncated");memcpy(&v,&mem[pos],n);pos+=n;return v;};
 vector<Ev> all;int frames=0;long long nr=0,ep=0,nfields=0;
 vector<vector<uint16_t>>pred(nb);vector<array<unsigned long long,14>> hit(ns+1),changed(ns+1);
 vector<array<double,14>>cost(ns+1);
 while(pos<mem.size()){
  verify(take(1)==255,"start");all.clear();for(auto&a:pred)a.clear();
  int counts[14]={};
  for(;;){
   unsigned tag=take(1);
   if(tag==254)break;
   if(tag>=1&&tag<=3){pos+=tag==1?48:tag==2?42:32;continue;}
   if(tag>=64&&tag<=96){
    unsigned len=tag-64;all.push_back({-1,len,take((len+7)/8),-1,0});ep+=len;continue;
   }
   verify(!tag,"tag");unsigned a=take(2),c=a&2047,y=a>>11,r=take(2);
   verify(c<1362&&r<512&&y<2,"row");nr++;
   int g=st2::family[c];int j=-2,i=-1,axis=0;
   if((g>=2&&g<=5)||g==9||g==13){
    uint16_t buf[464];verify(bool(features.read((char*)buf,sizeof(buf))),"features");
    const uint16_t*x=buf+2;j=buf[1];i=counts[j]++;nfields++;
    axis=g==2?int(c)-25:g<=5?g-3:g==9?(c<170?0:c<175?1:2):clamp(int(x[47])-1,0,3);
    verify(a==buf[0]&&c==x[0]&&r==x[1]&&g==x[2],"align");
    verify((g<6&&j==g)||(g==9&&j==(c<170?6:7))||(g==13&&11<=j&&j<=13),"bank");
    for(unsigned h=1;h<=ns;h++){
     int id=stages[h].b[j];if(id<0||int(pred[id].size())>i)continue;
     int sum=0;
     for(auto&t:bank[id].tables){
      unsigned ix=0;
      for(int l=0;l<6;++l)ix|=unsigned(x[t.f[l]]<=t.v[l])<<l;
      sum+=t.tab[ix];
     }
     unsigned q=oddsRow(r,clamp(sum*bank[id].num+194*bank[id].den,0,384*bank[id].den)/(4*bank[id].den));
     if(bank[id].prec){
      int resolution=bank[id].prec;
      int ix=clamp(int(floor(.5+double(sum*bank[id].num)*resolution/(64*bank[id].den))),-3*resolution,3*resolution);
      unsigned long long mult=llround(exp2(double(ix)/resolution)*1048576);
      auto a0=mult*(2*r+1),b0=1048576ULL*(1023-2*r);
      q=unsigned((a0<<9)/(a0+b0));
     }
     verify(q<=511,"p");pred[id].push_back(q);
    }
   }
   all.push_back({j,r,y,i,axis});
  }
  for(unsigned h=0;h<=ns;h++){
   auto &mode=stages[h];Out wr;
   auto q=[&](const Ev&e){int k=e.j>=0?mode.b[e.j]:-1;unsigned gate=mode.code%100;return k<0 || (gate>70 && gate<=84 && !((gate-70)&(1u<<e.axis)))?e.row:unsigned(pred[k][e.index]);};
   for(auto&e:all){
    if(e.j==-1){for(int a=int(e.row)-1;a>=0;a--)wr.bypass((e.bin>>a)&1);continue;}
    unsigned p=q(e);double z=wr.regular(e.bin,p,nullptr);
    if(e.j>=0){++hit[h][e.j];changed[h][e.j]+=p!=e.row;cost[h][e.j]+=z;}
   }
   wr.finish();pricecheck::Read rd(wr.buf);
   for(auto&e:all)verify((e.j==-1?rd.fixed(e.row):rd.regular(q(e)))==e.bin,"inverse");
   rd.end();unsigned a[]={mode.code,unsigned(wr.buf.size())};out.write((char*)a,sizeof(a));out.write((char*)wr.buf.data(),wr.buf.size());
  }
  frames++;
 }
 verify(features.peek()==EOF&&bool(out),"trailing");
 audit<<"mode,head,events,changed,cost,regular,ep\n";
 for(unsigned h=0;h<=ns;h++)for(int j=0;j<14;j++)if(hit[h][j])audit<<stages[h].code<<','<<j<<','<<hit[h][j]<<','<<changed[h][j]<<','<<setprecision(16)<<cost[h][j]<<','<<nr<<','<<ep<<'\n';
 cout<<frames<<' '<<ns<<' '<<nfields<<endl;
}
