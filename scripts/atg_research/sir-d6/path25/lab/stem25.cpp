#include "stem25.hpp"
namespace stem25{
struct Ctx{
 double n=0,curv=0,g=0;
 double adj[6]{},d[6][Len]{},H[Len][Len]{};
 void push(Coordinates&z,const Full&p,int u,int q,int y){
  double pr=(q+.5)/512,wt=pr*(1-pr),e=y-pr;
  double phi=prior[q]-prior[u],pre=prior[p.record]-prior[u];
  double main=p.stage*M_LN2/16,base=p.amount*M_LN2/64.;
  double a[6]={wt*phi,e,wt*pre,wt*main,wt*base,wt*p.secondary*M_LN2/64.};
  n++;curv+=wt;g+=e;
  adj[0]+=wt*phi*phi;adj[1]+=e*phi;adj[2]+=wt*pre*pre;
  adj[3]+=wt*main*main;adj[4]+=wt*base*base;adj[5]+=e*pre;
  alignas(64)double x[Len];for(int i=0;i<Len;i++)x[i]=double(z.z[i])/32;
  for(int j=0;j<6;j++)for(int l=0;l<Len;l++)d[j][l]+=a[j]*x[l];
  for(int j=0;j<Len;j++){
   double v=x[j]*wt;
   #pragma omp simd
   for(int l=0;l<Len;l++)H[j][l]+=v*x[l];
  }
 }
};
void run(string part){
 auto ls=files(part);auto m=make_unique<Ctx[]>(12);
 double st=omp_get_wtime();vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2) schedule(static,1)
 for(int i=0;i<ls.size();i++){
  Source d(ls[i],part);Full p;p.init(d);Coordinates c;
  long long n=0,ex=0;int k0=0;
  auto h=d.visit(p,[&](Full&u,const Event&e,const Side&s,int frame,int q,int y){
   if(which(e)!=1)return;
   int k=s.val[12];assert(k==1||k==k0+1);k0=k;
   if(k==1){ex++;c.fix(u,e.u,q,s,!u.hist.ongoing);}
   else{n++;c.local(e.u,e.c);m[6*omp_get_thread_num()+k-2].push(c,u,e.u,q,y);}
  });
  ostringstream o;o<<d.m.id<<','<<h<<','<<ex<<','<<n<<'\n';out[i]=o.str();
  if(i%10==0)cerr<<part<<" "<<d.m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 vector<double>a(sizeof(Ctx)*6/8),b(a.size());
 memcpy(a.data(),m.get(),6*sizeof(Ctx));memcpy(b.data(),m.get()+6,6*sizeof(Ctx));
 for(int i=0;i<a.size();i++)a[i]+=b[i];
 string txt="i,digest,first,suffix\n";for(auto&v:out)txt+=v;
 store25("stem_"+part,txt);
 p5::save5("path25/work/"+part+".stem",a.data(),a.size()*8);
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)stem25::run(argv[i]);}
