#define NOEXTRACT
#include "extract.cpp"
#include "compact.h"
#include <numeric>
#include <sstream>
#include <iomanip>
struct Raw{unsigned v,lps;};
#include "writer.inc"
int main(int argc,char**argv){
  if(argc!=3)return 2;
  Compact<8> book;book.load("headgrid4.bin");Out code,ref;
  bool seen=false;int event=0;
  const string k="lowdelay_RaceHorsesC_s160_f3_q27";
  frame(string(argv[1])+"/"+k,string(argv[2])+"/spectrum/trace/"+k,0,
    [&](const Point&a,const Region&b,const Shelf&sp,const Past&p,int g){
       ++event;
       if(a.c==65534){
          uint32_t v=(unsigned(a.fast)<<16)|a.r;
          for(int i=int(a.step)-1;i>=0;i--){ref.bypass((v>>i)&1);code.bypass((v>>i)&1);}
          return;
       }
       int t=a.r;
       if(g>=0&&g<4){
          auto x=describe(a,b,sp,p,g);x[86]=g;if(g==1)x[1]=511-t;
          book.fresh();int d=book.score(x,g);if(g==1)d=-d;
          t=Book::row(a.r,d);
          if(g==3&&abs(d)>=8&&!seen){
             seen=true;int s=0;
             auto y=book.base;book.accumulate(y,1,x);book.accumulate(y,2,x);
             vector<int> z,h;
             for(int j=0;j<8;j++){
                int v=y[j]*4+book.bias[j];z.push_back(v);
                int hh=(v<0?-1:1)*int(H[min(512,(abs(v)+2)/4)]);h.push_back(hh);s+=hh;
             }
             auto print=[](string key,auto a){cout<<"\""<<key<<"\":[";
                 bool first=true;for(auto e:a){if(!first)cout<<",";cout<<int(e);first=false;}cout<<"],\n";};
             cout<<"{\"case\":\""<<k<<"\",\"frame\":0,\"ordinal_one_based\":"<<event<<",\"ctx\":"<<a.c<<",\"r\":"<<a.r<<",\"axis\":"<<int(a.axis)<<",\"prefixX\":"<<int(a.hx)<<",\"prefixY\":"<<int(a.hy)<<",\n";
             print("x",x);print("z",z);print("h",h);
             cout<<"\"sum\":"<<s<<",\"delta\":"<<d<<",\"row\":"<<t<<",\"range\":"<<code.v<<",\"lp\":"<<1+code.v*min(t,511-t)/512<<",\"truth\":"<<int(a.truth)<<"}\n";
          }
       }
       ref.regular(a.truth,a.r,nullptr);code.regular(a.truth,t,nullptr);
    });
  code.finish();
  check(code.buf==load<uint8_t>("h8/"+k+"/15/0.rbsp"));
}
