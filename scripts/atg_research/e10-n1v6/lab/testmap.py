from layout6 import *
import math
def runcheck():
 src0='''#include <vector>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <cassert>
using namespace std;
'''+gridbody+'''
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
 cout<<B<<","<<w<<","<<h<<","<<W<<","<<H<<","<<bytes<<","<<grid.cells.capacity()<<","<<sizeof(grid)<<","<<checks<<"\\n";
}
int main(){
 cout<<"bits,width,height,grid_width,grid_height,payload,capacity,map_object,verified\\n";
 for(auto sz:vector<pair<int,int>>{{1,1},{13,29},{127,131},{416,240},{832,480},{1280,720},{1920,1080},{3840,2160},{7680,4320}}){
  test<8>(sz.first,sz.second);test<4>(sz.first,sz.second);test<2>(sz.first,sz.second);
 }
}
'''
 put(lab/'testmap.cpp',src0)
 run(['g++','-O2','-std=c++17','-fsanitize=undefined','-fno-sanitize-recover=all',lab/'testmap.cpp','-o',bin0/'testmap'],root,'log/testmapc')
 run([bin0/'testmap'],root,'log/testmap')
 shutil.copyfile(root/'log/testmap.log',tables/'maps.csv')
 print('passed',sum(int(t['verified'])for t in read('maps')))
if __name__=='__main__':runcheck()
