#include "modal10.hpp"
using namespace mode10;
constexpr int keys10[]={0,1,2,3,4,5,6,8,9,10,12,14,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,38,42,44,45,49,55,56,57};
constexpr int Kt=sizeof(keys10)/sizeof(int),nc10=Kt*49*64,axes10=4,scopes=4;
struct FrameMom{
 float g[axes10]{},h[axes10]{};
 inline void add(float y,float p,const Row10&r){
  float x[axes10]={1.f,clamp(prior[r.q]*.5f,-2.f,2.f),clamp(2*(prior[r.r]-prior[r.u]),-2.f,2.f),clamp(2*(prior[r.q]-prior[r.r]),-2.f,2.f)};
  for(int i=0;i<axes10;i++){g[i]+=(y-p)*x[i];h[i]+=p*(1-p)*x[i]*x[i];}
 }
 inline void push(const FrameMom&a){for(int i=0;i<axes10;i++){g[i]+=a.g[i];h[i]+=a.h[i];}}
};
struct Pair10{
 double num=0,den=0;
 void hit(float g,float h,float c,float d){
  double v=clamp(double(c)/(d+48.),-.6,.6);num+=v*g;den+=v*v*h;
 }
};
void trans(const Meta&m,ostream&w){
 Input x(m);Extra s(m);auto modes=readSnap(snapfile(m.id));auto cost=get7<Price10>("path10/work/"+to_string(m.id)+".q",x.n);
 vector<FrameMom> f0(nc10),all(nc10),prev(nc10),f1(nc10);
 vector<int> first(nc10,-1),touched;int frame=-1;
 size_t j=0;Snap u{};Gather g{};
 vector<int> tags;vector<FrameMom>values;
 auto flush=[&](){
  if(frame<0)return;
  for(int a:touched){tags.push_back(a);values.push_back(f0[a]);all[a].push(f0[a]);f0[a]={};}
  touched.clear();tags.push_back(-1);values.push_back({});
 };
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&b=s[k];int y=e.y;e.y=0;
  if(j<modes.size()&&modes[j].at==k)u=modes[j++];
  if(b.flag&32){flush();g=Gather{};frame++;}
  if(b.flag&2)g.pos=0;
  int tag=task7(e,b);if(tag==37||tag==38)continue;
  Row10 row{};g.prepare(e,b,u,cost[k].q[1],tag,row);
  g.commit(row,y);g.pos++;
  for(int z=0;z<Kt;z++){
   int a=(tag*Kt+z)*64+row.f[keys10[z]];
   if(first[a]!=frame){touched.push_back(a);first[a]=frame;}
   f0[a].add(y,float(pval(row.q)),row);
  }
 }
 flush();assert(j==modes.size()&&frame+1==m.frames);frame=0;
 vector<int> last(nc10,-2);Pair10 cells[Kt][axes10][scopes]{};
 for(size_t ix=0;ix<tags.size();ix++){
  int a=tags[ix];if(a<0){frame++;continue;}
  int k=a/64%Kt;
  auto&v=values[ix];auto&c=prev[a];auto&d=all[a];auto&b=f1[a];
  for(int j=0;j<axes10;j++){
   auto*p=cells[k][j];float df=v.g[j],w=v.h[j];
   p[0].hit(df,w,c.g[j],c.h[j]);
   if(last[a]==frame-1)p[1].hit(df,w,b.g[j],b.h[j]);
   p[2].hit(df,w,d.g[j]-df,max(0.f,d.h[j]-w));
   p[3].hit(df,w,df,w);
  }
  c.push(v);b=v;last[a]=frame;
 }
 for(int k=0;k<Kt;k++)for(int j=0;j<axes10;j++)for(int z=0;z<scopes;z++){
  auto&q=cells[k][j][z];w<<m.id<<','<<id10[keys10[k]]<<','<<j<<','<<z<<','<<q.num<<','<<q.den<<'\n';
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string key=argv[1];assert(key=="train"||key=="select");auto list=files(key);vector<string> out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){ostringstream w;w<<setprecision(12);trans(list[i],w);out[i]=w.str();if(i%12==0)cerr<<i<<endl;}
 string s="i,feature,axis,scope,num,den\n";for(auto&v:out)s+=v;
 p5::save5("path10/tables/trans_"+key+".csv",s.data(),s.size());
}
