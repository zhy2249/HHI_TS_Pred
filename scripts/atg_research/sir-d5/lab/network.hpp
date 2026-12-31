#pragma once
#include "signals.hpp"
#ifndef WIDTH
#define WIDTH 32
#endif
constexpr int H=WIDTH,N=9300;
static_assert(H%8==0);
struct alignas(32) Vec{
 float a[H]{};
 float&operator[](int i){return a[i];}
 void add(const Vec&b){for(int i=0;i<H;i++)a[i]+=b.a[i];}
};
struct alignas(32) Parameter{
 Vec value,g,m,s;int stamp=0,round=0;
 void change(float lr,float decay=0){
  round++;float rate=lr*sqrt(1-pow(.995,round))/(1-pow(.92,round));
  for(int k=0;k<H;k++){
   float v=clamp(g[k],-120.f,120.f);
   m[k]=.92f*m[k]+.08f*v;s[k]=.995f*s[k]+.005f*v*v;
   value[k]=(1-decay)*value[k]+rate*m[k]/(sqrt(s[k])+.0001f);g[k]=0;
  }
 }
};
struct Cell{
 Vec h,read,gate,unit,inference;
 int obs[10],score[4],write[6],alpha[3];
 float d=0,grad=0;
};
struct Buffer{
 File file;
 int n=0;const Token*p;
 vector<pair<int,int>>spans;
 explicit Buffer(string path):file(path){
   n=file.size/sizeof(Token);p=(const Token*)file.start;assert(size_t(n)*sizeof(Token)==file.size);
   for(int i=0;i<n;i++){
    if(!i||p[i].seq!=p[i-1].seq)spans.push_back({i,0});
    spans.back().second++;
   }
 }
};
float prior5[512];
void setup5(){start5();for(int r=0;r<512;r++)prior5[r]=log((r+.5)/(511.5-r));}
inline int grade(int x){return (x>=-64)+(x>=-16)+(x>=-4)+(x>=0)+(x>=4)+(x>=16)+(x>=64);}
inline int sizecode(unsigned v){return !v?0:32-__builtin_clz(v);}
constexpr int SPL=3100;
struct Engine {
 vector<Parameter>x;Parameter recur[H];Vec h{};
 vector<int> touched;
 int stamp=1;
 Engine():x(N){
  mt19937 rg(7021);
  normal_distribution<float>n(0.f,1.f);
  for(int i=0;i<N;i++){
   float scale=i<SPL?.075f:(i<4700?.005f:i<7600?.12f:.1f);
   for(int j=0;j<H;j++)x[i].value[j]=n(rg)*scale;
  }
  for(int i=0;i<H;i++)for(int j=0;j<H;j++)recur[i].value[j]=n(rg)*(.65f/sqrtf(H))+(i==j?.2f:0);
 }
 void clear(){h=Vec();}
 template<int K>inline Vec sum(int(&a)[K]){
  Vec v=x[a[0]].value;
  for(int k=1;k<K;k++)v.add(x[a[k]].value);return v;
 }
 template<int K>inline void accum(int(&a)[K],const Vec&delta){
  for(int i:a){auto&r=x[i];r.g.add(delta);if(r.stamp!=stamp){r.stamp=stamp;touched.push_back(i);}}
 }
 // current symbol is unavailable at this point
 inline float predict(const Token&v,Cell&cell){
  int c=v.c,a=v.role,b=v.r,g=grade(b-v.u),sh=min(7,int(v.lw+v.lh)/2);
  int mode=min(3,int(v.mode)),plane=min(3,int(v.plane)),skip=min(2,int(v.skip)),age=min(15,int(v.already));
  auto&k=cell.obs;
  k[0]=c;k[1]=1363+a;k[2]=1401+b/8;k[3]=1465+g*16+v.u/32;
  k[4]=1593+(v.phase%16)*4+plane;k[5]=1657+sh*16+min(15,int(v.depth));
  k[6]=1785+mode*12+skip*4+min(int(v.merge),3);
  k[7]=1833+v.earlier*8+min(7,int(v.run));k[8]=2137+(v.word&15)*8+age%8;
  k[9]=2265+age*16+(v.prefix&15);
  auto &f=cell.score;f[0]=3100+c;f[1]=4463+a;f[2]=4501+b/16;f[3]=4533+g;
  auto code=sum(k);cell.read=sum(f);cell.h=h;float d=0;
  for(int i=0;i<H;i++){
   float v0=h[i]+code[i];
   float u=v0/sqrtf(1+v0*v0);
   cell.inference[i]=u;d+=cell.read[i]*u;
  }
  return cell.d=d;
 }
 inline void commit(const Token&v,Cell&cell){
  int a=v.role,y=v.y,b=v.r,c=v.c;
  auto&w=cell.write;w[0]=4700+c;w[1]=6063+2*a+y;w[2]=6139+2*(b/16)+y;w[3]=6203+2*grade(b-v.u)+y;
  w[4]=6219+2*(v.phase%16)+y;w[5]=6251+2*((v.word&15)*8+min(7,int(v.already)))+y;
  auto&g=cell.alpha;g[0]=7600+c;g[1]=8963+2*a+y;g[2]=9039+2*(b/16)+y;
  auto in=sum(w);auto gt=sum(g);
  for(int i=0;i<H;i++){
   float z=h[i];auto &R=recur[i].value;
   for(int j=0;j<H;j++)in[j]+=z*R[j];
  }
  for(int i=0;i<H;i++){
   float v0=in[i],gr=gt[i]+((i%4)*.6f-1.45f);
   float accept=.5f+.5f*gr/sqrtf(1+gr*gr);
   float next=v0/sqrtf(1+v0*v0);
   cell.unit[i]=next;cell.gate[i]=accept;h[i]+=accept*(next-h[i]);
  }
 }
 void back(Cell&c,Vec&adj){
  Vec obs,rd,unit,gate,z;
  for(int i=0;i<H;i++){
   float u=c.inference[i],h0=c.h[i],v=c.unit[i],q=c.gate[i],g=2*q-1;
   float aux=max(0.f,1-u*u);obs[i]=c.grad*c.read[i]*aux*sqrtf(aux);rd[i]=c.grad*u;
   aux=max(0.f,1-v*v);unit[i]=adj[i]*q*aux*sqrtf(aux);
   aux=max(0.f,1-g*g);gate[i]=.5f*adj[i]*(v-h0)*aux*sqrtf(aux);
   z[i]=obs[i]+(1-q)*adj[i];
  }
  accum(c.obs,obs);accum(c.score,rd);accum(c.write,unit);accum(c.alpha,gate);
  for(int i=0;i<H;i++){
   float dot=0,q=c.h[i];auto&r=recur[i];
   for(int j=0;j<H;j++){dot+=r.value[j]*unit[j];r.g[j]+=q*unit[j];}
   adj[i]=clamp(z[i]+dot,-4.f,4.f);
  }
 }
 void step(float scale){
  for(int j:touched)x[j].change(scale*((j<SPL||j>=4700)?1.f:.38f),.00008f);
  touched.clear();stamp++;for(auto&r:recur)r.change(.52f*scale,.0004f);
 }
 void train(const Token*v,int len,int burn,float weight){
  Cell cell[160];clear();
  for(int i=0;i<len;i++){
   float d=predict(v[i],cell[i]);
   float l0=v[i].role==37?0:prior5[v[i].r];
   if(i>=burn)cell[i].grad=weight*(v[i].y-1.f/(1.f+expf(-clamp(l0+d,-12.f,12.f))));
   commit(v[i],cell[i]);
  }
  Vec grad{};
  for(int k=len-1;k>=0;k--)back(cell[k],grad);
 }
 void store(const string&name){
  ofstream out("models/"+name+".net",ios::binary);
  for(auto&v:x)out.write((char*)&v.value,sizeof(Vec));
  for(auto&v:recur)out.write((char*)&v.value,sizeof(Vec));
  assert(out);
 }
 void load(const string&name){
  ifstream f("models/"+name+".net",ios::binary);
  for(auto&v:x)f.read((char*)&v.value,sizeof(Vec));
  for(auto&v:recur)f.read((char*)&v.value,sizeof(Vec));
  assert(f&&f.peek()==EOF);
 }
};
inline int finalrow(int q,float s){
 int n=clamp(int(lroundf(s*(16.f/logf(2.f)))),-48,48);
 return odds(q,n);
}

