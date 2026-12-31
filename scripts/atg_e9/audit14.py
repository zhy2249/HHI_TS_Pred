"""Check emitted constant kernels and finite-score optimality for fixed, already decoded paths."""
from scale3 import *
def generate():
    s=(t/'check13.cpp').read_text()
    i=s.index('struct TestFrame');j=s.index('static vector<Term> restrict13',i)
    s=s[:i]+r'''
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
''' +s[j:]
    s=s.replace('k<5;k++)for(int g','k<2;k++)for(int g')
    s=s.replace('root+(k==0?string("/radial13B"):string("/halo13")+char(\'A\'+k-1))','root+(k==0?string("/residual14A"):string("/compact14B"))')
    s=s.replace(' vector<array<unsigned long long,4>> counts(list.size());',' vector<array<unsigned long long,4>> counts(list.size());vector<string> outputs(list.size());')
    s=s.replace('   const auto&v=list[z];','   const auto&v=list[z];Oracle14 book[2];')
    s=s.replace('TestFrame p{};p.mode=33;', 'AtgPath::State p{};p.mode=37;')
    i=s.index('          int value[4]');j=s.index('          counts[z]',i)
    s=s[:i]+r'''          p.a=a;p.evidence=f.ev[j];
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
''' +s[j:]
    s=s.replace('   }\n }\n ofstream out(root+"/check13.csv");','''   }
   outputs[z]=book[0].result(v.key,12)+book[1].result(v.key,13);
 }
 ofstream audit(root+"/oracle14.csv");
 audit<<"case,g,events,identity,online,affine,bias16,slope16,monotone,unconstrained,K1,K2,K4,K8\\n";
 for(auto &s:outputs)audit<<s;
 ofstream out(root+"/check14.csv");''')
    assert 'oracle14.csv' in s
    (t/'audit14.cpp').write_text(s)
    compile_it('audit14')
    subprocess.run([r/'audit14',r],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    assert sha(r/'check14.csv')==sha(r/'check13.csv')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':generate()
