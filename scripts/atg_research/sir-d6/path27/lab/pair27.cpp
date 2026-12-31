#include "schedule25.hpp"
#include "pair27.hpp"
namespace dwell27{
using namespace span25;
struct Bank{
 int16_t x[384][16][5];
};
struct Test:test27::Engine<18>{
 int j=0;const int16_t*ptr;dense27::All param;
 void init(const Source&d,const Bank&v){
  load18("path24/work/Joint24.bin",".");ptr=d.signedSum.data();
  for(int i=0;i<384;i++)for(int k=0;k<16;k++){
   int n=v.x[i][k][0]+7;
   if(k%2==0)net.records[i].read[k/2]=n;
   else net.records[i].read[k/2]|=n<<4;
   for(int y=0;y<2;y++){
    param.r[i].a[y][k]=v.x[i][k][2+2*y];
    param.r[i].b[y][k]=v.x[i][k][1+2*y];
   }
  }
  dense27::current=&param;
 }
 int query(const Event&e,const Side&s){
  secondary=ptr[j++];return test27::Engine<18>::query(e,s);
 }
};
void run(string tag){
 ifstream b("path27/work/"+tag+".i16",ios::binary|ios::ate);
 size_t bytes=b.tellg();assert(bytes>0&&bytes%sizeof(Bank)==0);
 vector<Bank> ls(bytes/sizeof(Bank));b.seekg(0);b.read((char*)ls.data(),bytes);assert(b);
 struct Input27{int16_t unit,idx[1536],rows[1536][16];};
 vector<Input27>book(25);
 ifstream in("path26/work/palette.i16",ios::binary);
 in.read((char*)book.data(),book.size()*sizeof(Input27));assert(in&&in.peek()==EOF);
 auto list=files("select");vector<string>out(list.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(int k=0;k<ls.size();k++){
   Test z;z.init(d,ls[k]);
   if(k)z.external=book[1+5*((k-1)/6)].rows;
   int f=0;Measure w;double parts[7]{};
   auto sig=d.visit(z,[&](Test&q,const Event&e,const Side&s,int frame,int r,int y){
    if(f!=frame){if(f)w.flush();f=frame;}
    w.post(r,y,f==1,e.role==37);parts[coarse(q.t)]+=price[r][y];
   });
   w.flush();assert(w.digest==sig&&z.j==d.x.n);
   text<<m.id<<','<<k<<','<<sig<<','<<w.total<<','<<w.cost<<','<<w.first;
   for(auto u:parts)text<<','<<u;
   text<<'\n';
  }
  out[i]=text.str();if(i%4==0)cerr<<m.id<<" "<<omp_get_wtime()-t0<<endl;
 }
 string s="i,model,digest,payload,cost,first,g0,g1,g2,g3,g4,g5,g6\n";
 for(auto&v:out)s+=v;
 p5::save5("path27/tables/"+tag+".csv",s.data(),s.size());
}
}
int main(int argc,char**argv){assert(argc==2);setup();dwell27::run(argv[1]);}
