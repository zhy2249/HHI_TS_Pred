#include "moreio16.hpp"
using namespace joint16;
struct Model16{
 int16_t weight[354][64]{};
 string name;
 void load(string tag,const Teacher&t){
  name=tag;
  if(tag=="ref"){
   for(int r=0;r<354;r++)for(int j=0;j<64;j++)weight[r][j]=t.rows[r].w[j];
   return;
  }
  ifstream f("path16/work/"+tag+".data",ios::binary);assert(f);
  for(auto&k:weight)for(auto&v:k)v=int8_t(f.get());
  assert(f&&f.peek()==EOF);
 }
 inline int eval(const Teacher&teacher,int g,int t,const U*a)const{
  int s=0;
  for(int j=teacher.start[g],k=0;j<teacher.start[g+1];j++,k++){
   if(a[k]==255)continue;
   auto&w=teacher.rows[j];s+=w.bias+w.m[t]*int(weight[j][a[k]]);
  }
  return s;
 }
};
void test(const Batch&d,const Teacher&teacher,const Model16&key,int mode,ostream&out){
 Small15 p;p.prepare(".");p.kind=mode;double full=0,base=0,ep=0;int total=0,moved=0;double fees[38]{};
 auto h=d.visit(p,[&](Event&e,int g,int t,const U*a){
  int score=key.eval(teacher,g,t,a);p.amount=score;int q=prior16::predict(e.u,score);
  int du=clamp((clamp(score,-192,192)+2)>>2,-48,48),u=e.u;
  if(mode&16){
   int x=2*u+1;
   // Quadratic Taylor surrogate for direction classification. Accurate reference still used for charging.
   int v=x*(1024-x);
   int dl=du*355;
   int s1=int((int64_t(v)*dl+(1<<23))>>24);
   int s2=int((int64_t(s1)*dl*(512-x)+(1<<22))>>23);
   q=clamp(u+s1+s2,0,511);
   if(mode&128){
    int term=dl*dl;
    // third and fourth order terms, using Q14 for the probability
    int third=int((int64_t(s1)*term*(1048576-6*v)+(3LL<<46))/(6LL<<46));
    // Signed nearest; here the error is only used for coarse classification.
    if(s1*(1048576-6*v)<0)third=int((int64_t(s1)*term*(1048576-6*v)-(3LL<<46))/(6LL<<46));
    q=clamp(u+s1+s2+third,0,511);
   }
   if((mode&256)&&abs(du)>10)q=prior16::predict(e.u,score);
  }
  if(mode&32)q=clamp(e10::parallel(u,du*4),0,511);
  moved+=e.r!=q;total++;e.r=q;
 },[&](int g,int t,const U*a,int y,int q,int r,const Event&e,const Small15&u){
  double v=price[q][y];full+=v;fees[e.role]+=v;
  if(g==20)ep+=v;
  base+=g==20?1:price[e.r][y];
 });
 out<<d.m.id<<','<<key.name<<'_'<<mode<<','<<total<<','<<moved<<','<<full<<','<<base<<','<<ep<<','<<h;
 for(auto x:fees)out<<','<<x;out<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc>=3);Teacher t;t.load("../sir-d5/meta/teacher.txt");
 string file=argv[1];vector<Model16>m(argc-2);for(int i=2;i<argc;i++)m[i-2].load(argv[i],t);
 auto a=files("select");vector<string>rows(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(a.size());i++){
  Batch d(a[i],"select");ostringstream z;z<<setprecision(16);for(auto&key:m)for(int n:{0,68,69,70,71,79,87,215,343,471})test(d,t,key,n,z);
  rows[i]=z.str();cerr<<i<<' '<<a[i].id<<endl;
 }
 string data="i,model,n,changed,bits,base,ep,digest";
 for(int k=0;k<38;k++)data+=",t"+to_string(k);
 data+="\n";for(auto&v:rows)data+=v;save(file,data);
}
