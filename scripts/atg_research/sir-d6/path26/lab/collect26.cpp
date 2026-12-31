#include "field25.hpp"
namespace span26{
using namespace span25;
struct Item{
 uint32_t event;
 uint16_t src,ctx,g,r,part,u,q,y;
 int16_t amount,contrast,stage,shift;
 int16_t feed[16],h[16],d[16],decay[16];
};
static_assert(sizeof(Item)==156);
void run(const string&part,int stride){
 auto list=files(part);vector<vector<Item>>out(list.size());vector<string>report(list.size());double begin=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int j=0;j<list.size();j++){
  auto&m=list[j];Source d(m,part);Full x;x.init(d);long long active=0,pass=0,total=0,ends=0;
  auto h=d.visit(x,[&](Full&a,const Event&e,const Side&s,int frame,int q,int y){
   total++;if(a.writing){pass++;return;}
   active++;bool end=!(a.hist.level&&y&&a.hist.part<7);ends+=end;
   if(ticket(total-1,m.id)%stride)return;
   Item&r=out[j].emplace_back();
   r.event=total-1;r.src=m.id;r.ctx=a.word.id;r.g=coarse(a.t);r.r=a.t;r.part=a.hist.level?int(a.hist.part):8;
   r.u=e.role==37?512:e.u;r.q=q;r.y=y;r.amount=e.role==37?0:a.amount;r.contrast=e.role==37?0:a.secondary;r.stage=a.stage;r.shift=a.filter.shift;
   auto v=_mm256_sll_epi16(bank23::decoded(a.slot().read),_mm_cvtsi32_si128((a.token>>9)&7));
   v=_mm256_add_epi16(v,a.net.head.evaluate(a.word.group,e.role==37?256:e.u,r.amount));
   if(a.word.kind)v=_mm256_add_epi16(v,a.projected);
   memcpy(r.feed,&a.feed,32);memcpy(r.h,a.state.h,32);memcpy(r.d,&v,32);
   auto xx=_mm256_add_epi16(a.feed,_mm256_loadu_si256((const __m256i*)a.state.h));
   auto ss=_mm256_madd_epi16(xx,v);
   assert(!memcmp(&ss,&a.ss,32)&&!memcmp(&xx,&a.xx,32));
   if(end){
    int z=a.token&511,b=a.net.palette[z]>>(4*y)&15;
    for(int i=0;i<16;i++)r.decay[i]=a.net.lut[b][1][nibble(a.net.event[2*z+y],i)];
   }else std::fill_n(r.decay,16,256);
  });
  ostringstream o;o<<m.id<<','<<stride<<','<<h<<','<<total<<','<<active<<','<<pass<<','<<ends<<','<<out[j].size()<<'\n';report[j]=o.str();
  if(j%6==0)cerr<<part<<" "<<j<<" "<<omp_get_wtime()-begin<<endl;
 }
 string rows="i,stride,digest,n,active,pass,ends,drawn\n";string f="path26/work/"+part+".obs";
 ofstream w(f,ios::binary);for(int i=0;i<list.size();i++){
  w.write((char*)out[i].data(),out[i].size()*sizeof(Item));rows+=report[i];
 }
 w.close();assert(w);p5::save5("path26/tables/"+part+"_sample.csv",rows.data(),rows.size());
}
}
int main(){setup();span26::run("select",48);span26::run("train",96);}
