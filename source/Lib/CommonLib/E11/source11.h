#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
namespace posterior11 {
struct Source {
    unsigned prev=0,mask=0,action=0,rs=0,tt=0,scope=0,tap=0;
    unsigned run=0,tally=0,history=0,age=0,before=0,envelope=0,prior=0,output=0;
    unsigned zeros=0,ones=0,after=0,side=0,active=0;
    uint32_t mark[20]{},count[20]{};
    void bypass(unsigned value,unsigned n){
       if(!n)return;
       if(!run){before=prev;prior=history;tap=0;}
       run+=n;output+=n;
       history=n>=16?value&65535u:((history<<n)|value)&65535u;
       tap+=__builtin_popcount(n>=32?value:value&((1u<<n)-1));
    }
    void enter(){scope=0;mask=0;action=0;rs=0;tt=0;zeros=ones=after=side=active=0;}
    void commit(unsigned c,unsigned family,unsigned y,unsigned r,unsigned tick){
       if(run){
          age=1;envelope=std::min(255u,run);tally=std::min(255u,tap);
          run=0;
       }else if(age<65535)++age;
       prev=c+1;
       ++scope;rs+=y;tt+=r;mask|=1<<family;
       action=(action<<5)|(family+1);
       ++count[family];mark[family]+=y;
       if(family==12){zeros+=!y;ones+=y;}
       if(family==13){after+=!y;side+=y;}
       active=(active<<1)|y;
       (void)tick;
    }
    using Extra=std::array<uint16_t,48>;
    Extra read(unsigned c,unsigned g,unsigned tick)const{
       Extra a{};
       auto fit=[](unsigned x){return uint16_t(std::min(65535u,x));};
       auto lg=[](unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;};
       a[0]=fit(run);a[1]=fit(run?0:age);a[2]=fit(run?run:envelope);
       a[3]=fit(before);a[4]=fit(output);a[5]=uint16_t(prior);
       a[6]=history;a[7]=history&15;a[8]=history&3;a[9]=history&1;a[10]=history&255;
       a[11]=__builtin_popcount(history);a[12]=fit(run?tap:tally);a[13]=fit(run+age);
       a[14]=lg(output);a[15]=fit(output*16/(tick+1));
       a[16]=fit(scope);a[17]=fit(rs);a[18]=fit(scope-rs);a[19]=mask&65535;
       a[20]=fit(64*rs/(scope+1));a[21]=fit(tt/(scope+1));a[22]=action&1023;
       a[23]=(action>>10)&1023;a[24]=action>>15;a[25]=active&15;a[26]=active&255;
       a[27]=__builtin_popcount(active);a[28]=fit(zeros);a[29]=fit(ones);a[30]=fit(after);a[31]=fit(side);
       a[32]=fit(64*ones/(zeros+ones+1));a[33]=fit(64*side/(after+side+1));
       a[34]=fit(zeros+ones);a[35]=fit(after+side);
       a[36]=fit(count[g]);a[37]=fit(mark[g]);a[38]=fit(mark[g]*256/(count[g]+1));
       a[39]=fit(64*count[g]/(tick+1));
       a[40]=lg(count[0]);a[41]=lg(count[4]);a[42]=lg(count[10]);a[43]=lg(count[12]);
       a[44]=fit((count[10]+1)*64/(count[0]+1));
       a[45]=fit(32*count[12]/(count[10]+1));
       a[46]=fit(32*count[13]/(count[12]+1));
       a[47]=fit(256*mark[12]/(count[12]+1));
       (void)c;
       return a;
    }
};
}
