#include "shape6.hpp"
using namespace d6;
constexpr int N=14;
const char*names[N]={"primary","pair","aligned","node","neighbours","left","spatial","age","distance","qgap","first","other","both","conf"};
struct Stat{int n=0;double g=0,h=0;int v=0;};
using Channel=array<array<array<Stat,96>,38>,N>;
struct Cost{double b=0;int n=0,use=0;};
void task(const Meta&m,vector<Index>&frames,Channel&fit,bool train,string&ans){
 auto a=stream(m);auto blocks=node5::readnode(node5::nnfile(m.id));assert(int(frames.size())==m.frames);
 vector<Book>map0(m.frames);
 Cost pts[N][38]{};int reps=0,sp=0,match=0,field=0,active=0;
 for(size_t i=0;i<blocks.size();i++){
  auto&p=blocks[i];if(!p.w)continue;
  int stop=i+1<blocks.size()?blocks[i+1].at:a.size(),k=0;
  // The substream index is known before decoding the node.
  while(sp<=int(p.at)){if(a[sp].flags&32)field++;sp++;}
  k=field-1;assert(k>=0&&k<m.frames);
  Ref6 r;r.get(map0,frames,k,p);Stamp now;
  for(int j=p.at;j<stop;j++){
   const auto&e=a[j];int t=e.task;
   if(e.kind==3||now.n[t]==8)continue;
   int l=now.n[t],x=key(*r.sa,t,l),y=key(*r.sb,t,l),h=key(*r.sc,t,l),v=key(*r.sd,t,l),z=aligned(*r.sa,now,t,l);
   int keys[N]={x,x?x*3+y:y?y:0,z,x?x+2*(l>0):0,h||v?h*3+v:0,h, x*9+h*3+v,x?x+2*min(3,l):0,x?x+2*r.dist:0,x?x+2*r.ratio:0,l==0?x:0,key(*r.se,t,l),z||y?z*3+aligned(*r.sb,now,t,l):0,x?x+2*(scale64(e.q)/64):0};
   double q=prob4(e.q);
   for(int f=0;f<N;f++){
    int ix=keys[f];if(!ix)continue;
    assert(ix>0&&ix<96);
    auto&u=fit[f][t][ix];
    if(train){u.g+=e.y-q;u.h+=q*(1-q);u.n++;}
    else{
     auto&g=pts[f][t];g.b+=price[e.q][e.y]-price[table0[e.q][48+u.v]][e.y];
     g.n++;g.use+=u.v!=0;
    }
   }
   active++;match+=x!=0;now.update(e);
  }
  auto id=point(p.x,p.y,p.w,p.h,p.channel);
  auto&b=map0[k];reps+=b.count(id);b[id]=now;
 }
 if(!train){
  ostringstream s;s<<setprecision(14);
  for(int l=0;l<N;l++)for(int t=0;t<38;t++){
   auto&g=pts[l][t];s<<m.id<<','<<names[l]<<','<<t<<','<<g.n<<','<<g.use<<','<<g.b<<','<<reps<<','<<match<<','<<active<<'\n';
  }
  ans=s.str();
 }
}
int main(){
 setup();Channel main0{};
 for(string key0:{"train","select"}){
  auto rec=files(key0);auto meta=frames(key0);vector<string>res(rec.size());vector<Channel>fit(rec.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(size_t i=0;i<rec.size();i++)task(rec[i],meta.at(rec[i].id),key0=="train"?fit[i]:main0,key0=="train",res[i]);
  if(key0=="train"){
   ofstream f("path6/tables/copy_fit.csv");f<<"source,task,slot,n,g,h,tick\n";
   for(int k=0;k<N;k++)for(int t=0;t<38;t++)for(int b=1;b<96;b++){
    auto&z=main0[k][t][b];for(auto&g:fit){auto&u=g[k][t][b];z.g+=u.g;z.h+=u.h;z.n+=u.n;}
    z.v=clamp(int(round(z.g*16./log(2.)/(z.h+24))),-48,48);
    if(z.n)f<<names[k]<<','<<t<<','<<b<<','<<z.n<<','<<z.g<<','<<z.h<<','<<z.v<<'\n';
   }
  }else report6("copy","i,source,role,n,used,bits,duplicates,matched,observed",res);
 }
}
