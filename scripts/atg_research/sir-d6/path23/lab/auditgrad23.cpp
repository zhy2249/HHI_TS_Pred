#define main grad_main23
#include "grad23.cpp"
#undef main
namespace pool23{
double scalar(const Params&p,const vector<Input>&rows){
 auto&w=p.task[0];double z[2][16]{};double loss=0;
 for(int t=0;t<rows.size();t+=4){
  double tmp[16]{};
  for(int i=t;i<min(int(rows.size()),t+4);i++){
   const auto&x=rows[i];
   double a=p.dc[x.id]+double(x.fine)*355/(1<<21),y=x.raw>>10;
   for(int j=0;j<16;j++)a+=x.f[j]*(w.intercept.f[j]+w.gains[0].f[j]*z[0][j]+w.gains[1].f[j]*z[1][j])/32.;
   double b=prob(x.raw&1023),q=b/(b+(1-b)*exp(-a)),u=.85*y+.15*prob(x.target);
   loss+=u*log(q)+(1.-u)*log1p(-q);assert(abs(a)<7);
   for(int j=0;j<16;j++)tmp[j]+=x.f[j]*(y-q)/512;
  }
  for(int k=0;k<2;k++)for(int j=0;j<16;j++)z[k][j]=clamp((k?2047./2048:31./32)*z[k][j]+tmp[j],-16.,16.);
 }
 return loss;
}
void verify(){
 mt19937 g(24623);ostringstream doc;doc<<"set,n,block,lane,numeric,reverse,absolute\n"<<setprecision(16);int cnt=0;double largest=0;
 for(int a=0;a<6;a++){
  vector<Input> rows(17+a*53);Params p{};
  for(auto&x:rows){
   for(auto&v:x.f)v=int(g()%129)-64;
   x.raw=g()%513+1024*(g()%2);x.target=g()%513;x.fine=int(g()%257)-128;x.id=g()%8;
  }
  for(auto &w:p.task[0].gains)for(float&v:w.f)v=.0005f*int(g()%110);
  Result v;vector<Batch23>b;observe23<0>(p.task[0],p.dc,rows.data(),rows.size(),b,v);
  for(int k=0;k<4;k++)for(int j=0;j<(k==3?8:16);j++){
   auto&val=k==3?p.dc[j]:(k?p.task[0].gains[k-1]:p.task[0].intercept).f[j];
   double der=k==3?v.b[j]:v.g[k][j];
   float base=val;val=base-1.f/32768;double lo=scalar(p,rows);
   val=base+1.f/32768;double hi=scalar(p,rows);val=base;
   double est=(hi-lo)*16384;double err=abs(est-der);
   assert(err<.00003*(1+abs(est)));largest=max(largest,err);cnt++;
   doc<<a<<','<<rows.size()<<','<<k<<','<<j<<','<<est<<','<<der<<','<<err<<'\n';
  }
 }
 auto s=doc.str();p5::save5("path23/tables/gradcheck.csv",s.data(),s.size());
 cout<<cnt<<" gradients max abs "<<largest<<endl;
}
}
int main(){pool23::verify();}
