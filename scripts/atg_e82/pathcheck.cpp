// Offline check against the frozen model on independent causal views.
#include "Atg82.h"
#include <string>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <algorithm>
#include <cstdint>
struct Event { uint16_t ctx, st, width; uint8_t lps, y; };
static_assert(sizeof(Event)==8 && sizeof(AtgPath::View)==88);
int main(int argc,char **argv)
{
  if(argc<3)return 1;
  std::cout<<"set,case,frames,regular,bypass,terminations,signature\n";
  for(int arg=2;arg<argc;++arg)
  {
    std::string root=argv[1],list=argv[arg],role,name;
    std::ifstream f(root+"/"+list+".txt");
    if(!f)throw std::runtime_error("manifest missing");
    int n;
    while(f>>role>>name>>n)
    {
      long long reg=0,bypass=0,trm=0;
      uint64_t sig=0;
      for(int i=0;i<n;i++)
      {
        std::string p=root+"/data/"+name+"/"+std::to_string(i);
        std::ifstream raw(p+".ev",std::ios::binary),view(p+".view",std::ios::binary);
        AtgPath::State x{},z{};
        x.mode=z.mode=3;
        Event e{};
        while(raw.read((char*)&e,sizeof(e)))
        {
          if(e.ctx==65534){x.ep(e.y,1);z.ep(e.y,1);++bypass;continue;}
          if(e.ctx==65535){++trm;continue;}
          if(!view.read((char*)&x.a,sizeof(x.a)))throw std::runtime_error("short view file");
          z.a=x.a;
          const unsigned c=e.ctx,q=e.st>>6,g=Atg82::families[c];
          unsigned r=x.row(c,q,e.width);
          unsigned b=Atg82::row(z,c,q,g);
          if(r!=b)
          {
            std::cerr<<name<<" picture "<<i<<" bin "<<reg<<" c="<<c<<" q="<<q<<" baseline="<<r<<" actual="<<b<<"\n";
            return 3;
          }
          sig=sig*UINT64_C(1099511628211)+r+1024*c+e.y;
          x.push(c,q,e.y);
          Atg82::push(z,c,q,e.y,g);
          if(x.history!=z.history||x.tick!=z.tick||x.lastRow!=z.lastRow||x.ordinal!=unsigned(z.tick-z.ordinal)||
             x.sinceGroup!=unsigned(z.tick-z.sinceGroup)||x.prevNode!=z.prevNode||x.prevTU!=z.prevTU||
             x.occupied!=z.occupied||x.excess!=z.excess||x.visited!=z.visited||x.miss!=z.miss||
             x.previous!=z.previous||x.activity!=z.activity||x.preceding!=z.preceding||x.run!=z.run||
             x.last[c]!=z.last[c]||x.last0[g]!=z.last0[g]||x.last1[g]!=z.last1[g]||
             x.sinceSig!=z.last0[12]||x.sinceGt!=z.last1[13])
             throw std::runtime_error("successor mismatch "+name);
          ++reg;
        }
        if(!raw.eof()||view.peek()!=EOF||e.ctx!=65535||!e.y)throw std::runtime_error("bad termination");
      }
      std::cout<<list<<","<<name<<","<<n<<","<<reg<<","<<bypass<<","<<trm<<","<<sig<<"\n";
    }
  }
}
