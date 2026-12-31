#include "single31.hpp"
#include "measure18.hpp"
using namespace single31;
struct Stream31 {
 single31::Spec opt;vector<int16_t> d;Measure w;
 int64_t clips=0,move=0,first=0,updates=0,seen=0;int high=0;
 void init(single31::Spec x){opt=x;d.resize(x.size());}
 void reset(bool firstFrame){
  if(!firstFrame){w.flush();if(seen==1)first=w.total;}
  seen++;fill(d.begin(),d.end(),0);
 }
 inline void post(int c,int u,int family,const single31::Prior&r,int y){
  int j=opt.at(c,u,family,r);int v=d[j];
  int z=adjust(u,v,opt.form);assert(z>=0&&z<=511);
  w.post(z,y,seen==1,false);
  int next=correct(v,z,y,opt.speed,opt.decay);
  clips+=next>=32767||next<=-32768;move+=z!=u;updates+=next!=v;high=max(high,abs(next));d[j]=next;
 }
};
void run(const string&set,const string&plan){
 assert(set=="check"&&plan=="small");
 auto ls=files(set);vector<single31::Spec> specs;ifstream input("path31/work/"+plan+".txt");int j;single31::Spec s;
 while(input>>j>>s.level>>s.width>>s.source>>s.speed>>s.decay>>s.form){assert(specs.size()==j);specs.push_back(s);}assert(!specs.empty());
 vector<string>out(ls.size());double tm=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];::Input x(m);vector<Stream31> banks(specs.size());
  for(int k=0;k<specs.size();k++)banks[k].init(specs[k]);
  single31::Prior hist;int last=-1;Measure original;int64_t base1=0;
  for(int r=0;r<x.n;r++){
   auto&e=x[r];if(e.seq!=last){
    if(last>=0){
     original.flush();
     if(last==0)base1=original.total;
    }
    last=e.seq;hist.reset();for(auto&b:banks)b.reset(last==0);
   }
   if(e.role==37){
    original.post(512,e.y,!last,true);for(auto&b:banks)b.w.post(512,e.y,!last,true);continue;
   }
   original.post(e.u,e.y,!last,false);
   for(auto&b:banks)b.post(e.c,e.u,st2::family[e.c],hist,e.y);
   hist.append(e.c,e.u,e.y);
  }
  original.flush();if(last==0)base1=original.total;
  ostringstream q;q<<setprecision(15);
  for(int k=0;k<specs.size();k++){
   auto&b=banks[k];b.reset(false);
   q<<m.id<<','<<k<<','<<original.digest<<','<<original.total<<','<<original.cost<<','<<base1<<','<<b.w.digest<<','<<b.w.total<<','<<b.w.cost<<','<<b.first<<','<<b.move<<','<<b.clips<<','<<b.updates<<','<<b.high<<'\n';
  }
  out[i]=q.str();if(i%10==0)cerr<<set<<' '<<m.id<<' '<<omp_get_wtime()-tm<<endl;
 }
 string report="i,id,base_digest,base,nominal_ref,first_ref,digest,total,nominal,first,changed,clips,updates,high\n";for(auto&x:out)report+=x;
 p5::save5("path31/tables/"+plan+"_"+set+".csv",report.data(),report.size());
}
int main(int argc,char**argv){
 setup();
 for(int u=0;u<512;u++)for(int d=-32768;d<=32767;d++)for(int f=0;f<3;f++){
  int p=adjust(u,d,f);assert(p>=0&&p<=511);if(!d)assert(p==u);
 }
 assert(argc>2);for(int k=2;k<argc;k++)run(argv[k],argv[1]);
}
