#include "flex30.hpp"
#include "merge29.hpp"
namespace delta30{
constexpr int clip30(int d){return d< -128?-128:d>127?127:d;}
struct Bundle {
 string name;Matrix mat;int mask,version,news;int8_t extra[37][3][8];
 step28::Record<8,true> r[K];int8_t gate[K][8];
 int8_t term[words][8];int scale;
 int overflow=0,active=0;
 void init(string input,int step){
  name=input;scale=step;
  if(input=="Start"){mask=version=news=0;mat.init();}
  else{
   int epoch;assert(sscanf(name.c_str(),"G%dr%dm%de%d",&version,&news,&mask,&epoch)==4);
   ifstream f(prefix+name+".f32",ios::binary);f.read((char*)&mat,sizeof mat);assert(f&&f.peek()==EOF);
  }
  for(int i=0;i<K;i++){
   const auto&v=mat.rec[i];auto&u=r[i];
   for(int j=0;j<8;j++){
    u.w[j]=clip30(lrint(v.read[j]*64./M_LN2));u.correction[j]=clip30(lrint(v.obs[j]*64./M_LN2));
    u.decay[0][j]=clamp<long>(lrint(v.decay[j]*256.),0,255);
    u.drive[0][j]=clip30(lrint(v.drive[j]*64.));gate[i][j]=clip30(lrint(v.gate[j]*64.));
    for(int y=0;y<2;y++)u.bias[y][j]=clip30(lrint(v.bias[y][j]*32.));
   }
  }
  for(int j=0;j<37;j++)for(int k=0;k<8;k++){
   extra[j][0][k]=clip30(lrint(mat.ext[j].u[k]*64./M_LN2));
   extra[j][1][k]=clip30(lrint(mat.ext[j].sum[k]*64./M_LN2));
   extra[j][2][k]=clip30(lrint(mat.ext[j].gate[k]*64.));
  }
  if(name=="Start")assert(!memcmp(r,pull29::lite.items,sizeof r));
  for(int j=0;j<words;j++)for(int i=0;i<8;i++){
   int k=lrint(mat.z[j].x[i]*step);term[j][i]=clip30(k);overflow+=clip30(k)!=k;active+=k!=0;
  }
 }
};
struct alignas(16) Fast{int16_t k[8];};
struct Bank {
 __m128i h,v[37];
 Measure measure[2];int start[2];int images=0;double cont=0;__m256 hf;
 void begin(){
  if(images)for(int j=0;j<2;j++){
   measure[j].flush();if(images==1)start[j]=measure[j].total;
  }
  images++;h=_mm_setzero_si128();memset(v,0,sizeof v);hf=_mm256_setzero_ps();
 }
 template<int mask>inline void event(const Bundle&b,const Token&t,const Fast&feedback,bool first){
  auto x=t.obs();int i=t.slot,y=t.a&1;auto&r=b.r[i];auto&f=b.mat.rec[i];
  auto zz=_mm_setzero_si128();auto xf=_mm256_setzero_ps();
  #pragma GCC unroll 10
  for(int j=0;j<components;j++)if(mask&(1<<j)){
   int k=t.key.id(j);
   zz=_mm_add_epi16(zz,step28::Chain<8,true>::read8(b.term[k]));xf=_mm256_add_ps(xf,_mm256_load_ps(b.mat.z[k].x));
  }
  auto delta=_mm_sll_epi16(zz,_mm_cvtsi32_si128(__builtin_ctz(512/b.scale)));
  auto before=_mm_add_epi16(h,delta);
  auto z=_mm_srai_epi16(_mm_add_epi16(before,_mm_set1_epi16(4)),3);
  auto decode=[](const int8_t*p){return step28::Chain<8,true>::read8(p);};
  auto w=decode(r.correction);
  auto bias=decode(r.w);
  if(b.news&1)bias=_mm_add_epi16(bias,_mm_mulhrs_epi16(decode(b.extra[t.role][0]),_mm_set1_epi16(256*((t.u>>1)-128))));
  if(b.news&2)bias=_mm_add_epi16(bias,_mm_mulhrs_epi16(_mm_slli_epi16(decode(b.extra[t.role][1]),2),_mm_set1_epi16(t.s*128)));
  auto result=_mm_add_epi32(_mm_madd_epi16(x,w),_mm_madd_epi16(z,bias));
  int sc=step28::dot(result)+64*t.s;
  auto&memory=v[t.role];
  int da=step28::dot(_mm_madd_epi16(x,_mm_mulhrs_epi16(memory,_mm_set1_epi16(8192))));
  int one=step28::row(t.u,sc);
  int two=step28::row(t.u,sc+((da+32)>>6));
  measure[0].post(one,y,first,false);measure[1].post(two,y,first,false);
  auto shift=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),_mm_load_si128((const __m128i*)feedback.k));
  memory=_mm_adds_epi16(memory,_mm_mulhrs_epi16(shift,_mm_set1_epi16(32*(y*1024-2*two-1))));
  auto decay=_mm_slli_epi16(_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)r.decay)),7);
  auto impulse=_mm_mulhrs_epi16(_mm_slli_epi16(decode(r.drive[0]),5),_mm_set1_epi16(t.s*128));
  if(b.version==1||b.version==2)h=_mm_sub_epi16(_mm_mulhrs_epi16(decay,before),delta);
  else h=_mm_mulhrs_epi16(decay,h);
  if(b.version==0||b.version==2){
   auto v=decode(b.version==0?b.gate[i]:b.extra[t.role][2]);
   auto proj=_mm_mulhrs_epi16(_mm_slli_epi16(delta,2),_mm_slli_epi16(v,7));
   h=_mm_add_epi16(h,proj);
  }
  h=_mm_add_epi16(h,_mm_add_epi16(impulse,_mm_slli_epi16(decode(r.bias[y]),4)));
  h=_mm_min_epi16(_mm_max_epi16(h,_mm_set1_epi16(-12288)),_mm_set1_epi16(12288));
  auto zf=_mm256_add_ps(hf,xf);
  auto rr=_mm256_load_ps(f.read);
  if(b.news&1)rr=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].u),_mm256_set1_ps(((t.u>>1)-128)/128.f),rr);
  if(b.news&2)rr=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].sum),_mm256_set1_ps(t.s/64.f),rr);
  float est=prior[t.u]+float(M_LN2/64.)*t.s+sum8(_mm256_fmadd_ps(t.feature(),_mm256_load_ps(f.obs),_mm256_mul_ps(zf,rr)));
  cont+=log1p(exp(double(y?-est:est)))/M_LN2;
  auto common=_mm256_fmadd_ps(_mm256_load_ps(f.drive),_mm256_set1_ps(t.s/64.f),_mm256_load_ps(f.bias[y]));
  auto a=_mm256_load_ps(f.decay);
  if(b.version==0)hf=_mm256_fmadd_ps(a,hf,_mm256_fmadd_ps(xf,_mm256_load_ps(f.gate),common));
  if(b.version==1)hf=_mm256_sub_ps(_mm256_fmadd_ps(a,zf,common),xf);
  if(b.version==2)hf=_mm256_fmadd_ps(_mm256_load_ps(b.mat.ext[t.role].gate),xf,_mm256_sub_ps(_mm256_fmadd_ps(a,zf,common),xf));
  if(b.version==3)hf=_mm256_fmadd_ps(a,hf,common);
  hf=_mm256_min_ps(_mm256_max_ps(hf,_mm256_set1_ps(-24)),_mm256_set1_ps(24));
 }
};
void run(const string&tag,const vector<Bundle>&w){
 Fast feedback[37];ifstream file("path29/work/Lean29.bin",ios::binary);file.seekg(9042);file.read((char*)feedback,sizeof feedback);assert(file&&file.peek()==EOF);
 auto ls=files("select");double tm=omp_get_wtime();vector<string>all(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,"select");vector<Bank> banks(w.size());int frame=-1;
  for(int j=0;j<d.x.n;j++){
   auto&e=d.x[j];
   if(frame!=e.seq){frame=e.seq;for(auto&b:banks)b.begin();}
   if(e.role==37){
    for(auto&b:banks){b.cont++;for(auto&g:b.measure)g.post(512,e.y,!frame,true);}
    continue;
   }
   Token t;t.bind(e,d.s[j],d.score[j],d.signedSum[j],0,e.y);
   for(int k=0;k<w.size();k++){
    auto&b=w[k];auto&v=banks[k];
    #define OPTION(x) case x:v.event<x>(b,t,feedback[e.role],!frame);break
    switch(b.mask){OPTION(0);OPTION(15);OPTION(240);OPTION(255);OPTION(1023);default:abort();}
    #undef OPTION
   }
  }
  ostringstream o;o<<setprecision(15);
  for(int k=0;k<w.size();k++){
   auto&b=w[k];auto&v=banks[k];v.begin();
   for(int r=0;r<2;r++){
    auto&a=v.measure[r];
    o<<m.id<<','<<b.name<<','<<b.scale<<','<<b.version<<','<<b.mask<<','<<b.active<<','<<b.overflow<<','<<r<<','<<a.digest<<','<<a.total<<','<<a.cost<<','<<v.start[r]<<','<<v.cont<<'\n';
   }
  }
  all[i]=o.str();if(i%6==0)cerr<<m.id<<' '<<omp_get_wtime()-tm<<endl;
 }
 string a="i,label,scale,version,mask,active,overflow,feedback,digest,payload,nominal,first,continuous_base\n";for(auto&s:all)a+=s;
 p5::save5("path30/tables/"+tag+".csv",a.data(),a.size());
}
}
int main(int argc,char**argv){
 setup();pull29::load();vector<delta30::Bundle>b;
 b.emplace_back().init("Start",64);
 for(int i=3;i<argc;i++){int d=stoi(argv[2]);assert(d>=128||string(argv[i]).find("m1023")==string::npos);b.emplace_back().init(argv[i],d);}
 delta30::run(argv[1],b);
}
