#include "label28.hpp"
#include "round28.hpp"
namespace quick28{
void run(string tag){
 string dir="path28/work/";
 ifstream in(dir+tag+".i16",ios::binary|ios::ate);size_t n=in.tellg();assert(n&&n%(384*sizeof(Quantized))==0);
 vector<Quantized> banks(n/sizeof(Quantized));in.seekg(0);in.read((char*)banks.data(),n);assert(in);
 uint16_t slot[1362];ifstream file("path24/work/Joint24.bin",ios::binary);file.seekg(6400);file.read((char*)slot,sizeof slot);assert(file);for(auto&v:slot)v&=511;
 ifstream plan("path28/tables/"+tag+"_plan.csv");string line;getline(plan,line);
 vector<pair<int,int>> recipes;
 while(getline(plan,line)){
  int i=0,j=0;vector<string> f;for(;j<=int(line.size());j++)if(j==line.size()||line[j]==','){f.push_back(line.substr(i,j-i));i=j+1;}
  assert(stoi(f[0])==recipes.size()&&f.size()>=5);
  recipes.emplace_back(stoi(f[3]),stoi(f[4]));
 }
 assert(recipes.size()*384==banks.size());
 auto ls=files("select");vector<string>out(ls.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<int(ls.size());i++){
  auto&m=ls[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(int id=0;id<int(recipes.size());id++){
   auto [drive,scale]=recipes[id];
   State28<16> h{};Measure w[2];int frame=-1;
   for(size_t j=0;j<d.x.n;j++){
    const auto&e=d.x[j];
    if(frame!=e.seq){if(frame!=-1)for(auto&a:w)a.flush();h={};frame=e.seq;}
    bool ep=e.role==37;
    if(ep){for(auto&a:w)a.post(512,e.y,frame==0,true);continue;}
    auto&r=banks[384*id+slot[e.c]];Input x;
    x.set(e.u,d.score[j],d.signedSum[j],e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
    for(int k:{0,1})w[k].post(r.predict(h,x,e.u,scale==4,k),e.y,frame==0,false);
    r.commit(h,e.y,drive,x);
   }
   for(int k:{0,1}){
    auto&a=w[k];a.flush();assert(frame==m.frames-1);
    text<<m.id<<','<<id<<','<<drive<<','<<k<<','<<a.total<<','<<a.cost<<','<<a.first<<','<<a.digest<<'\n';
   }
  }
  out[i]=text.str();if(i%4==0)cerr<<m.id<<" "<<omp_get_wtime()-t0<<endl;
 }
 string s="i,id,ar,coarse,payload,cost,first,digest\n";for(auto&v:out)s+=v;send28(tag,s);
}
}
int main(int argc,char**argv){setup();assert(argc==2);quick28::run(argv[1]);}
