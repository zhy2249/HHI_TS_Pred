#include "shadow.hpp"
using namespace node5;
template<bool Lite>string example(){
 Node<Lite,2> v;v.strength=3;v.load("path5/work");Mirror<Lite,2> b(v);
 Position a{};a.w=16;a.h=8;a.qp=91;a.inter=1;a.layer=3;
 a.adj[8]=1;a.adj[9]=2;a.adj[10]=7;a.adj[11]=1;
 a.adj[12]=4;a.adj[13]=7;a.adj[22]=4;a.adj[23]=2;
 a.t[8]=1020;a.t[6]=664;a.t[12]=2;a.t[11]=32;a.t[27]=2;
 a.t[141]=129;a.t[137]=33;a.t[74]=9;a.t[89]=4;a.t[88]=5;
 a.t[94]=1;a.t[95]=3;a.t[62]=4;a.t[63]=2;
 Hint key;key.build(a);
 Event x{};x.role=0;x.c=0;x.u=220;x.r=172;x.phase=1;x.plane=0;x.lw=4;x.lh=3;x.depth=2;x.extra.quality=45;x.y=1;
 Side s{};s.layer=2;
 ostringstream o;
 for(int rep=0;rep<2;rep++){
  v.reset();b.clear();v.begin(a);b.set(a);
  ostringstream out;
  out<<"Mode C"<<(Lite?4:8)<<"\nkeys";for(int j=0;j<16;j++)out<<' '<<int(key.ix[j]);out<<"\nZ";for(auto q:b.loc)out<<' '<<q;out<<"\nY";
  for(int j=0;j<16;j++)out<<' '<<topRound((j%2?-23:23)*b.loc[j],9);
  out<<"\n";
  for(int i=0;i<2;i++){
   Event e=x;Side h=s;
   if(i){e.c=1362;e.role=37;e.u=e.r=256;e.earlier=0;e.run=1;e.y=0;h.line=4589;h.val[0]=1;}
   int truth=e.y;int r=b.step(e,h);e.y^=1;
   int q=v.query(e,h);assert(q==r);
   int64_t total=0;auto&u=v.net.weights;auto&f=v.word;
   for(int j=0;j<16;j++){
    auto term=[&](int t){return u.weight(t,j)*(1<<nibble(u.exp,t));};
    int aa=0,dir=0;for(int k=0;k<12;k++)aa+=term(f.in(k));for(int k=0;k<4;k++)dir+=term(baseRead+f.out(k));
    if(!f.kind)aa+=b.loc[j];else dir+=topRound((j%2?-23:23)*b.loc[j],9);
    total+=int64_t(aa+v.state.h[j])*dir;
   }
   out<<"branch "<<i<<" dot "<<total<<" tick "<<rnd(total,14)<<" calibrated "<<v.last.step<<" path "<<int(v.hist.shift)<<" row "<<q<<" y "<<truth;
   v.commit(truth);out<<" H0 "<<v.state.h[0]<<"\n";for(int j=0;j<16;j++)assert(b.h[j]==v.state.h[j]);
  }
  if(rep)assert(o.str()==out.str());else o<<out.str();
 }
 return o.str();
}
int main(){
 setup();cout<<example<false>()<<example<true>();
 for(int u=-5402;u<=5402;u++){
  int z=topRound(3*u,2),t=topRound(23*z,9);
  assert(z==int(floor(.75*u+.5))&&t==int(floor(z*23./512+.5)));
 }
 cout<<"PASS rounding, substream reset, scalar, SIMD and truth separation\n";
}
