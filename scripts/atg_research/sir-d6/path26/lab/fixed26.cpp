#include "round26.hpp"
#include "low26.hpp"
namespace span26{
using namespace span25;
struct Test:low26::Engine<18>{
 size_t j=0;const int16_t*ptr;
 int query(const Event&e,const Side&s){
  secondary=ptr[j++];return low26::Engine<18>::query(e,s);
 }
};
void run(){
 uint8_t weights[3][8][16];ifstream f("path26/work/scales.u8",ios::binary);
 f.read((char*)weights,sizeof weights);assert(f&&f.peek()==EOF);
 auto all=files("select");vector<string>output(all.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<all.size();i++){
  const auto&m=all[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(int k:{0,4,5,6,7,8,9,10,11}){
   vector<int>styles=k==0?vector<int>{0}:vector<int>{1,2,4,6,7};
   for(int st:styles){
    Test v;v.load18("path24/work/Joint24.bin",".");v.ptr=d.signedSum.data();v.mode=st;
    if(k){v.ph.train(weights[0][k-4],k);v.px.train(weights[1][k-4],k);v.pd.train(weights[2][k-4],k);}
    int f=0;Measure w;double parts[7]{};
    auto h=d.visit(v,[&](Test&u,const Event&e,const Side&s,int t,int q,int y){
     if(f!=t){if(f)w.flush();f=t;}
     w.post(q,y,f==1,e.role==37);
     parts[coarse(u.t)]+=price[q][y];
    });
    w.flush();assert(h==w.digest&&v.j==d.x.n);
    text<<m.id<<','<<k<<','<<st<<','<<w.total<<','<<w.cost<<','<<w.first;
    for(double a:parts)text<<','<<a;
    text<<','<<h<<'\n';
   }
  }
  output[i]=text.str();cerr<<i<<" "<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 string out="i,bits,mode,payload,cost,first,g0,g1,g2,g3,g4,g5,g6,digest\n";
 for(auto&v:output)out+=v;
 p5::save5("path26/tables/fixed.csv",out.data(),out.size());
}
}
int main(){setup();span26::run();}
