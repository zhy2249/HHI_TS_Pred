#include "extra.hpp"
struct Stat{int n[3][2]{};};
struct Target{unsigned short line;U n,j,part,rice,ri,site,prev,phase,pl,grp,qp,age,word,pos,y;};
constexpr int K=10;
const char*names[K]={"site","step","length","rice","order","prev","phase","cl","word","typed"};
inline void keys(const Target&v,unsigned(&k)[K]){
 unsigned line=v.line;unsigned j=min(8,int(v.j));unsigned p=min(10,int(v.ri));unsigned r=min(6,int(v.rice));
 k[0]=line;
 k[1]=(line*3+v.part)*12+(v.part==1?p:j);
 k[2]=(line*3+v.part)*144+(v.part==1?p:min(10,int(v.n))*12+j);
 k[3]=k[1]*8+r;
 k[4]=k[3]*8+min(7,int(v.n)-v.j);
 k[5]=k[3]*64+v.prev;
 k[6]=k[3]*64+(v.phase%16)*4+min(3,int(v.pl));
 k[7]=k[3]*16+v.qp/4;
 k[8]=k[3]*16+(v.word&15);
 k[9]=k[3]*256+min(7,v.n-v.j)*32+min(15,int(v.age))*2+unsigned(v.pos>0);
}
long double entropy(double a,double b){
 double n=a+b;if(!a||!b)return 0;
 return -a*log2(a/n)-b*log2(b/n);
}
int main(){
 vector<Target>cache;cache.reserve(25000000);
 unordered_map<unsigned,Stat>hist[K];
 ifstream f("work/train.txt");Meta m;
 struct Id{int i,k,pos,n;};vector<Id>refs;
 while(m.next(f)){
  Input z(m);Extra s(m);
  Id ref{m.id,fold(m.seq),int(cache.size()),m.ep};refs.push_back(ref);
  for(int i=0;i<int(z.n);i++){
   auto&e=z[i];if(e.role!=37)continue;
   auto&x=s[i];auto*u=x.val;
   assert(u[0]>u[1]&&u[2]<3&&e.earlier<38);
   Target v{x.line,u[0],u[1],u[2],u[3],u[4],U(epkind(x.line)),e.earlier,e.phase,e.plane,e.index1,e.extra.quality,e.already,e.prefix,e.last,e.y};
   unsigned a[K];keys(v,a);cache.push_back(v);
   for(int k=0;k<K;k++)hist[k][a[k]].n[ref.k][e.y]++;
  }
  assert(int(cache.size())==ref.pos+ref.n);
 }
 ofstream out("tables/ep.csv");out<<setprecision(16)<<"i,category,n,ones";
 for(auto&x:names)out<<','<<x;
 out<<'\n';
 for(auto&id:refs){
  double bits[12][K]{};int sums[12]{},ones[12]{};
  for(int t=0;t<id.n;t++){
   auto&z=cache[id.pos+t];unsigned keys0[K];keys(z,keys0);
   int h=z.site;sums[h]++;ones[h]+=z.y;
   for(int k=0;k<K;k++){
    auto&v=hist[k].at(keys0[k]);double a=4,b=4;
    for(int j=0;j<3;j++)if(j!=id.k){a+=v.n[j][0];b+=v.n[j][1];}
    int u=clamp(int(b*512/(a+b)),0,511);
    double p=a==b?.5:(u+.5)/512.;
    bits[h][k]+=1+log2(z.y?p:1-p);
   }
  }
  for(int h=0;h<12;h++){
   out<<id.i<<','<<h<<','<<sums[h]<<','<<ones[h];
   for(auto b:bits[h])out<<','<<b;
   out<<'\n';
  }
 }
 for(int k=0;k<K;k++)cout<<names[k]<<" "<<hist[k].size()<<endl;
}
