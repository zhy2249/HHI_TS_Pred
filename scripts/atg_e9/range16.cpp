#include "facts16.hpp"
#include "engine16.hpp"
#include "inverse16.inc"
struct Start16{uint32_t frame,tick,kind,x,y,w,h,channel;uint16_t fields[112];};
static_assert(sizeof(Start16)==256);
int main(int argc,char**argv){
 string root=argv[1];auto tasks=split(root,argv[2]);bool dev=string(argv[3])=="dev";
 constexpr int N=7;
 const char* names[N]={"main","batch","light","expand","expandB","ref","extra"};
 #pragma omp parallel for schedule(dynamic)
 for(int ti=0;ti<int(tasks.size());ti++){
   auto &v=tasks[ti];auto nodes=take<Start16>(root+"/land6/"+v.key+"/nodes.bin");size_t cur=0;
   string path[N];for(int j=0;j<N;j++){path[j]=root+"/fast16_"+names[j]+"/"+v.key+"/";fs::create_directories(path[j]);}
   ofstream info(path[0]+"prices.csv");
   info<<"case,frame,method,count,visits,eligible,added,changes,price,bits,live\n"<<setprecision(15);
   for(int i=0;i<v.count;i++){
      auto data=take<Fact16>(root+"/states16/"+v.key+"/"+to_string(i)+".u32");
      Out out[N];
      AtgScore16::State state[5]{};
      bool high=false;
      uint32_t key=~0u;
      unsigned visits=0,small=0,prior=0,tick=0,entered=0,elevated=0,costly=0;
      vector<array<uint16_t,N>> req(data.size());
      double cost[N]{};int nonzero[N]{};
      for(unsigned j=0;j<data.size();j++){
          auto &x=data[j];if(x.ctx==65534){for(auto &z:out)z.bypass(x.truth);continue;}
          while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)&&nodes[cur].tick<=tick){
              auto &a=nodes[cur++];if(a.kind!=1)continue;
              unsigned cell=(a.x>>7)+((a.y>>7)<<16);
              if(key!=cell){prior=small;small=visits=0;key=cell;}
              high=visits<64&&small<24;
              if(high){costly++;if(prior>=32)elevated++;}
              visits++;small+=a.w*a.h<256;entered++;
          }
          int g=Atg82::families[x.ctx],r=x.state.estimate(),k=g+(x.inter?20:0);
          for(int z=0;z<N;z++){
             int q=z==2?x.qPlain:((z==3||z==4||z==6)&&high?x.qPeak:x.qMerge);
             int shift=0;
             if(z<5){
                auto &a=state[z];a.before=q;shift=a.select(42+z,g,k,r,q);
                a.push(42+z,g,k,r,x.truth);
             }
             req[j][z]=row(q,shift);
             nonzero[z]+=req[j][z]!=q;
             cost[z]+=out[z].regular(x.truth,req[j][z],nullptr);
          }
          ++tick;
      }
      while(cur<nodes.size()&&nodes[cur].frame==unsigned(i+1)){verify(nodes[cur].tick==tick,"tick");cur++;}
      for(int z=0;z<N;z++){
          auto &a=out[z];a.finish();
          if(z==5)verify(a.buf==take<uint8_t>(root+"/s14_merge/"+v.key+"/"+to_string(i)+".rbsp"),"S14-26 anchor "+v.key);
          if(dev&&(z==0||z==2)){
             string control=root+"/forecast16/p"+string(z==0?"26":"28")+"v10/"+v.key+"/"+to_string(i)+".rbsp";
             verify(a.buf==take<uint8_t>(control),"projected check "+v.key);
          }
          pricecheck::Read dec(a.buf);
          for(unsigned j=0;j<data.size();j++){
            unsigned bit=data[j].ctx==65534?dec.bypass():dec.regular(req[j][z]);
            verify(bit==data[j].truth,"truth");
          }
          dec.end();store(path[z]+to_string(i)+".rbsp",a.buf);
          info<<v.key<<','<<i<<','<<names[z]<<','<<tick<<','<<entered<<','<<costly<<','<<elevated<<','<<nonzero[z]<<','<<cost[z]<<','<<a.buf.size()*8<<','<<sizeof(AtgScore16::State)<<'\n';
      }
   }
   cout<<v.key<<endl;
 }
}
