#include "cum.hpp"
using namespace node5;
struct Tot{
 double g=0,h=0;
};
struct Multi{
 float v[Q][32]{},z[Q][32]{};
 double grade[Q]{};
 void fit(const Pool&t,double ridge){
  for(int i=0;i<Q;i++){
   Tot a[32]{};auto&key=t.column[i];
   for(size_t j=0;j<t.g.size();j++){
    auto&w=a[key[j]];w.g+=t.g[j];w.h+=t.h[j];
   }
   grade[i]=0;
   for(int j=0;j<32;j++){
    v[i][j]=clamp(float(a[j].g/(a[j].h+ridge)),-.8f,.8f);
    z[i][j]=a[j].h;grade[i]+=a[j].g*v[i][j];
   }
  }
 }
};
void train5(const Pool&t,const Pool&s,int task,string&res){
 ostringstream w;w<<setprecision(12);vector<float>y;
 Multi m;m.fit(t,64);
 using Key=pair<int,int>;
 for(int j=0;j<Q;j++){
  Curve a;copy_n(m.v[j],32,a.w[j]);a.apply(s,y,j,j+1);report5(s,w,task,"field"+to_string(j),y);
 }
 vector<int>idx(Q);iota(idx.begin(),idx.end(),0);sort(idx.begin(),idx.end(),[&](int i,int j){return m.grade[i]>m.grade[j];});
 vector<pair<int,int>>groups={{0,Q},{0,8},{8,24},{24,Q}};
 for(auto [lo,hi]:groups)for(int reg:{48,256}){
  if(reg==256&&hi-lo<Q)continue;
  vector<float>b(t.g.size());Curve a;
  for(int epoch=1;epoch<=4;epoch++){
   for(int i:idx){
    if(i<lo||i>=hi)continue;
    auto&key=t.column[i];auto&x=a.w[i];
    double g[32]{};
    for(size_t k=0;k<t.g.size();k++){int c=key[k];g[c]+=t.g[k]-t.h[k]*b[k];}
    float delta[32];
    for(int j=0;j<32;j++){
     delta[j]=.75f*clamp(float((g[j]-reg*x[j])/(reg+m.z[i][j])),-.6f,.6f);
     x[j]+=delta[j];
    }
    for(size_t k=0;k<t.g.size();k++)b[k]+=delta[key[k]];
   }
   if(epoch==1||epoch==4){
    string name="fit"+to_string(lo)+"_"+to_string(hi)+"_"+to_string(reg)+"_"+to_string(epoch);
    a.apply(s,y);report5(s,w,task,name,y);
    if(hi-lo==Q){
     string path="path5/work/"+name+"_"+to_string(task)+".w";p5::save5(path,&a,sizeof a);
    }
   }
  }
 }
 res=w.str();
}
int main(){
 Pool l[U5],r[U5];intake("train",l);intake("select",r);cerr<<"loaded"<<endl;
 vector<string>rows(U5);
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(int task=0;task<U5;task++){train5(l[task],r[task],task,rows[task]);if(task%5==0)cerr<<task<<'\n';}
 p5::store5("diag","task,name,i,n,g,h,saved",rows);
}
