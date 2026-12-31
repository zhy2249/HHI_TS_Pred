#include "project.hpp"
struct ReadoutD3 {
 string name;int w[20][32][64]{},cnt[20]{};
 void init(const string&t){
  name=t;ifstream f("work/"+name+".values");int g,j;
  while(f>>g>>j){
   assert(j==cnt[g]++);for(auto&k:w[g][j])f>>k;assert(f);
  }
 }
 inline int apply(const Cost&x,int g)const{
  int sum=0;
  for(int k=0;k<width[g];k++)if(x.a[k]!=255){auto&v=rule[g][k];sum+=v.bias+v.m[x.t]*w[g][k][x.a[k]];}
  return sum;
 }
};
struct Summary{
 int n=0;double w=0,base=0,old=0,cost=0,kl=0,equal=0,q0=0,q1=0;
 void add(const Cost&x,int original,int v,double wt){
  double p0=(original+.5)/512;
  n++;w+=wt;base+=wt*entropy[x.raw][x.truth];old+=wt*entropy[original][x.truth];
  cost+=wt*entropy[v][x.truth];
  kl+=wt*((1-p0)*(entropy[v][0]-entropy[original][0])+p0*(entropy[v][1]-entropy[original][1]));
  equal+=wt*(v==original);
  q0+=wt*(x.truth-p0);q1+=wt*(x.truth-(v+.5)/512);
 }
 void write(ostream&out,string a,int g,int i,int r){
  out<<a<<','<<g<<','<<i<<','<<r<<','<<n<<','<<w<<','<<base<<','<<old<<','<<cost<<','<<kl<<','<<equal<<','<<q0<<','<<q1<<'\n';
 }
};
int main(int argc,char**argv){
 base0();
 char src=argv[1][0];ofstream out("tables/"+string(argv[2])+".csv");out<<setprecision(16)<<"model,group,cid,cfg,n,pop,base,old,cost,kl,equal,res_old,res_new\n";
 vector<ReadoutD3> all(argc-3);for(int i=0;i<argc-3;i++)all[i].init(argv[3+i]);
 for(int g=0;g<20;g++)if(all[0].cnt[g]){
  for(auto&a:all)assert(a.cnt[g]==width[g]);
  File f(string("work/")+src+to_string(g)+".data");int len=width[g]+4;
  auto z=parts(src,g);
  for(auto&q:z){
   auto*p=f.next(len*q.n);
   if(src=='b'&&q.train)continue;
   for(auto&a:all){
    Summary tmp;
    for(int j=0;j<q.n;j++){
     Cost x(p+len*j);
     int old=row(x.raw,x.old),val=row(x.raw,a.apply(x,g));if(a.name=="tI_F8")assert(val==old&&verify0(x,g));
     tmp.add(x,old,val,q.weight[x.t]);
    }
    tmp.write(out,a.name,g,q.id,q.ra);
   }
  }
  assert(f.end());
 }
 return 0;
}
