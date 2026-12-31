// Shared 32-bit arithmetic back end for all image representations.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <vector>
namespace e3 {
using Byte=uint8_t;
using U=uint32_t;
using W=uint64_t;
using Wide=__uint128_t;
using Data=std::vector<Byte>;
inline void check(bool b,const char* err){if(!b) throw std::runtime_error(err);}
constexpr int N=512, Mask=N-1, Count=24, Limit=24;
inline int ilog(U x){return 31-__builtin_clz(x);}
inline int canonical(int x){return ((x+N/2)&Mask)-N/2;}
inline int divround(int a,int b){return a>=0?(a+b/2)/b:-((-a+b/2)/b);}

struct Table{
  U cum[N+1]{};
  int penalty[N]{};
  double normal=0;
  void init(int spike){
    for(int i=0;i<N;i++){
      int m=std::abs(canonical(i));
      int l=m==0?0:std::min(Count,spike+2*ilog(m));
      penalty[i]=l;
      cum[i+1]=cum[i]+(1u<<(Count-l));
    }
    normal=std::log2(double(cum[N]))-Count;
  }
  U mass(int shift,int endpoint)const{
    int i=(-shift)&Mask;
    int j=i+endpoint;
    return j<=N ? cum[j]-cum[i]:cum[N]-cum[i]+cum[j-N];
  }
  int cost(int residual)const{return penalty[residual&Mask];}
};
inline std::array<Table,13> model;
inline void init(){
  for(int i=0;i<=12;i++)model[i].init(i);
}
inline W w0(int delta){return W(1)<<std::clamp(delta,0,Limit);}
inline W w1(int delta){return W(1)<<std::clamp(-delta,0,Limit);}
struct Distribution {
  const Table& t;
  int offset;
  W a,b;
  W denom()const{return (a+b)*t.cum[N];}
  W cdf(int j)const{return a*t.cum[j]+(b?b*t.mass(offset,j):0);}
  U edge(W range, int j)const{
    return U(j+Wide(range-N)*cdf(j)/denom());
  }
  int find(W range,U r)const{
    int lo=0,hi=N;
    const W z=denom();
    while(hi>lo+1){
      int mid=(hi+lo)/2;
      if(U(mid)<=r && Wide(range-N)*cdf(mid)<Wide(W(r)+1-mid)*z)lo=mid;
      else hi=mid;
    }
    return lo;
  }
};
struct IO{
  Data bytes;
  size_t ptr=0;
  W pending=0;
  U code=0;
  void put(U v){
    if(!(ptr&7))bytes.push_back(0);
    bytes.back()|=Byte(v<<(7-(ptr&7))); ++ptr;
  }
  U get(){
    W j=ptr++;
    return j<bytes.size()*8?((bytes[j/8]>>(7-j%8))&1):0;
  }
  void open(Data data){
    bytes=std::move(data);ptr=0;code=0;
    for(int i=0;i<32;i++)code=(code<<1)|get();
  }
  void emit(U v){
    put(v);while(pending){put(v^1);--pending;}
  }
};
enum class Op{Write,Read,Trial};
struct Range {
  static constexpr U H=0x80000000u,Q=0x40000000u;
  U lo=0,hi=~U(0);
  W consumed=0;
  W width()const{return W(hi)+1-lo;}
  double bits()const{return double(consumed)+32-std::log2(double(width()));}
  template<Op mode> void divide(U left,U right,IO* io){
    lo+=left;
    hi=lo+(right-left)-1;
    for(;;){
      if(hi<H || lo>=H){
        if constexpr(mode==Op::Write)io->emit(lo>=H);
      }else if(lo>=Q && hi<H+Q){
        lo-=Q;hi-=Q;
        if constexpr(mode==Op::Read)io->code-=Q;
        if constexpr(mode==Op::Write)io->pending++;
      }else break;
      lo<<=1;hi=(hi<<1)|1;
      if constexpr(mode==Op::Read)io->code=(io->code<<1)|io->get();
      consumed++;
    }
  }
  template<Op mode> int flag(IO* io,int delta,int bit=0){
    W a=w0(delta), b=w1(delta);
    U f=U(1+(width()-2)*a/(a+b));
    if constexpr(mode==Op::Read)bit=io->code-lo>=f;
    if(bit)divide<mode>(f,U(width()),io);
    else divide<mode>(0,f,io);
    return bit;
  }
  template<Op mode> int symbol(IO* io,const Distribution& p,int k=0){
    W v=width();
    if constexpr(mode==Op::Read)k=p.find(v,io->code-lo);
    U left=k?p.edge(v,k):0;
    U right=(k==N-1)?U(v):p.edge(v,k+1);
    divide<mode>(left,right,io);
    return k;
  }
  void close(IO& io)const{
    ++io.pending;
    io.emit(lo>=Q);
  }
};
}
