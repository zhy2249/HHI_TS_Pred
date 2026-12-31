#include "measure18.hpp"
#include "joint18.hpp"
constexpr double step18=M_LN2/262144.;
constexpr int Lanes=16;
struct Jet{
 int16_t d[16],score;
 uint16_t index[12];uint8_t gates[16],group,scale[16],active,motion;
 void setup(learn18::Pair&p,int q,int y){
  auto&f=p.word;
  for(int j=0;j<12;j++)index[j]=f.in(j);
  active=abs(p.stage)<48;motion=active&&abs(p.value9(y))<128;
  group=2*f.group+y;assert(group<96);
  _mm256_storeu_si256((__m256i*)d,p.tangent);
  score=1024*y-(q==512?512:2*q+1);
  if(f.kind==1&&y&&p.hist.part<7){group=96;return;}
  int m=keyRow(4,f,y);const auto&w=p.slot();
  alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
  constexpr uint8_t levels[16]={0,2,4,8,16,32,64,128,192,224,240,248,252,254,255,0};
  for(int j=0;j<16;j++){
   gates[j]=levels[w.write[y][j]>>4];
   scale[j]=abs(int(b[j]))<6000?nibble(p.net.code,16*m+j):5;
  }
 }
};
struct Bank{
 alignas(64) double moment[2][1536][16]{};
 void reverse(const vector<Jet>&v,const learn18::Pair&p){
  alignas(64) double h[16]={};
  for(size_t k=v.size();k-->0;){
   auto&z=v[k];alignas(64)double dx[16],instant[16],feed[16],s[16]{};
   bool end=z.group<96;double w=z.score*(1./1024),dw=w;
   if(end){
    #pragma omp simd reduction(+:dw)
    for(int j=0;j<16;j++){
     s[j]=h[j]*(1.-z.gates[j]*(1./256));
     dw+=s[j]*(z.motion?8.*p.net.move[z.group][j]:0.);
    }
   }
   double gain=z.active?step18:0.;
   for(int j=0;j<16;j++){
    double r=gain*z.d[j];instant[j]=r*w;
    dx[j]=r*dw-(end?.25*(int(z.scale[j])-5)*s[j]:0.);
    h[j]=h[j]-s[j]+r*dw;
   }
   for(int i=0;i<12;i++){
    auto t=z.index[i];auto&a=moment[0][t];auto&b=moment[1][t];
    #pragma omp simd
    for(int j=0;j<16;j++){a[j]+=dx[j];b[j]+=instant[j];}
   }
  }
 }
};
int main(int argc,char**argv){
 assert(argc==3);auto list=files("train");setup();
 string code=argv[1];auto a=make_unique<Bank[]>(2);vector<string>text(list.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int z=0;z<2;z++){
  for(int i=z;i<int(list.size());i+=2){
   auto&m=list[i];Study d(m,"train");learn18::Pair p;p.prepare(".");p.action(argv[2]);
   auto&bank=a[z];vector<Jet>seq;int frame=0;size_t active=0;double loss=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int f,int q,int y){
    if(f!=frame){bank.reverse(seq,p);seq.clear();frame=f;}
    if(!u.writing){seq.emplace_back().setup(p,q,y);active++;}
    loss+=price[q][y];
   });
   bank.reverse(seq,p);
   ostringstream ss;ss<<setprecision(17)<<m.id<<','<<active<<','<<loss<<','<<h<<'\n';text[i]=ss.str();
   if(i%10==0)cerr<<code<<" "<<i<<endl;
  }
 }
 for(int k=0;k<2;k++)for(int t=0;t<1536;t++)for(int j=0;j<16;j++)a[0].moment[k][t][j]+=a[1].moment[k][t][j];
 p5::save5("path18/work/"+code+".grad",a.get(),sizeof(Bank));
 string x="i,active,cost,hash\n";for(auto&s:text)x+=s;p5::save5("path18/tables/"+code+"_tangent.csv",x.data(),x.size());
}
