#include "schema.h"
#include <algorithm>
#include <iostream>
#include <cstdio>
#include <cmath>
#include <numeric>
#include <random>
#include <fstream>
#include <string>
#include <stdexcept>
using namespace std;
using namespace tq2;
constexpr int D=8;
struct Sample{Feature a;int16_t y;};
struct Pack{int field;vector<int> cut;int start;};
struct Data{
 int n=0,m=0;
 vector<unsigned short> id;
 vector<float> x0,y;
 void load(string phase,int g,vector<Pack>&labels,int &rows,bool train,bool bare){
    vector<Sample> a;
    a.reserve(6750000);
    for(int t=0;t<4;t++){
      ifstream f(phase+"/"+to_string(t)+".raw",ios::binary|ios::ate);
      if(!f)throw runtime_error(phase);
      int m=f.tellg()/sizeof(Sample);f.seekg(0);int begin=a.size();a.resize(begin+m);
      f.read((char*)&a[begin],sizeof(Sample)*m);
      for(int i=begin;i<begin+m;i++){
         a[i].a[86]=t;
         if(t==1){a[i].a[1]=511-a[i].a[1];a[i].y=1-a[i].y;}
      }
    }
    n=a.size();
    if(train)for(int j=0;j<NF;j++){
      if(bare&&((j>=20&&j<=28)||(j>=32&&j<86)||j>=112))continue;
      if(j==76||(j>=82&&j<=85))continue;
      int bins=j==0?128:j==1?32:12;
      if(g==1&&((j>=32&&j<72)||(j>=72&&j<86)||j>=100))continue;
      vector<int> val;val.reserve(n/3+1);
      for(int k=0;k<n;k+=11)if(a[k].a[j]!=0)val.push_back(a[k].a[j]);
      if(val.empty())continue;
      bool negative=*min_element(val.begin(),val.end())<0;
      val.push_back(0);
      sort(val.begin(),val.end());
      if(val.front()==val.back())continue;
      vector<int> v;
      for(int b=1;b<bins;b++){int t=val[uint64_t(val.size())*b/bins];if(t!=val.back()&&(v.empty()||t!=v.back()))v.push_back(t);}
      if(negative)v.push_back(-1);
      v.push_back(0);
      sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());
      labels.push_back(Pack{j,v,rows});rows+=v.size()+1;
    }
    if(rows>65000)throw runtime_error("width");
    m=labels.size();x0.resize(n);y.resize(n);id.resize(n*m);
    for(int i=0;i<n;i++){
      int r=a[i].a[1];x0[i]=float(log((r+.5)/(511.5-r)));y[i]=a[i].y;
      for(int j=0;j<m;j++){
        auto &l=labels[j];id[i*m+j]=l.start+(lower_bound(l.cut.begin(),l.cut.end(),a[i].a[l.field])-l.cut.begin());
      }
    }
 }
};
using Row=array<float,D>;
constexpr float scale=.34657359028f;
struct Model{
 vector<Row> w,v,u,dx;
 Model(int count,mt19937&rng,int m){
    w.resize(count);u.resize(count);v.resize(count);dx.resize(count);
    normal_distribution<float> n(0,1.0/sqrt(float(m)));
    for(auto&r:w)for(auto&x:r)x=n(rng);
 }
 template<bool train>float score(const Data&d,int i){
    Row z{};
    auto start=d.id.data()+i*d.m;
    for(int j=0;j<d.m;j++){
      auto&r=w[start[j]];for(int k=0;k<D;k++)z[k]+=r[k];
    }
    float out=d.x0[i];
    for(int k=0;k<D;k++){z[k]=tanhf(z[k]);out+=z[k]*scale;}
    if(train){
        float e=scale*(1.f/(1.f+expf(-out))-d.y[i]);
        for(int k=0;k<D;k++)z[k]=e*(1-z[k]*z[k]);
        for(int j=0;j<d.m;j++){
           auto&r=dx[start[j]];for(int k=0;k<D;k++)r[k]+=z[k];
        }
    }
    return out;
 }
 void update(float alpha,float decay){
   for(unsigned i=0;i<w.size();i++)for(int j=0;j<D;j++){
     float g=dx[i][j];auto &a=u[i][j],&b=v[i][j],&x=w[i][j];
     a=.9f*a+.1f*g;b=.99f*b+.01f*g*g;
     x=(1-decay)*x-alpha*a/(sqrtf(b)+.2f);
     dx[i][j]=0;
   }
 }
 double lift(const Data&d){
    double sum=0;
    for(int i=0;i<d.n;i++){
      auto z=score<false>(d,i);
      double s=d.y[i]?-1.:1.;
      sum+=log1p(exp(s*d.x0[i]))-log1p(exp(s*z));
    }
    return sum/log(2.);
 }
};
int main(int argc,char**argv){
    int g=atoi(argv[1]);string folder=argv[2];int epochs=atoi(argv[3]);
    mt19937 rng(1963+g);vector<Pack> p;int rows=0;Data tr,dev;
    tr.load("fit",g,p,rows,true,folder=="bare");dev.load("dev",g,p,rows,false,false);
    Model model(rows,rng,tr.m);vector<int> ids(tr.n);iota(ids.begin(),ids.end(),0);
    cerr<<"domain "<<g<<" widths "<<rows<<" "<<p.size()<<" rows "<<tr.n<<" "<<dev.n<<endl;
    for(int j=1;j<=epochs;j++){
        shuffle(ids.begin(),ids.end(),rng);
        const int size=1024;
        for(int i=0;i<tr.n;i+=size){
           for(int b=i;b<min(i+size,tr.n);b++)model.score<true>(tr,ids[b]);
           model.update(.0015f*(.12f+.88f*cosf(1.570796f*float(j-1)/epochs)),.000075f);
        }
        if(j==1||j%3==0||j==epochs)cerr<<g<<" epoch "<<j<<" lift "<<model.lift(dev)<<endl;
        if(j==epochs||j==3||j==6){
           ofstream f(folder+"/"+to_string(g)+"_"+to_string(j)+".tq");
           f<<D<<" "<<p.size()<<" "<<rows<<"\n";
           for(auto&l:p){f<<l.field<<" "<<l.start<<" "<<l.cut.size();for(int x:l.cut)f<<" "<<x;f<<"\n";}
           for(auto&r:model.w){for(float x:r)f<<int(lround(x*512))<<" ";f<<"\n";}
        }
    }
}
