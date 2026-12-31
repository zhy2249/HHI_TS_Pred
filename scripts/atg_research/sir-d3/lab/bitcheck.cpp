#define main unused_loader
#include "values.cpp"
#undef main
static int rounded(int u,int d,int skip,int rule0) {
 if(u>=256)return 0;
 const int v=d>64?64:(d<-64?-64:d);
 int c=rule0==3?1:rule0==2?3:skip?3:(rule0==0?1:0);
 int x=(c==3?(v+v+v):c==1?v:0);
 int y=(u>=128?16:8);x+=y/2;
 return x>=0?x/y:-((-x+y-1)/y);
}
int main(int argc,char**argv){
 base0();ofstream out("tables/check_lift.csv");out<<setprecision(16)<<"model,alias,cid,total,active,moves,cost,saved\n";
 ofstream sample("tables/fixture.csv");sample<<"case_id,event,raw,bit,flag,addresses\n";
 ofstream bands("tables/bands.csv");bands<<setprecision(16)<<"model,cid,upper,skip,total,old_cost,after_cost,changed,delta\n";
 for(int m=1;m<argc;m++){
  ReadoutD3 a;a.init(argv[m]);constexpr int g=4;
  File f("work/v4.data");const int len=4+width[4];bool given=false;
  for(auto&q:parts('v',g)){
   auto*p=f.next(len*q.n);double s0=0,all[4]{},lo[8]{},hi[8]{},diff[8]{};
   int enabled[4]{},change[4]{},cnt[8]{},jumps[8]{};
   for(int j=0;j<q.n;j++){
    Cost x(p+len*j);int d=a.apply(x,g);
    assert(x.a[3]!=255);
    int flag=!(x.a[3]&8);int id=(x.raw/128)*2+flag;
    int start=row(x.raw,d);
    double L=entropy[start][x.truth];s0+=L;cnt[id]++;lo[id]+=L;
    for(int h=0;h<4;h++){
     int adj=rounded(x.raw,d,flag,h);
     int ret=row(x.raw,d+adj);
     all[h]+=entropy[ret][x.truth];enabled[h]+=(x.raw<256&&(h!=1||flag));change[h]+=ret!=start;
     if(h==1){
      hi[id]+=entropy[ret][x.truth];jumps[id]+=ret!=start;
      if(m==1&&!given&&start!=ret&&d<0&&x.raw>=128){
       sample<<q.id<<','<<j<<','<<x.raw<<','<<x.truth<<','<<flag<<',';
       for(int i=0;i<width[g];i++)sample<<(i?" ":"")<<int(x.a[i]);
       sample<<'\n';given=true;
      }
     }
    }
   }
   for(int j=0;j<4;j++)out<<argv[m]<<','<<j<<','<<q.id<<','<<q.n<<','<<enabled[j]<<','<<change[j]<<','<<all[j]<<','<<s0-all[j]<<'\n';
   for(int j=0;j<8;j++)bands<<argv[m]<<','<<q.id<<','<<j/2<<','<<j%2<<','<<cnt[j]<<','<<lo[j]<<','<<hi[j]<<','<<jumps[j]<<','<<lo[j]-hi[j]<<'\n';
  }
  assert(f.end());
 }
}
