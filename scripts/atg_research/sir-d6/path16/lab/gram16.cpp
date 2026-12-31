#include "observe16.hpp"
using namespace joint16;
struct Fit{
 int n=0;uint64_t rows=0;vector<double>w,b,g,g0,count;vector<uint64_t>hist;
 void init(int k){
  n=width[k]*64;w.resize(n*n);b.resize(n);g.resize(n);g0.resize(n);count.resize(n);hist.resize(width[k]*4,0);
 }
 inline void add(int group,int key,const U*a,int y,int q,int orig,const Teacher&p){
  rows++;
  int address[30],sign[30],len=0,start=p.start[group];
  for(int k=0;k<width[group];k++){
   if(a[k]==255)continue;
   int id=64*k+a[k],sg=p.rows[start+k].m[key];hist[4*k+key]++;count[id]++;
   if(!sg)continue;
   address[len]=id;sign[len]=sg;len++;
  }
  double z=prob4(q),t=prob4(orig);
  double h=z*(1.-z),u=t*(1.-t),grad=(y-z)*invUnit,r=(y-t)*invUnit;
  for(int i=0;i<len;i++){
   int j=address[i],s=sign[i];b[j]+=u*s*s;g[j]+=grad*s;g0[j]+=r*s;
   double v=h*s;double*d=w.data()+n*j;
   for(int k=0;k<=i;k++)d[address[k]]+=sign[k]*v;
  }
 }
 void merge(const Fit&v){
  auto sum=[](auto&d,auto const&a){for(size_t j=0;j<a.size();j++)d[j]+=a[j];};
  rows+=v.rows;sum(w,v.w);sum(g,v.g);sum(g0,v.g0);sum(b,v.b);sum(count,v.count);sum(hist,v.hist);
 }
 void store(string stem)const{
  ofstream f(stem,ios::binary);auto save=[&](const auto&v){if(!v.empty())f.write((char*)v.data(),v.size()*8);};
  f.write((char*)&rows,8);save(hist);save(count);save(b);save(g);save(g0);
  for(int i=0;i<n;i++)f.write((char*)(w.data()+n*i),(i+1)*8);
  f.close();assert(f);int fd=open(stem.c_str(),O_RDONLY);assert(fd>=0&&!fsync(fd)&&!close(fd));
 }
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 setup();Teacher teacher;teacher.load("../sir-d5/meta/teacher.txt");Fit data[2][20];
 auto a=files(part);vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int b=0;b<2;b++){
  for(int g=0;g<20;g++)data[b][g].init(g);
  Small15 p;p.prepare(".");
  for(size_t j=b;j<a.size();j+=2){
   auto&m=a[j];Batch d(m,part);double cost=0,nominal=0;int n=0;
   auto h=d.visit(p,[](auto&,int,int,const U*){},[&](int g,int t,const U*k,int y,int q,int r,const Event&e,const auto&){
    cost+=price[q][y];
    if(g==20){nominal+=1;return;}
    assert(r==prior16::predict(e.u,teacher.sum(g,t,k)));
    n++;data[b][g].add(g,t,k,y,q,r,teacher);nominal+=price[r][y];
   });
   assert(n==m.n);
   ostringstream f;f<<setprecision(16)<<m.id<<','<<n<<','<<d.x.n<<','<<h<<','<<cost<<','<<nominal<<'\n';txt[j]=f.str();
   if(j%8==0)cerr<<j<<' '<<clock()/1e6<<endl;
  }
 }
 for(int g=0;g<20;g++){data[0][g].merge(data[1][g]);data[0][g].store("path16/work/"+part+to_string(g)+".gram");}
 string v="i,regular,n,digest,arc384,base\n";for(auto&q:txt)v+=q;
 save("metric_"+part,v);
}
