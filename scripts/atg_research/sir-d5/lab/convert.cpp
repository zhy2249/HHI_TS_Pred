#include "rich_signals.hpp"
struct Rule{int bias,m[4],w[64];} rules[20][31];
const unsigned wide[20]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0};
int main(int argc,char**argv){
 assert(argc==3);
 ifstream fp(argv[1]);int g0,j0,total=0;
 while(fp>>g0>>j0){assert(g0>=0&&g0<20&&j0>=0&&j0<31);auto&z=rules[g0][j0];fp>>z.bias;for(int&n:z.m)fp>>n;for(int&n:z.w)fp>>n;assert(fp);total++;}
 assert(total==354);
 File f("events.dat"),pr("pred.dat");
 ofstream out("sample.rich",ios::binary),ex("sample.extra",ios::binary);
 uint16_t sp[24]{},a[21]{},fr[16]{};
 Rich r{};int runs=0,eps=0,regular=0,age=0,last=37,vol=0,lastPlane=0;
 int seq=-1,ends=0,reads=0,matched=0,changed=0;Prefix p;Token preceding{};
 auto fill=[&](Token&t){
  t.earlier=p.task;t.prior=p.prev;t.run=min(255,p.run);t.ones=min(255,p.ones);t.last=p.y;t.word=p.word;
  t.tail=min(255,p.prevN);t.prefix=p.pre&255;t.already=min(p.count,255);t.history=p.ep8;t.index1=min(255,p.group);t.seq=seq;
 };
 auto save=[&](const Token&t){Token2 u{t,r};out.write((char*)&u,sizeof u);};
 auto pop=[](int k){return k?32-__builtin_clz(unsigned(k)):0;};
 while(!f.end()){
  int k=f.byte();
  if(k==255){
   assert(seq+1==ends);++seq;memset(sp,0,sizeof sp);memset(a,0,sizeof a);memset(fr,0,sizeof fr);r=Rich{};runs=0;age=0;vol=0;last=37;lastPlane=0;p=Prefix{};preceding={};continue;
  }
  assert(seq==ends);
  if(k==254){++ends;continue;}
  if(k>=64){
   int n=k-64;assert(n<=32);uint32_t input=0;memcpy(&input,f.next((n+7)/8),(n+7)/8);
   for(int j=n-1;j>=0;j--){Token t=preceding;t.c=1362;t.u=t.r=t.w=256;t.role=37;t.y=(input>>j)&1;fill(t);save(t);p.bit(t.y);eps++;}
   continue;
  }
  if(k==1){memcpy(sp,f.next(48),48);continue;}
  if(k==2){memcpy(a,f.next(42),42);continue;}
  if(k==3){memcpy(fr,f.next(32),32);continue;}
  assert(k==0);auto*z=f.next(4);uint16_t code=word(z),raw=word(z+2);int c=code&2047;assert(c<1362&&raw<512&&(code>>11)<=1);
  int g=st2::family[c];auto*e=pr.next(3+wide[g]);uint16_t row=word(e);U role=e[2];assert(role<37&&row<512);changed+=row!=raw;
  if(wide[g]){
   int task=g==1?role-1:g==10?role-10:g==13?role-13:g==6?role-20:g==14?role-24:0;
   assert(task>=0&&task<4);int shift=0;
   for(unsigned j=0;j<wide[g];j++)if(e[3+j]!=255){
    auto&q=rules[g][j];assert(e[j+3]<64);shift+=q.bias+q.m[task]*q.w[e[3+j]];reads++;
   }
   if(project(raw,shift)!=row){cerr<<"alignment failure "<<regular<<" c "<<c<<" g "<<g<<" task "<<task<<" r "<<raw<<" pred "<<row<<" calc "<<project(raw,shift)<<" shift "<<shift<<endl;return 1;}
   matched++;ex.write((char*)e+3,wide[g]);
  }
  Record rec{code,raw,row,U(seq),role,U(a[0]),U(a[3]),U(a[4]),U(a[5]),U(a[6]),U(a[13]),U(a[14]),U(a[15])};
  Token t{uint16_t(c),raw,row,row,U(code>>11),role,rec.phase,rec.plane,rec.lw,rec.lh,rec.depth,rec.mode,rec.skip,rec.merge};fill(t);
  if(t.role!=last)runs=0;
  if(t.phase!=8||t.plane!=lastPlane||t.role==30){vol=0;age=0;}
  const int ar=a[4]+a[5];
  r.geo=clamp(8+int(a[4])-int(a[5]),0,15)*8+min(7,ar/2);
  const auto rel=[&](int j){return !sp[j]?0:clamp(4+ar-int(sp[j])-int(sp[j+1]),1,7);};
  r.sp=rel(0)*8+rel(2);
  r.fr=8*min(7,int(fr[10]))+min(7,int(fr[11]));
  r.occupied=8*min(7,(int(sp[18])+int(sp[19]))/2)+min(7,int(sp[22]));
  r.shape=(min(7,int(a[7]))<<3)+min(7,int(a[8]));
  r.quality=32*min(1,int(a[1]))+clamp((int(a[19])-64)/2,0,31);
  r.split=min(7,int(a[9]))*8+min(7,int(a[10]));
  r.legal=min(63,int(a[11]));r.route=min(7,int(a[2])*4+int(a[3]))*8+min(7,int(a[18]));
  r.loc=8*min(7,pop(age))+min(7,pop(vol));r.recency=8*min(7,pop(runs))+min(7,pop(t.already));
  r.vol=8*min(7,int(fr[6]))+min(7,int(fr[7]));
  save(t);regular++;last=t.role;runs++;lastPlane=t.plane;age++;vol+=t.y;preceding=t;p.inc(Regular{rec,row,0});
 }
 out.close();ex.close();assert(out&&ex&&pr.end()&&seq+1==ends&&ends==stoi(argv[2])&&regular);
 cout<<regular<<" "<<eps<<" "<<matched<<" "<<reads<<" "<<ends<<" "<<changed<<endl;
}
