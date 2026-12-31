#include "packed.hpp"
template<bool four>void verify(const string&name){
 IntModel source;source.load("work/"+name+".q16");BitBank<four> q;
 q.pack(source);string path="release/"+name+".d6";ofstream out(path,ios::binary);out.write((char*)&q,sizeof q);out.close();assert(out);
 BitBank<four> z;ifstream f(path,ios::binary);f.read((char*)&z,sizeof z);assert(f&&f.peek()==EOF);
 ofstream info("tables/packed_"+name+".csv");info<<setprecision(16)<<"i,count,used,rows,total,record_bytes\n";
 Meta m;ifstream l("work/select.txt");
 int cases=0;long long matched=0;
 while(m.next(l)){
  Input p(m);Extra a(m);State ref,compressed;uint64_t hash=0;double total=0;int active=0;
  for(unsigned i=0;i<p.n;i++){
   if(!i||p[i].seq!=p[i-1].seq){ref.reset();compressed.reset();}
   Atom c{};c.set(p[i],a[i]);int j=z.read(compressed,c),k=source.row(ref,c);
   assert(j==k);active+=!c.pass();hash=hash*11400714819323198485ULL+uint64_t(j);
   total+=price[c.r][p[i].y]-price[j][p[i].y];
   z.write(compressed,c,p[i].y);source.commit(ref,c,p[i].y);
   assert(!memcmp(ref.h,compressed.h,sizeof ref.h));
  }
  matched+=p.n;cases++;info<<m.id<<','<<p.n<<','<<active<<','<<hash<<','<<total<<','<<sizeof(z)<<'\n';
 }
 assert(cases==25);cout<<name<<" "<<sizeof(z)<<" "<<matched<<endl;
}
int main(){
 setup();int n=0;
 for(int delta=-2048;delta<=2048;delta++)for(int a=0;a<15;a++){
  assert(retentionShift(delta,a)==rnd(delta*levels[a],8));n++;
 }
 cout<<"shift exact "<<n<<endl;
 verify<true>("four");verify<false>("shift");
}
