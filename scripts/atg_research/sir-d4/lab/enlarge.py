from base import *
def new():
 h=(lab/'kernel.hpp').read_text().replace('3*33','99+74+18+16').replace('chance[9]{};','chance[9]{},actor[NT]{},polarity[9]{},refine[8][1363]{};')
 h=h.replace('void reset(){','void reset(){memset(actor,0,sizeof(actor));memset(polarity,0,sizeof(polarity));memset(refine,0,sizeof(refine));')
 h=h.replace(' inline int value(',''' inline int extra(const Record&e,int j)const{
  int a=e.task,v=e.b,c=e.t&2047,q=turn(v-int(e.r)),p=min(7,int(e.lw+e.lh)/2),flag=(e.skip%3),geo=(e.lw>e.lh?2:e.lw==e.lh?1:0);
  switch(j){
   case 0:return a*3+flag;
   case 1:return a*16+p*2+(v>=256);
   case 2:return a*16+4*min(3,int(e.mode))+min(p/2,3);
   case 3:return a*8+(e.r>>6);
   case 4:return a*16+4*min(int(e.plane),3)+q/2;
   case 5:return a*24+3*p+flag;
   case 6:return a*16+4*(c%4)+(q>>1);
   default:return a*16+4*geo+min(3,int(e.depth));
  }
 }
 inline int value(''')
 h=h.replace('  int k=index/3','''  if(index>=191){
   int j=(index-191)/2;
   return refine[j][extra(e,j)].a[1+(index&1)];
  }
  if(index>=173)return polarity[(index-173)/2].a[(index-173)%2]*(e.b>e.r?1:e.b<e.r?-1:0);
  if(index>=99)return actor[(index-99)/2].a[(index-99)%2];
  int k=index/3''')
 h=h.replace('1+(index&1)','1+((index-191)&1)')
 h=h.replace('  coarse[g].inc(res);','''  actor[e.task].inc(res);
  polarity[g].inc(res*(e.b>e.r?1:e.b<e.r?-1:0));
  for(int j=0;j<8;j++)refine[j][extra(e,j)].inc(res);
  coarse[g].inc(res);''')
 write(lab/'extensions.hpp',h)
 h=(lab/'fullmoment.cpp').read_text().replace('kernel.hpp','extensions.hpp').replace('104;','208;').replace('allmom','plus')
 h=h.replace('for(int k=0;k<dimensions;k++)gram[j][k]+=a*x[k];','for(int k=0;k<=j;k++)gram[j][k]+=a*x[k];')
 h=h.replace('out.write((char*)&a.energy','for(int i=0;i<dimensions;i++)for(int j=0;j<i;j++)a.gram[j][i]=a.gram[i][j]; out.write((char*)&a.energy')
 h=h.replace('// Full curvature in the final solver.','// Exact for the selected training population.')
 write(lab/'expanded.cpp',h)
if __name__=='__main__':new()
