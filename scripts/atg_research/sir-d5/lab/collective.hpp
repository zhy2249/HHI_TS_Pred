#pragma once
#include "context.hpp"
struct PairRate{double v=0,h=0;};
struct Decision{int state;double d,p;};
struct OState{
 Vec head;
 float bias=0,scale=0,link=0;
 float fit(const Vec&z,float t,float b){
  float d=bias+scale*t+link*b;
  for(int i=0;i<H;i++)d+=head[i]*z.a[i];
  return d;
 }
 void update(const Vec&z,float t,float b,float diff,float rate,bool visible){
  float rho=1.f-rate*.06f;
  bias=rho*bias+rate*diff;
  scale=rho*scale+rate*diff*t*2;
  link=rho*link+rate*diff*b*2;
  if(visible)for(int j=0;j<H;j++)head[j]=rho*head[j]+rate*diff*z.a[j]*(4.f/H);
 }
};
struct Prob {
 int row;double p;
 double loss(int y)const{return row<0?1.:paid(y,row);}
};
inline Prob read5(const Token2&e,float drive){
 int k=clamp(int(lroundf(drive*(16.f/logf(2.f)))),-48,48);
 if(e.role==37&&k==0)return {-1,.5};
 int row=(e.role==37&&k<0)?511-odds(256,-k):odds(e.r,k);
 return {row,(row+.5)/512.};
}
struct Mixer{
 struct Spec{string name;float t,b,ep;int mode,rate;};
 Spec alg;OState bank[38*8+39];
 Mixer(const Spec&s):alg(s){}
 void clear(){fill_n(bank,38*8+39,OState{});}
 void combine(const Token2&e,float tt,float bb,Cell&z,OState*(&views)[3],int&n,float&l){
  int t=e.role;bool ep=t==37;
  l=(ep?alg.ep:alg.t)*tt+alg.b*bb;n=0;
  if(alg.mode){
   views[n++]=&bank[0];
   if(alg.mode!=1)views[n++]=&bank[1+t];
   if(alg.mode>=3)views[n++]=&bank[39+t*8+min((int(e.lw)+e.lh)/2,7)];
   for(int i=0;i<n;i++)l+=views[i]->fit(z.inference,tt,bb);
  }
 }
 Prob start(const Token2&e,float t,float b,Cell&z,OState*(&views)[3],int&n){
  if(alg.mode==-1)return e.role==37?Prob{-1,.5}:Prob{e.w,(e.w+.5)/512.};
  float l;combine(e,t,b,z,views,n,l);return read5(e,l);
 }
 void end(OState*(&views)[3],int n,float t,float b,Cell&z,float error){
  if(alg.mode<1)return;
  for(int j=0;j<n;j++)views[j]->update(z.inference,t,b,error,(j?.99f:.25f)/alg.rate,alg.mode>=4);
 }
};
inline vector<Mixer::Spec> variants(){
 return {{"original",0,0,0,-1,0},{"R100",1,0,1,0,0},{"R75",.75,0,.85,0,0},
 {"fusion",.75,.55,.85,0,0},{"fusion2",.60,.60,.85,0,0},{"base",.5,.8,.85,0,0},
 {"global",.7,.55,.85,1,48},{"role",.7,.55,.85,2,128},{"area",.7,.55,.85,3,256},
 {"hidden64",.7,.55,.85,4,64},{"hidden128",.7,.55,.85,4,128},{"hidden256",.7,.55,.85,4,256},
 {"hidden512",.7,.55,.85,4,512}};
}

