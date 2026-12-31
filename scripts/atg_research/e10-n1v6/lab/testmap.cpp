#include <vector>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <cassert>
using namespace std;
struct Map6 {
  int poc=-99999;
  int stride=0,lines=0;
  std::vector<uint8_t> cells;
  template<int Bits> size_t pitch() const {
    static_assert(Bits==8||Bits==4||Bits==2,"invalid tag precision");
    return (size_t(stride)*Bits+7)/8;
  }
  template<int Bits,class P> void init(const P&pic){
    poc=pic.m_poc;
    stride=(pic.getPicWidthInLumaSamples()+3)/4;
    lines=(pic.getPicHeightInLumaSamples()+3)/4;
    cells.assign(pitch<Bits>()*lines,0);
  }
  template<int Bits,class Rect> void store(const Rect&q,uint8_t label){
    constexpr unsigned per=8/Bits,mask=(1u<<Bits)-1;
    unsigned lo=unsigned(q.x)>>2,hi=std::min(unsigned(stride),(unsigned(q.x)+q.width+3)>>2);
    if(lo>=hi)return;
    const uint8_t spread=uint8_t((label&mask)*(255u/mask));
    for(unsigned v=unsigned(q.y)>>2;v<std::min(unsigned(lines),(unsigned(q.y)+q.height+3)>>2);++v){
      auto*row=cells.data()+size_t(v)*pitch<Bits>();
      unsigned u=lo;
      const auto set=[&](unsigned x) {
        unsigned b=(x%per)*Bits;
        auto& z=row[x/per];
        z=uint8_t((z&~(mask<<b))|((unsigned(label)&mask)<<b));
      };
      while(u<hi && (u%per)){set(u);++u;}
      if(u+per<=hi){
        std::fill(row+u/per,row+hi/per,spread);
        u=(hi/per)*per;
      }
      while(u<hi){set(u);++u;}
    }
  }
  template<int Bits> unsigned get(int x,int y)const{
    if(x<0||y<0||x/4>=stride||y/4>=lines)return 0;
    constexpr unsigned per=8/Bits,mask=(1u<<Bits)-1;
    unsigned u=unsigned(x)/4;
    return (cells[size_t(y/4)*pitch<Bits>()+u/per]>>((u%per)*Bits))&mask;
  }
};

struct Box {unsigned x,y,width,height;};
struct Pic {
 int m_poc=7,w,h;
 int getPicWidthInLumaSamples()const{return w;}
 int getPicHeightInLumaSamples()const{return h;}
};
template<int B>void test(int w,int h) {
 Map6 grid;grid.init<B>(Pic{7,w,h});
 int W=(w+3)/4,H=(h+3)/4;
 int bytes=((W*B+7)/8)*H;
 assert(int(grid.cells.size())==bytes);
 vector<int> truth(W*H,0);long long checks=0;
 auto read=[&](int x,int y) {
  unsigned code=grid.get<B>(x*4,y*4);
  assert(code==(x<0||x>=W||y<0||y>=H?0u:unsigned(truth[y*W+x])));
  checks++;
 };
 read(-1,0);read(W,0);read(0,H);read(0,-1);
 unsigned seed=2588;auto rnd=[&](){return seed=seed*1664525u+1013904223u;};
 for(unsigned m=0;m<500;++m){
  unsigned x0=rnd()%W,y0=rnd()%H,ww=rnd()%29+1,hh=rnd()%19+1;
  unsigned code=rnd()%(1<<B);
  grid.store<B>(Box{4*x0,4*y0,4*ww,4*hh},code);
  for(unsigned y=y0;y<min(y0+hh,unsigned(H));++y)
    for(unsigned x=x0;x<min(x0+ww,unsigned(W));++x)truth[y*W+x]=code;
  for(int y=max(0,int(y0)-1);y<min(int(y0+hh)+1,H);++y)
    for(int x=max(0,int(x0)-4);x<min(int(x0+ww)+4,W);++x)read(x,y);
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++)read(x,y);
 grid.init<B>(Pic{8,w,h});for(auto x:grid.cells)assert(!x);
 cout<<B<<","<<w<<","<<h<<","<<W<<","<<H<<","<<bytes<<","<<grid.cells.capacity()<<","<<sizeof(grid)<<","<<checks<<"\n";
}
int main(){
 cout<<"bits,width,height,grid_width,grid_height,payload,capacity,map_object,verified\n";
 for(auto sz:vector<pair<int,int>>{{1,1},{13,29},{127,131},{416,240},{832,480},{1280,720},{1920,1080},{3840,2160},{7680,4320}}){
  test<8>(sz.first,sz.second);test<4>(sz.first,sz.second);test<2>(sz.first,sz.second);
 }
}
