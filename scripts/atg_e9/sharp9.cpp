#include "lab.hpp"
int main(){
 for(int q:{255,511}){
    Out w;
    double cost=0;
    for(int j=0;j<3;j++)cost+=w.regular(0,q,nullptr);
    for(int j=0;j<5;j++){w.bypass(0);cost+=1;}
    auto k=w.k;auto r=w.v;
    w.finish();cout<<q<<' '<<k<<' '<<r<<' '<<w.buf.size()*8<<' '<<setprecision(15)<<cost<<endl;
 }
}