#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
#include "hazard13.hpp"
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};

#include "Atg9Joint.h"
struct Oracle14{
  static constexpr int N=97;
  double loss[N][N]{},causal=0;
  unsigned events=0;
  double cost[2][512]{};
  Oracle14(){
    for(int j=0;j<512;j++){cost[1][j]=-log2((j+.5)/512.);cost[0][j]=-log2((511.5-j)/512.);}
  }
  void add(unsigned raw,int step,int y,unsigned predicted){
    verify(raw<512&&predicted<512&&unsigned(y)<=1&&cost[0][raw]>0&&cost[1][raw]>0&&cost[0][raw]==cost[1][511-raw],"symmetry");
    int u=clamp(step,-48,48)+48;
    auto &arr=loss[u];auto &c=cost[y];
    for(int v=0;v<N;v++)arr[v]+=c[row(raw,v-48)];
    events++;causal+=c[predicted];
  }
  string result(const string&name,int g){
    double dp[N]{},limited[9][N]{},separate=0,plain=0;
    for(int u=0;u<N;u++){
        double best=1e80,run[9];fill_n(run,9,1e80);
        separate+=*min_element(loss[u],loss[u]+N);
        plain+=loss[u][u];
        for(int v=0;v<N;v++){
           best=min(best,dp[v]);dp[v]=best+loss[u][v];
           for(int k=1;k<=8;k++){
             double d=limited[k][v];run[k]=min(run[k],d);
             limited[k][v]=min(d,run[k-1])+loss[u][v];
           }
        }
    }
    double mono=*min_element(dp,dp+N),aff=1e99;
    int a0=0,b0=0;
    for(int a=-192;a<=192;a++)for(int b=0;b<=24;b++){
        double price=0;
        for(int u=0;u<N;u++){int z=a+(u-48)*b;price+=loss[u][48+clamp((z+(z<0?-8:8))/16,-48,48)];}
        if(price<aff){aff=price;a0=a;b0=b;}
    }
    verify(separate<=mono+1e-5&&mono<=aff+1e-5&&aff<=plain+1e-5,"lattice ordering");
    ostringstream x;x<<setprecision(15)<<name<<','<<g<<','<<events<<','<<plain<<','<<causal<<','<<aff<<','<<a0<<','<<b0<<','<<mono<<','<<separate;
    double prev=1e80;
    for(int k:{1,2,4,8}){
        double price=*min_element(limited[k],limited[k]+N);
        verify(price+1e-5>=mono&&prev+1e-5>=price,"ordered plateaus");x<<','<<price;prev=price;
    }
    x<<'\n';return x.str();
  }
};
static vector<Term> restrict13[5][2];
int main(int argc,char**argv){
 string root=argv[1];
 for(int k=0;k<2;k++)for(int g=0;g<2;g++){
   ifstream in(root+(k==0?string("/residual14A"):string("/compact14B"))+"/"+to_string(g+12)+".fit");
   verify(bool(in),"missing fit");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
      verify(g+12==group&&pos==int(restrict13[k][g].size())&&a.depth<=6,"shape");
      for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
      for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
      verify(!in.fail(),"partial");restrict13[k][g].push_back(a);
   }
 }

 auto list=split(root,"main,classB,history,dev32");
 vector<array<unsigned long long,4>> counts(list.size());vector<string> outputs(list.size());
 #pragma omp parallel for schedule(dynamic)
 for(unsigned z=0;z<list.size();z++){
   const auto&v=list[z];Oracle14 book[2];
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      unsigned j=0; Trace tr{};AtgPath::State p{};p.mode=37;
      for(auto ev:f.events){
        if(ev.ctx>=65534)continue;
        const auto&a=f.view.at(j);tr.begin(a);
        unsigned c=ev.ctx,g=Atg82::families[c],r=ev.st>>6,y=ev.x,m=ms.at(j);
        if(g==12||g==13){
          Pre st;static_cast<States&>(st)=f.sts[j];
          Record rec;rec.make(c,g,r,m,st,a,f.ev[j],tr);
          unsigned base=g==12&&a.inter?r:m;
          Aligned13 input;input.measure(rec.u,g,base);
          p.a=a;p.evidence=f.ev[j];
          p.spectra[0]=rec.u[124];p.spectra[1]=rec.u[125];p.spectra[2]=rec.u[121];p.spectra[3]=rec.u[122];
          int total=a.inter?AtgE4::delta(c,p.history,4):0;
          for(auto &test:restrict13[a.inter][g-12]){
              int slot=0;
              for(int b=0;b<test.depth;b++)slot|=int(input.u[test.f[b]]>test.t[b])<<b;
              total+=test.val[slot];
          }
          if(a.inter){
             auto& cal=p.joint14[g-12];
             unsigned expected=row(r,cal.output(total));
             unsigned actual=AtgJoint14::inter(p,c,g,r,p.lastRow,st);
             verify(expected==actual&&total==p.pending14,"joint table mismatch");
             book[g-12].add(r,total,y,actual);
             cal.commit(r,y,total);
             if(!(cal.count&63)){
               using I=__int128_t;
               I a=cal.a+32768,c=cal.c+1048576,b=cal.b;
               verify(a*c>b*b,"ridge positivity");
             }
          }else{
             auto obtained=AtgJoint14::intra(p,c,g,r,m,p.lastRow,st);
             verify(obtained==row(base,total),"intra table mismatch");
          }
          counts[z][2*unsigned(a.inter)+g-12]++;
        }
        tr.update(c,g,r,y,a);p.history=AtgE4::advance(p.history,c,y);p.lastRow=r;++j;
      }
   }
   outputs[z]=book[0].result(v.key,12)+book[1].result(v.key,13);
 }
 ofstream audit(root+"/oracle14.csv");
 audit<<"case,g,events,identity,online,affine,bias16,slope16,monotone,unconstrained,K1,K2,K4,K8\n";
 for(auto &s:outputs)audit<<s;
 ofstream out(root+"/check14.csv");
 out<<"case,I_sig,I_level,B_sig,B_level\n";
 for(unsigned k=0;k<list.size();k++){
    out<<list[k].key;
    for(auto count:counts[k])out<<','<<count;
    out<<'\n';
 }
 cout<<"verified "<<counts.size()<<" cases"<<endl;
}
