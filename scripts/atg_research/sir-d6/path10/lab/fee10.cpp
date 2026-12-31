#include "robust10.hpp"
#include <omp.h>
struct Cost{
 double gain[38]{},base[38]{};
 long n[38]{},u[38]{},valid[38]{};
 void add(const Event&e,const Atom&f,float d,float scale){
  int c=e.role,y=e.y;
  int r=c==37?512:e.r,b=c==37?512:e.u;
  int q=(f.pass()?r:interval(r,d*scale));
  n[c]++;u[c]+=q!=r;valid[c]+=!f.pass();
  base[c]+=price[b][y]-price[r][y];
  gain[c]+=price[r][y]-price[q][y];
 }
};
int main(int argc,char**argv){
 assert(argc>=3);string part=argv[1];int epo=stoi(argv[2]);
 assert(part=="select");setup();
 ifstream src("work/"+part+".txt");Meta m;vector<Meta>sets;
 while(m.next(src))sets.push_back(m);
 vector<vector<uint32_t>>indices(sets.size());for(size_t i=0;i<sets.size();i++)node5::hintList(sets[i],observed,indices[i]);
 vector<string>texts(sets.size());
 double t=omp_get_wtime();
 #pragma omp parallel num_threads(2)
 {
  vector<Model>models;vector<string>names;
  for(int k=stoi(argv[3]);k<stoi(argv[4]);k++)for(int j=epo;j<=epo;j++){
   auto tag="C"+to_string(H)+"_"+to_string(k)+"_"+to_string(j);names.push_back(tag);models.emplace_back(k);models.back().load(tag);
  }
  #pragma omp for schedule(dynamic)
  for(int l=0;l<int(sets.size());l++){
   auto&p=sets[l];Input a(p);Extra x(p);
   vector<NodeEvent>v(a.n);
   for(unsigned i=0;i<a.n;i++){v[i].source(a[i],x[i],&a[i],&x[i],i);v[i].where=indices[l][i];}
   ostringstream out;out<<setprecision(14);
   for(unsigned k=0;k<models.size();k++){
    auto&m=models[k];Cell c;Cost stats[4];
    for(unsigned i=0;i<a.n;i++){
     auto&e=a[i];if(!i||e.seq!=a[i-1].seq)m.clear();auto&f=v[i];
     float d=f.pass()?0:m.query(f,c);assert(isfinite(d));
     for(int j=0;j<4;j++)stats[j].add(e,f,d,.5f+.25f*j);
     if(!f.pass())m.commit(f,c);
    }
    for(int j=0;j<4;j++)for(int h=0;h<38;h++){
     auto&st=stats[j];out<<p.id<<','<<names[k]<<','<<.5+.25*j<<','<<h<<','<<st.n[h]<<','<<st.valid[h]<<','<<st.u[h]<<','<<st.base[h]<<','<<st.gain[h]<<'\n';
    }
   }
   texts[l]=out.str();
   #pragma omp critical
   {cerr<<l<<" "<<p.id<<" "<<omp_get_wtime()-t<<endl;}
  }
 }
 ofstream out("path10/tables/C"+to_string(H)+"_"+to_string(epo)+"_"+argv[3]+"_"+part+".csv");out<<"i,label,scale,role,n,valid,changed,base,bits\n";for(auto&str:texts)out<<str;
}
