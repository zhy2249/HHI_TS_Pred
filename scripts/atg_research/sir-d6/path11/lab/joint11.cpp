#include "adapt11.hpp"
using namespace mix11;
struct Recipe11{int idx=4,power=20,span=3,route=2,correct=0;};
struct Read11:Model11{
 Tuner11 u;
 Recipe11 c;
 void init(int off,const Recipe11&z){
  this->boot(".");ablation=off;c=z;
  auto raw=get7<float>("path11/work/cost"+to_string(off)+".bin",11*49*64);
  for(int t=0;t<49;t++)for(int j=0;j<64;j++)u.w[t][j]=int16_t(clamp(lround(raw[(c.idx*49+t)*64+j]*8192.*16/M_LN2*c.power/16.),-32767L,32767L));
 }
 int event(const Event&e,const Side&s,int y){
  int raw=sums[min(int(e.c),1361)];int q0=query(e,s);
  if(word.pass()){commit(y);return q0;}
  int v=filter.shift,a=edge.read(t,map);
  Features11 f;f.make(*this,e,q0);auto&st=u.state[t];
  int move=st.read(f);int p0=q0,est=0;
  if(c.route==3||c.route==4){
   int change=fix3::roundi(move,8);
   int row2=code3(word.r,last.step+v+a+change);
   int q1=row2;
   if(e.role!=37){
    int k=min(row2,511-row2),cap=min(24,(k+3)>>2);
    q1-=clamp(fix3::roundi(raw,9+max(0,7-len(k))),-cap,cap);
    if(c.route==3)sums[e.c]=clamp(raw+fix3::roundi((q1-e.u)*1024-raw,10),-32767,32767);
   }
   if(c.route==3){row=row2;record=q1;}
   p0=q1;
  }else if(c.route==2){
   int b=q0==512?512:2*q0+1;
   int d=fix3::roundi(int64_t(move)*355*b*(1024-b),32);
   if(q0!=512)p0=clamp(q0+d,0,511);
   else p0=predict(q0,move,1);
  }else p0=predict(q0,move,c.route);
  int source=c.route==3?p0:q0;
  int p=source==512?512:2*source+1;
  if(c.correct==1)est=fix3::roundi(int64_t(p)*(1024-p)*move*355,31);
  if(c.correct==2)est=p-(q0==512?512:2*q0+1);
  st.update(f,y*1024-p+est,u.w[t],c.span);
  commit(y);
  return p0;
 }
};
vector<Recipe11> plans(int off){
 vector<Recipe11>v{{4,20,3,0},{4,20,3,1},{4,20,3,2},{4,20,3,3},{4,20,3,3,1},{4,20,3,3,2},{4,20,3,4}};
 for(int k:{3,5,7,8,9,10})v.push_back({k,20,3,1});
 v.push_back({4,16,3,1});v.push_back({4,24,3,1});
 v.push_back({4,20,1,1});
 return v;
}
int main(int argc,char**argv){
 setup();auto list=files("select");assert(argc>1);
 for(int v=1;v<argc;v++){
  int off=atoi(argv[v]);auto specs=plans(off);vector<string>texts(list.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(int i=0;i<int(list.size());i++){
   auto&m=list[i];Input x(m);Extra s(m);auto old=baseline(m.id,x.n);auto nodes=node5::readnode(node5::nnfile(m.id));
   ostringstream w;w<<setprecision(12);
   int h=0;
   for(auto&cfg:specs){
    Read11 p;p.init(off,cfg);size_t z=0;double sum=0,part[3]{};uint64_t digest=0;
    for(size_t j=0;j<x.n;j++){
     auto e=x[j];auto&b=s[j];int truth=e.y;e.y^=1;
     if(b.flag&32){p.reset();p.u.reset();}
     if(z<nodes.size()&&nodes[z].at==j)p.begin(nodes[z++]);
     int out=p.event(e,b,truth);double val=price[old[j].row][truth]-price[out][truth];
     sum+=val;if(!p.word.pass())part[p.word.kind]+=val;
     digest=digest*11400714819323198485ULL+out;
    }
    assert(z==nodes.size()&&!p.hist.ongoing);w<<m.id<<','<<h++<<','<<off<<','<<cfg.idx<<','<<cfg.power<<','<<cfg.span<<','<<cfg.route<<','<<cfg.correct<<','<<digest;
    for(double a:part)w<<','<<a*100/m.bits;w<<','<<sum*100/m.bits<<'\n';
   }
   texts[i]=w.str();if(i%4==0)cerr<<off<<' '<<i<<' '<<omp_get_wtime()<<endl;
  }
  string txt="i,z,off,idx,power,span,route,correct,hash,regular,level,ep,total\n";for(auto&u:texts)txt+=u;
  p5::save5("path11/tables/joint"+to_string(off)+".csv",txt.data(),txt.size());
 }
}
