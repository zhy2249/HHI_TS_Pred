// Commit or retire a substream-private filter; do not wake up a state after missing a required update.
#include "facts16.hpp"
#include "Atg9Score.h"
#include "inverse16.inc"
struct Node17{uint32_t frame,tick,kind,x,y,w,h,channel;uint16_t fields[112];};
static_assert(sizeof(Node17)==256);
constexpr unsigned K=12;
const char *arms[K]={"anchor","basic","plain","coeff","mixed","past","strip","cut","budget","block","save","untouched"};
int main(int argc,char**argv){
 string root=argv[1];auto list=split(root,argv[2]);
 #pragma omp parallel for schedule(dynamic)
 for(unsigned ti=0;ti<list.size();ti++){
   auto &v=list[ti];auto nodes=take<Node17>(root+"/land6/"+v.key+"/nodes.bin");size_t cur=0;
   string path[K];for(unsigned j=0;j<K;j++){path[j]=root+"/stop17_"+arms[j]+"/"+v.key+"/";fs::create_directories(path[j]);}
   ofstream info(path[0]+"ledger.csv");info<<"case,frame,arm,regular,skips,old_level,dynamic,ticks,high,cheap,price,bits\n"<<setprecision(15);
   for(int i=0;i<v.count;i++){
      auto ev=take<Fact16>(root+"/states16/"+v.key+"/"+to_string(i)+".u32");
      Out out[K];AtgScore16::State state[K]{};
      unsigned cell=~0u,visits=0,fine=0,prior=0,start=0,last=0,tick=0,nodesHit=0;
      bool expanded=false,baseHigh=false,fineNode=false,pressure=false,retired=false;
      vector<array<uint16_t,K>> req(ev.size());double price[K]{};
      unsigned skips[K]{},old[K]{},dynamic[K]{},high[K]{},cheap[K]{};
      for(unsigned j=0;j<ev.size();j++){
         auto &x=ev[j];
         if(x.ctx==65534){for(auto &z:out)z.bypass(x.truth);continue;}
         while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=tick){
            const auto &p=nodes[cur++];if(p.kind!=1)continue;
            const unsigned key=(p.x>>7)+((p.y>>7)<<16);
            if(key!=cell){
               last=cell==~0u?0:tick-start;start=tick;
               prior=fine;fine=visits=0;cell=key;
            }
            expanded=visits<64&&fine<24;
            baseHigh=expanded&&prior<32;
            fineNode=p.w*p.h<256;
            // One regular symbol per eight pixels in a nominal 128x128 CTU is the pressure unit.
            pressure=(last>=2048||tick-start>=2048);
            retired=retired||tick-start>=2048;
            if(i){
               nodesHit++;
               for(unsigned z=0;z<K;z++){
                 bool full=(z==1||z==2)?baseHigh:expanded;
                 if(z==5||z==8||z==9||z==10)full=pressure?baseHigh:expanded;
                 high[z]+=full;
                 cheap[z]+=!full&&fineNode&&(z==2||z==4||z==6||z==9||z==10);
               }
            }
            fine+=fineNode;visits++;
         }
         int g=Atg82::families[x.ctx],r=x.state.estimate(),k=g+20*int(x.inter!=0);
         bool coef=g==12||g==13;
         for(unsigned z=0;z<K;z++){
            int q=expanded?x.qPeak:x.qMerge;
            bool active=true;
            if(!coef){
               if(z==1)q=x.qMerge;
               if(z==2)q=x.qPlain;
               if(z==5||z==8)q=pressure?x.qMerge:q;
               if(z==4||z==6)q=expanded?x.qPeak:x.qPlain;
               if(z==9||z==10)q=pressure?x.qPlain:(expanded?x.qPeak:x.qPlain);
            }else if(x.inter){
               // QPlain always uses the old amplitude branch. Group 12 is already the raw row there.
               bool useOld=(z==2||z==3||z==4||z==6||z==9);
               if(useOld){q=x.qPlain;old[z]+=g==13;}
               else if((z==7||z==8||z==10)&&retired&&g==12){q=r;active=false;}
               else dynamic[z]++;
               if(g==12&&((z==6||z==9)||(z==10&&retired)))active=false;
            }
            if(z==11)active=false;
            int step=0;
            if(active){
               state[z].before=q;step=state[z].select(46,g,k,r,q);
               state[z].push(46,g,k,r,x.truth);
            }else skips[z]++;
            req[j][z]=row(q,step);
            price[z]+=out[z].regular(x.truth,req[j][z],nullptr);
         }
         tick++;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==tick,"tick");++cur;}
      for(unsigned z=0;z<K;z++){
         out[z].finish();
         if(z==0||z==1||z==11){
            string ctrl=z==0?"s16_expandB":z==1?"s16_batch":"fast16_extra";
            verify(out[z].buf==take<uint8_t>(root+"/"+ctrl+"/"+v.key+"/"+to_string(i)+".rbsp"),"mismatch "+ctrl+" "+v.key);
         }
         pricecheck::Read dec(out[z].buf);
         for(unsigned j=0;j<ev.size();j++){
            unsigned found=ev[j].ctx==65534?dec.bypass():dec.regular(req[j][z]);
            verify(found==ev[j].truth,"inverse");
         }
         dec.end();
         store(path[z]+to_string(i)+".rbsp",out[z].buf);
         info<<v.key<<','<<i<<','<<arms[z]<<','<<tick<<','<<skips[z]<<','<<old[z]<<','<<dynamic[z]<<','<<nodesHit<<','<<high[z]<<','<<cheap[z]<<','<<price[z]<<','<<out[z].buf.size()*8<<'\n';
      }
   }
   cout<<v.key<<endl;
 }
}
