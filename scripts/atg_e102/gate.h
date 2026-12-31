#pragma once
namespace e102{
// All conditions known from syntax before the current event. QP is coded as slice QP + 64.
inline bool eligible(int policy,int family,int qp,int span,int cx,int intra){
 bool sig=family==12,mag=family==13,sign=family==16;
 bool high=(qp>0&&qp<=92);
 switch(policy){
 case 0:return true;
 case 1:return !sig;
 case 2:return !sig&&!mag;
 case 3:return !(high&&(sig||mag||sign));
 case 4:return !(sig||(high&&(mag||sign)));
 case 5:return !((sig||mag||sign)&&span>=48);
 case 6:return !((sig||mag||sign)&&cx>=12);
 case 7:return !(sig||(mag&&span>=48));
 case 8:return !(sig||(!intra&&(mag||sign)));
 case 9:return !(sig||mag||sign||family==11);
 }
 return true;
}
}
