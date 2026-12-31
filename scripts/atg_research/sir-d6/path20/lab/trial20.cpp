#include "compressed20.hpp"
using namespace probe20;
struct Plan20{
 uint32_t mask[20];Linear20 pred;
};
static_assert(sizeof(Plan20)==20*4+2*37*56);
int main(int argc,char**argv){
 assert(argc>=3);setup();auto list=files("select");
 ifstream in("path20/work/sparse.bin",ios::binary);
 vector<Plan20>plan(35);in.read((char*)plan.data(),plan.size()*sizeof(Plan20));assert(in&&in.peek()==EOF);
 vector<string>rows(list.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int ii=0;ii<int(list.size());ii++){
  auto&m=list[ii];Study d(m,"select");run16::Tape tx;tx.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
  vector<int16_t>base=d.score;
  ostringstream o;o<<setprecision(17);
  for(int a=1;a<argc;a++){
   int id=a==1?-1:stoi(argv[a]);sparse20::Wave p;p.prepare(".");
   p.mask=id<0?0:((1ULL<<37)-1);p.model=id<0?nullptr:&plan.at(id).pred;
   uint64_t selected=0,changed=0,reads=0;
   for(size_t i=0;i<d.x.n;i++){
    auto&e=d.x[i];if(e.role==37)continue;
    if(id<0){d.score[i]=base[i];continue;}
    int g=st2::family[e.c],r=prior16::task(g,e.role),s=0;
    auto* ptr=(prior16::obtain[g]?tx.data->extra:tx.data->kept).v.data()+tx.offset[i];
    uint32_t mask=plan[id].mask[g];
    for(;mask;mask&=mask-1){
     int k=__builtin_ctz(mask);if(ptr[k]==255)continue;
     int j=tx.t.start[g]+k;s+=tx.t.rows[j].bias+tx.t.rows[j].m[r]*tx.model[0][j][ptr[k]];reads++;
    }
    assert(s>=-32768&&s<32768);
    d.score[i]=s;
   }
   int j=0,f=0;Measure w;int touched=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int frame,int q,int y){
    if(f!=frame){if(f)w.flush();f=frame;}
    if(e.role!=37){
     selected+=u.amount!=base[j];changed+=u.word.r!=prior16::predict(e.u,base[j]);
     assert(u.word.r==prior16::predict(e.u,u.amount));touched++;
    }
    w.post(q,y,frame==1,e.role==37);j++;
   });w.flush();assert(touched==m.n&&uint64_t(j)==d.x.n);
   o<<m.id<<','<<id<<','<<h<<','<<w.cost<<','<<w.total<<','<<w.ep<<','<<w.first<<','<<selected<<','<<changed<<','<<reads<<'\n';
  }
  rows[ii]=o.str();cerr<<m.id<<endl;
 }
 string all="i,id,digest,cost,payload,ep,first,amount,row,access\n";
 for(auto&s:rows)all+=s;keep(argv[1],all);
}
