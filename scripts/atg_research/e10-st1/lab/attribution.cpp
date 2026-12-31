#include "sim.h"
struct Stats {
 long long n=0,a=0,q=0,d=0,nt=0,test=0;
 double local=0,actual=0;
};
static inline int width(unsigned range,unsigned q,unsigned y){
 int l=1+((range*min(q,511-q))>>9);
 return (q>>8)==y ? int(range)-l:l;
}
int main(int argc,char**argv){
 ensure(argc==6,"data dir models list csv");
 struct Arm {int h,g;Out c;Predictor s;Stats v[20]{};};
 Learn models[13];for(int i=1;i<=12;i++)models[i].read(i,argv[3]);
 vector<Arm> a;ifstream f(argv[4]);int id,target;
 while(f>>id>>target)a.push_back({id,target,{},{},{}});
 ensure(a.size()==19,"profile count");
 ofstream out(argv[5]);out<<"frame,module,scope,family,regular,applied,row_changes,act_changes,reads,tests,price_bits,local_bits\n"<<setprecision(15);
 int frame=0;
 parse(argv[1],[&](const Ev&e){
   if(e.g==255){for(auto &x:a){x.c=Out{};x.s=Predictor{};for(auto&v:x.v)v=Stats{};}return;}
   if(e.g==254){
    for(auto&x:a){
     x.c.finish();
     ifstream q(string(argv[2])+"/"+to_string(x.h)+"_"+to_string(x.g)+"/"+to_string(frame)+".rbsp",ios::binary);
     if(q){vector<unsigned char>buf((istreambuf_iterator<char>(q)),{});ensure(buf==x.c.buf,"replay");}
     if(!x.h)continue;
     for(int g=0;g<20;g++){
      const Stats&t=x.v[g];out<<frame<<','<<x.h<<','<<x.g<<','<<g<<','<<t.n<<','<<t.a<<','<<t.q<<','<<t.d<<','<<t.nt<<','<<t.test<<','<<t.actual<<','<<t.local<<"\n";
     }
     store(string(argv[2])+"/"+to_string(x.h)+"_"+to_string(x.g)+"/"+to_string(frame)+".rbsp",x.c.buf);
    }
    store(string(argv[2])+"/0_-1/"+to_string(frame)+".rbsp",a[0].c.buf);
    ++frame;return;
   }
   if(e.g>=64){for(int i=e.g-65;i>=0;i--)for(auto&x:a)x.c.bypass((unsigned(e.r)>>i)&1);return;}
   const unsigned range=a[0].c.v;
   double orig=a[0].c.regular(e.y,e.r,nullptr);
   for(auto&x:a){
    if(!x.h)continue;
    auto&t=x.v[e.g]; t.n++;int use=0;
    bool en=x.g<0||e.g==x.g||(x.g==20&&e.g<2);
    int v=en ? x.s.get(e,models[x.h],12,use):e.r;
    if(use || (en&&x.h==12&&slots[e.g][1-(e.m&1)]>=0))t.a++;
    if(v!=e.r)t.q++;
    t.nt+=use;
    for(int j=0;j<use;j++)t.test+=models[x.h].trees[e.g][j].sz;
    auto left=width(range,e.r,0),newleft=width(range,v,0);
    t.d+=left!=newleft || ((e.r^v)&256)!=0;
    if(left!=newleft)t.local+=log2(double(width(range,v,e.y))/width(range,e.r,e.y));
    t.actual+=orig-x.c.regular(e.y,v,nullptr);
   }
 });
}
