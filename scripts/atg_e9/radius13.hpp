#pragma once
// Causal geometry and occupancy. q is the effective predictor BEFORE reading the event.
struct Detail13 {
 uint16_t u[256]{};
 void make(const uint16_t*x,unsigned group,unsigned q){
   const int X=x[52],Y=x[53],s=x[60],last=x[65],endX=x[124],endY=x[125];
   const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
   const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
   const int known=x[51]>1&&x[59]==1&&x[55]==1;
   int n=0;
   auto store=[&](int v){u[n++]=uint16_t(std::clamp(v,0,65535));};
   auto bits=[](int v){return int(Atg83::bits(unsigned(v)));};
   auto cap=[](int v){return std::min(255,v);};
   store(q);store(x[0]);store(x[1]);store(int(q)-x[1]+512);
   for(int z:{4,5,6,7,8,9,10,11,14,15,17,18,19,35,37,38,39,40,47,51,52,53,54,55,56,57,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,148,152,153})store(x[z]);
   // 48 fields, followed by radial contrasts with the signalled last coordinate.
   store(endX);store(endY);store(bits(T));store(bits(R));
   store(cap(64*R/T));store(64+bits(T)-bits(R));
   store(256+endX-X);store(256+endY-Y);
   store(512+endX+endY-X-Y);store(std::abs(ex*py-ey*px));
   store(cap(std::abs(ex*py-ey*px)*64/T));store(cap((ex*px+ey*py)*64/T));
   store(cap(64*X/std::max(1,endX)));store(cap(64*Y/std::max(1,endY)));
   store(bits(last-s));store(last-s);store(std::max(0,last-s-x[54]));
   store(256+X-Y);store(256+endX-endY);
   store(64*X/std::max(1,X+Y));store(64*endX/std::max(1,endX+endY));
   store((ex>ey)==(px>py));store(bits(s));store(64+bits(last)-bits(s));
   store(bits(x[51]));store(known);
   store(known?x[54]:0);
   store(known?(q*x[54]+8)>>4:0);
   store(known?std::min(255,((512-int(q))*64)/std::max(1,512+int(q)*(int(x[54])-1))):0);
   store(cap((x[55]*64)/(1+std::max(0,16-int(x[54])))));
   store(x[15]+2*bits(R));store(x[15]+2*bits(T));
   // 80 fields. Mass, orientation and concentrations of the actual clipped stencil.
   for(int i=112;i<124;i++)store(x[i]);
   const int A=x[113],B=x[115],C=x[114],D=x[116],E=x[117];
   const int mass=x[121],occ=x[122],peak=std::max({A,B,C,D,E});
   store(mass-occ);store(mass*16/(occ+1));store(peak);
   store(cap(64*peak/(1+mass)));
   store(A+C);store(B+D);store(32+A+C-B-D);
   store(std::abs(A-B));store(std::min(A,B));store(A+B+2*E);
   store(A*(1+px)+B*(1+py));store(64+(A-B)*((ex>ey)?1:-1));
   store((A>0)+2*(B>0)+4*(C>0)+8*(D>0)+16*(E>0));
   store((A>1)+(B>1)+(C>1)+(D>1)+(E>1));
   store(16+mass-int(x[56]));store(16+peak-int(x[56]));
   store(256+bits(mass)-bits(R));store(128+bits(mass)+bits(T)-bits(R));
   store(32+mass-2*occ);store(known?mass:0);
   store(group==13 ? (mass+1)*16/(int(x[56])+1) : 0);
   store(mass?std::min(255,64*(A+B)/mass):0);
   store(32+ex+ey-px-py+mass);store(occ*bits(s));
   if(n!=116)throw std::runtime_error("bad detail layout "+std::to_string(n));
 }
};
