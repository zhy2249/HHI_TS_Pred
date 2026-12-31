#include "mom11.hpp"
using namespace fit11;
void packets(const Meta&m,string&txt){
 vector<Packet>buf;buf.reserve((m.n+m.ep)/256+50*m.frames);
 auto bb=make_unique<Sufficient11[]>(49);auto nodes=node5::readnode(node5::nnfile(m.id));Flat9<false,false> p;p.boot(".");
 int f=0;size_t ptr=0;long taken=0;
 auto flush=[&](){for(int k=0;k<49;k++)bb[k].output(k,f,buf);};
 load11(m,[&](const Event&e,const Side&b,const Stamp11&q,int tag,int y,size_t i){
  if(b.flag&32){flush();p.reset();f++;}
  if(ptr<nodes.size()&&nodes[ptr].at==i)p.begin(nodes[ptr++]);
  int r=p.query(e,b);assert(r==q.row&&tag==p.t);
  if(!p.word.pass()){
   auto&t=bb[tag];Phi11 z;z.read(p,e,r);t.add(z,r,y);taken++;
   if(t.n==256)t.output(tag,f,buf);
  }
  p.commit(y);
 });
 flush();assert(ptr==nodes.size()&&m.frames==f);
 p5::save5("path11/work/"+to_string(m.id)+".mom",buf.data(),sizeof(Packet)*buf.size());
 txt=to_string(m.id)+","+to_string(m.frames)+","+to_string(taken)+","+to_string(buf.size())+","+to_string(sizeof(Packet))+"\n";
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");auto list=files(part);vector<string>s(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(list.size());k++){if(list[k].id>=134)packets(list[k],s[k]);if(k%10==0)cerr<<k<<endl;}
 string a="i,frames,n,count,bytes\n";for(auto&v:s)a+=v;
 p5::save5("path11/work/tail_"+part+".csv",a.data(),a.size());
}
