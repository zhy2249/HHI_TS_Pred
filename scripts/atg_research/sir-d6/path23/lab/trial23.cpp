#include "samples23.hpp"
#include "cell23.hpp"
using namespace pool23;
using namespace joint23;
template<int R,int Type>void evaluate(const string&prefix,const string&part){
 string name="path23/work/"+prefix+".int";
 ifstream f(name,ios::binary|ios::ate);assert(f);
 auto size=size_t(f.tellg());int N0=int(size/sizeof(Config));assert(N0>0&&size==N0*sizeof(Config));
 vector<Config> configs(N0);f.seekg(0);f.read((char*)configs.data(),size);assert(f);
 auto seq=files(part);vector<string>txt(seq.size());double st=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int l=0;l<int(seq.size());l++){
  auto m=seq[l];Source d(m,part);Forward base;base.init(d);vector<Measure> acc(N0+1);
  vector<Run<R,Type>> machines(N0);
  for(int k=0;k<N0;k++)machines[k].cfg=configs[k];
  int frame=0;long long valid=0;vector<uint64_t>obs(N0);
  auto dig=d.visit(base,[&](auto&u,const Event&e,const Side&s,int fr,int q,int y){
   if(fr!=frame){
    for(auto&r:machines)r.reset();
    if(frame)for(auto&a:acc)a.flush();
    frame=fr;
   }
   bool first=fr==1,ep=e.role==37;
   acc.back().post(q,y,first,ep);
   if(u.writing){for(int k=0;k<N0;k++)acc[k].post(q,y,first,ep);return;}
   valid++;
   int group=u.adapt.group(u.t);
   auto c=common(u,ep?256:e.u,u.edge.read(u.t,u.map)),h=hidden(u);
   int fine=(u.residue+32)>>6;
   for(int k=0;k<N0;k++){
    auto&r=machines[k];int p=r.row(group,u.record,fine,u.token&511,c,h,y);
    obs[k]+=p!=q;acc[k].post(p,y,first,ep);
   }
  });
  assert(dig==acc.back().digest&&frame==m.frames);
  ostringstream s;s<<setprecision(17);
  for(int k=0;k<=N0;k++){
   auto&v=acc[k];v.flush();
   s<<m.id<<','<<(k==N0?-1:k)<<','<<v.cost<<','<<v.first<<','<<v.ep<<','<<v.total<<','<<v.digest<<','<<valid<<','<<(k==N0?0:obs[k])<<'\n';
  }
  txt[l]=s.str();
  if(l%8==0)cerr<<m.id<<' '<<omp_get_wtime()-st<<endl;
 }
 string a="i,id,cost,first,ep,payload,digest,active,different\n";for(auto&s:txt)a+=s;
 p5::save5("path23/tables/"+prefix+"_r"+to_string(R)+"_"+to_string(Type)+"_"+part+".csv",a.data(),a.size());
}
int main(int argc,char**argv){
 setup();assert(argc>=3);string prefix=argv[1],part=argv[2];assert(part=="train"||part=="select");
 if(argc==3)evaluate<4,0>(prefix,part);
 else if(string(argv[3])=="2")evaluate<2,0>(prefix,part);
 else if(string(argv[3])=="1")evaluate<1,0>(prefix,part);
 else if(string(argv[3])=="8")evaluate<8,0>(prefix,part);
 else if(string(argv[3])=="one")evaluate<4,1>(prefix,part);
 else if(string(argv[3])=="slow")evaluate<4,2>(prefix,part);
 else if(string(argv[3])=="fast")evaluate<4,3>(prefix,part);
 else return 2;
}
