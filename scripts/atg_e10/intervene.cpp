#include "trace.h"
#include "E10/Evidence.h"
#include "E10/Rows.inc"
#include "read.inc"
using namespace e10;
struct Bound{int d,l,u;};
struct Block{int f[6],t[6];Bound trans[64];};
struct Learner{
 string name;vector<Block> p[20];
 int state(const Input&x,int g,int&tests)const{
   int s=48;
   for(auto&b:p[g]){
     int j=0;
     for(int i=0;i<6;i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     auto t=b.trans[j];
     s=clamp(s+t.d,t.l,t.u);tests+=6;
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned){
   name=n;
   for(unsigned g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".bound");int cnt=0,w=0;f>>cnt>>w;
     verify(f.good()&&cnt>=0&&cnt<=48&&w==6,"width");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       for(int i=0;i<w;i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<320&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(auto &t:a.trans){
          f>>t.d>>t.l>>t.u;verify(!f.fail()&&abs(t.d)<=96&&t.l>=0&&t.u>=t.l&&t.u<=96,"clamp");
       }
     }
   }
 }
};

// Explicitly separate observations, deterministic hidden state and physical arithmetic width.
int cut[511][512];
int lp(int w,int q){return 1+w*min(q,511-q)/512;}
int label(int w,int q){int t=lp(w,q);return q<256?t:1024-t;}
bool same(int w,int a,int b){return label(w,a)==label(w,b);}
void bestsplit(){
  for(int v=64;v<=510;v++)for(int q=0;q<512;q++){
    double a=(min(q,511-q)+.5)/512.;
    auto pay=[&](int k){return -a*log(k/double(v))-(1.-a)*log(1.-k/double(v));};
    int x=max(1,int(v*a)),y=min(v/2,x+1);int k=pay(x)<=pay(y)?x:y;
    int j=(512*(k-1)+v-1)/v;
    verify(j<=255&&lp(v,j)==k,"representable");
    cut[v][q]=q>=256?511-j:j;
    verify(pay(lp(v,q))+1e-13>=pay(k),"local price worsened");
    if(q)verify(label(v,q-1)<=label(v,q),"order");
  }
}
struct Count{
  long long n=0,reads=0,saved=0,saturated=0,vanish=0,difforder=0,diffnone=0,linear=0,phys=0,reset=0,drop=0,weak=0;
};
int applyTo(int s,Bound a){return clamp(s+a.d,a.l,a.u);}
Bound then(Bound a,Bound b){return Bound{a.d+b.d,applyTo(a.l,b),applyTo(a.u,b)};}
int main(int argc,char**argv){
 verify(argc==3,"root and subset");string root=argv[1],out=root+"/controls";
 fs::create_directories(out);
 bestsplit();Learner U;U.open(root+"/U3","deep",0);
 auto list=pick(root,argv[2]);constexpr int m=5;
 const string names[m]={"deep","plain","sum","reverse","floorceil"};
 #pragma omp parallel for schedule(dynamic)
 for(size_t ji=0;ji<list.size();ji++){
   Job x=list[ji];
   for(int k=1;k<m;k++)fs::create_directories(out+"/"+names[k]+"/"+x.key);
   ofstream log(out+"/"+x.key+".csv");
   log<<"case,family,bins,reads,saved,clipped_calls,reset_calls,merged_central,merged_all,order_changes,bounds_changes,additive_changes,physical_bound_changes,physical_local_shift\n";
   array<Count,20> cnt{};
   for(int i=0;i<x.n;i++){
      Trace tr(root,x,i);Memory mem{};array<Out,m> enc;
      vector<array<uint16_t,m>> requests(tr.events.size());
      for(unsigned j=0;j<tr.events.size();j++){
         auto &a=tr.events[j];
         if(a.c==65534){ep(a,[&](unsigned y){for(auto&e:enc)e.bypass(y);});continue;}
         Input z;materialise(z,a,tr.metadata(j),mem);
         auto g=families[a.c];auto&r=cnt[g];r.n++;
         const auto &path=U.p[g];int k=0,flat=48,raw=48,st=48;
         array<Bound,48> f;
         for(auto&v:path){
           int h=0;for(int b=0;b<6;b++)h+=int(z[v.f[b]]<=v.t[b])<<b;
           Bound t=v.trans[h];f[k++]=t;r.reads++;
           flat=clamp(flat+t.d,0,96);raw+=t.d;
           int next=applyTo(st,t);
           r.saturated+=next!=clamp(st+t.d,0,96);
           r.reset+=t.l==t.u;
           st=next;
         }
         Bound joint{0,0,96};int rv=48,stop=0;
         int width=enc[0].v;
         auto cmd=[&](int s){return int(odds[512*s+a.r]);};
         for(int h=k-1;h>=0;--h){
            joint=then(f[h],joint);rv=applyTo(rv,f[h]);
            if(!stop&&h>0&&same(width,cmd(applyTo(0,joint)),cmd(applyTo(96,joint))))stop=h;
         }
         verify(st==applyTo(48,joint),"composition");
         r.saved+=stop;
         r.vanish+=same(width,cmd(applyTo(0,joint)),cmd(applyTo(96,joint)));
         r.weak+=same(width,cmd(applyTo(46,joint)),cmd(applyTo(50,joint)));
         array<int,m> q={cmd(st),cmd(flat),cmd(clamp(raw,0,96)),cmd(rv),cut[enc[4].v][cmd(st)]};
         r.difforder+=q[0]!=q[3];r.diffnone+=q[0]!=q[1];r.linear+=q[0]!=q[2];
         r.phys+=!same(width,q[0],q[1]);r.drop+=!same(width,q[0],cut[width][q[0]]);
         for(int b=0;b<m;b++){requests[j][b]=q[b];enc[b].regular(a.truth,q[b],nullptr);}
         mem.observe(a.c,a.r,a.truth);
      }
      for(int b=0;b<m;b++){
        auto&e=enc[b];e.finish();
        if(!b){verify(e.buf==readall<uint8_t>(root+"/U3/streams/deep/"+x.key+"/"+to_string(i)+".rbsp"),"reference output");continue;}
        pricecheck::Read v(e.buf);
        for(unsigned j=0;j<tr.events.size();j++){
          auto&a=tr.events[j];if(a.c==65534)ep(a,[&](unsigned y){verify(v.bypass()==y,"ep");});
          else verify(v.regular(requests[j][b])==a.truth,"decoded intervention");
        }
        v.end();store(out+"/"+names[b]+"/"+x.key+"/"+to_string(i)+".rbsp",e.buf);
      }
   }
   for(int g=0;g<20;g++){
     auto&r=cnt[g];log<<x.key<<','<<g<<','<<r.n<<','<<r.reads<<','<<r.saved<<','<<r.saturated<<','<<r.reset<<','<<r.weak<<','<<r.vanish<<','<<r.difforder<<','<<r.diffnone<<','<<r.linear<<','<<r.phys<<','<<r.drop<<'\n';
   }
   cout<<x.key<<" composition checked"<<endl;
 }
}
