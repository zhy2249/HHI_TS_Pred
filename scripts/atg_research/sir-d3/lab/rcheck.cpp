#define main unused_grid
#include "grids.cpp"
#undef main
struct Compact{
 int k=0,key[128]{},val[128]{},shift=0,bias=0;
 int apply(const Cost&x,bool sel=false)const{
  int s=0;
  for(int t=0;t<k;t++){int i=key[t],v=x.a[i/6];assert(v<64);s+=val[t]*(v>>(i%6)&1);}
  return bias+s*(1<<shift);
 }
};
struct Point{
 Compact header;Compact row[32];int count=0;
 void load(istream&f){
  f>>header.k;assert(header.k<=5);
  for(int k=0;k<header.k;k++){f>>header.key[k];header.val[k]=1<<k;}
  for(int k=0;k<(1<<header.k);k++){
   auto&v=row[k];f>>v.bias>>v.shift>>v.k;assert(v.k<128);
   for(int j=0;j<v.k;j++)f>>v.key[j]>>v.val[j];
  }
  assert(f);count++;
 }
};
struct Router{
 string name;Point p[20][10];
 void start(string t){
  name=t;ifstream f("work/"+name+".tree");int g,k;
  while(f>>g>>k)p[g][k].load(f);
 }
};
int main(int argc,char**argv){
 base0();tags();ofstream out("tables/router.csv");
 out<<setprecision(16)<<"model,group,cid,cfg,n,pop,base,old,cost,kl,equal,res_old,res_new\n";
 ofstream cnt("tables/router_counts.csv");cnt<<"model,group,cid,mode,code,calls\n";
 vector<Router>models(argc-1);
 for(int j=1;j<argc;j++)models[j-1].start(argv[j]);
 for(int g:{7,19,6,3,5,4}){
  int len=4+width[g];File f(string("work/v")+to_string(g)+".data");
  for(auto&q:parts('v',g)){
   auto*start=f.next(q.n*len);
   for(auto&m:models){
    Summary acc;int codes[10][32]{};
    for(int i=0;i<q.n;i++){
     Cost x(start+i*len);int old=row(x.raw,x.old),id=code(x,g);auto&u=m.p[g][id];assert(u.count==1);
     int key=u.header.apply(x);codes[id][key]++;
     acc.add(x,old,row(x.raw,u.row[key].apply(x)),1);
    }
    for(int k=0;k<10;k++)for(int j=0;j<32;j++)if(codes[k][j])cnt<<m.name<<','<<g<<','<<q.id<<','<<k<<','<<j<<','<<codes[k][j]<<'\n';
    acc.write(out,m.name,g,q.id,q.ra);
   }
  }assert(f.end());
 }
}
