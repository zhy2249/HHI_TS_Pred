#include "samples23.hpp"
#include "read23.hpp"
#include "link23.hpp"
namespace check23{
using namespace pool23;
int frac(int n,int d){return n>=0?n/d:-1-((-1-n)/d);}
int sat(int x){return clamp(x,-32768,32767);}
int recalc(int q,int step){
 int p=q==512?512:q*2+1;
 int v=frac(355*step+8,16)*((p*(1024-p)+8)/16);
 if(q!=512)return clamp(q+frac(v+(1<<23),1<<24),0,511);
 int a=(abs(v)+(1<<22))/(1<<23);
 return !a?512:v>0?255+(a+1)/2:256-(a+1)/2;
}
template<int L,bool Var>struct Scalar{
 unsigned char routing[47][3][L];
 int tag[1424];
 int h[47][L]{};
 uint64_t n=0,clips=0,sums=0,paired=0;
 int prev=-1;
 double bound=0.;
 uint64_t digest=0;
 void init(int idx){
  string file="path23/work/core"+to_string(idx)+"P.bin";
  ifstream f(file,ios::binary);f.seekg(2304+4096);
  for(auto&c:tag){int x=f.get(),y=f.get();c=x+256*y;}
  assert(f);
  ifstream u(file+".pulse",ios::binary);u.read((char*)routing,sizeof routing);assert(u&&u.peek()==EOF);
 }
 void reset(){memset(h,0,sizeof h);prev=-1;}
 int price(Forward&v,const Event&e,int truth,ostream*ex){
  auto&u=v.adapt;
  int g=v.t<37?v.t:v.t-2;
  int state=v.record;
  auto p=v.role==37;
  int z[32]={32,int(p?256:e.u)/4-64,p?0:v.amount,4*v.stage,4*v.filter.shift,p?0:v.secondary,8*v.edge.read(v.t,v.map),8*(state-v.row)};
  int32_t a[8];int16_t x[16];
  memcpy(a,&v.ss,32);memcpy(x,&v.xx,32);
  for(int k=0;k<8;k++)z[8+k]=frac(a[k]+512,1024);
  for(int k=0;k<16;k++)z[16+k]=frac(int(int16_t(x[k]+8)),16);
  for(int&k:z)k=clamp(k,-96,96);
  int dc=(tag[v.word.id]/4096)-8;int s=8192*dc,feat[L],orig[L],decay[L],kernel[L];
  double b=0;auto&t=routing[g];
  for(int j=0;j<L;j++){
   int ref=t[0][j]%16+(t[0][j]>=128?16:0);
   int gain=Var?t[1][j]%128:t[1][j];
   int o=t[2][j];if(o>=128)o-=256;
   int basis=64*o;
   int f=frac(z[ref]*gain+8,16);
   decay[j]=(Var?t[1][j]>=128:j>=L/2)?32764:32512;
   int c=sat(h[g][j]+basis);
   s+=c*f;
   b+=355./(1<<29)*double(f*f)/(1+decay[j]/32768.);
   feat[j]=f;orig[j]=h[g][j];kernel[j]=c;
   sums+=h[g][j]+basis!=c;
  }
  bound=max(b,bound);n++;paired+=g==prev;prev=g;
  int fine=frac(v.residue+32,64);
  int angle=clamp(frac(s+128,256)+fine,-4096,4096);
  int q=recalc(state,angle);
  int err=1024*truth-(q==512?512:2*q+1);
  for(int j=0;j<L;j++){
   int d=frac(h[g][j]*decay[j]+16384,32768)+frac(feat[j]*err+128,256);
   h[g][j]=sat(d);clips+=h[g][j]!=d;
  }
  if(ex&&n==17){
   *ex<<"task,index,base,dc,inner,fine,step,row,y,err,lane,coord,value,gain,prior,input,state,weight,decay,after\n";
   for(int j=0;j<L;j++){
    int ref=t[0][j]%16+(t[0][j]>=128?16:0);
    *ex<<v.t<<','<<v.word.id<<','<<state<<','<<dc<<','<<s<<','<<fine<<','<<angle<<','<<q<<','<<truth<<','<<err<<','<<j<<','<<ref<<','<<z[ref]<<','<<int(t[1][j]&127)<<','<<int(int8_t(t[2][j]))*64<<','<<feat[j]<<','<<orig[j]<<','<<kernel[j]<<','<<decay[j]<<','<<h[g][j]<<'\n';
   }
  }
  return q;
 }
};
template<int L,bool Var>void report(const Scalar<L,Var>&u,int i,ostream&s){
 using M=link23::Engine<L,1,Var,true>;
 s<<i<<','<<L<<','<<u.n<<','<<u.digest<<','<<u.clips<<','<<u.sums<<','<<u.paired<<','<<u.bound<<','<<sizeof(M)<<','<<sizeof(typename M::Field)<<','<<sizeof(root23::Live<L,1,Var>)<<'\n';
}
}
int main(){
 using namespace check23;
 setup();vector<Meta>frames=files("select");vector<string>res(frames.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int k=0;k<frames.size();k++){
  auto&m=frames[k];Source d(m,"select");Forward p;p.init(d);
  Scalar<16,true> a;a.init(42);Scalar<8,false>b;b.init(30);
  int prev=0;ostringstream ex;
  d.visit(p,[&](auto&u,const Event&e,const Side&,int fr,int q,int y){
   if(prev!=fr){prev=fr;a.reset();b.reset();}
   auto test=[&](auto&app,ostream*x){
    int i=u.writing?q:app.price(u,e,y,x);
    app.digest=app.digest*11400714819323198485ULL+unsigned(i);
   };
   test(a,m.id==30?&ex:nullptr);test(b,nullptr);
  });
  if(m.id==30){
   string t=ex.str();p5::save5("path23/tables/example.csv",t.data(),t.size());
  }
  ostringstream st;st<<setprecision(17);report(a,m.id,st);report(b,m.id,st);res[k]=st.str();
  cout<<m.id<<" "<<a.digest<<' '<<b.digest<<endl;
 }
 string t="i,width,n,digest,stateclip,readclip,adjacent,stability,object,word,feedback\n";
 for(auto&v:res)t+=v;
 p5::save5("path23/tables/scalar.csv",t.data(),t.size());
}
