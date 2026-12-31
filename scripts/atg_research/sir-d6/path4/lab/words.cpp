#include "escape.hpp"
using rz::Input4;
constexpr int Pn=16;
const char*items[Pn]={"slot","parity","state","pivot","height","prefix","previous","count","past2","phase","primed","prior","diff","fill","line","grid"};
inline void keys(const Input4&x,int*p){
 int k=min(4,int(x.k)),h=min(int(x.code),4),g=x.group;
 int o=k*12+g,di=1+(x.st&1),r=(x.part==1?0:(1+min(2,int(x.pos))));
 int key=k*20+4*h+r;
 p[0]=o;p[1]=2*o+(x.st&1);p[2]=4*o+x.st;
 p[3]=o*4+x.history;
 p[4]=2*key+(x.st&1);
 p[5]=key*4+x.history;
 p[6]=p[4]*6+min(5,logbin(x.recent));p[7]=p[4]*8+logbin(x.fill);
 p[8]=p[4]*16+4*min(3,int(x.recent))+min(3,int(x.earlier));
 p[9]=p[4]*4+x.plane;
 p[10]=key*4+int(x.code==di)+2*(x.run==0);
 p[11]=p[4]*8+(x.row==512?4:x.row/64);
 p[12]=p[4]*4+min(3,logbin(x.recent+x.earlier));
 p[13]=p[4]*8+quant(x.nz,x.depth);
 p[14]=p[4]*8+quant(x.fill,x.depth);
 p[15]=p[4]*16+4*min(3,logbin(x.depth))+min(3,logbin(x.fill));
 for(int i=0;i<Pn;i++)assert(p[i]<4096);
}
struct B{double g=0,h=0;int sum=0,n=0,delta=0,row=0;};
static B bins[Pn][4096];
int main(){
 setup();for(string part:{"train","select"}){
  auto v=files(part);vector<string>out;
  for(auto&m:v){
   struct Count{double s=0,b=0,raw=0;int n=0;}stats[Pn][2]{};
   ifstream f(rz::file(m),ios::binary);assert(f);Input4 x;
   while(f.read((char*)&x,sizeof x)){
    double p=prob4(x.row);int pref=x.part==1;
    int slots[Pn];keys(x,slots);
    for(int j=0;j<Pn;j++){
     auto&u=bins[j][slots[j]];
     if(part[0]=='t'){u.g+=x.bin-p;u.h+=p*(1-p);u.sum+=x.bin;u.n++;}
     else{
      auto&b=stats[j][pref];
      b.b+=price[x.row][x.bin];
      b.s+=price[table0[x.row][48+u.delta]][x.bin];
      b.raw+=price[u.row][x.bin];b.n++;
     }
    }
   }
   if(part[0]!='t'){
    ostringstream w;w<<setprecision(13);
    for(int j=0;j<Pn;j++)for(int t=0;t<2;t++){auto&b=stats[j][t];w<<m.id<<','<<items[j]<<','<<t<<','<<b.n<<','<<b.b<<','<<b.s<<','<<b.raw<<'\n';}
    out.push_back(w.str());
   }
  }
  if(part[0]=='t'){
   ofstream record("path4/tables/rice_keys.csv");record<<"key,slot,n,ones,g,h,delta,row\n";
   for(int j=0;j<Pn;j++)for(int a=0;a<4096;a++){
    auto&u=bins[j][a];u.row=clamp(int(512*(u.sum+.5)/(u.n+1)),0,511);
    u.delta=clamp(int(round(16./log(2.)*u.g/(u.h+10))),-36,36);
    if(u.n)record<<items[j]<<','<<a<<','<<u.n<<','<<u.sum<<','<<u.g<<','<<u.h<<','<<u.delta<<','<<u.row<<'\n';
   }
  }
  else writeLines("rice_gain","i,key,prefix,n,prior,price,direct",out);
 }
}
