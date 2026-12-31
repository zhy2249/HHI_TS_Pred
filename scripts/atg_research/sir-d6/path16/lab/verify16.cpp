#include "prior16.hpp"
using namespace prior16;
int main(int argc,char**argv){
 assert(argc==5);Meta m;m.file=argv[1];m.n=stoi(argv[2]);m.ep=stoi(argv[3]);Input x(m);
 Keys data(m.file,".");Teacher t;t.load(argv[4]);
 ifstream f("exact.tmp",ios::binary);unsigned regular=0,frames=0,count=0,newcols=0;
 for(size_t i=0;i<x.n;i++){
  auto&e=x[i];uint16_t q[3];f.read((char*)q,sizeof q);
  assert(f&&q[0]==e.c+(e.y<<11)&&q[1]==e.u&&q[2]==e.r);
  frames=max(frames,unsigned(e.seq)+1);if(e.role==37)continue;
  int c=e.c,g=st2::family[c],key=task(g,e.role);
  assert(key>=0&&key<4);
  auto w=data.next(g);
  int s=t.sum(g,key,w);
  if(predict(e.u,s)!=e.r){cerr<<i<<' '<<g<<' '<<key<<' '<<e.u<<' '<<e.r<<' '<<s<<' '<<predict(e.u,s)<<endl;return 1;}
  regular++;count+=width[g];newcols+=obtain[g];
 }
 assert(regular==unsigned(m.n)&&data.end()&&f.peek()==EOF);
 cout<<frames<<' '<<x.n<<' '<<regular<<' '<<count<<' '<<newcols<<'\n';
}
