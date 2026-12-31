#include "phase4.hpp"
using namespace marks;
constexpr int K=8;
constexpr int G=64;
const char*labels[]={"cube","l1","l2mix","rho","heavy","central","smooth","abs3"};
static float cosM[8][128][128];
struct Term{double g=0,h=0;int n=0;float slope=0;};
struct Fit{Term coef[K][G]{};};
struct Reply{double saving=0;int n=0,hit=0;};
void process(const Meta&m,Fit&f,bool fit,ostream&w){
 auto v=marks::load(m);
 int prev=-1,seen=0;double mass=0;alignas(64) float plane[128*128]{};
 Reply result[K][2]{};
 for(auto&item:v){
  int x=item.x(),y=item.y(),width=item.w(),height=item.h(),n=width*height;
  int sx=__builtin_ctz(width),sy=__builtin_ctz(height);
  assert((1<<sx)==width&&(1<<sy)==height&&x<width&&y<height);
  if(prev!=int(item.tu)){
    prev=item.tu;seen=0;mass=0;
    fill_n(plane,n,0.f);
  }
  float amp=min(8,item.a());float d=1-2*item.sign();
  float c0=0,c1=0,c2=0,c3=0,c4=0,c5=0,c6=0,c7=0;
  float var=float(mass+1.),theta=sqrtf(var);
  auto*bx=cosM[sx][x];auto*by=cosM[sy][y];
  for(int b=0;b<height;b++){
   float*src=plane+b*width;float key=by[b];
   #pragma omp simd reduction(+:c0,c1,c2,c3,c4,c5,c6,c7)
   for(int a=0;a<width;a++){
    float h=src[a],base=bx[a]*key;
    float s=h*h,t=base*amp;
    c0+=h*s*base;
    c1+=fabsf(h-t)-fabsf(h+t);
    c2+=h*s*base/(s+var);
    c3+=h*s*base/(s+.25f*var);
    c4+=h*s*base/(s+4*var);
    c5+=h*s*base/(s+.04f*var);
    c6+=h*fabsf(h)*base;
    c7+=t*t*h*base;
    src[a]=h+t*d;
   }
  }
  if(seen){
   int group=32*item.inside()+16*item.inter()+8*(item.a()>1)+4*(n>=256)+2*(seen>=16)+int(seen>=64);
   float scale=1.f/(theta*sqrtf(float(n)));
   float u[K]={c0*scale/(3*var),c1/(2.f*amp*sqrtf(float(n))),c2*scale*3,c3*scale*4,c4*scale*5,c5*scale*10,c6*scale/theta,(c0+c7)*scale/(3*var)};
   for(int a=0;a<K;a++){
    auto&q=f.coef[a][group];float value=clamp(u[a],-2.f,2.f);
    if(fit){q.g+=.5f*value*d;q.h+=.25f*value*value;q.n++;}
    else{
     auto&b=result[a][item.inside()];b.n++;b.hit+=value*d>0;
     int tick=clamp(int(roundf(-value*q.slope*16.f/logf(2.f))),-36,36);
     b.saving+=1.-price[table0[512][48+tick]][item.sign()];
    }
   }
  }
  seen++;mass+=amp*amp;
 }
 if(!fit)for(int a=0;a<K;a++)for(int j=0;j<2;j++){
  auto&r=result[a][j];w<<m.id<<','<<labels[a]<<','<<j<<','<<r.n<<','<<r.hit<<','<<r.saving<<'\n';
 }
}
int main(){
 setup();
 for(int l=0;l<8;l++){
  int n=1<<l;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)cosM[l][i][j]=i?sqrt(2.)*cos(M_PI*(j+.5)*i/n):1.;
 }
 Fit global;
 for(string part:{"train","select"}){
  auto v=files(part);vector<string>rows(v.size());vector<Fit>t(v.size());
  #pragma omp parallel for num_threads(3) schedule(dynamic)
  for(int i=0;i<int(v.size());i++){
    ostringstream w;w<<setprecision(16);process(v[i],part=="train"?t[i]:global,part=="train",w);rows[i]=w.str();
    if(i%10==0)cerr<<part<<" "<<i<<'\n';
  }
  if(part=="train"){
   ofstream s("path4/tables/shape_fit.csv");s<<"shape,k,n,g,h,slope\n";
   for(int a=0;a<K;a++)for(int i=0;i<G;i++){
    auto&z=global.coef[a][i];for(auto&r:t){auto&k=r.coef[a][i];z.g+=k.g;z.h+=k.h;z.n+=k.n;}
    z.slope=clamp(z.g/(z.h+16),-3.,3.);s<<labels[a]<<','<<i<<','<<z.n<<','<<z.g<<','<<z.h<<','<<z.slope<<'\n';
   }
  }else writeLines("shape","i,shape,inside,n,hit,gain",rows);
 }
}
