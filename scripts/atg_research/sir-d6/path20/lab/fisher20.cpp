#include "observer20.hpp"
using namespace probe20;
namespace correction20{
struct Cell{
 int n,start,len;vector<double>H,G;
 void init(int g,const prior16::Teacher&t,const uint16_t*map){
  start=t.start[g];len=prior16::width[g];
  n=len?*max_element(map+64*start,map+64*(start+len))+1:0;
  assert(n<1800);
  H.assign(n*n,0);G.assign(n,0);
 }
 void add(const U*a,int s,int role,const prior16::Teacher&t,const uint16_t*map,int y,int q){
  int index[30],sign[30],k=0;
  for(int i=0;i<len;i++){
   int m=t.rows[start+i].m[s];if(a[i]==255||!m)continue;
   index[k]=map[64*(start+i)+a[i]];sign[k]=m;k++;
  }
  double z=prob4(q),var=z*(1.-z),grad=64./M_LN2*(y-z);
  for(int i=0;i<k;i++){
   int j=index[i];G[j]+=sign[i]*grad;double u=var*sign[i];
   auto*dst=H.data()+j*n;
   for(int h=0;h<=i;h++)dst[index[h]]+=sign[h]*u;
  }
 }
 void save(const string&name,const Cell&b){
  if(!n)return;
  vector<double>a(n+n*(n+1)/2);
  for(int i=0;i<n;i++){
   a[i]=G[i]+b.G[i];for(int j=0;j<=i;j++)a[n+i*(i+1)/2+j]=H[i*n+j]+b.H[i*n+j];
  }
  p5::save5(name,a.data(),a.size()*sizeof(double));
 }
};
}
int main(){
 setup();prior16::Teacher t;t.load("../sir-d5/meta/teacher.txt");
 uint16_t map[354*64];
 ifstream kp("path20/work/index.u16",ios::binary);kp.read((char*)map,sizeof map);assert(kp&&kp.peek()==EOF);
 correction20::Cell B[2][20];auto all=files("train");vector<string>txt(all.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int lane=0;lane<2;lane++){
  for(int g=0;g<20;g++)B[lane][g].init(g,t,map);
  direct18::Wave p;p.prepare(".");
  for(int i=lane;i<int(all.size());i+=2){
   auto&m=all[i];Study d(m,"train");run16::Tape tx;tx.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
   size_t j=0;int n=0;
   auto hash=d.visit(p,[&](auto&u,const Event&e,const Side&,int,int q,int y){
    auto k=j++;if(e.role==37)return;
    int g=st2::family[e.c],sub=prior16::task(g,e.role);
    const U*a=(prior16::obtain[g]?tx.data->extra:tx.data->kept).v.data()+tx.offset[k];
    B[lane][g].add(a,sub,e.role,t,map,y,q);n++;
   });
   assert(n==m.n&&j==d.x.n);
   txt[i]=to_string(m.id)+","+to_string(n)+","+to_string(hash)+"\n";if(i%10==0)cerr<<i<<endl;
  }
 }
 for(int g=0;g<20;g++)B[0][g].save("path20/work/gram"+to_string(g)+".sum",B[1][g]);
 string s="i,n,hash\n";for(auto&q:txt)s+=q;
 keep("gradient",s);
}
