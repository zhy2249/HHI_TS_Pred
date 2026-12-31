#include "observations.hpp"
struct Page{int8_t w[2726]{};int mask=0;};
int nibble(int x){return (x^(x>>4)^(x>>8))&15;}
struct Plan{
 string id;int n;bool early;Page*a[1362][4]{};
 void build(istream&f){
  f>>early;
  for(int i=0;i<n;i++){
   int c,j,h,w;f>>c>>j>>h>>w;assert(f&&w&&abs(w)<=96);
   if(!a[c][j])a[c][j]=new Page;
   a[c][j]->w[h]=w;a[c][j]->mask|=1<<nibble(early&&j==0?h/2:h);
  }
 }
};
struct Stats{
 int n=0,device=0,hits=0,queries=0,filter=0,ny=0,changes=0,removed=0,peak=0,late=0;
 double gain[2]{},normal=0;
};
int main(){
 init();ifstream list("work/list.txt"),defs("meta/replacement.txt");Case k;vector<Plan>p;string id;int n;
 while(defs>>id>>n){p.emplace_back();auto&u=p.back();u.id=id;u.n=n;u.build(defs);}
 assert(p.size()>=10);
 ofstream z("tables/joint.csv");
 z<<setprecision(14)<<"case,method,reader,n,enabled,hits,rows,filter,nonzero,changes,removed,peak,late,save508,save567,without_parent\n";
 int count=0;
 while(k.read(list)){
  vector<array<Stats,6>> eval(p.size());File sc("work/"+k.name+".sc");
  visit(k,[&](const Event&e){
   auto*scale=(const int8_t*)sc.next(2);
   int g=e.g==18?0:e.part==9?1:e.g==12?2:e.g==10?3:e.g==6?4:e.g==14?5:-1;
   if(g<0)return;
   bool repl=g<3;bool del=g<2;
   assert(repl||(scale[0]!=127&&scale[1]!=127));
   assert(g!=2||e.raw==e.row[1]);
   int c=e.c,y=e.y;int bit[4];
   for(int j=0;j<4;j++)bit[j]=1<<nibble(e.h[j]);
   int h0=1<<nibble(e.h[0]>>1);
   for(size_t i=0;i<p.size();i++){
    auto&r=eval[i][g];auto&v=p[i];r.n++;
    if(del)r.removed+=g==0?15:22;
    int d=0,reads=0,fold=0;
    for(int j=0;j<4;j++)if(auto*page=v.a[c][j]){
     int w=page->w[e.h[j]];
     d+=w;reads++;
     int ok=(page->mask&(v.early&&!j?h0:bit[j]))!=0;
     assert(ok||!w);fold+=ok;r.ny+=w!=0;
     if(j==0&&e.h[0]>0&&w!=page->w[e.h[0]^1]){r.late++;assert(!v.early);}
    }
    if(reads)r.device++;
    r.queries+=reads;r.filter+=fold;r.peak=max(r.peak,fold);r.hits+=(fold>0);
    int m=1+int(v.early);int delta=cut(clamp(d,-48*m,48*m),m*(repl?1:4));
    if(!delta&&!repl)continue;
    for(int l=0;l<2;l++){
     int s=repl?0:int(scale[l]);
     int row=odds(e.raw,s+delta);
     r.gain[l]+=paid(y,e.row[l])-paid(y,row);
     if(l)r.changes+=row!=e.row[l];
    }
    r.normal+=paid(y,e.raw)-paid(y,odds(e.raw,delta));
   }
  });
  assert(sc.end());
  for(size_t i=0;i<p.size();i++)for(int j=0;j<6;j++){
   auto&r=eval[i][j];z<<k.name<<','<<p[i].id<<','<<j<<','<<r.n<<','<<r.device<<','<<r.hits<<','<<r.queries<<','<<r.filter<<','<<r.ny<<','<<r.changes<<','<<r.removed<<','<<r.peak<<','<<r.late<<','<<r.gain[0]<<','<<r.gain[1]<<','<<r.normal<<'\n';
  }
  if(++count%16==0)cerr<<count<<endl;
 }
 assert(count==64&&z);
}
