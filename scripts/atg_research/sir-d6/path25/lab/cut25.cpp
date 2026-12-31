#include "schedule25.hpp"
#include "cut25.hpp"
using namespace span25;
struct M:cut25::Engine<18>{
 const int16_t*ptr=nullptr;int j=0;
 int query(const Event&e,const Side&s){secondary=ptr[j++];return cut25::Engine<18>::query(e,s);}
};
int main(){
 setup();auto list=files("select");vector<string>arr(list.size());double st=omp_get_wtime();
 vector<unsigned>keys{0};
 for(int i=0;i<16;i++)keys.push_back(1u<<i);
 for(unsigned t:{3,12,15,4100,16387,17408,24576,25088,32+64+128,1+2+32+64+128,1+2+4+8+32+64+128+256,1+2+32+64+128+16384,1+2+32+64+128+16384+512+8192,1+2+4+8+32+64+128+256+16384+512+1024+8192})keys.push_back(t);
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Source d(m,"select");
  ostringstream o;o<<setprecision(17);
  for(unsigned t:keys){
   M v;v.load18("path24/work/Joint24.bin",".");v.disable=t;v.ptr=d.signedSum.data();int f=0;
   Measure w;double fees[8]{};
   uint64_t h=d.visit(v,[&](auto&b,const Event&e,const Side&s,int frame,int q,int y){
    if(f!=frame){if(f)w.flush();f=frame;}
    w.post(q,y,f==1,e.role==37);if(which(e)>=0)fees[s.val[12]]+=price[q][y];
   });w.flush();assert(h==w.digest&&v.j==d.x.n);
   o<<m.id<<','<<t<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<h;
   for(double x:fees)o<<','<<x;
   o<<'\n';
  }
  arr[i]=o.str();cerr<<m.id<<' '<<omp_get_wtime()-st<<endl;
 }
 string txt="i,disable,cost,payload,first,digest,s0,s1,s2,s3,s4,s5,s6,s7\n";for(auto&w:arr)txt+=w;
 store25("cut",txt);
}
