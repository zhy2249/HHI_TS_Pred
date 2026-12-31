#include "bv_engine.hpp"
#include <omp.h>
const float amp[6]={0,.5f,.75f,.875f,1,1.125f};
static inline int predict_row(const Token2&e,int seed,float v,float alpha){
 int off=clamp(int(lroundf((v*alpha)*(16.f/logf(2.f)))),-48,48);
 if(e.role==37){
  if(!off)return 512;
  return off<0?511-odds(256,-off):odds(256,off);
 }
 return odds(seed,off);
}
int mix(int a,int b,int i,bool ep){
 if(!i)return a;if(i==4)return b;
 int t=(4-i)*(a==512?512:a*2+1)+i*(b==512?512:b*2+1);
 return ep&&t==2048?512:t/8;
}
struct Group{
 double raw=0,old=0,cost[6]{},open[6]{};
 int n=0,head=0,changes[6]{};
 void save(int i,const Token2&e,int r){
   double v=r==512?1.:paid(e.y,r);
   cost[i]+=v;if(!e.seq)open[i]+=v;
   changes[i]+=r!=(e.role==37?512:e.r);
 }
};
struct Setting{int epoch,reg,ep;};
void freeFile(string path){
 int fd=open(path.c_str(),O_RDONLY);assert(fd!=-1);posix_fadvise(fd,0,0,POSIX_FADV_DONTNEED);close(fd);
}
void score(string list,string tag,int early,int idA=-1,int idD=-1){
 bool pre=early>0;
 Setting pair[2];
 if(!pre){
  ifstream chosen("meta/bv_choice.txt");for(auto&u:pair)chosen>>u.epoch>>u.reg>>u.ep;assert(chosen);
 }else for(auto&u:pair)u={early,0,0};

 ifstream f(list);string path;int id,frames,count=0;
 auto fn="tables/"+tag+".csv";ofstream out(fn+".partial");out<<setprecision(16);
 out<<"id,task,n,first_n,current,original";
 for(int i=0;i<(pre?12:5);i++)out<<",c"<<i<<",first"<<i<<",changed"<<i;
 out<<'\n';
 struct Item{int id;string path;int frames;size_t length;};
 vector<Item> jobs;
 while(f>>id>>path>>frames)jobs.push_back({id,path,frames,filesystem::file_size(path)});
 vector<string> pieces(jobs.size());vector<int> order;
 for(int j=0;j<int(jobs.size());j++)order.push_back(j);
 sort(order.begin(),order.end(),[&](int i,int j){return jobs[i].length>jobs[j].length;});
 #pragma omp parallel num_threads(3)
 {
  Engine a(false),d(true);a.load("BV_A"+to_string(pair[0].epoch));d.load("BV_D"+to_string(pair[1].epoch));
 #pragma omp for schedule(dynamic,1)
 for(int q=0;q<int(order.size());q++){
  int pos0=order[q];
  const auto&j0=jobs[pos0];
  int id=j0.id,frames=j0.frames;string path=j0.path;
  ostringstream out;out<<setprecision(16);
  int groups=pre?2:38;Group stat[38]{};
  {
   Buffer b(path);a.data=d.data=&b;
   assert(int(b.spans.size())==frames);
   for(int fr=0;fr<frames;fr++){
    if(pre&&fr!=0&&fr!=1&&fr!=frames/2&&fr!=frames-1)continue;
    auto[pos,len]=b.spans[fr];a.clear();d.clear();Cell lastA,lastD;
    for(auto j=pos;j<pos+len;j++){
     const auto&e=b.p[j];assert(e.seq==fr&&e.role<=37&&e.u<512&&e.r<512);
     bool ep=e.role==37;
     float x=clamp(a.predict(e,lastA),-2.f,2.f),y=clamp(d.predict(e,lastD),-2.f,2.f);
     auto&r=stat[pre?ep:int(e.role)];r.n++;r.head+=fr==0;
     r.raw+=ep?1.:paid(e.y,e.u);r.old+=ep?1.:paid(e.y,e.r);
     if(pre){
      for(int i=0;i<6;i++){
       r.save(i,e,predict_row(e,e.r,x,amp[i]));
       stat[2+ep].save(i,e,predict_row(e,e.u,y,amp[i]));
      }
     }else{
      int r1=predict_row(e,e.r,x,amp[ep?pair[0].ep:pair[0].reg]);
      int r2=predict_row(e,e.u,y,amp[ep?pair[1].ep:pair[1].reg]);
      for(int i=0;i<5;i++)r.save(i,e,mix(r1,r2,i,ep));
     }
     a.commit(e,lastA);d.commit(e,lastD);
    }
   }
  }
  freeFile(path);freeFile(path.substr(0,path.size()-5)+".extra");
  for(int j=0;j<groups;j++){
   auto&r=stat[j];out<<id<<","<<j<<","<<r.n<<","<<r.head<<","<<r.raw<<","<<r.old;
   for(int i=0;i<(pre?12:5);i++){
    auto&v=stat[j+2*(i>=6)];out<<","<<v.cost[i%6]<<","<<v.open[i%6]<<","<<v.changes[i%6];
   }
   out<<'\n';
  }
  pieces[pos0]=out.str();
  #pragma omp critical
  if(++count%8==0)cerr<<tag<<" "<<count<<" elapsed "<<omp_get_wtime()<<endl;
 }
 }
 for(auto&z:pieces)out<<z;
 assert(count==(list=="meta/bv_dev.list"?35:64));out.close();assert(out);
 int fd=open((fn+".partial").c_str(),O_RDONLY);assert(fd!=-1);int rc=fsync(fd);assert(!rc);close(fd);
 rc=rename((fn+".partial").c_str(),fn.c_str());assert(!rc);
}
int main(int argc,char**argv){
 setup5();assert(argc==2);int n=stoi(argv[1]);assert(n>=-1&&n<=4);
 if(n>=1)score("meta/bv_dev.list","bv_pre"+to_string(n),n);
 if(n==0)score("meta/bv_dev.list","bv_full",0);
 if(n==-1)score("meta/bv_eval.list","bv_test",0);
}
