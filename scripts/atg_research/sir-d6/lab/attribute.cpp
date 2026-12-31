#include "affine.hpp"
#include <omp.h>
const int who[38]={1,1,1,1,3,3,3,6,6,6,4,4,4,5,5,5,5,2,2,2,7,7,7,7,8,8,8,8,7,9,9,9,8,9,9,8,7,0};
static_assert(sizeof(who)/sizeof(int)==38);
constexpr int methods=8;
struct Summary{
 long n=0,processed=0;double prior=0,base=0,bits[methods]{},peak=0;long differ=0;
 void report(ostream&f,int id,int role)const{
  f<<id<<","<<role<<","<<n<<","<<processed<<","<<prior<<","<<base;
  for(double x:bits)f<<","<<base-x;
  f<<","<<peak<<","<<differ<<"\n";
 }
};
int main(int argc,char**argv){
 setup();assert(argc==2);string sub=argv[1];assert(sub=="select"||sub=="check");
 ifstream rows("work/"+sub+".txt");Meta m;vector<Meta>data;
 while(m.next(rows))data.push_back(m);
 vector<string>lines(data.size());
 #pragma omp parallel num_threads(2)
 {
  Model model(2),fix(1),static0(0),static3(0);
  model.load("S16_2_4");fix.load("S16_1_4");static0.load("S16_0_4");static3.load("S16_0_3");
  #pragma omp for schedule(dynamic)
  for(int l=0;l<int(data.size());l++){
   Meta entry=data[l];Input a(entry);Extra z(entry);Cell cur,control;
   double hist[10][H]{};Summary s[38]{};
   for(int i=0;i<int(a.n);i++){
    if(!i||a[i].seq!=a[i-1].seq){memset(hist,0,sizeof hist);model.clear();fix.clear();}
    auto&e=a[i];int family=who[e.role];Atom f{};f.set(e,z[i]);auto&r=s[e.role];r.n++;
    r.prior+=price[e.role==37?512:e.u][e.y];r.base+=price[f.r][e.y];
    if(f.pass()){for(auto&v:r.bits)v+=1.;continue;}
    r.processed++;
    float d=model.query(f,cur);float q[methods]{};
    q[0]=d;q[1]=static0.query(f,control);q[2]=static3.query(f,control);q[3]=fix.query(f,control);fix.commit(f,control);
    for(int j=0;j<H;j++){
     float now=cur.ctx.z[j]-cur.old.z[j],dir=cur.dir.z[j];
     double self=hist[family][j],all=0;
     for(int b=0;b<10;b++)all+=hist[b][j];
     r.peak=max(r.peak,abs(double(cur.old.z[j])-all));
     q[4]+=dir*now;q[5]+=dir*(now+float(self));q[6]+=dir*(now+float(all-self));q[7]+=dir*cur.old.z[j];
    }
    model.commit(f,cur);
    for(int j=0;j<H;j++){
     double k=cur.gate.z[j];
     for(int b=0;b<10;b++)hist[b][j]*=k;
     hist[family][j]+=(1.-k)*cur.write.z[j];
    }
    int rows0[methods];
    for(int j=0;j<methods;j++){rows0[j]=interval(f.r,.75f*q[j]);r.bits[j]+=price[rows0[j]][e.y];}
    r.differ+=interval(f.r,.75f*(q[4]+q[7]))!=rows0[0];
   }
   ostringstream str;str<<setprecision(16);
   for(int j=0;j<38;j++){assert(s[j].peak<.00001);s[j].report(str,entry.id,j);}
   lines[l]=str.str();
   #pragma omp critical
   {cerr<<l<<" "<<entry.id<<endl;}
  }
 }
 ofstream out("tables/contribution_"+sub+".csv");
 out<<"i,role,n,processed,raw,old,main,static4,static3,fix,terms,own,other,memory,peak,differ\n";
 for(auto&line:lines)out<<line;
}
