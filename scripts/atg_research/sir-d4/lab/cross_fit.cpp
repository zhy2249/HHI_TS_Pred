#include "wide.hpp"
struct Info{int16_t row,src;U title,y,cfg,id;float weight;};
struct Hist{float h=0,s=0;};
struct Tap{int field,pen;double score,train;array<int,256> values{};};
struct Data{
 int t,n,nf;vector<int>pre;vector<Info>a;vector<U>x;
 Data(int t0,int nfeat,int fold):t(t0),nf(nfeat){
  File f("work/"+to_string(t)+".wt");n=f.size/(sizeof(Info)+nf);a.resize(n);x.resize(nf*n);
  for(int i=0;i<n;i++){
   memcpy(&a[i],f.next(sizeof(Info)),sizeof(Info));memcpy(x.data()+nf*i,f.next(nf),nf);
  }
  assert(f.end());File mo("work/"+to_string(t)+".jointpkt");
  for(int i=0;i<n;i++){
   auto*buf=(const signed char*)mo.next(8);
   assert(buf[5]==a[i].y&&buf[6]==a[i].id);
   pre.push_back(buf[fold==9?4:fold]);
  }
  assert(mo.end());
 }
};
bool eligible(char typ,int k,int task){
 int y=field[k].kind,s=field[k].owner;
 if(typ=='B')return y<=1||y==10||y==12||(y==14&&dir0[s]==dir0[task])||((y>=7&&y<=9||y==13)&&s==dir0[task]);
 if(typ=='P')return y<=1||y==10||y==12;
 if(typ=='S')return y<14;
 if(typ=='F')return y<=1||y==10||y>=12;
 if(typ=='W')return y!=12;
 if(typ=='V')return y<=1||y==3||y==4||y==7||y==8||y==10||y==13||y==14;
 if(typ=='M')return y==0||y==10||y==14;
 if(typ=='N')return y==0||y==1||y==10||y==13||y==7||y==8||y==9;
 if(typ=='C')return y==0;
 if(typ=='I')return y<=1;
 if(typ=='O')return y<=1||y==3||y==4;
 if(typ=='A')return y<=1||y==3;
 if(typ=='H')return y<=6;
 if(typ=='M')return y<=1||y>=7;
 if(typ=='R')return y<=1||y==3||y==4||y==7||y==8;
 if(typ=='J')return true;
 if(typ=='E')return y==0||y==3||y==4||y==5||y==6;
 abort();
}
inline int round0(double p){return clamp(int(lround(p)),-18,18);}
struct Fit{
 const Data&d;vector<int> use;vector<int16_t> step;vector<Tap> terms;
 Fit(const Data&data,char mode):d(data),step(data.n){
  for(int j=0;j<d.nf;j++)if(eligible(mode,j,d.t))use.push_back(j);
 }
 void grow(int fold,int rounds,int budget,double cutoff){
  int len=use.size();vector<Hist> hist(4*len*budget);
  for(int it=0;it<rounds;it++){
   fill(hist.begin(),hist.end(),Hist{});
   for(int i=0;i<d.n;i++){
    auto&e=d.a[i];if(e.title==fold)continue;
    int b=odds(e.row,d.pre[i]+(step[i]*3/4));double p=(b+.5)/512.;
    float s=e.weight*(e.y-p),h=e.weight*p*(1-p);
    auto*base=hist.data()+e.title*len*budget;
    auto*u=d.x.data()+i*d.nf;
    for(int j=0;j<len;j++){
     Hist &q=base[j*budget+(u[use[j]]&(budget-1))];q.s+=s;q.h+=h;
    }
   }
   Tap best{};best.score=cutoff;int sel=-1;
   for(int j=0;j<len;j++){
    if(find_if(terms.begin(),terms.end(),[&](const Tap&a){return a.field==use[j];})!=terms.end())continue;
    double H[256]{},G[256]{};
    for(int f=0;f<4;f++)if(f!=fold)for(int k=0;k<budget;k++){
     auto&v=hist[(len*f+j)*budget+k];H[k]+=v.h;G[k]+=v.s;
    }
    for(int amp:{32,128,512,2048}){
     double tt=0,vv=0;double byF[4]{};
     for(int k=0;k<budget;k++)if(H[k]>0){
      for(int f=0;f<4;f++)if(f!=fold){
       auto&v=hist[(len*f+j)*budget+k];
       double a=round0((G[k]-v.s)/((H[k]-v.h+amp)*eta))*eta;
       double y=(v.s*a-.5*v.h*a*a)/log(2.);
       byF[f]+=y;tt+=y;
      }
     }
     for(int f=0;f<4;f++)if(f!=fold)vv+=pow(byF[f]-tt/(fold<4?3.:4.),2);
     double score=tt-.28*sqrt(vv);
     if(score>best.score){
      double train=0;
      for(int k=0;k<budget;k++){
       int r=round0(G[k]/((H[k]+amp)*eta));
       double z=r*eta;train+=(G[k]*z-.5*H[k]*z*z)/log(2.);
       best.values[k]=r;
      }
      best.field=use[j];best.pen=amp;best.score=score;best.train=train;sel=j;
     }
    }
   }
   if(sel<0)break;
   for(int i=0;i<d.n;i++){
    int value=best.values[d.x[i*d.nf+best.field]&(budget-1)];
    step[i]+=value;
   }
   terms.push_back(best);
  }
 }
};
int main(int argc,char**argv){
 setup();int nf=define();string mode=argv[1];int fold=atoi(argv[2]),rounds=atoi(argv[3]),budget=atoi(argv[4]);double cost=atof(argv[5]);string name=argv[6];
 assert(budget>0&&budget<=256&&!(budget&(budget-1)));
 ofstream file("models/"+name+".readers");ofstream out("tables/"+name+"_fit.csv");
 out<<"fold,mode,budget,role,round,index,term,code,slot,pen,projected,fit\n"<<setprecision(12);
 file<<mode<<" "<<budget<<" "<<rounds<<' '<<fold<<'\n';
 double start=double(clock())/CLOCKS_PER_SEC;
 for(int t=0;t<NT;t++){
  Data d(t,nf,fold);
  for(char m:mode){
   Fit f(d,m);f.grow(fold,rounds,budget,cost);
   int i=0;file<<m<<" "<<t<<" "<<f.terms.size()<<'\n';
   for(auto&q:f.terms){
    auto&h=field[q.field];
    out<<fold<<','<<m<<','<<budget<<','<<t<<','<<++i<<','<<q.field<<','<<h.key<<','<<h.kind<<','<<h.owner<<','<<q.pen<<','<<q.score<<','<<q.train<<'\n';
    file<<q.field<<" "<<q.pen;
    for(int k=0;k<budget;k++)file<<' '<<q.values[k];file<<'\n';
   }
  }
  if(t%4==0)cerr<<t<<' '<<double(clock())/CLOCKS_PER_SEC-start<<endl;
 }
 assert(file&&out);
}
