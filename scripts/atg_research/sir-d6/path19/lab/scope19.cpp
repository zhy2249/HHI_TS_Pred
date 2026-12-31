#include "measure18.hpp"
#include "run18.hpp"
struct Activity{
 uint64_t n=0,match=0,same=0,stop=0,lead=0,edges=0;
 int task=-1,part=-1;
 double cold=0,legacy=0,plain=0,stage=0,prior=0,nom=0,sumkl=0;
 inline void add(direct18::Wave&p,const Event&e,const Side&s,int step,int q,int y){
  n++;int u=e.role==37?512:e.u;int host=e.role==37?512:e.r;
  int a=abs(q-host);same+=!a;
  bool ep=p.writing;
  bool first=!p.hist.ongoing;
  if(!ep){
   stop+=!(p.word.kind==1&&y&&p.hist.part<7);
   lead+=first;
   if(first)edges+=p.filter.used;
  }
  int ph=which(e)>=0?s.val[12]:0;
  if(n==1){task=p.t;part=ph;}
  else{if(task!=p.t)task=-1;if(part!=ph)part=-1;}
  cold+=price[u][y];legacy+=price[host][y];nom+=price[q][y];match+=q==u;
  plain+=price[(ep?q:p.row)][y];stage+=price[ep?q:p.record][y];
  if(!ep){
   int t=clamp(((p.residue+32)>>6),-4096,4096);
   prior+=price[forecast11::project11(p.record,t)][y];
  }else prior+=price[q][y];
  double r=prob4(q);
  sumkl+=(1.-r)*(price[host][0]-price[q][0])+r*(price[host][1]-price[q][1]);
 }
 void out(ostream&o,int i,int type,int id)const{
  if(n)o<<i<<','<<type<<','<<id<<','<<task<<','<<part<<','<<n<<','<<cold<<','<<legacy<<','<<plain<<','<<stage<<','<<prior<<','<<nom<<','<<sumkl<<','<<same<<','<<match<<','<<stop<<','<<lead<<','<<edges<<'\n';
 }
};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 auto list=files(part);vector<string>rec(list.size()),dig(list.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];Study d(m,part);direct18::Wave p;p.prepare(".");
  vector<Activity>roles(49),cells(49*8*8),ids(1424);
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int frame,int q,int y){
   int t=u.t,k=which(e)>=0?s.val[12]:0,c=e.role==37?1363+ep_site(s.line):e.c;
   int mass=e.role==37?256:min(int(e.r),511-e.r);
   int bin=min(7,max(0,len(mass)-1));
   assert(k>=0&&k<=7&&t>=0&&t<49&&c<1424);
   for(auto*r:{&roles[t],&cells[t*64+k*8+bin],&ids[c]})r->add(u,e,s,frame,q,y);
  });
  ostringstream os;os<<setprecision(17);
  for(int t=0;t<49;t++)roles[t].out(os,m.id,0,t);
  for(int c=0;c<int(cells.size());c++)cells[c].out(os,m.id,1,c);
  for(int c=0;c<1424;c++)ids[c].out(os,m.id,2,c);
  rec[j]=os.str();dig[j]=to_string(m.id)+","+to_string(h)+"\n";
  if(j%10==0)cerr<<j<<endl;
 }
 string r="i,kind,id,task,part,n,cold,host,raw,mean,previous,cost,div,host_match,current_match,advance,first,cells\n",d="i,digest\n";
 for(size_t j=0;j<list.size();j++)r+=rec[j],d+=dig[j];
 p5::save5("path19/tables/digest_"+part+".csv",d.data(),d.size());
 p5::save5("path19/tables/scope_"+part+".csv",r.data(),r.size());
}
