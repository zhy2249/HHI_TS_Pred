#include "trace.hpp"
#define CM_TRAINER 1
#include "../../sir-d5/meta/E10Probability.h"
int fold(int s){
 switch(s){case 1:case 4:case 11:case 14:case 16:case 20:case 30:return 0;
 case 3:case 7:case 15:case 18:case 21:case 27:return 1;
 case 6:case 10:case 19:case 29:case 31:case 32:return 2;}
 abort();
}
const int R=38,C=1363;
struct Field{const char*name;int rows,cols;};
constexpr Field config[]={
 {"role",R,1},{"ctx",C,1},{"prob",R,32},{"delta",R,32},{"role_geo",R,128},{"role_qp",R,64},
 {"ctx_qp",C,64},{"ctx_geo",C,128},{"ctx_move",C,16},{"ctx_phase",C,64},{"ctx_route",C,64},
 {"role_prev",R,C+1},{"role_lastvalue",R,2*(C+1)},{"ctx_prevrole",C,R+1},{"ctx_lastrole",C,2*(R+1)},{"ctx_prev",C,C+1},
 {"role_lag2",R,2*(C+1)},{"role_lag4",R,2*(C+1)},{"role_lag8",R,2*(C+1)},{"role_lag16",R,2*(C+1)},
 {"ctx_lane",C,128},{"ctx_loc",C,64},{"ctx_occ",C,64},{"ctx_fr",C,64},{"ctx_word",C,32},{"ctx_err",C,32},
 {"ctx_sp",C,64},{"ctx_prefix",C,128},{"ctx_earlier",C,2*(R+1)},{"ctx_progress",C,64},{"ctx_age",C,64},
 {"ctx_broad",C,64},{"ctx_state",C,64},{"ctx_legal",C,64},{"ctx_band",C,64},
 {"ep_taskpos",R,38*16*2},{"ep_wordpos",R,128*16}
};
constexpr int NF=sizeof(config)/sizeof(Field);
struct History{
 int c[16]{},val[16]{},task[16]{},n=0,lastReg=37,epw=0,ep=0;
 const int lagc(int k)const{return n>=k?c[(n-k)&15]:C;}
 const int lagy(int k)const{return n>=k?val[(n-k)&15]:0;}
 const int lagr(int k)const{return n>=k?task[(n-k)&15]:R;}
 const int lagcy(int k)const{return lagc(k)*2+lagy(k);}
 int errCode=0;
 void commit(const Event&e){
  c[n&15]=e.c;val[n&15]=e.y;task[n&15]=e.role;n++;
  errCode=(errCode*2+int((e.r>=256)!=e.y))&31;
  if(e.role==37){ep++;epw=(epw*2+e.y)&127;}else{ep=0;epw=0;lastReg=e.role;}
 }
 void keys(const Event&e,int (&v)[NF])const{
  const auto&q=e.extra;int k=0;
  v[k++]=0;v[k++]=0;v[k++]=e.r/16;
  int d=e.r-e.u,m=d?min(15,32-__builtin_clz(unsigned(abs(d)))):0;
  v[k++]=m+16*(d<0);v[k++]=q.geo;v[k++]=q.quality;v[k++]=q.quality;v[k++]=q.geo;v[k++]=min(7,m)+8*(d<0);v[k++]=4*(e.phase%16)+min(3,int(e.plane));v[k++]=q.route;
  v[k++]=lagc(1);v[k++]=lagcy(1);v[k++]=lagr(1);v[k++]=2*lagr(1)+lagy(1);v[k++]=lagc(1);
  v[k++]=lagcy(2);v[k++]=lagcy(4);v[k++]=lagcy(8);v[k++]=lagcy(16);
  v[k++]=min(15,int(e.depth))*8+min(7,int(e.lw+e.lh)/2);v[k++]=q.loc;v[k++]=q.occupied;v[k++]=q.fr;v[k++]=e.word&31;v[k++]=errCode;
  v[k++]=q.sp;v[k++]=(e.prefix&15)*8+min(7,int(e.already));v[k++]=lagr(2)*2+lagy(2);v[k++]=q.recency;v[k++]=min(7,int(e.run))*8+min(7,int(e.ones));
  v[k++]=q.shape;v[k++]=e.u/8;v[k++]=q.legal;v[k++]=q.vol;
  v[k++]=e.role==37?(lastReg*16+min(ep,15))*2+e.last:0;
  v[k++]=e.role==37?epw*16+min(ep,15):0;
  assert(k==NF);
 }
};
struct Hist{float x=0,h=0;};
struct Bucket{Hist v[3];};
struct Method{
 vector<Bucket>pop;
 vector<array<int8_t,3>> code;
 void freeze(){
  code.resize(pop.size());
  for(unsigned i=0;i<pop.size();i++)for(int k=0;k<3;k++){
   Hist a=pop[i].v[(k+1)%3],b=pop[i].v[(k+2)%3];
   code[i][k]=clamp(lround((a.x+b.x)*16/log(2.)/(a.h+b.h+12.)),-24L,24L);
  }
  vector<Bucket>().swap(pop);
 }
};
Method model[NF];double saving[513][2][49]{};
int main(){
 for(int j=0;j<NF;j++)model[j].pop.resize(config[j].rows*config[j].cols);
 for(int r=0;r<=512;r++)for(int k=-24;k<=24;k++){
  double p=r==512?.5:(r+.5)/512.;
  int id=r==512?(k<0?511-int(e10::oddsRow(256,48-k)):int(e10::oddsRow(256,48+k))):int(e10::oddsRow(r,48+k));
  double q=r==512&&!k?.5:(id+.5)/512.;
  saving[r][1][k+24]=log2(q/p);saving[r][0][k+24]=log2((1-q)/(1-p));
 }
 ofstream out("tables/survey.csv");out<<setprecision(14)<<"i,name,rows,cols,role,n,bits,acts,align,oppose\n";
 for(int pass=0;pass<2;pass++){
  ifstream src("work/train.txt");Meta m;int cnt=0;
  if(pass)for(auto&x:model)x.freeze();
  while(m.next(src)){
   int k=fold(m.seq);Input in(m);History h;int last=-1;
   double cost[NF][R]{},positive[NF][R]{},negative[NF][R]{};int count[R]{},used[NF][R]{};
   for(int i=0;i<int(in.n);i++){
    auto&e=in[i];if(last!=e.seq){last=e.seq;h={};}
    int v[NF];h.keys(e,v);double q=p0(e),y=e.y-q;int r=e.role;
    assert(e.r<=511&&r<R&&e.y<=1&&e.c<C);count[r]++;
    for(int j=0;j<NF;j++){
     auto&spec=config[j];assert(v[j]>=0&&v[j]<spec.cols);int idx=(spec.rows==C?e.c:r)*spec.cols+v[j];
     if(!pass){auto&x=model[j].pop[idx].v[k];x.x+=y;x.h+=q*(1.-q);}
     else{
      int shift=model[j].code[idx][k];
      cost[j][r]+=saving[r==37?512:e.r][e.y][24+shift];
      used[j][r]+=shift!=0;
      if(shift*y>0)positive[j][r]+=shift*y;else negative[j][r]-=shift*y;
     }
    }
    h.commit(e);
   }
   if(pass)for(int j=0;j<NF;j++)for(int u=0;u<R;u++)out<<m.id<<','<<config[j].name<<','<<config[j].rows<<','<<config[j].cols<<','<<u<<','<<count[u]<<','<<cost[j][u]<<','<<used[j][u]<<','<<positive[j][u]<<','<<negative[j][u]<<'\n';
   if(++cnt%10==0)cerr<<pass<<" "<<cnt<<endl;
  }
  assert(cnt==77);
 }
}
