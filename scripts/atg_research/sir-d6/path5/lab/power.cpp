#include "spectrum.hpp"
using namespace p5;
constexpr int K=16,T=8,S=1024;
constexpr const char* name[K]={"only","energy","base","texture","ratio","peak","norm2","shape","width","rescale","near","target","phase","power","center","full"};
struct Bin{double g=0,h=0;int n=0,t=0;};
struct Block {Bin v[T][K][S]{};};
struct Stat{double n=0,g=0,now=0,sign=0,abs=0,proxy=0;};
static int bins(int a){return min(7,len(abs(a)));}
inline int quant5(float q){
 return (q>.06f)+(q>.12f)+(q>.25f)+(q>.50f)+(q>1.f)+(q>2.f)+(q>4.f);
}
inline void vector5(const Entry&e,const Pack&p,int*q){
 int a=abs(int(p.coefficient));
 int norm=quant5(a*exp2f((4.-p.qp)/6.f)*.25f);
 int local=quant5(p.border*exp2f((4.-p.qp)/6.f)*.25f);
 int all=quant5(p.rms*exp2f((4.-p.qp)/6.f)*.25f);
 int peak=quant5(a/(.1f+p.border));
 int r=4*int(p.plain())+2*(e.comp>0)+p.inter();
 int d=max(quant(e.x,e.w),quant(e.y,e.h));
 int z=e.sign()?bins(e.mag):e.q/64;
 int match=r*8+norm;
 q[0]=r;q[1]=match;q[2]=r*8+z;q[3]=r*8+all;q[4]=r*8+peak;q[5]=match*8+peak;
 q[6]=match*8+local;q[7]=64*r+8*norm+(d>3)*4+min(3,z);q[8]=match*8+bins(e.w+e.h);
 q[9]=match*8+all;q[10]=r*8+local;q[11]=match*8+z;q[12]=match*8+d;q[13]=64*r+8*local+z;
 q[14]=r*64+8*peak+z;q[15]=match*16+(z/2)*4+local/2;
}
void perf(const Meta&m,bool fit,Block&dict,string&bill){
 auto v=fetch5<Entry>(m,"j");auto aux=fetch5<Pack>(m,"s");assert(v.size()==aux.size());
 Stat stat[K][T][2]{};
 int keys[K];
 for(size_t i=0;i<v.size();i++){
  auto&x=v[i];auto&q=aux[i];
  if(!q.valid()||x.x+x.y==0)continue;
  if(x.sign()&&!q.coefficient)continue;
  vector5(x,q,keys);
  int t=x.sign()?6+x.near():min(int(x.j),5);
  int z=x.sign()?(q.coefficient>0?1:-1):1;
  float p0=prob4(x.q);
  for(int a=0;a<K;a++){
   auto&u=dict.v[t][a][keys[a]];
   if(fit){u.g+=z*(x.ybit-p0);u.h+=p0*(1.-p0);u.n++;continue;}
   int p=table0[x.q][48+u.t*z];
   auto&b=stat[a][t][q.inter()];
   b.n++;
   b.g+=price[x.q][x.ybit]-price[p][x.ybit];
   b.now+=price[x.q][x.ybit];b.sign+=((x.ybit!=0)==(z>0));b.abs+=u.t!=0;
  }
 }
 if(!fit){
  ostringstream w;w<<setprecision(14);
  for(int a=0;a<K;a++)for(int j=0;j<T;j++)for(int k=0;k<2;k++){
   auto&r=stat[a][j][k];
   w<<m.id<<','<<a<<','<<name[a]<<','<<j<<','<<k<<','<<r.n<<','<<r.now<<','<<r.g<<','<<r.sign<<','<<r.abs<<'\n';
  }
  bill=w.str();
 }
}
int main(){
 setup();auto dict=make_unique<Block>();int k=0;string str;
 for(auto&m:files("train")){perf(m,true,*dict,str);if(++k%10==0)cerr<<k<<'\n';}
 ofstream out("path5/tables/power_fit.csv");out<<"task,key,slot,n,g,h,tick\n";
 for(int t=0;t<T;t++)for(int j=0;j<K;j++)for(int b=0;b<S;b++){
  auto&u=dict->v[t][j][b];if(!u.n)continue;u.t=clamp(int(lround(ticks*u.g/(u.h+8.))),-42,42);
  out<<t<<','<<j<<','<<b<<','<<u.n<<','<<u.g<<','<<u.h<<','<<u.t<<'\n';
 }
 out.close();auto rec=files("select");vector<string>res(rec.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t i=0;i<rec.size();i++)perf(rec[i],false,*dict,res[i]);
 store5("power","i,key,description,type,inter,n,base,saved,aligned,changed",res);
}
