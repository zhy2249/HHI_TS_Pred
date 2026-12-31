#include "schedule25.hpp"
namespace span25{
struct Item{
 uint64_t n=0,active=0,change=0,write=0,part=0,begin=0,end=0,runs=0,maxlen=0;
 double cur=0,pr=0,ref=0,skip=0;
 void add(int y,int a,int b,int r,int q,bool p){
  n++;cur+=price[a][y];pr+=price[b][y];ref+=price[r][y];skip+=price[q][y];
  change+=r!=q;active+=p;
 }
 void print(ostream&v){
  v<<n<<','<<active<<','<<change<<','<<write<<','<<part<<','<<begin<<','<<end<<','<<runs<<','<<maxlen<<','<<cur<<','<<pr<<','<<ref<<','<<skip<<'\n';
 }
};
struct Audit:Full{
 int mask=0;int rule=0;bool omitted=false;
 int query(const Event&e,const Side&s){
  t=roleID(e,s);omitted=mask>>coarse(t)&1;
  if(!omitted)return Full::query(e,s);
  ++j;
  if(t==37||t==38){assert(ready);ready=false;}
  row=rule==1?raw25(e):backoff(e);
  return row;
 }
 void commit(int y){
  if(!omitted)Full::commit(y);
  else if(rule==2)edge.push<0>(t,row,y);
 }
};
void run(const string&part){
 auto all=files(part);int n0=all.size();
 vector<string>tables(n0),expo(n0),wide(n0),profiles(n0);
 double st=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int i=0;i<n0;i++){
  auto&m=all[i];Source d(m,part);vector<uint16_t>rows(d.x.n);
  vector<uint8_t>groups(d.x.n),roles(d.x.n);
  ostringstream o,p,q,a;p<<setprecision(17);o<<setprecision(17);q<<setprecision(17);a<<setprecision(17);
  bool design=part=="select";
  vector<pair<int,int>> plans={{0,0}};
  if(design){
   for(int k=0;k<7;k++)plans.push_back({1<<k,0});
   for(int g:{1,5,13,17,29,61,93,125})plans.push_back({g,2});
   for(int g:{1,13,125,127})plans.push_back({g,1});
  }
  for(auto [mask,r]:plans){
   Audit v;v.init(d);v.mask=mask;v.rule=r;
   Item piece[49]{},summary[7]{},phase[2][7]{};
   int frame=0,prev=-1,tag=-1,bucket=-1;size_t j=0,run=0;
   Measure w;
   auto h=d.visit(v,[&](auto&u,const Event&e,const Side&s,int f,int z,int y){
    int t=roleID(e,s),g=coarse(t);assert(t>=0&&t<49);
    if(!mask){rows[j]=z;groups[j]=g;roles[j]=t;}
    int h=rows[j];assert(groups[j]==g&&roles[j]==t);
    if(frame!=f){if(frame)w.flush();frame=f;prev=-1;tag=-1;bucket=0;}
    w.post(z,y,f==1,e.role==37);
    int cut=(s.flag&16)||g!=prev;
    if(cut){run=0;summary[g].runs++;}run++;
    summary[g].maxlen=max<uint64_t>(summary[g].maxlen,run);
    if(t!=tag)piece[t].runs++;
    int low=m.cfg=="RA"?f<=2:f==1;
    auto row=[&](Item&b){
     b.add(y,raw25(e),backoff(e),h,z,!u.omitted&& !u.writing);
     if(!u.omitted&&!u.writing){
      b.write+=!(u.word.kind==1&&y&&u.hist.part<7);
      b.begin+=!u.hist.ongoing;
      b.end+=u.hist.ongoing;
     }
     b.part+=e.role==37;
    };
    row(summary[g]);if(!mask){row(piece[t]);row(phase[low][g]);}
    prev=g;tag=t;j++;
   });
   w.flush();assert(h==w.digest&&j==v.j&&j==d.x.n&&frame==m.frames);
   q<<m.id<<','<<mask<<','<<r<<','<<h<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<w.ep<<'\n';
   for(int k=0;k<7;k++){
    o<<m.id<<','<<mask<<','<<r<<','<<k<<',';summary[k].print(o);
    if(!mask)for(int l=0;l<2;l++){a<<m.id<<','<<l<<','<<k<<',';phase[l][k].print(a);}
   }
   if(!mask)for(int k=0;k<49;k++){p<<m.id<<','<<k<<',';piece[k].print(p);}
  }
  tables[i]=o.str();expo[i]=p.str();wide[i]=q.str();profiles[i]=a.str();
  if(i%5==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 auto save=[&](string file,string head,const auto&v){
  for(auto&r:v)head+=r;
  store25(file+"_"+part,head);
 };
 string b="n,active,change,writes,ep,starts,cont,runs,max,cur,prior,ref,skip\n";
 save("sections","i,mask,rule,group,"+b,tables);save("tasks","i,task,"+b,expo);
 save("phase","i,low,group,"+b,profiles);
 save("charge","i,mask,rule,digest,payload,cost,first,ep\n",wide);
}
}
int main(int argc,char**argv){setup();for(int n=1;n<argc;n++)span25::run(argv[n]);}
