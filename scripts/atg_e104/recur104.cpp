#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;
struct Block{int f[8],t[8],score[256];};
struct Learner{
 int prefix[20],bound[20];int gain=4;
 string name;vector<Block> p[20];int model[20]{},width[20]{};unsigned route;
 int ask(const array<uint16_t,336>&x,int g,int&tests,int qp,int span)const{
   int s=0;
   if(bound[g]>0&&span>=bound[g])return 0;
   int top=qp==0?0:(qp<=94?prefix[g]:int(p[g].size()));for(auto&b:p[g]){
     if(top--<=0)break;
     int j=0;
     for(int i=0;i<width[g];i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=width[g];
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned k){route=k;
   name=n;ifstream rules(base+"/"+name+"/rules");for(int&i:prefix)rules>>i;for(int&i:bound)rules>>i;verify(rules.good(),"prefix");
   for(int g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".code");int cnt=0,bits;f>>model[g]>>cnt>>width[g]>>bits;verify(width[g]>=2&&width[g]<=8,"arity");
     verify(f.good()&&cnt>=0&&cnt<=48&&model[g]>=0&&model[g]<5,"depth");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       int low,shift;f>>low>>shift;for(int i=0;i<width[g];i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<336&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(int j=0;j<(1<<width[g]);j++){int &t=a.score[j];f>>t;verify(!f.fail()&&abs(t)<=96,"score");}
     }
   }
 }
};
#include "cell.h"
#include "chord.h"
#include "basis102.h"


// Evidence compensation in the one-use offset states only. The nominal state,
// including the normal slice snapshot, is not altered.
struct Rates {
 int a,b,c,d,o0,o1;
 int w0,w1,shift;
 explicit Rates(const Point &z){
   int w[]={10,12,16,20,22};
   w0=w[z.weight>>3];w1=w[z.weight&7];shift=w0+w1<=32?11:12;
   const int h=z.rate>>4,l=z.rate&15,y=z.truth,ws=y?z.one:z.zero;
   o0=max(2,h+(ws>>4)-7);o1=max(2,l+(ws&15)-7);
   auto call=[&](int x,int k){return x-(x>>k)+y*(32767>>k);};
   a=call(z.first,h);b=call(z.second,l);
   c=call(z.first,o0);d=call(z.second,o1);
 }
 int row(int x,int y)const{return (w0*x+w1*y)>>shift;}
};
struct Next{
 int u=0,v=0;
 static int value(int x,int dx,int s){
   int q=(abs(dx)+(1<<(s-1)))>>s;
   return clamp(x+(dx<0?q:-q),0,32767);
 }
 void update(const Rates &b,int jump,int how,int group){
    if(how==5){u=b.a;v=b.b;return;}
    const int m=how==1?2:how==2?1:how==3?4:how==4?-2:how==6&&group>2?2:0;
    const int delta=m*32*jump;
    u=value(b.c,delta,b.o0);v=value(b.d,delta,b.o1);
 }
};
inline int project(int m,int row,int d){
 if(m==10)return e103::emit<5>(row,d);
 if(m==11)return e103::emit<1>(row,d);
 if(m==12 || m==13 || m==14 || m==15){
   int s=clamp(d,-96,96),x=2*row+1,z=512-x,k=min(x,1024-x);
   if(m==12){
      const int H=2*(65536-z*s);
      int p=s*x*(1024-x);
      return clamp(row+(p>=0?(p+H/2)/H:-((-p+H/2)/H)),0,511);
   }
   if(m==13){
      int a=clamp(s+((z*s*s+32768)>>16),-100,100);
      return clamp(row+((x*(1024-x)*a+65536-(a>0))>>17),0,511);
   }
   int speed=min(7*k,min(5*k+256,2*k+1024));
   int h=max(abs(s)-16,0)+max(abs(s)-48,0);
   int curve=(z>0?1:-1)*min(3*k,512-k);
   int p=s*speed+(m==14?curve*h:0);
   return clamp(row+((p+512-(s>0))>>10),0,511);
 }
 return e103::emit<2>(row,d);
}
struct Count{uint64_t total=0,changed=0,calls=0;double lift=0;};
int main(int argc,char**argv){
 verify(argc==4,"data tags models");
 string root=argv[1],home=root+"/"+argv[3];
 ifstream defs(home+"/order.txt");vector<Learner> bank;string nm;unsigned opt;
 while(defs>>nm>>opt){bank.emplace_back();bank.back().open(home,nm,opt);}
 const int M=int(bank.size());verify(M>0&&M<=24,"matrix");
 auto jobs=pick(root,argv[2]);
 #pragma omp parallel for schedule(dynamic)
 for(unsigned ji=0;ji<jobs.size();ji++){
   auto &job=jobs[ji];
   string path=home+"/priced/"+job.key+"/";
   fs::create_directories(path);
   if(fs::exists(path+"complete.csv")&&fs::file_size(path+"complete.csv"))continue;
   ofstream log(path+"current.csv");
   log<<"case,frame,method,bytes,price,reg,ep,tests,changed\n"<<setprecision(16);
   ofstream costs(path+"families.csv");costs<<"case,frame,method,syntax,events,changes,conditions,price\n"<<setprecision(16);
   for(int k=0;k<M;k++)fs::create_directories(home+"/streams/"+bank[k].name+"/"+job.key);
   auto shortwin=readall<array<unsigned,3>>(root+"/trace/"+job.key+"/short.bin");size_t next=0;
   for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);Memory p{}; Trail trail;vector<array<e103::Cell,20>> cells(M);
      vector<array<Next,1362>> step(M);
      vector<Memory> past(M);
      array<int,1362> fast0{},slow0{},rate{},zero{},one{};
      array<Next,1362> last{};array<bool,1362> seen{};
      vector<Out> enc(M);Out ref;
      vector<array<Count,20>> tbl(M);unsigned epbits=0;
      vector<uint16_t> request(tr.events.size()*M);
      for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];
          if(a.c==65534){ep(a,[&](unsigned x){ref.bypass(x);for(auto& u:enc)u.bypass(x);epbits++;});continue;}
          auto&n=tr.metadata(j);Input basic;materialise(basic,a,n,p);
          auto more=trail.read(a,p.tick);array<uint16_t,336> f;
          copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
          unsigned g=families[a.c];
          // CTU replays only reset the fast one-use state and its nominal pole.
          while(next<shortwin.size()&&shortwin[next][0]==unsigned(i+1)&&shortwin[next][1]<=p.tick){
             auto s=shortwin[next++];int c=s[2]>>1,y=s[2]&1;
             if(!seen[c])continue;
             int z=fast0[c],k0=rate[c]>>4,ko=max(2,k0+((y?one[c]:zero[c])>>4)-7);
             fast0[c]=z-(z>>k0)+y*(32767>>k0);
             last[c].u=z-(z>>ko)+y*(32767>>ko);
             for(int k=0;k<M;k++)step[k][c].u=last[c].u;
          }
          Rates v(a);
          verify(v.row(a.fast,a.slow)==a.r,"weighted base");
          if(seen[a.c])verify(last[a.c].u==a.fast&&last[a.c].v==a.slow,"offset verification");
          if(seen[a.c])verify(fast0[a.c]==a.first && slow0[a.c]==a.second,"nominal verification");
          fast0[a.c]=v.a;slow0[a.c]=v.b;rate[a.c]=a.rate;zero[a.c]=a.zero;one[a.c]=a.one;
          last[a.c].update(v,0,0,g);
          double price=ref.regular(a.truth,a.r,nullptr);
          for(int k=0;k<M;k++){
             auto &u=tbl[k][g];u.total++;
             const auto &b=bank[k];
             int raw=a.r;
             int z=b.route;
             if(z>=1&&z<=6){
                if(seen[a.c])raw=v.row(step[k][a.c].u,step[k][a.c].v);
                auto x=a;x.r=raw;Input u2;materialise(u2,x,n,past[k]);copy(u2.begin(),u2.end(),f.begin());
                past[k].observe(x.c,raw,x.truth);
             }else copy(basic.begin(),basic.end(),f.begin());
             int count=0;int d=b.ask(f,g,count,n.size[0],a.span);
             auto &adj=cells[k][g];bool active=e103::live(g)&&z!=7;
             int dd=active?adj.updateScore(d,z==8?0:4):d;
             unsigned q=count?project(z,raw,dd):raw;
             if(z>=1&&z<=6)step[k][a.c].update(v,int(q)-raw,z,g);
             if(z==9)q=a.r;
             if(count&&active)adj.arrive(clamp(d,-24,24),q,a.truth);
             request[j*M+k]=q;u.lift+=price-enc[k].regular(a.truth,q,nullptr);
             u.changed+=q!=a.r;u.calls+=count;
          }
          seen[a.c]=true;trail.see(a.c,a.r,a.truth,p.tick);
          p.observe(a.c,a.r,a.truth);
      }
      while(next<shortwin.size()&&shortwin[next][0]==unsigned(i+1)){verify(shortwin[next][1]==p.tick,"last block");next++;}
      ref.finish();verify(ref.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"baseline");
      for(int k=0;k<M;k++){
         Out &e=enc[k];e.finish();
         pricecheck::Read inverse(e.buf);
         for(unsigned j=0;j<tr.events.size();j++){
            const auto&a=tr.events[j];
            if(a.c==65534)ep(a,[&](unsigned x){verify(inverse.bypass()==x,"EP mismatch");});
            else verify(inverse.regular(request[j*M+k])==a.truth,"regular mismatch");
         }
         inverse.end();
         store(home+"/streams/"+bank[k].name+"/"+job.key+"/"+to_string(i)+".rbsp",e.buf);
         double net=0;uint64_t tests=0,reg=0,changed=0;
         for(int g=0;g<20;g++){
            auto &u=tbl[k][g];tests+=u.calls;net+=u.lift;reg+=u.total;changed+=u.changed;
            costs<<job.key<<','<<i<<','<<bank[k].name<<','<<g<<','<<u.total<<','<<u.changed<<','<<u.calls<<','<<u.lift<<'\n';
         }
         log<<job.key<<','<<i<<','<<bank[k].name<<','<<e.buf.size()<<','<<net<<','<<reg<<','<<epbits<<','<<tests<<','<<changed<<'\n';
      }
   }
   log.close();costs.close();fs::rename(path+"current.csv",path+"complete.csv");
   cout<<job.key<<" checked"<<endl;
 }
}













