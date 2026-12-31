#include "facts24.hpp"
#include "post24.hpp"
using namespace facts24;
struct Network:post24::Engine<16,1,true,true>{
 const int16_t*second=nullptr;
 size_t idx=0;
 int query(const Event&e,const Side&s){
  secondary=second[idx++];
  return post24::Engine<16,1,true,true>::query(e,s);
 }
};
struct Choice{int f,rule,w,r,form;int idx=-1,off=0;};
int main(int argc,char**argv){
 setup();
 assert(argc==2);string part=argv[1];
 vector<Choice>tasks;
 vector<int16_t>W(24*48*48);
 ifstream in("path24/work/flat.int",ios::binary);in.read((char*)W.data(),2*W.size());assert(in&&in.peek()==EOF);
 tasks.push_back({-1,8,0,0,0});
 assert(part=="post");
 for(int m:{-1,2,7,10,14,18}){
  int rule=m<0?8:1;int f=m<0?0:1;
  if(m>=0)tasks.push_back({m,rule,0,f,0});
  for(int idx=0;idx<4;idx++)tasks.push_back({m,rule,0,f,0,idx,0});
  if(m==18||m<0)for(int off:{1,2})tasks.push_back({m,rule,0,f,0,0,off});
 }
 carry24::Program data[4];
 ifstream w0("path24/work/carrier.i16",ios::binary);w0.read((char*)data,sizeof data);assert(w0&&w0.peek()==EOF);
 auto meta=files("select");vector<string>result(meta.size());double st=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<int(meta.size());j++){
  auto&m=meta[j];Source d(m,"select");ostringstream r;r<<setprecision(17);int gid=0;
  for(auto z:tasks){
   Network p;p.load18("path23/work/core42P.bin",".");p.second=d.signedSum.data();p.f=z.f;p.fit=z.f==-1?nullptr:W.data()+z.f*48*48;
   p.method=z.rule;p.writepick=z.w;p.filterpick=z.r;p.form=z.form;
   if(z.idx>=0){
    p.path.code=data+z.idx;p.path.width=z.idx<2?8:16;p.path.shift=4+(z.idx&1);p.path.ablate=z.off;
   }
   Measure w;int fr=0;double coeff=0,opening=0;long long head=0;
   auto digest=d.visit(p,[&](auto&x,const Event&e,const Side&s,int f,int q,int y){
    if(fr!=f){if(fr)w.flush();if(f==3)head=w.total;fr=f;}
    w.post(q,y,f==1,e.role==37);
    if(which(e)>=0){coeff+=price[q][y];if(e.role==31)opening+=price[q][y];}
   });w.flush();assert(w.digest==digest);
   r<<m.id<<','<<gid++<<','<<z.f<<','<<z.rule<<','<<z.w<<','<<z.r<<','<<z.idx<<','<<z.off<<','<<digest<<','<<w.cost<<','<<w.total<<','<<head<<','<<w.first<<','<<coeff<<','<<opening<<'\n';
  }
  result[j]=r.str();cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 string text="i,id,f,rule,w,r,idx,off,digest,cost,payload,head,first,coeff,opening\n";for(auto&w:result)text+=w;
 p5::save5("path24/tables/"+part+".csv",text.data(),text.size());
}
