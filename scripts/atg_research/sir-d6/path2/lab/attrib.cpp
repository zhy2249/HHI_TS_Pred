#include "contrast.hpp"
struct Cost{
 long n=0;double curr=0,base=0,a4=0,fl=0,m4=0;
};
int main(){
 setup();Transfer<false>f;Transfer<true>g;for(auto&tag:readPlan("path2/work/locked.list")){
  if(tag.code=="Flux")f.restore(tag);
  if(tag.code=="Mix")g.restore(tag);
 }
 ifstream input("work/check.txt");Meta m;ofstream out("path2/work/credit.csv");
 out<<setprecision(15)<<"i,role,head,n,Current,host,A4,Flux8,Mix4\n";
 while(m.next(input)){
  stringstream stem;stem<<"path2/work/bits/"<<setw(3)<<setfill('0')<<m.id<<".a4";
  Input a(m);Extra x(m);vector<uint16_t>old(a.n);
  ifstream pr(stem.str(),ios::binary);pr.read((char*)old.data(),2*a.n);assert(pr&&pr.peek()==EOF);
  State s,t;Cost cnt[38][2]{};
  for(int i=0;i<int(a.n);i++){
   auto&e=a[i];if(!i||e.seq!=a[i-1].seq){s.reset();t.reset();}
   Atom v{};v.set(e,x[i]);
   auto&z=cnt[e.role][!e.seq];__m256i p{},q{};int yf=f.query(s,v,p),yg=g.query(t,v,q);
   z.n++;z.curr+=price[e.role==37?512:e.u][e.y];z.base+=price[v.r][e.y];z.a4+=price[old[i]][e.y];z.fl+=price[yf][e.y];z.m4+=price[yg][e.y];
   f.commit(s,v,p,e.y);g.commit(t,v,q,e.y);
  }
  for(int k=0;k<38;k++)for(int b=0;b<2;b++){
   auto&z=cnt[k][b];out<<m.id<<','<<k<<','<<b<<','<<z.n<<','<<z.curr<<','<<z.base<<','<<z.a4<<','<<z.fl<<','<<z.m4<<'\n';
  }
 }
}
