#pragma once
// Reading a table of labeled observations only. No bitstream operations.
#include <bits/stdc++.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
#define CM_TRAINER 1
#include "../meta/E10Probability.h"
#include "../meta/family.h"
struct File {
 size_t size,pos=0;
 const unsigned char *start;
 explicit File(string p){
  int fd=open(p.c_str(),O_RDONLY);if(fd<0)throw runtime_error(p);
  struct stat st;int r=fstat(fd,&st);assert(!r&&st.st_size>=0);size=st.st_size;
  start=size?(const unsigned char*)mmap(nullptr,size,PROT_READ,MAP_PRIVATE,fd,0):nullptr;
  assert(start!=MAP_FAILED);close(fd);if(size)madvise((void*)start,size,MADV_SEQUENTIAL);
 }
 const unsigned char* next(size_t k){assert(k+pos<=size);pos+=k;return start+pos-k;}
 unsigned byte(){return *next(1);}
 bool end()const{return pos==size;}
 ~File(){if(size)munmap((void*)start,size);}
};
using U=uint8_t;
struct Token{uint16_t c,u,r,w;U y,role,phase,plane,lw,lh,depth,mode,skip,merge,prior,earlier,run,ones,last,word,tail,prefix,already,history,index1,seq;};
static_assert(sizeof(Token)==30);
struct Rich{U geo,sp,fr,occupied,shape,quality,split,legal,route,loc,recency,vol;};
struct Token2:Token{Rich rich;};
static_assert(sizeof(Token2)==42);

static double price[2][512];
static uint16_t probs[97][512];
inline int odds(int base,int delta){return probs[clamp(delta+48,0,96)][base];}
inline double paid(int y,int row){return price[y][row];}
void baseCost(){
 for(int r=0;r<512;r++){
  price[1][r]=-log2((2.*r+1)/1024);price[0][r]=-log2((1023.-2*r)/1024);
  for(int x=0;x<97;x++)probs[x][r]=e10::oddsRow(r,x);
 }
}
#ifndef WIDTH
#define WIDTH 32
#endif
constexpr int H=WIDTH,N=28648;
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
constexpr int widths[21]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0,0};
constexpr int jumps[21]={0,30,56,86,112,134,156,0,0,166,188,0,0,206,214,0,0,0,0,0,0};
inline int typ(const Token2&v){return v.role==37?20:st2::family[v.c];}
struct Cell{
 int extra[30],used=0;Vec context;
 Vec h,read,gate,unit,inference;
 int obs[22],score[5],write[8],alpha[5];
 float d=0,grad=0;
};
struct Buffer{
 File file;File addr;vector<uint32_t>off;
 int n=0;const Token2*p;
 vector<pair<int,int>>spans;
 explicit Buffer(string path):file(path),addr(path.substr(0,path.size()-5)+".extra"){
   n=file.size/sizeof(Token2);p=(const Token2*)file.start;assert(size_t(n)*sizeof(Token2)==file.size);
   uint32_t offset=0;off.reserve(n);
   for(int i=0;i<n;i++){
    off.push_back(offset);offset+=widths[typ(p[i])];
    if(!i||p[i].seq!=p[i-1].seq)spans.push_back({i,0});
    spans.back().second++;
   }
   assert(offset==addr.size);
 }
};
float prior5[512];
void setup5(){baseCost();for(int r=0;r<512;r++)prior5[r]=log((r+.5)/(511.5-r));}
inline int grade(int x){return (x>=-64)+(x>=-16)+(x>=-4)+(x>=0)+(x>=4)+(x>=16)+(x>=64);}
inline int sizecode(unsigned v){return !v?0:32-__builtin_clz(v);}
constexpr int SPL=3100;
struct Engine {
 const U*streamAd=nullptr;const Buffer*data=nullptr;vector<Parameter>x;Parameter recur[H],gateRec[H];Vec h{};
 vector<int> touched;
 int stamp=1;
 const bool direct;
 explicit Engine(bool raw):x(N),direct(raw){
  mt19937 rg(7021);
  normal_distribution<float>n(0.f,1.f);
  for(int i=0;i<N;i++){
   float scale=i<SPL?.065f:(i<4700?.004f:i<7600?.10f:i<9300?.08f:i<10132?.04f:.09f);
   for(int j=0;j<H;j++)x[i].value[j]=i>=13800?0.f:n(rg)*scale;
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
 inline float predict(const Token2&v,Cell&cell){
  int c=v.c,a=v.role,b=(direct?v.u:v.r),g=grade(b-v.u),sh=min(7,int(v.lw+v.lh)/2);
  int mode=min(3,int(v.mode)),plane=min(3,int(v.plane)),skip=min(2,int(v.skip)),age=min(15,int(v.already));
  auto&k=cell.obs;
  k[0]=c;k[1]=1363+a;k[2]=1401+b/8;k[3]=1465+g*16+v.u/32;
  k[4]=1593+(v.phase%16)*4+plane;k[5]=1657+sh*16+min(15,int(v.depth));
  k[6]=1785+mode*12+skip*4+min(int(v.merge),3);
  k[7]=1833+v.earlier*8+min(7,int(v.run));k[8]=2137+(v.word&15)*8+age%8;
  k[9]=2265+age*16+(v.prefix&15);
  auto&q=v.rich;
  k[10]=9300+q.geo;k[11]=9428+q.sp;k[12]=9492+q.fr;k[13]=9556+q.occupied;
  k[14]=9620+q.shape;k[15]=9684+q.quality;k[16]=9748+q.split;k[17]=9812+q.legal;
  k[18]=9876+q.route;k[19]=9940+q.loc;k[20]=10004+q.recency;k[21]=10068+q.vol;
  auto &f=cell.score;f[4]=4541+q.quality;f[0]=3100+c;f[1]=4463+a;f[2]=4501+b/16;f[3]=4533+g;
  const U*ad=streamAd?streamAd:data->addr.start+data->off[&v-data->p];
  int group=typ(v);cell.used=0;cell.context=Vec{};
  for(int b0=0;b0<widths[group];b0++)if(ad[b0]!=255){
   assert(ad[b0]<64);
   int key=13800+64*(jumps[group]+b0)+ad[b0];
   cell.extra[cell.used++]=key;cell.context.add(x[key].value);
  }
  auto code=sum(k);cell.read=sum(f);cell.h=h;float d=0;
  for(int i=0;i<H;i++){
   float v0=h[i]+code[i]+cell.context[i]*.45f;
   float u=v0/sqrtf(1+v0*v0);
   cell.inference[i]=u;d+=cell.read[i]*u;
  }
  return cell.d=d;
 }
 inline void commit(const Token2&v,Cell&cell){
  int a=v.role,y=v.y,b=(direct?v.u:v.r),c=v.c;
  auto&w=cell.write;w[0]=4700+c;w[1]=6063+2*a+y;w[2]=6139+2*(b/16)+y;w[3]=6203+2*grade(b-v.u)+y;
  w[4]=6219+2*(v.phase%16)+y;w[5]=6251+2*((v.word&15)*8+min(7,int(v.already)))+y;
  w[6]=10132+c*2+y;w[7]=12858+2*v.rich.geo+y;
  auto&g=cell.alpha;g[3]=13114+v.rich.quality;g[4]=13178+v.rich.loc;g[0]=7600+c;g[1]=8963+2*a+y;g[2]=9039+2*(b/16)+y;
  auto in=sum(w);auto gt=sum(g);
  for(int i=0;i<H;i++){
   in[i]+=.45f*cell.context[i];float z=h[i];auto &R=recur[i].value;
   for(int j=0;j<H;j++)in[j]+=z*R[j];
#ifdef CONTEXTGATE
   auto&rr=gateRec[i].value;
   for(int j=0;j<H;j++)gt[j]+=z*rr[j];
#endif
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
  Vec shifted;
  for(int i=0;i<H;i++)shifted[i]=.45f*(unit[i]+obs[i]);
  for(int j=0;j<c.used;j++){int v=c.extra[j];auto&r=x[v];r.g.add(shifted);if(r.stamp!=stamp){r.stamp=stamp;touched.push_back(v);}}
  accum(c.obs,obs);accum(c.score,rd);accum(c.write,unit);accum(c.alpha,gate);
  for(int i=0;i<H;i++){
   float dot=0,q=c.h[i];auto&r=recur[i];
   for(int j=0;j<H;j++){dot+=r.value[j]*unit[j];r.g[j]+=q*unit[j];}
#ifdef CONTEXTGATE
   auto &r2=gateRec[i];
   for(int j=0;j<H;j++){dot+=r2.value[j]*gate[j];r2.g[j]+=q*gate[j];}
#endif
   adj[i]=clamp(z[i]+dot,-4.f,4.f);
  }
 }
 void step(float scale){
  for(int j:touched)x[j].change(scale*(j>=13800?.45f:1.f)*((j<SPL||j>=4700)?1.f:.38f),.00008f);
  touched.clear();stamp++;
#ifdef CONTEXTGATE
  for(auto&r:gateRec)r.change(.42f*scale,.0005f);
#endif
  for(auto&r:recur)r.change(.52f*scale,.0004f);
 }
 void train(const Token2*v,int len,int burn,float weight){
  Cell cell[160];clear();
  for(int i=0;i<len;i++){
   float d=predict(v[i],cell[i]);if(streamAd)streamAd+=widths[typ(v[i])];
   float l0=v[i].role==37?0:prior5[direct?v[i].u:v[i].r];
   if(i>=burn)cell[i].grad=weight*(v[i].y-1.f/(1.f+expf(-clamp(l0+d,-12.f,12.f))));
   commit(v[i],cell[i]);
  }
  Vec grad{};
  for(int k=len-1;k>=0;k--)back(cell[k],grad);
 }
 void store(const string&name){
  ofstream out("models/"+name+".net",ios::binary);
  for(auto&v:x){Vec empty{};out.write((char*)(v.round?&v.value:&empty),sizeof(Vec));}
  for(auto&v:recur)out.write((char*)&v.value,sizeof(Vec));
#ifdef CONTEXTGATE
  for(auto&v:gateRec)out.write((char*)&v.value,sizeof(Vec));
#endif
  assert(out);
 }
 void load(const string&name){
  ifstream f("models/"+name+".net",ios::binary);
  for(auto&v:x)f.read((char*)&v.value,sizeof(Vec));
  for(auto&v:recur)f.read((char*)&v.value,sizeof(Vec));
#ifdef CONTEXTGATE
  for(auto&v:gateRec)f.read((char*)&v.value,sizeof(Vec));
#endif
  assert(f&&f.peek()==EOF);
 }
};
inline int finalrow(int q,float s){
 int n=clamp(int(lroundf(s*(16.f/logf(2.f)))),-48,48);
 return odds(q,n);
}

