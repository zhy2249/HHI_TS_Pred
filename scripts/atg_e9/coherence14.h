#pragma once
#include <algorithm>
#include <cstdint>
namespace AtgJoint14 {
// A lagged two-parameter ridge score on the applied odds displacement.
// Each entry is derived from a decoded truth and the unmodified HHI row.
struct Calibrator {
    int64_t a=0,b=0,c=0,d=0,e=0;
    int slope=16,intercept=0;
    unsigned count=0;
    static int64_t nearest(int64_t v,int64_t t){
        return (v+(v<0?-(t/2):t/2))/t;
    }
    int output(int s)const{
        int x=intercept+slope*std::clamp(s,-48,48);
        return std::clamp((x+(x<0?-8:8))/16,-48,48);
    }
    void commit(unsigned raw,unsigned y,int s){
        const int m=(int(raw)<<1)+1;
        const int residual=1024*int(y)-m;
        const int weight=(m*(1024-m)+512)>>10;
        s=std::clamp(s,-48,48);
        a+=weight;b+=weight*s;c+=weight*s*s;
        d+=residual;e+=residual*s;
        if(!(++count&63))refresh();
    }
    void refresh(){
        // a<=524288, |b|<=25165824, c<=1207959552, |e|<=100564992
        const int64_t x=a+32768,z=c+1048576;
        const int64_t u=23*d,v=23*e+1048576;
        const int64_t den=x*z-b*b;
        intercept=int(std::clamp<int64_t>(nearest(16*(z*u-b*v),den),-192,192));
        slope=int(std::clamp<int64_t>(nearest(16*(x*v-b*u),den),0,24));
        if(count==1024){a/=2;b/=2;c/=2;d/=2;e/=2;count=0;}
    }
};
} // namespace AtgJoint14
