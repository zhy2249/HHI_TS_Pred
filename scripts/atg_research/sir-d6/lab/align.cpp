#include "trace.hpp"
#include "fields.hpp"
int main(int argc,char**argv){
 assert(argc==4);Meta m;m.n=atoi(argv[2]);m.ep=atoi(argv[3]);m.file=argv[1];Input v(m);
 ifstream g("aux.tmp",ios::binary);ofstream f("fields.bin",ios::binary);
 int c[6]{},reg=0,missing=0,na=0,ep=0;
 for(size_t i=0;i<v.n;i++){
  Mark r;g.read((char*)&r,sizeof r);assert(g);
  auto&e=v[i];if(r.t!=e.c+2048*e.y||r.u!=e.u||r.r!=e.r){
   cerr<<i<<" actual "<<r.t<<" "<<r.u<<" "<<r.r<<" expected "<<e.c+2048*e.y<<" "<<e.u<<" "<<e.r<<endl;return 2;
  }
  if(e.role==37){ep++;missing+=!r.v.line;}else{reg++;na+=!r.v.line;}
  for(int j=0;j<6;j++)c[j]+=(r.v.flag>>j)&1;
  assert(bool(r.v.flag&32)==(!i||e.seq!=v[i-1].seq));
  f.write((char*)&r.v,sizeof(Side));
 }
 assert(g.peek()==EOF&&reg==m.n&&ep==m.ep);f.close();assert(f);
 for(int x:c)cout<<x<<" ";
 cout<<na<<" "<<missing<<endl;
}
