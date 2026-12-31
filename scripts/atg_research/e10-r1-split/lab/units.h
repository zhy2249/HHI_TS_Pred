#pragma once
// Normalized R1 final coding targets. Zero-based internally. Id 20 is outside the six tasks.
inline unsigned partid(unsigned c,unsigned level){
  if(c<25)return c<10?0:c<16?1:c<21?2:3;
  if(c<28)return 4+c-25;
  if(c<70)return c<31?17:c<41?18:19;
  if(c>=168&&c<=174)return c<170?7:8;
  if(c>=1296&&c<=1298)return 9;
  if((c>=711&&c<833)||(c>=1125&&c<1203))
    return (c<750||(c>=1125&&c<1164))?10:(c<789||c>=1164)?11:12;
  if((c>=269&&c<445)||(c>=535&&c<711)||(c>=927&&c<1103))return 13+level;
  return 20;
}
