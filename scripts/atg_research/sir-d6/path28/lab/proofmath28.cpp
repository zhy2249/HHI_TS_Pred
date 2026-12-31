#include "driver21.hpp"
#include "ref27.hpp"
#include "one28.hpp"
namespace mathematics28 {
using namespace dwell27;
int64_t rounded(int64_t p,int64_t d){return p>=0?(p+d/2)/d:-((-p+d/2-1)/d);}
int reference(int u,int d){
 int k=abs(d);auto&r=e10::oddsRatio[48+k-(k>48?48:0)];
 uint64_t v=uint64_t(r.num)<<(k>48?3:0),w=r.den;if(d<0)swap(w,v);
 uint64_t a=(2*u+1)*v,b=(1023-2*u)*w;
 return int((a*512)/(a+b));
}
void sweep(){
 long n=0;
 for(int u=0;u<512;u++)for(int i=-96;i<=96;i++)for(int residue:{-128,-127,0,127}){
  assert(step28::row(u,256*i+residue)==reference(u,i));n++;
 }
 cerr<<"mapping "<<n<<endl;
}
template<int K,int D,bool T>void check(const char*label,uint64_t hash,int rep,std::ostringstream&rec,std::ostringstream&detail){
 using Line=step28::Table<K,D,T>;using Chain=step28::Chain<D,T>;
 string path=string("path28/work/")+label+".bin";
 auto net=make_unique<Line>();net->load(path,hash);
 bool refused=false;
 try{net->load(path,hash+1);}catch(const std::runtime_error&){refused=true;}
 assert(refused);net->load(path,hash);
 std::mt19937 engine(25761);
 int64_t largest=0,peak=0;long long n=0;
 for(int c=0;c<1362;c++){
  const auto&u=net->get(c);
  for(int k=0;k<rep;k++){
   Chain q;q.reset();int16_t h[D],act[D];
   for(int j=0;j<D;j++)h[j]=int(engine()%24577)-12288;
   if(k==0||k==1)std::fill_n(h,D,k==1?-12288:12288);
   memcpy(&q,h,sizeof h);
   int raw=engine()%512,s=k==0?192:k==1?-192:int(engine()%385)-192;
   int side=k==0?-192:k==1?192:int(engine()%385)-192;
   int quality=engine()%64,w=engine()%8,hg=engine()%8,depth=engine()%16;
   int features[8]={64,s,side,(raw>>1)-128,quality-32,(w+hg-8)*8,(w-hg)*8,(depth-3)*16};
   int64_t z=s*64;
   for(int j=0;j<D;j++)z+=rounded(h[j],8)*u.w[j];
   for(int j=0;j<8;j++)z+=features[j]*u.correction[j];
   largest=max(largest,abs(z));
   int d=std::clamp<int>(rounded(z,256),-96,96);
   int v=q.predict(u,raw,s,side,quality,w,hg,depth);
   assert(v==reference(raw,d));
   for(unsigned y:{0,1}){
    Chain a=q;a.apply(u,y,s);memcpy(act,&a,sizeof act);
    for(int j=0;j<D;j++){
     int m=T?0:y;
     int64_t total=rounded(int(h[j])*u.decay[m][j],256)+int(u.bias[y][j])*16+rounded(s*int(u.drive[m][j]),8);
     peak=max(peak,abs(total));assert(act[j]==clamp<int>(total,-12288,12288));
    }
    n++;
   }
  }
 }
 rec<<label<<','<<n<<','<<largest<<','<<peak<<','<<sizeof(Line)<<','<<sizeof(Chain)<<','<<refused<<'\n';
}
struct Illustration {
 step28::Table<128,16,true> model;
 step28::Chain<16,true> chain;
};
void example(uint64_t hash,std::ostringstream&o){
 auto a=files("select");auto it=find_if(a.begin(),a.end(),[](const Meta&m){return m.id==30;});assert(it!=a.end());
 Source d(*it,"select");Illustration q{};q.model.load("path28/work/Line28.bin",hash);
 uint64_t key=0;int frame=-1;bool found=false;
 for(size_t i=0;i<d.x.n;i++){
  auto e=d.x[i];if(e.seq!=frame){frame=e.seq;q.chain.reset();}
  if(e.role==37){key=key*11400714819323198485ULL+512;continue;}
  auto&u=q.model.get(e.c);int s=d.score[i],t=d.signedSum[i];
  int16_t before[16],after[16],tmp[16];memcpy(before,&q.chain,32);
  auto row=q.chain.predict(u,e.u,s,t,e.extra.quality,e.lw,e.lh,e.depth);
  key=key*11400714819323198485ULL+row;memcpy(tmp,&q.chain,32);
  q.chain.apply(u,e.y,s);memcpy(after,&q.chain,32);
  if(!found&&i>=1000&&row!=e.u&&s!=0&&e.y==1&&u.drive[0][0]&&u.bias[0][0]!=u.bias[1][0]){
   int64_t z=64*s,r=0,h=0;
   int f[8]={64,s,t,(int(e.u)>>1)-128,int(e.extra.quality)-32,(e.lw+e.lh-8)*8,(e.lw-e.lh)*8,(e.depth-3)*16};
   for(int j=0;j<16;j++)h+=rounded(before[j],8)*u.w[j];
   for(int j=0;j<8;j++)r+=f[j]*u.correction[j];
   assert(int(row)==reference(e.u,std::clamp<int>(rounded(z+r+h,256),-96,96)));
   for(int j=0;j<16;j++){
    o<<i<<','<<e.c<<','<<int(q.model.slot[e.c])<<','<<e.u<<','<<s<<','<<t<<','<<z<<','<<r<<','<<h<<','<<z+r+h<<','<<rounded(z+r+h,256)<<','<<row<<','<<int(e.y)<<','<<j<<','<<before[j]<<','<<int(u.w[j])<<','<<int(u.decay[0][j])<<','<<int(u.drive[0][j])<<','<<tmp[j]<<','<<int(u.bias[0][j])<<','<<int(u.bias[1][j])<<','<<after[j]<<'\n';
   }
   found=true;
  }
 }
 assert(found&&key==10665735818756383962ULL);cerr<<"trace "<<key<<endl;
}
}

int main(){
 using namespace mathematics28;setup();sweep();
 std::ostringstream record,trace;
 record<<"model,cases,maxscore,maxpre,table,state,wrong\n";
 trace<<"ix,c,slot,u,sum,side,base,local,memory,score,tick,q,y,lane,old,read,decay,drive,early,bias0,bias1,after\n";
 check<256,16,0>("Fork28",13083284754627274437ULL,32,record,trace);
 check<256,16,1>("Wide28",8649559536048065304ULL,32,record,trace);
 check<128,16,1>("Line28",11643755577416070090ULL,32,record,trace);
 example(11643755577416070090ULL,trace);
 check<160,8,1>("Lite28",7783827563618779414ULL,32,record,trace);
 auto a=record.str(),b=trace.str();
 p5::save5("path28/tables/proof.csv",a.data(),a.size());
 p5::save5("path28/tables/example.csv",b.data(),b.size());
}
