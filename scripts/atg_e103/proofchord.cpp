#include <iostream>
#include <cstdlib>
#include <cmath>
#include <cassert>
#include "basis102.h"
#include "chord.h"
int main(){
 std::cout<<"mode,checked,different,largest_error,mean_abs_logit,worst_abs_logit,lowest_row_step,largest_row_step\n";
 for(int i=1;i<=5;i++){
    int n=0,diff=0,worst=0,lower=100,upper=-100;
    double err=0,hi=0;
    for(int r=0;r<512;r++)for(int d=-96;d<=96;d++){
        int a=e103::choose(i,r,d),b=e102::parallel(r,d);
        assert(0<=a&&a<=511);assert(a+e103::choose(i,511-r,-d)==511);
        if(r>0){int dx=a-e103::choose(i,r-1,d);lower=std::min(lower,dx);upper=std::max(upper,dx);}
        if(!d)assert(a==r);
        if(d>-96)assert(a>=e103::choose(i,r,d-1));
        int loss=std::abs(a-b);worst=std::max(worst,loss);n++;diff+=loss>0;
        double error=std::abs(a+.5-512/(1+std::exp(-d/64.)*(511.5-r)/(r+.5)));err+=error;hi=std::max(hi,error);
    }
    if(i==3)assert(!diff);
    if(i<=4)assert(lower>=0);
    std::cout<<i<<','<<n<<','<<diff<<','<<worst<<','<<err/n<<','<<hi<<','<<lower<<','<<upper<<std::endl;
 }
}
