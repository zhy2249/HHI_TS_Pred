#include "trace.hpp"
#include "observer13.hpp"
using namespace observation13;
int main(int argc,char**argv){
 assert(argc==4);Meta m;m.file=argv[1];m.n=stoi(argv[2]);m.ep=stoi(argv[3]);Input x(m);
 ifstream f("base.data",ios::binary),g("exact.tmp",ios::binary);
 int regular=0,frames=0,spread=0;unsigned peak=0;
 for(size_t i=0;i<x.n;i++){
  auto&e=x[i];uint16_t r[3];g.read((char*)r,sizeof r);assert(g);
  assert(e.c+(e.y<<11)==r[0]&&e.u==r[1]&&e.r==r[2]);
  if(!i||x[i-1].seq!=e.seq)frames++;
  if(e.role==37)continue;
  Prior b;f.read((char*)&b,sizeof b);assert(f&&b.row()==e.u);regular++;
  spread+=b.u0!=b.v0||b.u1!=b.v1;
  peak=max<unsigned>(peak,max({b.u0,b.u1,b.v0,b.v1}));
 }
 assert(regular==m.n&&f.peek()==EOF&&g.peek()==EOF);
 cout<<frames<<' '<<x.n<<' '<<regular<<' '<<spread<<' '<<peak<<'\n';
}
