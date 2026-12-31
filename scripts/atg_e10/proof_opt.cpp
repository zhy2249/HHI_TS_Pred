#include "boundfit.h"
using namespace fold;
int main(){
 mt19937 gen(32131);int count=0;
 for(int trial=0;trial<80;trial++){
    Cost c{};
    for(auto&a:c)if(gen()%3)for(double &v:a)v=double(gen()%300)/139;
    double tau=(trial%11)/10.;
    auto p=fit(c,tau,false);
    double best=1e30;
    for(int d=-B;d<=B;d++)for(int l=0;l<L;l++)for(int u=l;u<L;u++){
       best=min(best,Bound{d,l,u}.score(c,tau));++count;
    }
    verify(abs(best-p.score(c,tau))<1e-6,"optimality");
 }
 cout<<"exact search 80 nonconvex matrices, "<<count<<" assignments checked"<<endl;
 long n=0,marks=0;
 for(int t=0;t<100000;t++){
    auto randomBound=[&](){int l=gen()%L,u=gen()%L;return Bound{int(gen()%(2*B+1))-B,min(l,u),max(l,u)};};
    auto a=randomBound(),b=randomBound(),c=randomBound();
    Bound x=c.after(b).after(a),y=c.after(b.after(a));
    for(int j=0;j<L;j++){verify(x.apply(j)==y.apply(j)&&y.apply(j)==c.apply(b.apply(a.apply(j))),"semigroup");n++;}
    for(int i=0;i<N;i++){
       bool y0=a.apply(i)!=a.apply(i+1)||b.apply(i)!=b.apply(i+1)||c.apply(i)!=c.apply(i+1);
       int l0=clamp(a.l-a.d,0,N),u0=clamp(a.u-a.d,0,N);
       int l1=clamp(b.l-b.d,0,N),u1=clamp(b.u-b.d,0,N);
       int l2=clamp(c.l-c.d,0,N),u2=clamp(c.u-c.d,0,N);
       verify(y0==((i>=l0&&i<u0)||(i>=l1&&i<u1)||(i>=l2&&i<u2)),"separating cuts");
       marks++;
    }
 }
 cout<<n<<" direct states and "<<marks<<" boundary tests matched"<<endl;
}
