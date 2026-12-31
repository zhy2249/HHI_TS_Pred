#include "observations.hpp"
const int F[20]={0,0,2,1,1,1,6,6,8,5,3,8,8,4,7,7,8,8,7,6};
struct Line{int8_t value[2726]{};unsigned fam=0,fold=0;};
inline int shade(int u){return (u^(u>>4)^(u>>8))&15;}
inline int owner(int u){return u>=2?st2::family[(u>>1)-1]:20;}
struct Profile{
 string id;int n;
 Line*rows[1362][4]{};
 void input(istream&f){
  for(int i=0;i<n;i++){
   int c,j,t,v;f>>c>>j>>t>>v;assert(f&&v==W4[c][j][t]&&v);
   Line*&a=rows[c][j];if(!a)a=new Line;
   assert(!a->value[t]);a->value[t]=v;
   a->fam|=1u<<owner(t);a->fold|=1u<<shade(t);
  }
 }
};
struct Stats{
 long long n=0,any=0,rows=0,mask=0,fold=0,nonzero=0,late=0,correction=0,changed=0;
 int maxreads=0;
 double s=0,v=0,early=0,weak=0,nohit=0,both=0,lag=0,single=0,lo=0,hi=0;
 long long ambiguous=0,fullrange=0;
 void disp(ostream&o)const{
  o<<n<<','<<any<<','<<rows<<','<<mask<<','<<fold<<','<<nonzero<<','<<late<<','<<correction<<','<<changed<<','<<maxreads<<','<<s<<','<<v<<','<<early<<','<<weak<<','<<nohit<<','<<both<<','<<lag<<','<<single<<','<<lo<<','<<hi<<','<<ambiguous<<','<<fullrange<<'\n';
 }
};
static int low[512][512],high[512][512],near0[512][512];
static double X[512],rho[512][512];
struct Geometry{
 int64_t n=0;double a=0,b=0,aa=0,ab=0,bb=0;
 void push(int y,int raw,int r,int delta){
  double p=(r+0.5)/512.,u=delta*log(2.)/16,w=rho[raw][r],e=y-p,t=p*(1-p);
  ++n;a+=e*u;b+=e*w;aa+=t*u*u;bb+=t*w*w;ab+=t*w*u;
 }
};
int main(){
 init();ifstream f("work/list.txt"),models("meta/keep.txt");Case k;int num=0;
 vector<Profile>plans; string name;int n;while(models>>name>>n){plans.emplace_back();auto&v=plans.back();v.id=name;v.n=n;v.input(models);}
 assert(plans.size()>=12);
 for(int r=0;r<512;r++)X[r]=log((r+.5)/(511.5-r));
 for(int r=0;r<512;r++){
  for(int p=0;p<512;p++){low[r][p]=99;high[r][p]=-99;near0[r][p]=99;rho[r][p]=X[p]-X[r];}
  for(int j=-48;j<=48;j++){int p=odds(r,j);low[r][p]=min(j,low[r][p]);high[r][p]=j;if(abs(j)<abs(near0[r][p]))near0[r][p]=j;}
 }
 ofstream out("tables/prices.csv"),xx("tables/gradient.csv");
 out<<setprecision(14)<<"case,method,unit,events,seen,queries,family,fold,nonzero,y_sensitive,corrected,moved,peak,extra508,extra567,early,weak,neutral,same_side,first3,fused0,fused_min,fused_max,ambiguous,outside\n";
 xx<<setprecision(14)<<"case,unit,n,gh,gv,hh,hv,vv\n";
 while(k.read(f)){
  vector<array<Stats,10>>summary(plans.size());
  Geometry gg[10]{};
  visit(k,[&](const Event&e){
   int g=e.g==12?9:F[e.g],c=e.c,y=e.y,rs=e.row[0],rv=e.row[1];
   int orig=e.raw,hl=low[orig][rv],hh=high[orig][rv],hn=near0[orig][rv];
   gg[g].push(y,orig,rv,e.delta);
   if(!plans[0].rows[c][0]&&!plans[0].rows[c][1]&&!plans[0].rows[c][2]&&!plans[0].rows[c][3]){
    for(auto&x:summary)x[g].n++;
    return;
   }
   int family[4],code[4];for(int j=0;j<4;j++){family[j]=1<<owner(e.h[j]);code[j]=1<<shade(e.h[j]);}
   for(int i=0;i<int(plans.size());i++){
    auto&p=plans[i];auto&r=summary[i][g];++r.n;
    int d=0,r0=0,d3=0,reads=0,potential=0;
    for(int j=0;j<4;j++)if(auto*slot=p.rows[c][j]){
     ++r.rows;++reads;int token=e.h[j];int w=slot->value[token];
     r.mask+=!!(slot->fam&family[j]);r.fold+=!!(slot->fold&code[j]);r.nonzero+=w!=0;
     d+=w;if(j<3)d3+=w;
     if(j==0&&token>0){r0=slot->value[token^1]-w;r.late+=r0!=0;}
     potential|=(w!=0);
    }
    r.maxreads=max(r.maxreads,reads);r.any+=reads!=0;
    if(!potential&&!r0)continue;
    int factor=g==9?1:4;
    int dh=cut(clamp(d,-48,48),factor);
    int dp=cut(clamp(2*d+r0,-96,96),factor*2);
    double before=paid(y,rv);
    auto price=[&](int raw,int j){return paid(y,raw)-paid(y,odds(raw,j));};
    double change=price(rv,dh);
    r.s+=price(rs,dh);r.v+=change;r.early+=price(rv,dp);
    r.weak+=price(rv,cut(clamp(d,-48,48),4));r.lag+=price(rv,cut(clamp(d3,-48,48),factor));
    r.nohit+=(rv==orig)*change;r.both+=((rv-orig)*dh>0)*change;
    r.correction+=dh!=0;r.changed+=odds(rv,dh)!=rv;
    if(!dh)continue;
    assert(hl<=hh&&hn>=hl&&hn<=hh);
    r.ambiguous+=(hl!=hh);r.fullrange+=abs(hl+dh)>48||abs(hh+dh)>48;
    double l=before-paid(y,odds(orig,hl+dh)),h=before-paid(y,odds(orig,hh+dh));
    r.lo+=min(l,h);r.hi+=max(l,h);r.single+=before-paid(y,odds(orig,hn+dh));
   }
  });
  for(int g=0;g<10;g++){
   for(size_t i=0;i<plans.size();i++){
    out<<k.name<<','<<plans[i].id<<','<<g<<',';summary[i][g].disp(out);
   }
   auto &x=gg[g];xx<<k.name<<','<<g<<','<<x.n<<','<<x.a<<','<<x.b<<','<<x.aa<<','<<x.ab<<','<<x.bb<<'\n';
  }
  if(++num%8==0)cerr<<num<<endl;
 }
 assert(num==64&&out&&xx);
}
