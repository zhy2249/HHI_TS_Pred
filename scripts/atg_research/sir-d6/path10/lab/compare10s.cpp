#include "integer10.hpp"
#include "view9.hpp"
using namespace future9;
struct Charge10{uint16_t q[2];};
int main(int argc,char**argv){
 setup();assert(argc==4);auto list=files("select");int s=stoi(argv[1]),e=stoi(argv[2]),epoch=stoi(argv[3]);
 vector<string>names;vector<Device>profiles;profiles.reserve(40);
 for(int k=s;k<e;k++){
  string q=k<0?"D16_6_6":"C16_"+to_string(k)+"_"+to_string(epoch);
  names.push_back(q);auto&p=profiles.emplace_back();p.boot(".",string(k<0?"path9":"path10")+"/work/"+(k<0?"":"scaled/")+q+".int",max(0,k),128);
 }
 assert(!names.empty());vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int b=0;b<int(list.size());b++){
  auto&m=list[b];Input x(m);Extra z(m);auto events=node5::readnode(node5::nnfile(m.id));auto charges=get7<Charge10>("path10/work/"+to_string(m.id)+".q",x.n);
  ostringstream st;st<<setprecision(16);
  for(size_t a=0;a<names.size();a++){
   auto t=profiles[a];double cost=0,delta=0,sub[3]{},shift=0;int j=0,n=0;uint64_t dig=0;
   for(size_t i=0;i<x.n;i++){
    auto q=x[i];auto&w=z[i];if(w.flag&32)t.reset();
    if(j<int(events.size())&&events[j].at==i)t.begin(events[j++]);
    int y=q.y;q.y^=1;int r=t.query(q,w);t.commit(y);
    double d=price[charges[i].q[1]][y]-price[r][y];shift+=price[charges[i].q[0]][y]-price[r][y];
    if(!t.word.pass())sub[t.word.kind]+=d;
    cost+=price[r][y];delta+=d;n+=r!=charges[i].q[1];dig=dig*11400714819323198485ULL+r;
   }
   assert(j==int(events.size()));st<<m.id<<','<<names[a]<<','<<x.n<<','<<cost<<','<<delta<<','<<sub[0]<<','<<sub[1]<<','<<sub[2]<<','<<shift<<','<<n<<','<<dig<<'\n';
  }
  if(b%6==0)cerr<<b<<' '<<omp_get_wtime()<<'\n';out[b]=st.str();
 }
 string file="path10/tables/scaled_"+to_string(s)+"_"+to_string(epoch)+".csv";
 string text="i,model,n,cost,bits,control,coeff,ep,tiny,change,hash\n";for(auto&x:out)text+=x;p5::save5(file,text.data(),text.size());
}
