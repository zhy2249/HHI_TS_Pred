#include "label28.hpp"
#include "affine28.hpp"
namespace quick28{
constexpr int Plan=8;
struct Row {
 double H[32][32]{},b[32]{},g[32]{},sum[6]{};
 void add(const Design&x,int q,int y,int u,int sum0){
  double p=prior27(q),v=p*(1-p),e=y-p;
  double r=double(prior[q])-prior[u]-sum0*M_LN2/64;
  sum[0]++;sum[1]+=v;sum[2]+=r*v;sum[3]+=e;sum[4]+=r*r*v;sum[5]+=r*e;
  alignas(64) double s[32];
  for(int i=0;i<32;i++)s[i]=x.z[i]/64.;
  for(int i=0;i<32;i++){
   double a=s[i]*v;b[i]+=a*r;g[i]+=s[i]*e;
   #pragma omp simd
   for(int j=0;j<=i;j++)H[i][j]+=a*s[j];
  }
 }
};
struct All {
 Trans data[Plan][Slots*2];
};
struct Raw {
 State28<16> h[Plan];
 void action(const All&book,int id,const Input&x){
  for(int p=1;p<4;p++)book.data[p][id].advance<1>(h[p],x.x);
  for(int p=4;p<Plan;p++)book.data[p][id].advance<4>(h[p],x.x);
 }
};
void run(const All&book,string part,int stride){
 auto list=files(part);vector<string>out(list.size());double t=omp_get_wtime();
 auto bank=make_unique<Row[]>(2*Plan*Slots);
 #pragma omp parallel for num_threads(2) schedule(static,1)
 for(int i=0;i<list.size();i++){
  auto&m=list[i];Source d(m,part);Reference p;p.init(d);Raw live{};int frame=0,j=0,samples=0;
  Row*local=bank.get()+omp_get_thread_num()*Plan*Slots;
  double err[Plan]{},mass=0;
  auto hash=d.visit(p,[&](Reference&u,const Event&e,const Side&s,int t0,int q,int y){
   if(t0!=frame){live=Raw{};frame=t0;}
   if(e.role==37)return;
   int k=u.token&511;Input z;
   z.set(e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
   if(ticket(j++,m.id)%stride==0){
    Design x;samples++;
    for(int l=0;l<16;l++)mass+=double(u.state.h[l])*u.state.h[l];
    for(int p=0;p<Plan;p++){
     x.set(live.h[p],z);
     local[Slots*p+k].add(x,q,y,e.u,u.amount);
     for(int l=0;l<16;l++){double diff=u.state.h[l]-live.h[p].h[l];err[p]+=diff*diff;}
    }
   }
   live.action(book,k*2+y,z);
  });
  assert(j==m.n&&p.j==d.x.n&&mass>0);
  ostringstream r;r<<setprecision(17)<<m.id<<','<<hash<<','<<j<<','<<samples<<','<<stride<<','<<mass;
  for(double a:err)r<<','<<a;
  out[i]=r.str()+"\n";if(i%8==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-t<<endl;
 }
 vector<double>x(sizeof(Row)*Slots*Plan/8),b(x.size());memcpy(x.data(),bank.get(),x.size()*8);memcpy(b.data(),bank.get()+Plan*Slots,x.size()*8);
 for(int i=0;i<x.size();i++)x[i]+=b[i];
 p5::save5("path28/work/"+part+".state",x.data(),8*x.size());
 string s="i,digest,n,samples,stride,total,m0,m1,m2,m3,m4,m5,m6,m7\n";for(auto&v:out)s+=v;send28(part+"_mom",s);
}
}
int main(){setup();auto u=make_unique<quick28::All>();ifstream f("path28/work/evolution.i16",ios::binary);f.read((char*)u.get(),sizeof(*u));assert(f&&f.peek()==EOF);quick28::run(*u,"select",6);quick28::run(*u,"train",10);}
