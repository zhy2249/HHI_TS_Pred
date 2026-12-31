#include "label28.hpp"
namespace quick28{
struct alignas(64) Record{
 double matrix[Base][Base];
 double prev[Ch][Base],next[Ch][Base];
 double uu[Ch],uv[Ch],vv[Ch];
 void add(const Signal&z,const int16_t*old,const int16_t*target,double w){
  double d[Base];
  for(int i=0;i<Base;i++)d[i]=z.x[i]/64.;
  for(int i=0;i<Base;i++){
   double v=w*d[i];
   #pragma omp simd
   for(int j=0;j<Base;j++)matrix[i][j]+=v*d[j];
  }
  for(int i=0;i<Ch;i++){
   double x=old[i]/512.,y=target[i]/512.,a=x*w,b=y*w;
   uu[i]+=a*x;uv[i]+=a*y;vv[i]+=b*y;
   #pragma omp simd
   for(int j=0;j<Base;j++){prev[i][j]+=a*d[j];next[i][j]+=b*d[j];}
  }
 }
};
static_assert(sizeof(Record)==(64+2*Ch*Base+48)*8);
struct State{
 Signal z{};int16_t h[Ch]{};int y=0,frame=0;bool kept=false;
 void update(const Reference&u,const Event&e,const Side&s,int f,int a){
  memcpy(h,u.state.h,sizeof h);z.make(u,e,s);y=a;frame=f;kept=true;
 }
};
constexpr int Sets=Slots*2;
void collect(string part){
 auto items=files(part);vector<string>out(items.size());auto bank=make_unique<Record[]>(2*Sets);double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(static,1)
 for(int i=0;i<items.size();i++){
  auto&m=items[i];Source d(m,part);Reference v;v.init(d);State memory;int reg=0,posts=0,tail=0,j=0,off=0;
  long long bits=0;double cur=0,pred=0,ep=0,rep=0;
  auto digest=d.visit(v,[&](Reference&u,const Event&e,const Side&s,int f,int r,int y){
   if(e.role==37){bits++;ep+=1-price[r][y];return;}
   if(memory.kept&&memory.frame==f){
    int ix=2*memory.z.id+memory.y;
    bank[Sets*omp_get_thread_num()+ix].add(memory.z,memory.h,u.state.h,1.);
    posts++;off+=bits>0;
   }
   bits=0;
   memory.update(u,e,s,f,y);
   reg++;cur+=price[e.u][y];pred+=price[r][y];rep+=price[e.r][y];
   if(!u.permitted(y))tail++;
   assert(u.hist.level==(which(e)>=0));
   if(!u.hist.level)assert(u.hist.part==0||u.hist.part<=255);
  });
  assert(reg==m.n&&v.j==d.x.n&&posts==reg-m.frames);
  ostringstream s;s<<setprecision(17)<<m.id<<','<<digest<<','<<reg<<','<<m.ep<<','<<posts<<','<<off<<','<<tail<<','<<cur<<','<<pred<<','<<rep<<','<<ep<<'\n';out[i]=s.str();
  if(i%7==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 vector<double>v(sizeof(Record)/8*Sets),b(v.size());memcpy(v.data(),bank.get(),8*v.size());memcpy(b.data(),bank.get()+Sets,8*b.size());for(int i=0;i<v.size();i++)v[i]+=b[i];
 p5::save5("path28/work/"+part+".obs",v.data(),8*v.size());
 string r="i,digest,n,ep,pairs,gaps,open,current,teacher,prior,extra_ep\n";for(auto&s:out)r+=s;send28("latent_"+part,r);
}
}
int main(){setup();quick28::collect("select");quick28::collect("train");}
