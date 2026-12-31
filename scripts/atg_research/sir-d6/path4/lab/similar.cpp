#include "similar.hpp"
struct Hist{float g=0,h=0;};
struct Axis{
 double G=0,H=0,n=0,Gminus=0,Hminus=0,u=0;
 void add(Hist&cell,float d,float v,float leak,float reg){
  double x=cell.g/(reg+cell.h);
  G+=d*x;H+=v*x*x;n+=1;
  u+=abs(x);
  cell.g+=(d-leak*cell.g);cell.h+=v-leak*cell.h;
 }
};
struct Sketch{
 Hist ctx[Events];Hist a[48][V4-1][64];
 void step(Axis*acc,const int*k,int group,int y,float p,float leak,float reg){
  float d=y-p,w=p*(1-p);
  acc[0].add(ctx[k[0]],d,w,leak,reg);
  for(int j=1;j<V4;j++)acc[j].add(a[group][j-1][k[j]],d,w,leak,reg);
 }
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");
 setup();
 auto records=files(part);vector<string>out(records.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t i=0;i<records.size();i++){
  auto&m=records[i];Data4 a(m);
  Axis cells[3][7][V4]{};
  auto v=make_unique<Sketch[]>(3);
  for(size_t k=0;k<a.raw.n;k++){
   auto&e=a.raw[k];auto&s=a.side[k];if(s.flag&32)for(int z=0;z<3;z++)memset(&v[z],0,sizeof(Sketch));
   Atom x{};x.set(e,s);if(x.pass())continue;
   int tab[V4];slots4(tab,e,s,x,a.pr[k]);
   int group=e.role==31?0:e.role==13?1:which(e)==1?2:e.role==37?3:e.role<4?4:e.role==10||e.role==11?5:6;
   for(int z=0;z<3;z++)v[z].step(cells[z][group],tab,x.group,e.y,prob4(a.pr[k]),z==0?.03125f:z==1?.001953125f:.0001220703125f,z==0?8:32);
  }
  ostringstream r;r<<setprecision(14);
  for(int z=0;z<3;z++)for(int group=0;group<7;group++)for(int t=0;t<V4;t++){
   auto&x=cells[z][group][t];r<<m.id<<','<<z<<','<<group<<','<<title4[t]<<','<<x.n<<','<<x.G<<','<<x.H<<','<<x.u<<'\n';
  }
  out[i]=r.str();
 }
 writeLines("similar_"+part,"i,range,task,key,n,G,H,magnitude",out);
}
