#include "trace.hpp"
#include "context10.hpp"
int main(int argc,char**argv){
 assert(argc==4);Meta m;m.file=argv[1];m.n=stoi(argv[2]);m.ep=stoi(argv[3]);
 Input x(m);ifstream f("mode.data",ios::binary),g("exact.tmp",ios::binary);
 context10::Snap a{};int n=0,active=0,start=-1,frames=0;
 vector<int>pts;
 while(f.read((char*)&a,sizeof a)){
  if(!n)assert(!a.at);
  assert(int(a.at)>start&&a.at<x.n);
  start=a.at;pts.push_back(start);
  active+=a.step!=0;n++;
 }
 assert(f.eof()&&n);
 for(int i=0;i<int(x.n);i++){
  auto&e=x[i];uint16_t p[3];g.read((char*)p,sizeof p);assert(g);
  assert(e.c+(e.y<<11)==p[0]&&e.u==p[1]&&e.r==p[2]);
  if(!i||x[i-1].seq!=e.seq){assert(binary_search(pts.begin(),pts.end(),i));frames++;}
 }
 assert(g.peek()==EOF);
 cout<<frames<<' '<<x.n<<' '<<n<<' '<<active<<'\n';
}
