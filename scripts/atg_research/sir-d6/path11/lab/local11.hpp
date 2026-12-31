#pragma once
#include "trace11.hpp"
namespace fit11{
constexpr int D11=5;
struct Config11{int kind=0,size=0;int tau=12;double ridge=24;int refresh=8,style=0,lag=1;};
struct Tangent{
 int n=0;
 double g[D11]{},F[D11][D11]{},old[D11]{},next[D11]{};
 void publish(Config11 cfg){
  double x[D11]{},a[D11][D11]{};
  int r=cfg.size;
  for(int i=0;i<r;i++){
   for(int j=0;j<r;j++)a[i][j]=F[i][j];
   a[i][i]+=cfg.ridge;
   x[i]=g[i];
  }
  for(int j=0;j<r;j++){
   assert(a[j][j]>0);
   double s=1./a[j][j];x[j]*=s;
   for(int k=j+1;k<r;k++)a[j][k]*=s;
   for(int i=j+1;i<r;i++){x[i]-=a[i][j]*x[j];for(int k=j+1;k<r;k++)a[i][k]-=a[i][j]*a[j][k];}
  }
  double b=1.-double(cfg.refresh)/(1<<cfg.tau);
  for(int i=r-1;i>=0;i--){
   for(int j=i+1;j<r;j++)x[i]-=a[i][j]*x[j];
   old[i]=cfg.lag?next[i]:x[i];next[i]=x[i];g[i]*=b;
   for(int j=0;j<r;j++)F[i][j]*=b;
  }
 }
 inline double query(const double*u,int r)const{
  double d=0;for(int i=0;i<r;i++)d+=old[i]*u[i];return clamp(d,-.7,.7);
 }
 inline void add(Config11 cfg,const double*u,int r,int y,double d){
  double p=prob4(r),h=p*(1-p),s=y-p+h*d;
  for(int i=0;i<cfg.size;i++){g[i]+=s*u[i];for(int j=0;j<cfg.size;j++)F[i][j]+=h*u[i]*u[j];}
  if(++n==cfg.refresh){n=0;publish(cfg);}
 }
};
inline void fill11(int kind,const Event&e,const Stamp11&q,int advance,int step,double*feat){
 double l=e.role==37?0:prior[e.u],a=e.role==37?0:prior[e.r]-l,b=q.local*M_LN2/16.;
 double c=step*M_LN2/16.,d=advance*M_LN2/16.;
 feat[0]=1.;feat[1]=clamp(a+b,-2.,2.);feat[2]=clamp(.5*l,-2.,2.);feat[3]=clamp(2*b,-2.,2.);feat[4]=clamp(2*(c+d),-2.,2.);
 if(kind==2)feat[1]=clamp(a+b+c+d,-2.,2.);
 if(kind==3){feat[1]=clamp(a,-2.,2.);swap(feat[2],feat[3]);}
 if(kind==4){feat[1]=clamp(a+b+c+d,-2.,2.);feat[2]=clamp(.5*(l+a+b+c+d),-2.,2.);}
 if(kind==5){feat[1]=clamp(a+b,-2.,2.);feat[2]=clamp(l*.5,-2.,2.);feat[3]=clamp(abs(l)-1.,-1.,1.);}
}
struct Live11{
 Map map;Storage edge;sparse9::Direct filter;fix3::Bank<38> bank;int16_t sums[1362]{};DirectSlot9 hist;Atom word;Tangent cells[49]{};int reg=0;
 void init(){map.load(".",0);filter.load(".");}
 void reset(){
  filter.reset();edge.reset(2048);fill_n(sums,1362,0);hist.reset();bank.reset();fill_n(cells,49,Tangent{});reg=0;word={};
 }
 void begin(const Spot&v){edge.begin<0>(v,map);}
 void form(const Event&e,const Side&b){
  if(hist.ongoing){
   assert(which(e)==1&&b.val[12]>0&&b.val[12]<=7);word.id=e.c;word.r=e.r;word.group=e.role;word.band=e.r>>4;
   int j=int(e.r)-e.u;word.grade=min(7,len(abs(j)))+8*(j<0);word.key[5]=e.extra.recency;word.key[11]=pack(reg,b.val[12]);
  }else{
   word.set(e,b);if(word.pass())return;hist.open(word);
   if(word.kind==1){reg=e.role==31?min(6,int(e.r)/72):7;if(e.role!=31)word.key[11]=pack(reg,b.val[12]);}
  }
  hist.part=b.val[12];
 }
 int tick(const Event&e,const Side&s,const Stamp11&q,int y,Config11 cfg){
  int t=task7(e,s);
  form(e,s);
  if(word.pass()){edge.push<0>(t,512,y);return 512;}
  int a=edge.read(t,map);
  int b=filter.read(word,e,s,t,hist.ongoing,0,a);
  auto&stat=cells[cfg.style?t:e.role];int l=0;double v[D11]{},shift=0.;
  auto k=fix3::project(bank.target(e.role),e.role==37?512:e.u,word.r,q.local);
  if(cfg.kind==-1)l=k.step-q.local;
  else if(cfg.size){fill11(cfg.kind,e,q,a,b,v);shift=stat.query(v,cfg.size);l=int(lround(16/M_LN2*shift));}
  int row=code3(word.r,clamp(q.local+l,-48,48)+b+a),r=row;
  if(e.role!=37){
   auto&j=sums[e.c];int w=j,z=min(r,511-r),cap=min(24,(z+3)>>2);
   r-=clamp(fix3::roundi(w,9+max(0,7-len(z))),-cap,cap);
   j=clamp(w+fix3::roundi((r-e.u)*1024-w,10),-32767,32767);
  }
  if(cfg.kind==-1){assert(q.row==r&&q.mid==row&&q.path==b&&q.edge==a);fix3::observe(bank.target(e.role),k,row,y);}
  if(cfg.size)stat.add(cfg,v,r,y,shift);
  hist.finish(row,y);filter.write(row,r,y,hist.ongoing);edge.push<0>(t,r,y);
  return r;
 }
};
}
