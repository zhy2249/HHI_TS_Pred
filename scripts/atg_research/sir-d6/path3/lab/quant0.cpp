#include "runtime.hpp"
int main(){
 setup();Transfer<false> a,b;
 a.restore({"Flux","",4,0,1.f});b.scale({"Flux","",4,0,1.f});
 ifstream f("path3/work/J16_0_6.bin",ios::binary);Model m(2);
 for(auto&v:m.x)f.read((char*)&v,sizeof(Vec));assert(f);
 for(int k=baseRead;k<baseWrite;k++)for(float&v:m.x[k].z)v*=1.f/.75f;
 IntModel q;q.make(m,8,4,true);
 b.weights.pack(q);b.bound();
 for(size_t j=0;j<sizeof(a.weights);j++){
   int x=((U*)&a.weights)[j],y=((U*)&b.weights)[j];
   if(x!=y)cerr<<"diff byte offset,flux,J0 "<<j<<" "<<x<<" "<<y<<'\n';
 }
 cout<<"i,events,rows_differ,total_bits_J0_minus_Flux8,max_row_dist\n";
 for(string tag:{"select","check"}){
  ifstream src("work/"+tag+".txt");Meta item;
  while(item.next(src)){
   Input v(item);Extra w(item);State s1,s2;double delta=0;
   int changes=0,dist=0;
   for(unsigned i=0;i<v.n;i++){
    auto&e=v[i];if(!i||v[i-1].seq!=e.seq){s1.reset();s2.reset();}
    Atom z{};z.set(e,w[i]);__m256i g{},h{};int t=0;
    int r=a.query(s1,z,g,t),u=b.query(s2,z,h,t);
    a.commit(s1,z,g,e.y);b.commit(s2,z,h,e.y);
    delta+=price[u][e.y]-price[r][e.y];changes+=u!=r;dist=max(dist,abs((u==512?256:u)-(r==512?256:r)));
   }
   cout<<item.id<<','<<v.n<<','<<changes<<','<<setprecision(16)<<delta<<','<<dist<<'\n';
  }
 }
}
