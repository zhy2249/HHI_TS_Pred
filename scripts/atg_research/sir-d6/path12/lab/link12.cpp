#include "observe12.hpp"
#include "phase12.hpp"
#include "link12.hpp"
using namespace link12;
namespace lag12{
constexpr int V=10,P=60,Max=24;
struct Scan{
 Hist12 st;
 void get(const marks::Code&e,float*f){
  if(st.id!=int(e.tu))st.begin(e.tu);
  const int m=min(e.a(),2);fill_n(f,P,0);
  st.read(e.x(),e.y(),m,[&](int j,int a,int b){
   int k=j<4?j:j<6?4:5;
   int sg=sgn12(a)+sgn12(b),w=m*(a+b);
   auto out=f+k*V;
   float p0=st.a[j]/(st.count[j]+8.f);
   float p1=st.z[j]/(st.power[j]+32.f);
   float p2=st.linear[j]/(st.weight[j]+32.f);
   float p3=st.ma[j]/(st.mb[j]+200.f);
   out[0]+=sg*p0;out[1]+=w*p1;
   out[2]+=sg*p2;out[3]+=(m+1)*(a+b+sg)*p3;
   out[4]+=sg*st.both[j]/16.f;out[5]+=w*st.extra[j]/64.f;
   out[6]+=sg*p0*abs(p0);out[7]+=w*p1*abs(p1);
   out[8]+=sg*p0*(m>1);out[9]+=w*p1*(e.count()>=8);
  });
 }
};
struct Gram{
 double G[P]{},H[P][P]{},n=0;
 void fit(float*f,int y){
  n++;
  for(int i=0;i<P;i++)if(f[i]!=0){
   G[i]+=(1-2*y)*f[i];
   #pragma omp simd
   for(int t=0;t<=i;t++)H[i][t]+=f[i]*f[t];
  }
 }
};
void run(const Meta&m,bool train,const vector<float>&w,string&text){
 auto signs=marks::load(m);auto stat=make_unique<Scan>();auto q=make_unique<Gram[]>(4);double gain[Max][4]{};
 for(auto e:signs){
  int y=e.sign();e.w2&=~(1U<<16);int a=e.inside()*2+e.inter();
  float f[P];stat->get(e,f);
  if(train)q[a].fit(f,y);
  else{
   for(int i=0;i<Max;i++){
    auto v=&w[(i*4+a)*P];float z=0;
    #pragma omp simd reduction(+:z)
    for(int k=0;k<P;k++)z+=v[k]*f[k];
    int row=interval(512,clamp(-2*z,-2.f,2.f));
    gain[i][a]+=1.-price[row][y];
   }
  }
  stat->st.commit(e.x(),e.y(),min(2,e.a()),y);
 }
 if(train)p5::save5("path12/work/"+to_string(m.id)+".link",q.get(),sizeof(Gram)*4);
 else{
  ostringstream r;r<<setprecision(13);
  for(int j=0;j<Max;j++){r<<m.id<<','<<j;double total=0;for(double v:gain[j]){total+=v;r<<','<<100*v/m.bits;}r<<','<<100*total/m.bits<<'\n';}
  text=r.str();
 }
}
}
int main(int argc,char**argv){
 setup();assert(argc==2);string k=argv[1];bool train=k=="train";assert(train||k=="select");auto sets=files(k);vector<string>u(sets.size());
 vector<float>w;if(!train)w=path7::get7<float>("path12/work/link.w",lag12::Max*4*lag12::P);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(sets.size());i++)lag12::run(sets[i],train,w,u[i]);
 if(!train){string a="i,key,a,b,c,d,gain\n";for(auto&s:u)a+=s;p5::save5("path12/tables/link_site.csv",a.data(),a.size());}
}
