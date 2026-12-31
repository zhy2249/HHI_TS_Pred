from base import *
def make():
 h=(lab/'field.hpp').read_text().replace('NF=128','NF=336')
 h=h.replace('int history=0;', '''int history=0;
 Emit slots[NT],recent[4];
 int ticks[NT]{},lastgap[9]{},rs[9]{},ones[9]{},support[9]{},window[NT]{},used[NT]{};
 int level=0,same=0,prev=0,rate=0,number=0,age=0;
 int lastRole=-1; int hi[4]{};
 ''')
 h=h.replace('  if(h[0].role!=m)', '''  if(lastRole!=m){
   if(lastRole>=0){
    for(int i=3;i>0;i--)recent[i]=recent[i-1],hi[i]=hi[i-1];
    recent[0]=h[0];hi[0]=(min(run,7)<<2)+min(3,run1);
   }
   lastRole=m;
  }
  if(h[0].role==37||dir0[h[0].role]!=j){lastgap[j]=buckettime(tick-local[j][0].when);rs[j]=0;ones[j]=0;}
  rs[j]=min(31,rs[j]+1);ones[j]=min(31,ones[j]+y);
  slots[m]=r;window[m]=((window[m]<<1)|y)&7;used[m]=clamp(used[m]*3/4+e,-4095,4095);
  ticks[m]=min(ticks[m]+1,1023);
  int w=y?(r.q-r.r):(r.r-r.q);
  support[j]=clamp(support[j]*3/4+w,-2047,2047);
  rate=clamp(rate*7/8+w,-2047,2047);
  if(h[0].role!=m)''').replace(' void end(const Record&v){',' int buckettime(int k){return k<=2?0:k<=8?1:k<=32?2:3;} void end(const Record&v){')
 h=h.replace(' return at;',r'''
 // A fresh source register is written once when that task is completed. No read of the present truth.
 int motion=std::min(3,int(v.skip)),mode=std::min(3,int(v.mode)),plane=std::min(3,int(v.plane));
 int aspect=(v.lw<v.lh?0:(v.lw==v.lh?1:2)),extent=clamp(int(v.lw+v.lh),0,15);
 int shape=std::min(3,int(v.depth))*4+aspect;
 add(64*mode+16*motion+4*plane+(z>>1),"mode_plane",10);
 add(16*extent+shape,"area",10);
 add(32*(extent>>1)+4*z+mode,"shape_conf",10);
 add(16*(v.phase&15)+4*motion+mode,"stage",10);
 add(16*ct+4*motion+mode,"ctx_shape",10);
 add((v.phase&15)*16+2*s+(r>>8),"phase_move",10);
 add((q>>4)*8+((v.lw+v.lh)&7),"bin_area",10);
 add(8*clamp8((b.rate+256)>>6)+s,"gain_trace",11);
 add(16*ct+clamp((b.rate+256)>>5,0,15),"ctx_gain",11);
 add(32*clamp8((b.score+1024)>>8)+8*clamp((b.rate+256)>>7,0,3)+s,"pred_gain",11);
 add(ct*16+b.prevY[g],"same_word",12);
 add(clamp8(b.run)*32+min(b.run1,3)*8+z,"course",11);
 add(64*plane+(b.history&63),"plane_history",11);
 add(64*motion+(b.history&63),"skip_history",11);
 add((v.phase&15)*16+(b.history&15),"phase_history",11);
 add(((h.node&31)*8)+(t.node&7),"two_words",11);
 add((h.node&31)*8+(k.node&7),"two_sources",11);
 add((b.tick<2?0:1+(b.h[1].role%31)*8+h.sign()),"predictor_pair",11);
 for(int j=0;j<3;j++){
  const auto&s0=b.recent[j];
  add((s0.node&127)*2+s0.y,"last_segment",11,j);
  add((s0.role&31)*8+min(7,b.hi[j]>>2),"segment_size",11,j);
  add((s0.role&31)*8+s0.sign(),"segment_status",11,j);
 }
 for(int j=0;j<9;j++){
  auto &src=b.local[j][0];
  int t=b.tick-src.when;
  int life=src.when<0?0:t<=1?1:t<=3?2:t<=7?3:t<=15?4:t<=31?5:t<=127?6:7;
  int class0=src.when<0?0:1+(src.role%7);
  add(32*life+8*(b.prevY[j]&3)+(s>>0),"recent_weight",13,j);
  add(32*life+4*class0+(b.prevY[j]&3),"recent_kind",13,j);
  add(32*life+4*min(7,b.rs[j])+min(3,b.ones[j]),"recent_pop",13,j);
  add(32*life+4*clamp8((b.support[j]+128)>>5)+(z>>1),"recent_gain",13,j);
  add(16*ct+4*(b.prevY[j]&3)+bucket(t),"source_cross",13,j);
  add((src.node&31)*8+(b.prevY[j]&7),"source_word",13,j);
  add((b.prevY[j]&15)*16+min(3,b.rs[j])*4+plane,"source_count",13,j);
  add((b.prevY[j]&15)*16+clamp8((b.trend[j]+1024)>>8)*2+int(b.lastgap[j]>1),"source_trace",13,j);
 }
 for(int j=0;j<NT;j++){
  auto &src=b.slots[j];int t=b.tick-src.when;
  int life=src.when<0?0:t==1?1:t<=3?2:t<=7?3:t<=15?4:t<=63?5:t<=255?6:7;
  int group=src.when<0?0:1+src.node%7;
  add(life*32+(b.window[j]&3)*8+group,"actor_word",14,j);
  add(life*32+src.sign()*4+(s>>1),"actor_error",14,j);
  add(life*32+clamp8((b.used[j]+1024)>>8)*4+(z>>1),"actor_drive",14,j);
 }
 return at;''')
 write(lab/'wide.hpp',h)
 old=(lab/'collect.cpp').read_text().replace('"field.hpp"','"wide.hpp"').replace('fields.csv','dictionary.csv').replace('subsample','selected').replace('.tv','.wt').replace('16000','9200')
 write(lab/'gather.cpp',old)
 s=(lab/'learn.cpp').read_text().replace('"field.hpp"','"wide.hpp"').replace('.tv','.wt')
 s=s.replace(" if(typ=='C')",r""" if(typ=='B')return y<=1||y==10||y==12||(y==14&&dir0[s]==dir0[task])||((y>=7&&y<=9||y==13)&&s==dir0[task]);
 if(typ=='P')return y<=1||y==10||y==12;
 if(typ=='S')return y<14;
 if(typ=='F')return y<=1||y==10||y>=12;
 if(typ=='W')return y!=12;
 if(typ=='V')return y<=1||y==3||y==4||y==7||y==8||y==10||y==13||y==14;
 if(typ=='M')return y==0||y==10||y==14;
 if(typ=='N')return y==0||y==1||y==10||y==13||y==7||y==8||y==9;
 if(typ=='C')""")
 s=s.replace('round0(double p){return clamp(int(lround(p)),-24,24);}','round0(double p){return clamp(int(lround(p)),-18,18);}')
 s=s.replace('for(int amp:{16,64,256,1024})','for(int amp:{32,128,512,2048})')
 s=s.replace('step[i]+=best.values[d.x[i*d.nf+best.field]&(budget-1)];','''{
    int value=best.values[d.x[i*d.nf+best.field]&(budget-1)];
    step[i]+=value;
   }''')
 write(lab/'choose.cpp',s)
 write(lab/'scores.hpp',(lab/'score.hpp').read_text().replace('field.hpp','wide.hpp'))
if __name__=='__main__':make()
