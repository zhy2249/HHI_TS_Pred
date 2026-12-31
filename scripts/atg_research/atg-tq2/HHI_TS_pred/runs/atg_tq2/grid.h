#pragma once
#include "engine.h"
namespace tq2 {
struct Tile{
   unsigned field;
   vector<int16_t> cuts;
   unsigned base;
};
struct Grid {
   int step=0;
   vector<Tile> tiles;
   vector<array<int8_t,32>> weight;
   array<int16_t,32> bias{};
   void loadfile(const string& path){
     ifstream f(path,ios::binary);
     auto byte=[&](){int v=f.get();if(v<0)throw runtime_error("short model");return v;};
     auto word=[&](){int v=byte();int raw=v+256*byte();return raw>32767?raw-65536:raw;};
     if(byte()!='T'||byte()!='Q'||byte()!=2)throw runtime_error("model identity");
     step=byte();int rows=word();int nt=word();
     if(rows!=1230||nt!=128||!(step==4||step==16))throw runtime_error("model size");
     tiles.resize(nt);int at=0;
     for(auto&t:tiles){
        t.field=byte();t.base=at;int n=byte();
        if(t.field>=NF)throw runtime_error("field");
        t.cuts.resize(n);for(auto& v:t.cuts)v=word();at+=n+1;
        if(!is_sorted(t.cuts.begin(),t.cuts.end()))throw runtime_error("order");
     }
     if(at!=rows)throw runtime_error("total");
     for(auto&v:bias)v=word();
     weight.resize(rows);f.read(reinterpret_cast<char*>(weight.data()),32*rows);
     if(!f||f.peek()!=EOF)throw runtime_error("payload");
   }
   int score(const Feature&z)const{
     array<int16_t,32> cache{};
     for(const auto&t:tiles){
        const auto i=lower_bound(t.cuts.begin(),t.cuts.end(),z[t.field])-t.cuts.begin()+t.base;
        const auto&row=weight[i];
        for(int k=0;k<32;k++)cache[k]+=row[k];
     }
     int s=0;
     for(unsigned k=0;k<32;k++){
        int v=cache[k]*step+bias[k];
        s+=(v<0?-1:1)*int(H[min(512,(abs(v)+2)/4)]);
     }
     return (s<0?-1:1)*((abs(s)+8)/16);
   }
};
}
