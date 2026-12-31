#define main unused_grid
#include "grids.cpp"
#undef main
struct Rho {
 int r=0,s=0,d=0,m=0,b[128]{};
 int apply(const Cost&x,int z)const{int raw=x.raw;if(m<0)return 0;if(m>1){int key=m-2;int a=x.a[key/6];assert(a<64);int t=(raw>>7)*2+((a>>(key%6))&1);return b[2*t]+((b[2*t+1]*clamp(z,-64,64)+32)>>6);}
  const auto p=raw>>(9-r);
  if(m==1)return b[2*p]+((b[2*p+1]*clamp(z,-64,64)+32)>>6);
  int i=clamp((z>>d)+(1<<(s-1)),0,(1<<s)-1);
  return b[(p<<s)+i];
 }
};
struct Correction{
 string name;
 Rho cell[20][12];
 void init(string nm){
  name=nm;int g,t;ifstream f("work/"+name+".coef");assert(f);
  while(f>>g>>t){
   auto&a=cell[g][t];f>>a.r>>a.s>>a.d>>a.m;
   int n=a.m<0?0:a.m?2<<a.r:1<<(a.r+a.s);
   for(int i=0;i<n;i++)f>>a.b[i];assert(f);
  }
 }
};
int main(int argc,char**argv){
 base0();tags();
 char src=argv[1][0];ofstream out("tables/"+string(argv[2])+".csv");out<<setprecision(16)<<"model,group,cid,cfg,n,pop,base,old,cost,kl,equal,res_old,res_new\n";
 map<string,vector<Correction>>list;
 for(int i=3;i<argc;i++){string nm=argv[i];Correction a;a.init(nm);list[nm.substr(0,nm.find('-'))].push_back(a);}
 for(int g:{7,19,6,3,5,4})for(auto&[nm,tests]:list){
  ReadoutD3 a;a.init(nm);assert(a.cnt[g]);int len=4+width[g];File f(string("work/")+src+to_string(g)+".data");
  for(auto&q:parts(src,g)){
   auto*p=f.next(q.n*len);if(src=='b'&&q.train)continue;
   vector<Summary>u(tests.size());
   for(int i=0;i<q.n;i++){
    Cost x(p+len*i);int id=code(x,g),old=row(x.raw,x.old),z=a.apply(x,g);
    assert(x.t==roster[g][id].t);
    for(size_t j=0;j<tests.size();j++){
     int v=row(x.raw,z+tests[j].cell[g][id].apply(x,z));u[j].add(x,old,v,q.weight[x.t]);
    }
   }
   for(size_t j=0;j<tests.size();j++)u[j].write(out,tests[j].name,g,q.id,q.ra);
  }
  assert(f.end());
 }
}
