#include "observer20.hpp"
using namespace probe20;
struct Block{
 int16_t d[32]{};
};
int main(int argc,char**argv){
 assert(argc==2);setup();auto list=files("select");
 string name=argv[1];ifstream f("path20/work/"+name+".bin",ios::binary|ios::ate);
 size_t n=f.tellg();assert(n%(354*64)==0);int m=n/(354*64);assert(m>0&&m<=32);
 vector<int8_t>read(n);f.seekg(0);f.read((char*)read.data(),n);assert(f);
 vector<Block>w(354*64);
 for(int j=0;j<m;j++)for(size_t k=0;k<w.size();k++)w[k].d[j]=read[j*w.size()+k];
 vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int l=0;l<int(list.size());l++){
  auto&item=list[l];Study d(item,"select");ostringstream z;z<<setprecision(17);
  vector<int16_t>base=d.score;
  vector<vector<int16_t>>tmp(m);
  for(auto&v:tmp)v.reserve(item.n);
  {
   run16::Tape tx;tx.load(".",item,d.x,"path16/work/keys/"+pad(item.id));
   for(size_t i=0;i<d.x.n;i++){
    auto&e=d.x[i];if(e.role==37)continue;
    int g=st2::family[e.c],s=prior16::task(g,e.role);
    auto *p=(prior16::obtain[g]?tx.data->extra:tx.data->kept).v.data()+tx.offset[i];
    int sum[32]{},bias=0;
    for(int j=0;j<prior16::width[g];j++){
     if(p[j]==255)continue;
     int k=tx.t.start[g]+j;auto&b=tx.t.rows[k];bias+=b.bias;
     auto&a=w[k*64+p[j]].d;
     #pragma omp simd
     for(int t=0;t<32;t++)sum[t]+=b.m[s]*a[t];
    }
    for(int t=0;t<m;t++)tmp[t].push_back(clamp(bias+sum[t],-192,192));
   }
  }
  for(int k=-1;k<m;k++){
   direct18::Wave p;p.prepare(".");size_t selected=0,changed=0,at=0;
   if(k>=0){
    for(size_t i=0;i<d.x.n;i++){
     auto&e=d.x[i];if(e.role==37)continue;
     int s=tmp[k][at++];selected+=s!=base[i];changed+=prior16::predict(e.u,s)!=prior16::predict(e.u,base[i]);d.score[i]=s;
    }
    assert(at==item.n);
   }
   Measure w;int frame=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int fr,int q,int y){
    if(fr!=frame){if(frame)w.flush();frame=fr;}
    w.post(q,y,fr==1,e.role==37);
   });
   w.flush();assert(h==w.digest);
   z<<item.id<<','<<k<<','<<h<<','<<w.cost<<','<<w.total<<','<<w.ep<<','<<w.first<<','<<selected<<','<<changed<<'\n';
  }
  lines[l]=z.str();cerr<<item.id<<endl;
 }
 string out="i,id,digest,cost,payload,ep,first,amount,row\n";for(auto&z:lines)out+=z;
 keep(name+"_raw",out);
}
