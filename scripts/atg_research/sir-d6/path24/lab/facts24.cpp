#include "facts24.hpp"
namespace facts24 {
struct Gram{
 double H[N][N]{},grad[N]{},plain[N]{},loss[N]{},count=0;
};
struct Batch{
 alignas(64)float H[N][N]{};int cx=0;
 void flush(Gram&g){
  if(!cx)return;
  for(int i=0;i<N;i++)for(int j=0;j<=i;j++){g.H[i][j]+=H[i][j];H[i][j]=0;}
  cx=0;
 }
 void note(Gram&g,const Base&b,const Path&d,const Event&e,int q,int y){
  double prob=(q+.5)/512;
  double delta=y-prob,w=prob*(1-prob);
  double z=prior[q]-prior[e.u] - M_LN2*b.amount/64;
  double gain=delta*z+.5*w*z*z;
  auto u=d.v;
  for(int l=0;l<N;l++){
   g.grad[l]+=delta*u[l];g.plain[l]+=w*z*u[l];
   int end=(l+16)&~15;
   float t=w*u[l];
   #pragma omp simd
   for(int j=0;j<end;j++)H[l][j]+=t*u[j];
  }
  g.loss[0]+=gain;g.loss[1]+=delta*z;g.loss[2]+=w*z*z;
  g.loss[3]+=price[e.u][y]-price[q][y];
  g.loss[4]+=price[e.r][y]-price[q][y];
  g.loss[5]+=price[q][y];g.loss[6]+=y;g.count++;
  if(++cx>=1024)flush(g);
 }
};
void run(string key){
 auto list=files(key);auto data=make_unique<Gram[]>(2*8);vector<string>out(list.size());double st=omp_get_wtime();
 #pragma omp parallel for schedule(static,1)num_threads(2)
 for(int k=0;k<int(list.size());k++){
  auto&m=list[k];Source d(m,key);Base p;p.attach(d);
  auto piece=make_unique<Batch[]>(8);auto g=data.get()+8*omp_get_thread_num();Path path;
  long long groups=0,continuations=0,active=0;int maxk=0,peak=0;
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int fr,int q,int y){
   if(which(e)<0)return;
   int at=s.val[12];assert(e.role!=31||(!at&&!u.amount&&!u.secondary));
   maxk=max(maxk,at);peak=max(peak,int(s.val[7]));
   active++;continuations+=u.hist.ongoing;groups+=!u.hist.ongoing;
   path.push(u,e,s,q);
   piece[at].note(g[at],u,path,e,q,y);
  });
  for(int i=0;i<8;i++)piece[i].flush(g[i]);
  ostringstream w;w<<m.id<<','<<m.bits<<','<<h<<','<<active<<','<<groups<<','<<continuations<<','<<maxk<<','<<peak<<'\n';
  out[k]=w.str();if(k%5==0)cerr<<key<<" "<<k<<" "<<omp_get_wtime()-st<<endl;
 }
 vector<double>X(8*sizeof(Gram)/8),Y(X.size());
 memcpy(X.data(),data.get(),X.size()*8);memcpy(Y.data(),data.get()+8,X.size()*8);
 for(size_t i=0;i<X.size();i++)X[i]+=Y[i];
 string s="i,bits,digest,n,starts,continue,max,state\n";for(auto&w:out)s+=w;
 p5::save5("path24/tables/gram_"+key+".csv",s.data(),s.size());
 p5::save5("path24/work/"+key+".gram",X.data(),X.size()*8);
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)facts24::run(argv[i]);}
