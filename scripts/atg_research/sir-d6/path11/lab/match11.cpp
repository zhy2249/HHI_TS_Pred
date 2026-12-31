#include "pulse11.hpp"
#include "view9.hpp"
using namespace future9;
using namespace pulse11;
struct Scalar{
 struct Cell{int u[16]{},l[16]{},c[16]{},b[16]{},count=0;};
 Cell cells[49];
 int keys[16];int n=0,events=0,changed=0,masked=0,clipped=0,batches=0,uses=0,paths=0,peak=0,saturated=0;
 long long maximum=0;
 int S(long long v,int h)const{
  long long a=v+(1LL<<(h-1));return a<0?-int(((-a)+(1LL<<h)-1)>>h):int(a>>h);
 }
 void reset(){std::fill_n(cells,49,Cell{});}
 template<class P> int value(P&p,const Event&e){
  if(p.word.pass())return 512;
  auto&t=cells[p.t];auto&z=p.adapt.state[p.t][0];auto&v=p.adapt;
  int q=p.record;
  int x[8]={32,(e.role==37?0:fix3::scaleof(e.u))*2,p.correction*8,(8*p.stage+(p.stage>0)-(p.stage<0))/3,16*p.filter.shift/3,(p.last.step-p.stage)*8,p.edge.read(p.t,p.map)*8,0};
  int16_t a[16];int b[8];std::memcpy(a,&p.xx,32);std::memcpy(b,&p.ss,32);
  int16_t check[16];std::memcpy(check,&v.slots[0],32);
  long long sum=0;events++;uses+=p.filter.used;
  for(int i=0;i<16;i++){
   int m=(v.masks[p.t]>>i)&1;
   int f=m?S(a[i],4):(i<8?x[i]:S(b[i-8],10));
   keys[i]=clamp(f,-96,96);masked+=m;clipped+=keys[i]!=f;
   assert(check[i]==keys[i]&&z.beta.u[i]==t.b[i]);sum+=t.b[i]*keys[i];
  }
  maximum=max(maximum,llabs(sum));
  int delta=clamp(S(sum,8),-4096,4096);
  int prob=q==512?512:2*q+1;
  int h=S(prob*(1024-prob),4);
  long long m=h*S(delta*355,4);int answer=0;
  if(q==512){int k=S(abs(m),23);answer=k?(m>0?255+(k+1)/2:256-(k+1)/2):512;}
  else answer=clamp(q+S(m,24),0,511);
  changed+=answer!=q;peak=max(peak,abs(delta));
  return answer;
 }
 template<class P> void commit(P&p,int y){
  if(p.word.pass())return;
  auto&v=p.adapt;auto&t=cells[p.t];auto&z=v.state[p.t][0];auto&w=v.table[p.t][0];
  int d=1024*y-(p.record==512?512:2*p.record+1);
  bool flag=++t.count==4;if(flag){t.count=0;batches++;}
  paths+=!p.hist.ongoing;
  assert(v.count[p.t]==t.count);
  for(int i=0;i<16;i++){
   t.c[i]+=S(d*keys[i],8);
   if(flag){
    int h=t.u[i]+t.c[i]-S(t.u[i],4),l=t.l[i]+t.c[i]-S(t.l[i],10);
    t.u[i]=clamp(h,-32768,32767);t.l[i]=clamp(l,-32768,32767);
    int b=S(1LL*t.u[i]*w[0].u[i]+1LL*t.l[i]*w[1].u[i],9);t.b[i]=clamp(b,-32768,32767);
    saturated+=h!=t.u[i]||l!=t.l[i]||b!=t.b[i];t.c[i]=0;
   }
   assert(z.high.u[i]==t.u[i]&&z.low.u[i]==t.l[i]&&z.queue.u[i]==t.c[i]&&z.beta.u[i]==t.b[i]);
  }
 }
};
template<bool Lite>void verify(const Meta&m,ostream&w){
 Decoder<Lite>p;p.prepare(".");Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));Scalar s;
 int f=0;size_t n=0;uint64_t digest=0,shadow=0;double cost=0;
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];int y=e.y;e.y^=1;auto&b=side[k];
  if(b.flag&32){assert(!p.hist.ongoing);p.reset();s.reset();f++;}
  if(n<nodes.size()&&nodes[n].at==k)p.begin(nodes[n++]);
  int q=p.query(e,b);assert(q==s.value(p,e));digest=digest*11400714819323198485ULL+q;shadow=shadow*11400714819323198485ULL+p.record;
  p.commit(y);s.commit(p,y);cost+=price[q][y];
 }
 assert(f==m.frames&&nodes.size()==n&&!p.hist.ongoing);
 w<<m.id<<','<<(Lite?"Pulse4":"Pulse8")<<','<<x.n<<','<<f<<','<<s.events<<','<<s.paths<<','<<s.uses<<','<<s.changed<<','<<s.batches<<','<<s.masked<<','<<s.clipped<<','<<s.peak<<','<<s.maximum<<','<<s.saturated<<','<<sizeof(p)<<','<<sizeof(p.adapt)<<','<<shadow<<','<<digest<<','<<cost<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];auto a=files(part);vector<string>rows(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(a.size());k++){
  auto&m=a[k];string f="path11/work/match_"+to_string(m.id)+".line";
  ifstream q(f);if(q){rows[k]=string((istreambuf_iterator<char>(q)),{});assert(count(rows[k].begin(),rows[k].end(),'\n')==2);continue;}
  ostringstream w;w<<setprecision(16);verify<false>(m,w);verify<true>(m,w);rows[k]=w.str();p5::save5(f,rows[k].data(),rows[k].size());if(k%8==0)cerr<<k<<endl;
 }
 string s="i,label,n,frames,active,paths,exposure,changed,batches,masked,clipped,peak,maximum,saturated,object,engine,inner,digest,cost\n";
 for(auto&w:rows)s+=w;p5::save5("path11/tables/verified_"+part+".csv",s.data(),s.size());
}
