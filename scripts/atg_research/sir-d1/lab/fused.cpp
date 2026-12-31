#include "observations.hpp"
struct Line{int8_t value[2726]{};unsigned fam=0,fold=0;};
inline int shade(int u){return (u^(u>>4)^(u>>8))&15;}
inline int owner(int u){return u>=2?st2::family[(u>>1)-1]:20;}
struct Profile{
 string id;int n=0;bool early=false,exact=false;Line*rows[1362][4]{};
 void input(istream&f){
  f>>early>>exact;
  for(int i=0;i<n;i++){int c,j,t,v;f>>c>>j>>t>>v;assert(f&&abs(v)<=96&&v);
   Line*&a=rows[c][j];if(!a)a=new Line;
   assert(!a->value[t]);a->value[t]=v;
   a->fam|=1u<<owner(t);a->fold|=1u<<shade(early&&j==0?t/2:t);
  }
 }
};
struct Stats{
 long long n=0,any=0,rows=0,mask=0,fold=0,nonzero=0,late=0,correction=0,changed=0;
 int maxreads=0;
 double lo[2]{},hi[2]{},two[2]{},cf=0,ca=0;
 long long ambiguous[2]{},n1=0;
 void disp(ostream&o)const{
  o<<n<<','<<any<<','<<rows<<','<<mask<<','<<fold<<','<<nonzero<<','<<late<<','<<correction<<','<<changed<<','<<maxreads;
  for(int m=0;m<2;m++)o<<','<<two[m]<<','<<lo[m]<<','<<hi[m]<<','<<ambiguous[m];
  o<<','<<cf<<','<<ca<<','<<n1<<'\n';
 }
};
static int low[512][512],high[512][512];
int main(){
 init();ifstream f("work/list.txt"),models("meta/struct.txt");Case k;int num=0;
 vector<Profile>plans; string name;int n;while(models>>name>>n){plans.emplace_back();auto&v=plans.back();v.id=name;v.n=n;v.input(models);}
 assert(plans.size()>=12);
 for(int r=0;r<512;r++){
  for(int p=0;p<512;p++){low[r][p]=99;high[r][p]=-99;}
  for(int j=-48;j<=48;j++){int p=odds(r,j);low[r][p]=min(j,low[r][p]);high[r][p]=j;}
 }
 ofstream out("tables/fusions.csv");
 out<<setprecision(14)<<"case,method,unit,events,seen,queries,family,fold,nonzero,y_sensitive,corrected,moved,peak,seq508,low508,high508,amb508,seq567,low567,high567,amb567,sig,shared,single_row\n";
 while(k.read(f)){
  vector<array<Stats,10>>summary(plans.size());
  File scales("work/"+k.name+".sc");
  visit(k,[&](const Event&e){
   constexpr int index[20]={0,0,2,1,1,1,6,6,8,5,3,8,9,4,7,7,8,8,7,6};
   int g=index[e.g],c=e.c,y=e.y,orig=e.raw;
   auto*sc=(const int8_t*)scales.next(2);
   if(!plans[0].rows[c][0]&&!plans[0].rows[c][1]&&!plans[0].rows[c][2]&&!plans[0].rows[c][3]){
    for(auto&x:summary)x[g].n++;
    return;
   }
   int family[4],code[4];for(int j=0;j<4;j++){family[j]=1<<owner(e.h[j]);code[j]=1<<shade(e.h[j]);}
   int prev=1<<shade(e.h[0]/2);
   for(int i=0;i<int(plans.size());i++){
    auto&p=plans[i];auto&r=summary[i][g];++r.n;
    int d=0,reads=0;
    for(int j=0;j<4;j++)if(auto*slot=p.rows[c][j]){
     ++r.rows;++reads;int token=e.h[j];int w=slot->value[token];
     bool mask=(slot->fam&family[j]),fold=slot->fold&(p.early&&j==0?prev:code[j]);assert(!w||(mask&&fold));
     r.mask+=mask;r.fold+=fold;r.nonzero+=w!=0;
     d+=w;
     if(j==0&&token>0&&slot->value[token^1]!=w){r.late++;assert(!p.early);}
    }
    r.maxreads=max(r.maxreads,reads);r.any+=reads!=0;
    int mul=1+int(p.early);int dh=cut(clamp(d,-48*mul,48*mul),mul*(g==9?1:4));
    if(!dh)continue;
    r.correction++;
    for(int m=0;m<2;m++){
     int z=e.row[m],s=sc[m];
     int l=s==127?low[orig][z]:s,h=s==127?high[orig][z]:s;
     assert(l<=h&&(!p.exact||s!=127));
     double old=paid(y,z);
     r.two[m]+=old-paid(y,odds(z,dh));
     int v=odds(orig,l+dh),w=odds(orig,h+dh);
     double a=old-paid(y,v),b=old-paid(y,w);
     r.lo[m]+=min(a,b);r.hi[m]+=max(a,b);r.ambiguous[m]+=v!=w;
     if(m==1&&v==w){
      r.n1++;r.changed+=v!=z;
      (g==9?r.cf:r.ca)+=a;
     }
    }
   }
  });
  assert(scales.end());
  for(int g=0;g<10;g++)for(size_t i=0;i<plans.size();i++){
   out<<k.name<<','<<plans[i].id<<','<<g<<',';summary[i][g].disp(out);
  }
  if(++num%8==0)cerr<<num<<endl;
 }
 assert(num==64&&out);
}
