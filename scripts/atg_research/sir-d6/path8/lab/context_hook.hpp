#pragma once
#include <array>
#include <cstdint>
#include <algorithm>
#include <cstdio>
namespace ctxprobe {
constexpr int nlanes=9,nctx=1362;
int update8(int lane,unsigned ctx,unsigned raw,unsigned side,unsigned truth);
void advanceEpoch();
struct Track{
 std::array<BinProbModel_Std,nctx> states;
 std::array<bool,nctx> used{};
 e10::Memory history{};
 e10::State::Trail trail{};
};
static Track sim[nlanes];
static uint64_t gaps,seen,clip[nlanes]{},change[nlanes]{};
constexpr int gf[nlanes]={0,0,0,0,4,1,0,1,0};
constexpr int gs[nlanes]={0,0,4,4,4,1,2,4,-4};
inline int delta(int diff,int rate,int gain,int lane,int old){
 // The original rate acts after a correction of the prior state.
 int den=4*((1<<rate)-1);
 int num=64*diff*gain;
 int shift=(num>=0?(num+den/2)/den:-((-num+den/2)/den));
 int v=old-shift,q=std::clamp(v,0,32767);
 clip[lane]+=q!=v;change[lane]+=q!=old;
 return q;
}
inline void reset(){
 for(auto&t:sim){t.used.fill(false);t.history={};t.trail={};}
 advanceEpoch();
}
void above(BinStoreVector*stored){
 for(const auto&entry:*stored){
  if(entry.ctxId>=nctx)std::abort();
  for(auto&t:sim)if(t.used[entry.ctxId])
   for(int j=0;j<entry.count;j++)t.states[entry.ctxId].updateShortWin(entry.bin(j));
 }
}
inline void finish(){
 auto f=std::fopen("counts.csv","w");
 std::fprintf(f,"lane,seen,gap,adjusted,clipped\n");
 for(int i=0;i<nlanes;i++)std::fprintf(f,"%d,%llu,%llu,%llu,%llu\n",i,(unsigned long long)seen,(unsigned long long)gaps,(unsigned long long)change[i],(unsigned long long)clip[i]);
 std::fclose(f);
}
inline void test(unsigned c,const BinProbModel_Std&src,unsigned y,e10::State&actual,unsigned raw,unsigned side){
 if(c>=nctx)std::abort();
 if(!seen)std::atexit(finish);
 ++seen;
 auto&b=sim[0].states[c];
 bool visited=sim[0].used[c];
 bool refresh=!visited||b.getState()!=src.getState()||b.getStateUsed()!=src.getStateUsed()||b.getWinSizes()!=src.getWinSizes()||b.getAdaptRateWeight()!=src.getAdaptRateWeight()||b.getAdaptRateOffset(0)!=src.getAdaptRateOffset(0)||b.getAdaptRateOffset(1)!=src.getAdaptRateOffset(1);
 gaps+=refresh&&visited;
 for(int i=0;i<nlanes;i++){
  auto&t=sim[i];auto&p=t.states[c];
  if(refresh){p=src;t.used[c]=true;}
  e10::State view=actual;view.memory=t.history;view.trail=t.trail;
  unsigned u=p.state_est(),v=view.run(c,u,p);
  if(i==0&&(u!=raw||v!=side))std::abort();
  if(u>=512||v>=512)std::abort();
  int q=update8(i,c,u,v,y);
  if(q<0||q>=512)std::abort();
  auto orig=p.getState();unsigned r=p.getWinSizes();
  int d=q-int(u);
  if(i>1)p.setState({uint16_t(delta(d,r>>4,gf[i],i,orig.first)),uint16_t(delta(d,r&15,gs[i],i,orig.second))});
  p.update(y);
  view.advance(c,u,q,y);t.history=view.memory;t.trail=view.trail;
 }
}
}
