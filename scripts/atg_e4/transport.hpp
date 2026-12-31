#pragma once
// Replay a committed HHI syntax path with two finite arithmetic partitions.
// Each source range, source payload, test event and final length is checkable.
#include "paths.hpp"
#include "AtgE4.h"
#include <map>
#include <iostream>
#include <iomanip>
#include <sstream>
using namespace e4;
using namespace std;
using Bytes = vector<uint8_t>;
void require(bool ok, string msg) { if (!ok) throw runtime_error(msg); }

struct Ledger {
  W symbols=0, bypass=0, changed=0, reversed=0, q15=0, shifts=0;
  double nll=0;
};
struct Writer : Ledger {
  U low=0, width=510, left=23, cached=255, waiting=0;
  Bytes out;
  void bitshift(U bits){
    shifts+=bits;
    left-=bits;
    if(left>=12) return;
    U head=low>>(24-left);
    left+=8;
    low&=(~U(0))>>left;
    if(head==255){++waiting;return;}
    if(waiting){
      U carry=head>>8;
      out.push_back(uint8_t(cached+carry));
      out.insert(out.end(),waiting-1,uint8_t(255+carry));
    }
    waiting=1;cached=head&255;
  }
  void bypassBit(U bit){
    ++bypass;
    low=2*low+bit*width;
    bitshift(1);
  }
  void regular(U bin,U row,U lps){
    ++symbols;
    U rest=width-lps;
    if(bin==(row>>8)){
      U k=rest<256;
      width=rest<<k;
      low<<=k;
      bitshift(k);
    } else {
      U k=min(6u,8u-(31u-__builtin_clz(lps)));
      width=lps<<k;
      low=(low+rest)<<k;
      bitshift(k);
    }
    if(width<64 || width>511) throw runtime_error("invalid width");
  }
  double interval() const {return double(shifts)+log2(510./width);}
  void terminate(){
    low=(low+width-2)<<7; width=256;
    bitshift(7);
    U carry=low>>(32-left);
    require(carry<=1 && (!carry || waiting>0),"carry");
    if(waiting){
      out.push_back(uint8_t(cached+carry));
      out.insert(out.end(),waiting-1,carry?0:255);
    }
    if(carry)low-=U(1)<<(32-left);
    // HHI finish writes low >> 8, then a one and zero padding.
    U n=24-left+1, pad=(8-n%8)%8;
    U word=(((low>>8)<<1)|1)<<pad;
    for(U i=n+pad;i;i-=8)out.push_back(uint8_t(word>>(i-8)));
    require(out.size()==(shifts+9)/8,"termination length");
  }
};
