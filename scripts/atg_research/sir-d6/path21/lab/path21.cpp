#include "record21.hpp"
using namespace share21;
using namespace update21;
namespace same21{
constexpr int M=32;
struct Direction{
 double B[2][48][16][16];
};
struct Entry{
 double score[M]{},mask[M][M]{};
 void observe(const double*v,double err,double w){
  for(int j=0;j<M;j++){
   double r=v[j];score[j]+=err*r;double b=w*r;
   #pragma omp simd
   for(int k=0;k<M;k++)mask[j][k]+=b*v[k];
  }
 }
};
struct alignas(64) Propagate{
 double memory[16][M]{};
 void reset(){std::memset(memory,0,sizeof memory);}
 inline void forward(const Frame&x,const Query21&q,const observation21::Wave&p,const Direction&d,Entry&out,int sub){
  alignas(64) double v[M]{};
  if(abs(x.k)<48){
   for(int i=0;i<16;i++){
    double slope=x.d[i]*(M_LN2/262144.);
    #pragma omp simd
    for(int j=0;j<M;j++)v[j]+=slope*memory[i][j];
   }
   double prob=prob4(x.q);
   out.observe(v,x.y-prob,prob*(1-prob));
  }
  if(x.live)return;
  const auto&drift=p.net.drift[2*x.group+x.y];
  for(int i=0;i<16;i++){
   double a=x.shrink[i]/256.,r=1-a;
   double c=abs(x.drive)<128?8.*r*((nibble(drift,i)-8)*13):0;
   #pragma omp simd
   for(int j=0;j<M;j++)memory[i][j]=a*memory[i][j]+c*v[j];
   double b=-.25*x.feed[i];
   double u[2];
   for(int k=0;k<2;k++){
    const auto&w=d.B[k][x.group][i];
    double z=0;
    for(int t=0;t<5;t++)z+=w[t]*q.value[t];
    z*=b/64.;
    for(int t=5+x.y;t<=14;t+=2)z+=.125*w[t]*q.value[t];
    u[k]=r*z;
   }
   memory[i][0]+=u[0]-r*x.target[i];
   memory[i][i+1]+=u[1];
   memory[i][17+sub]+=u[1];
  }
 }
};
}
int main(int argc,char**argv){
 assert(argc>=4);setup();string part=argv[1],label=argv[2];assert(part=="select"||part=="train");
 using same21::Direction;using same21::Entry;using same21::Propagate;
 static_assert(sizeof(Direction)==2*48*256*8);
 ifstream b("path21/work/tangent.base",ios::binary);unsigned char ids[48];b.read((char*)ids,sizeof ids);
 int width=argc-3;assert(width<=4);
 vector<Direction>modes(width);
 for(int k=0;k<width;k++){
  b.seekg(48+atoi(argv[3+k])*sizeof(Direction));b.read((char*)&modes[k],sizeof(Direction));assert(b);
 }
 Split21 mask;mask.init();auto list=files(part);
 vector<Entry>values(list.size()*width);vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(list.size());k++){
  auto&m=list[k];Study data(m,part);run16::Tape keys;keys.load(".",m,data.x,"path16/work/keys/"+pad(m.id));
  vector<Propagate>y(width);int at=0,frame=0;observation21::Wave p;p.prepare(".");
  auto digest=data.visit(p,[&](auto&u,const Event&e,const Side&s,int f,int row,int bit){
   if(f!=frame){frame=f;for(auto&v:y)v.reset();}
   if(!u.writing){
    Frame x;x.fill(u,e,row,bit,at,data.score[at]);Query21 q;
    if(!x.live)q.set(x.u,x.r,x.q,x.z,x.k,x.drive,mask.read(keys,e,at),x.y);
    for(int j=0;j<width;j++)y[j].forward(x,q,u,modes[j],values[k*width+j],ids[x.group]);
   }
   at++;
  });
  lines[k]=to_string(m.id)+","+to_string(digest)+"\n";if(k%10==0)cerr<<label<<" "<<part<<" "<<k<<endl;
 }
 string s="i,digest\n";for(auto&w:lines)s+=w;
 p5::save5("path21/work/"+label+"_"+part+".dyn",values.data(),values.size()*sizeof(Entry));
 save21(label+"_"+part,s);
}
