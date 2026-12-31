#pragma once
#include "radius13.hpp"
// Quantized coordinates used to measure conditional hazard. Tables are fixed once for all titles.
struct Aligned13 : Detail13 {
 void measure(const uint16_t *x,unsigned g,unsigned q){
   make(x,g,q);
   int pos=116;
   auto add=[&](int v){u[pos++]=uint16_t(std::clamp(v,0,65535));};
   int X=x[52]-1,Y=x[53]-1,U=x[124]-1,V=x[125]-1;
   int a=x[17],b=x[18];
   auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
   int x0=scale(X,a),y0=scale(Y,b),u0=scale(U,a),v0=scale(V,b);
   auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
   auto dist=[](int p,int q){return int(std::min<int64_t>(2000000,1LL+p*p+q*q));};
   int A=dist(x0,y0),B=dist(u0,v0);
   int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
   auto nbits=[](int k){return int(Atg83::bits(std::max(0,k)));};
   add(x0);add(y0);add(u0);add(v0);add(nbits(A));add(nbits(B));add(48+nbits(A)-nbits(B));
   add(ratio(A,B));add(ratio(radial,B));add(ratio(D,B));add(ratio(D,radial+1));
   add(ratio(X+Y+1,U+V+1));add(ratio(1+x0+y0,1+u0+v0));add(std::abs(x0-u0)+std::abs(y0-v0));
   add(std::min(x0,y0));add(std::max(x0,y0));add(2048+x0+y0-u0-v0);
   add(512+std::abs(X-U)+std::abs(Y-V));add(nbits(D));add(nbits(radial));
   add(x[15]+2*nbits(A));add(x[15]+2*nbits(B));
   add((int(x[60])<<8)/std::max(1,int(x[65])));
   add(ratio((X+1)*(Y+1),(U+1)*(V+1)));
   // 140. Depth k of the binary survival test, neighborhood occupancy and censored energy.
   int k=x[56],occ=x[122],mass=x[121],energy=mass-occ;
   add(mass);add(occ);add(energy);add(64+energy-occ);
   add(64+energy-occ*k);add(64+energy-2*occ);
   add(64+mass-k);add(64+energy-k);
   add(64+energy-2*k);add(64+energy-4*k);
   add(128*occ/(mass+1));add(ratio(1+occ,1+energy));
   add(ratio(1+mass,(k+1)*(1+occ)));
   add(ratio(1+mass,1+k));add(64+energy-4*x[55]);
   add(128*q/(int(q)+1+(512-int(q))*(k+1)));
   // 156. Forced-support likelihoods with unit and two-sided priors.
   int pending=(x[51]>1&&x[59]==1&&x[55]==1)?x[54]:0;
   int n=std::min(16,pending);
   add(n);add(n*q);add(n*int(x[1]));add(n*occ);
   add(n?1024*int(q)/(512+(n-1)*int(q)):0);
   add(n?1024/(n+1):0);
   add(n?nbits(std::max(0,int(x[65])-x[60])):0);
   add(n?ratio(mass+1,n):0);
   add((q+1)*k);add((512-int(q))*k);
   add((int(x[1])+1)*k);add((512-int(x[1]))*k);
   add(256+nbits(energy+1)+nbits(B)-nbits(A));
   add(256+nbits(occ+1)+nbits(B)-nbits(A));
   add(x[61]+4*int(x[59]==2));add((x[56]>=4?x[56]-3:0));
   // 172. Directional regressors without extra accesses. Each is a pre-event value.
   add(64+(x0>y0)*16+(u0>v0)*8+int(x0>u0)*4+int(y0>v0)*2+int(X==U||Y==V));
   add(ratio(X+1,1+U+V));add(ratio(Y+1,1+U+V));
   add(64+std::abs(X-U)-std::abs(Y-V));
   add(x[55]*x[54]);add(k*nbits(A));add(ratio(k*x[60],x[65]));
   add(x[15]+2*nbits(int(x[60])));add(x[15]+2*nbits(int(x[65])));
   add(32+int(nbits(x[60]))-int(nbits(x[65])));
   if(pos!=182)throw std::runtime_error("feature count "+std::to_string(pos));
 }
};
