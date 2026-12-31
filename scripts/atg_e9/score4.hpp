#pragma once
// A one dimensional prior on the logarithmic tilt of a Bernoulli model.
// d/1024 is the observed score, v/2^20 is the cumulative Fisher information.
namespace tilted {
struct Debt {
  int64_t d=0,v=0;
  void add(unsigned p,unsigned y) {
    const int a=2*int(p)+1;
    d+=1024*int(y)-a;
    v+=a*(1024-a);
  }
  Debt operator+(const Debt&b)const{return {d+b.d,v+b.v};}
  unsigned bin()const{
    if(!v)return 0;
    const int64_t x=(d>=0?d:-d)*1024;
    const int64_t norm=v+(int64_t(6)<<20);
    const unsigned t=(x*16>norm)+(x*8>norm)+(x*4>norm)+(x*2>norm)+(x>norm);
    return 1+(d<0?5-t:5+t);
  }
};
struct Phase {
  unsigned tu=~0u,plane=0,sub=0;
  Debt now[2]{},before[2]{},prior[2]{};
  void enter(const View&a){
    if(a.tu!=tu || a.plane!=plane){
      for (int k=0;k<2;++k){
        prior[k]=before[k]+now[k];before[k]=now[k]={};
      }
      tu=a.tu;plane=a.plane;sub=a.sub;
    }else if(a.sub!=sub){
      for (int k=0;k<2;++k){before[k]=before[k]+now[k];now[k]={};}
      sub=a.sub;
    }
  }
  std::array<unsigned,6> bins(unsigned g)const{
    const auto past=before[0]+before[1], active=now[0]+now[1];
    return {0,active.bin(),past.bin(),(past+active).bin(),(before[g]+now[g]).bin(),(prior[0]+prior[1]).bin()};
  }
};
constexpr unsigned groups=3*2*2*4;
constexpr unsigned strategies=6;
constexpr unsigned width=12;
struct Stat{
  long long grad=0,hessian=0,n=0;
  void push(unsigned q,unsigned y){
    const int t=2*int(q)+1;
    n++;grad+=1024*int(y)-t;hessian+=t*(1024-t);
  }
  int value()const{
    double g=grad/1024.,h=hessian/1048576.;
    return std::clamp(int(std::round(23*g/(h+120.))),-16,16);
  }
};
inline unsigned category(unsigned g,const View&a,unsigned q){
  return ((g?1u+unsigned(a.kind>1):0u)*4+2*unsigned(a.plane>1)+unsigned(a.inter!=0))*4+(q>>7);
}
static int8_t shift[groups][strategies][width]{};
inline void fit(const std::string&root){
   Stat stat[groups][strategies][width]{};
   for(auto&v:split(root,"fit,transfer"))for(int i=0;i<v.count;i++){
     Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
     Phase coord{};size_t j=0;
     for(auto x:f.events){
        if(x.ctx>=65534)continue;
        const View&a=f.view.at(j);unsigned g=Atg82::families[x.ctx],q=ms.at(j++);
        if(g!=12&&g!=13)continue;
        g-=12;if(g==0&&a.inter)q=x.st>>6;
        coord.enter(a);
        auto address=coord.bins(g);
        auto key=category(g,a,q);
        for(unsigned h=0;h<strategies;h++)stat[key][h][address[h]].push(q,x.x);
        coord.now[g].add(q,x.x);
     }
     verify(j==ms.size(),"exposures");
   }
   std::ofstream out(root+"/score4.csv");
   out<<"category,strategy,bin,n,grad1024,hess1048576,step\n";
   for(unsigned c=0;c<groups;c++)for(unsigned h=0;h<strategies;h++)for(unsigned i=0;i<width;i++){
     const Stat&v=stat[c][h][i];
     shift[c][h][i]=v.value();
     out<<c<<','<<h<<','<<i<<','<<v.n<<','<<v.grad<<','<<v.hessian<<','<<v.value()<<'\n';
   }
}
}
