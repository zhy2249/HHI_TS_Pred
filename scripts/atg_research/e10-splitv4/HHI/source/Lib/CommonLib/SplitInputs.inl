// F: first-TU residual flags and last-position span, length-weighted on a causal edge.
struct EdgeStats {
 int valid=0,cb=0,band=0,fill=0,mean=0,peak=0,high=0,hit=0,dense=0,luma=0,chroma=0,low=0,activity=0;
};
static EdgeStats scanEdge(int edge,const CodingUnit*u,const CodingStructure&cs,const Partitioner&part){
 EdgeStats z;
 if(!u)return z;
 const auto ch=part.chType;
 const auto&rect=part.currArea().block(ch);
 const auto ref=part.currArea().lumaPos();
 const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);
 const int len=edge?rect.width:rect.height;
 const Position origin=rect.pos();
 int off=0,w=0,h=0,active=0,dense=0,y=0,c=0,lb=0,hit=0;
 while(u&&off<len){
  const auto&k=u->block(ch);int until=std::min(len,edge?int(k.x)-int(rect.x)+int(k.width):int(k.y)-int(rect.y)+int(k.height));
  if(until<=off)break;
  const int l=until-off;int cb=0,band=0,fill=0;
  if(!u->skip&&!CU::isPLT(*u)&&u->firstTU){
   const auto&tu=*u->firstTU;
   for(auto id:{COMP_Y,COMP_Cb,COMP_Cr})
    if(tu.blocks[id].valid()&&TU::getCbf(tu,id))cb|=1<<int(id);
   const auto id=tu.blocks[COMP_Y].valid()?COMP_Y:COMP_Cb;
   if((cb&(1<<int(id))) && tu.mtsIdx[id]!=MtsType::SKIP){
    unsigned n=tu.blocks[id].area(),last=unsigned(tu.lastPos[id]);
    if(last<n){band=int(bits(last+1));fill=1+int(std::min(16u,16*bits(last+1)/bits(n)));}
   }
  }
  if(!off){z.valid=1;z.cb=cb;z.band=band;z.fill=fill;}
  w+=l*fill;h+=l*band;active+=l*(cb>0);y+=l*bool(cb&1);c+=l*bool(cb&6);
  dense+=l*(band>=4);lb+=l*(band>0&&band<4);hit+=l*(band>0);z.high=std::max(z.high,band);
  off=until;
  if(off==len)break;
  Position q=edge?origin.offset(off,-1):origin.offset(-1,off);
  u=cs.getCURestricted(q,origin,slice,tile,ch);
 }
 if(len>0){
  z.mean=w/len;z.peak=h/len;z.dense=16*dense/len;z.hit=16*hit/len;
  z.luma=16*y/len;z.chroma=16*c/len;z.low=16*lb/len;z.activity=16*active/len;
 }
 return z;
}
void frequency(Input&v,const CodingStructure&cs,const Partitioner&part,const CodingUnit*l,const CodingUnit*u){
 auto a=scanEdge(0,l,cs,part),b=scanEdge(1,u,cs,part);
 auto x=v.x+128;
 for(int j=0;j<2;j++){
  auto&t=j?b:a;auto q=x+12*j;
  q[0]=t.valid+t.cb;q[1]=t.band;q[2]=t.fill;q[3]=t.mean;q[4]=t.peak;q[5]=t.high;
  q[6]=t.hit;q[7]=t.dense;q[8]=t.luma;q[9]=t.chroma;q[10]=t.low;q[11]=t.activity;
 }
 x[24]=a.mean+b.mean;x[25]=std::max(a.mean,b.mean);x[26]=std::abs(a.mean-b.mean);
 x[27]=std::max(a.high,b.high);x[28]=a.activity+b.activity;x[29]=a.luma+b.luma;
 x[30]=a.dense+b.dense;x[31]=a.cb+8*b.cb;
}
// H: four earlier regular bins. 0 denotes a missing history record.
void additional(const Input&v,unsigned c,unsigned raw,uint64_t history,int fast,int slow,int f0,int s0){
 if(v.experiment%10&2){
  uint8_t*x=v.x+160;unsigned p[4],b[4];
  for(int i=0;i<4;i++){
   unsigned r=uint16_t(history>>(i*16));p[i]=r>>1;b[i]=r&1;
   auto q=x+6*i;
   q[0]=clamp8(p[i]);q[1]=clamp8(p[i]>>3);q[2]=clamp8(r);
   q[3]=p[i]?1+b[i]:0;q[4]=p[i]?1+2*(p[i]==c+1)+b[i]:0;
   q[5]=p[i]?clamp8(32+int(p[i])-1-int(c)):0;
  }
  x[24]=b[0]+2*b[1]+4*b[2]+8*b[3];x[25]=b[0]+b[1]+b[2]+b[3];
  x[26]=p[0]&&p[0]==p[1];x[27]=(p[0]==c+1)+2*(p[1]==c+1)+4*(p[2]==c+1)+8*(p[3]==c+1);
  x[28]=p[0]&&p[0]<=25?1+2*(p[0]-1)+b[0]:0;
  x[29]=clamp8(128+int(p[0])-int(p[1]));
  x[30]=p[0]?1+((p[0]-1)&63)*2+b[0]:0;
  x[31]=p[1]?1+((p[1]-1)&63)*2+b[1]:0;
 }
 if(v.experiment%10&4){
  uint8_t*x=v.x+192;
  int f=fast>>6,s=slow>>6,a=f0>>6,b=s0>>6,r=int(raw);
  int data[32]={f>>1,s>>1,a>>1,b>>1,f&1,s&1,a&1,b&1,
   128+f-s,128+a-b,128+f-a,128+s-b,128+f-r,128+s-r,128+a-r,128+b-r,
   std::abs(f-s),std::abs(a-b),std::abs(f-r),std::abs(s-r),std::abs(a-r),std::abs(b-r),
   (f>=256)+2*(s>=256)+4*(r>=256),std::min(f,511-f),std::min(s,511-s),
   std::min(a,511-a),std::min(b,511-b),std::min(r,511-r),r&1,
   128+(fast-slow)/16,128+(f0-s0)/16,128+f+s-2*r};
  for(int i=0;i<32;i++)x[i]=clamp8(data[i]);
 }
}
