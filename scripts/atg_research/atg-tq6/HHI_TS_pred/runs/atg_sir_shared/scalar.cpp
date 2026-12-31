// Independent min-plus sums on three labels. No codec processing.
#include <algorithm>
#include <cmath>
static constexpr int next[4][2]={{0,1},{2,3},{1,0},{3,2}};
extern "C" void score(const int n,const int A,const int *start,const double *D,const double *W,double *Y) {
 for(int t=0;t<n;t++){
    const auto R=W+103*3*t;
    int e=start[t];
    for(int a=0;a<A;a++){
        const double *c=D+60*(a+t*A);
        const double *c2=c+40+(e%2)*10;
        double best=1.e50;
        for(int x=0;x<10;x++){
            double v=c2[x]+R[std::min(x,2)];
            if(v>=best)continue;
            int s=next[e][x&1];
            const double *c1=c+20+(s%2)*10;
            for(int y=0;y<10;y++){
                double w=v+c1[y]+R[3+3*(x&1)+std::min(y,2)];
                if(w>=best)continue;
                const double *c0=c+(next[s][y&1]%2)*10;
                const double *r=R+9+3*(10*x+y);
                best=std::min(best,w+std::min({c0[0]+r[0],c0[1]+r[1],c0[2]+r[2]}));
            }
        }
        Y[A*t+a]=best;
    }
 }
}
