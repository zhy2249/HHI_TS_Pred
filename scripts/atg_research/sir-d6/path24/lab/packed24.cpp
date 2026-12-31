#include "facts24.hpp"
#include "route24.hpp"
#include "link24.hpp"
using namespace facts24;
template<int F>struct Run24:link24::Engine<F>{
 const int16_t*aux=nullptr;
 size_t n=0;
 int query(Event e,const Side&s){
  e.r=511-e.r;
  this->secondary=aux[n++];
  return link24::Engine<F>::query(e,s);
 }
};
template<int F>void score(Source&d,const string&label,ostream&out){
 Run24<F> p;p.aux=d.signedSum.data();p.load18("path24/work/"+label+".bin",".");
 Measure w;int frame=0;int paths=0;int sr=0;
 auto hash=d.visit(p,[&](auto&u,const Event&e,const Side&s,int f,int q,int y){
  if(f!=frame){if(frame)w.flush();frame=f;}
  w.post(q,y,f==1,e.role==37);
  if(which(e)==1&&s.val[12]==1)paths++;
  sr+=which(e)==1;
 });
 w.flush();assert(hash==w.digest&&p.n==d.x.n);
 out<<d.m.id<<','<<label<<','<<p.n<<','<<w.cost<<','<<w.total<<','<<hash<<','<<paths<<','<<sr<<','<<sizeof(link24::Engine<F>)<<'\n';
}
int main(){
 setup();
 int count=0;
 for(int u=0;u<512;u++)for(int s=-192;s<=192;s++){
  int x=route24::linear(u,route24::raw_step(s));
  assert((x+4)/8==unit24::memory(u,s));count++;
 }
 cout<<"projection pairs "<<count<<endl;
 auto ls=files("select");vector<string>rows(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<int(ls.size());j++){
  Source d(ls[j],"select");ostringstream s;s<<setprecision(17);
  score<2>(d,"Axis24",s);score<7>(d,"Fold24",s);
  score<10>(d,"Band24",s);score<18>(d,"Joint24",s);
  rows[j]=s.str();cerr<<d.m.id<<endl;
 }
 string t="i,label,n,cost,payload,digest,paths,stages,object\n";for(auto&s:rows)t+=s;
 p5::save5("path24/tables/packed.csv",t.data(),t.size());
}
