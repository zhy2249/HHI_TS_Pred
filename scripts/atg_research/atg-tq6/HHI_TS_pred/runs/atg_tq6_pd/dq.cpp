// Offline minimization of a separable distortion and a signed magnitude length over a finite trellis.
#include <array>
#include <algorithm>
#include <cmath>
#include <cassert>
static constexpr double inf=1.e60;
static constexpr int nxt[4][2]={{0,1},{2,3},{1,0},{3,2}};
using State=std::array<double,32>;
extern "C" void evaluate(int n,const int *scan,const int*mask,int limit,const double *grid,const double *X,double *out) {
  // row 0: all positions priced; 1: prefix to chosen last; 2: matched last; 3: matched support.
  for(int a=0;a<8;a++){
    State d[4],e[4];
    for(auto& z:d)z.fill(inf);
    double blank=0;bool seen=false;
    for(int j=n-1;j>=0;j--){
      int i=scan[j],bit=i?(1<<((i-1)%3)):0;
      double x=std::abs(X[n*a+i]),zero=x*x;
      double cell[2][2]={{inf,inf},{inf,inf}};
      for(int m=1;m<=limit;m++){
        double cost=2+2*(31-__builtin_clz((unsigned)m));
        for(int phase=0;phase<2;phase++){
          double q=grid[2*m-phase]-x;
          cell[phase][m&1]=std::min(cell[phase][m&1],q*q+cost);
        }
        if(m>=2 && grid[2*m-3]>=x)break;
      }
      for(int mode=0;mode<4;mode++){
        auto& now=d[mode];auto& next=e[mode];next.fill(inf);
        bool keep=mode<3||mask[i];
        bool force=mode==3 && mask[i];
        for(int s=0;s<4;s++){
          double ce=keep?cell[s&1][0]:inf;
          if(!force)ce=std::min(ce,zero);
          double co=keep?cell[s&1][1]:inf;
          for(int a0=0;a0<8;a0++){
            int k=nxt[s][0]*8+a0;int l=nxt[s][1]*8+(a0^bit);
            next[k]=std::min(next[k],now[8*s+a0]+ce);
            next[l]=std::min(next[l],now[8*s+a0]+co);
          }
        }
        if(mode<2||(!seen && mask[i])){
          double b=blank+(mode==1?j:0);
          next[0]=std::min(next[0],b+cell[0][0]);
          next[8+bit]=std::min(next[8+bit],b+cell[0][1]);
        }
        now=next;
      }
      // Matched-last and matched-support cannot insert a new first pulse once an earlier mandatory one is passed.
      blank+=zero;seen=seen||mask[i];
    }
    for(int m=0;m<4;m++)for(int b=0;b<8;b++){
       double cost=inf;
       for(int s=0;s<4;s++)cost=std::min(cost,d[m][8*s+b]);
       out[64*m+8*a+b]=cost;
    }
  }
}
