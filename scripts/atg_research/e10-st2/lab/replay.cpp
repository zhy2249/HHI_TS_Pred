#include "data.h"
struct Raw{unsigned v,lps;};
#include "writer.inc"
inline void verify(bool ok,const char *s){if(!ok)throw runtime_error(s);}
#include "read.inc"
struct Event{
 uint16_t row[16]{};
 unsigned y=0;
 int g=0,n=0;
};
struct Cost{
 int regular=0,eligible=0,applied=0,changed=0,activeRow=0,peak=0;
 long long checks=0;
 double price=0;
};
static Cost metrics[16][20]{};
static Bank models[16][20];
static int width(unsigned v,unsigned q,unsigned y){
 unsigned p=1+(v*min(q,511-q))/512;
 return (q>>8)==y?v-p:p;
}
static void write4(ofstream&out,unsigned n){out.write((char*)&n,4);}
int main(int argc,char **argv){
 ensure(argc==6,"trace models output csv dev/test");
 bool full=string(argv[5])=="test";
 for(int m=1;m<=15;m++)for(int g=0;g<20;g++)models[m][g].load(string(argv[2])+"/"+to_string(m)+"_"+to_string(g)+".txt");
 ofstream file(argv[3],ios::binary);ofstream costs(argv[4]);
 costs<<"mask,family,regular,eligible,applied,row_changes,nonzero_tick,tests,max_used,local_bits\n"<<setprecision(15);
 vector<Event> list0;int frames=0;Out base;
 auto write_frame=[&](int m,int scope){
  Out s;
  for(const auto&e:list0){
   if(e.g==64) {for(int i=e.n-1;i>=0;i--)s.bypass((e.y>>i)&1);}
   else s.regular(e.y,e.row[(scope<0||scope==e.g)?m:0],nullptr);
  }
  s.finish();
  if(!m)ensure(s.buf==base.buf,"baseline divergent");
  pricecheck::Read read(s.buf);
  for(const auto&e:list0){
   if(e.g==64){if(read.fixed(e.n)!=e.y)throw runtime_error("bypass");}
   else if(read.regular(e.row[(scope<0||scope==e.g)?m:0])!=e.y)throw runtime_error("regular");
  }
  read.end();write4(file,m*32+scope+1);write4(file,s.buf.size());
  file.write((char*)s.buf.data(),s.buf.size());
 };
 parse(argv[1],[&](const Ev&a){
  if(a.kind==2){list0.clear();base=Out{};return;}
  if(a.kind==3){
   base.finish();write_frame(0,-1);
   for(int m=1;m<=15;m++)for(int g=-1;g<(full?20:0);g++)write_frame(m,g);
   frames++;return;
  }
  list0.emplace_back();auto &e=list0.back();e.y=a.y;
  if(a.kind==1){
   e.g=64;e.n=a.n;
   for(int i=e.n-1;i>=0;i--)base.bypass((e.y>>i)&1);
   return;
  }
  e.g=a.g;e.row[0]=a.r;unsigned v=base.v;
  int w0=width(v,a.r,a.y);base.regular(a.y,a.r,nullptr);
  for(int m=1;m<=15;m++){
   auto &s=metrics[m][a.g];auto&t=models[m][e.g];s.regular++;e.row[m]=a.r;
   if(!(a.active&m))continue;
   s.eligible++;if(!t.trees)continue;
   s.applied++;
   unsigned k=0;
   int d=score<true>(t.nodes.data(),t.trees,a.x,k);s.checks+=k;s.peak=max(s.peak,int(k));
   e.row[m]=project(a.r,d);
   s.changed+=e.row[m]!=a.r;s.activeRow+=clamp(d+194,0,384)/4!=48;
   int w1=width(v,e.row[m],a.y);
   if(w1!=w0)s.price+=log2(double(w1)/w0);
  }
 });
 for(int m=1;m<=15;m++)for(int g=0;g<20;g++){
  auto&s=metrics[m][g];
  costs<<m<<','<<g<<','<<s.regular<<','<<s.eligible<<','<<s.applied<<','<<s.changed<<','<<s.activeRow<<','<<s.checks<<','<<s.peak<<','<<s.price<<'\n';
 }
 ensure(file&&costs,"file error");cout<<"verified "<<frames<<" frames "<<(full?316:16)<<" profiles\n";
}
