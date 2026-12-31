#include "sets.hpp"
#include "SIR_D4.hpp"
using sird4::DecoderState;
int main(){
 setup();int nf=define();
 ofstream summary("tables/recheck.csv"),demo("tables/example.csv");
 summary<<"cid,model,role,events,changed,old,cost,ticks_lo,ticks_hi\n"<<setprecision(16);
 demo<<"cid,event,frame,role,c,u,q,y,lookup,residual,tick,row,loss_before,loss_after\n"<<setprecision(14);
 auto full=loadmap("plus");auto streamstate=make_unique<System0>();
 ofstream usage("tables/ram.csv");usage<<"model,values,state_bytes,history_bytes,table_arrays,reads,compiled_base,expanded_lookups,read_descriptors,update_descriptors\n";
 for(auto&s:segments){
  int f=s.title<4?s.title:9;string tag=to_string(f);
  vector<string> names{"B8","H16","L4","D8","S4"};
  vector<sird4::Model>model;for(auto&n:names)model.emplace_back("pkg/"+n+"_"+tag+".sd4");
  vector<DecoderState>work0;
  for(auto&m:model)work0.emplace_back(m);
  Program lookup;lookup.read("joint"+tag);
  auto&K=full[f].at("E8");array<int,37>seen{};int prev=-1,cur=0;
  if(s.i==7){
   int i=0;
   for(auto&m:model){
    int n0=0,n1=0,n2=0;for(auto&t:m.tasks)n0+=t.maps.size(),n1+=t.terms.size(),n2+=t.emit.size();
    usage<<names[i++]<<','<<m.count<<','<<m.count*4<<','<<sizeof(sird4::History)<<','<<n0<<','<<n1<<','<<sizeof(sird4::Model)<<','<<n0*sizeof(sird4::Query)<<','<<n1*sizeof(sird4::Read)<<','<<n2*sizeof(sird4::Slot)<<'\n';
   }
  }
  double old[37]{},loss[5][37]{};int moves[5][37]{},lo[5][37]{},hi[5][37]{};
  for(auto&v:lo)std::fill_n(v,37,99);for(auto&v:hi)std::fill_n(v,37,-99);
  stream(s,[&](const Record&e,const Bus&b){
   int t=e.task,q=e.b,y=e.t>>11,c=e.t&2047;
   if(prev!=e.fr){prev=e.fr;for(auto&ws:work0)ws.reset();streamstate->reset();}
   sird4::Input input{c,e.r,q,t,e.phase,e.plane,e.lw,e.lh,e.depth,e.mode,e.skip};
   View0 idx=streamstate->key(e,b);int A=0,B=0;
   U lut[NF];assert(build(e,b,lut)==nf);
   if(cur%1024==0)for(int j=0;j<nf;j++)if(work0[0].common.index(j,input,dir0[t])!=lut[j]){cerr<<"different "<<s.i<<" "<<cur<<" "<<j<<endl;abort();}
   for(auto&k:lookup.tab[t][0])A+=k.v[lut[k.k]];
   for(auto&[j,w]:K.k[t]){
    int a=1;while(a<512&&2*a<=abs(w))a*=2;
    if(a<512&&3*a<=2*abs(w))a*=2;
    B+=(w<0?-a:a)*streamstate->value(idx,j,e);
   }
   old[t]+=paid(y,q);
   for(int i=0;i<5;i++){
    auto&ws=work0[i];const auto&m=model[i];
    auto v=ws.predict(m,input,[](int row,int k){return int(e10::oddsRow(row,k+48));});
    if(!i){
     if(v.table!=A||v.history!=B){
      for(auto&k:lookup.tab[t][0])cerr<<"check #"<<k.k<<" official "<<int(lut[k.k])<<" read "<<ws.common.index(k.k,input,dir0[t])<<'\n';
      cerr<<"event "<<s.i<<","<<cur<<","<<t<<' '<<v.table<<' '<<A<<' '<<v.history<<' '<<B<<'\n';abort();}
     assert(v.row==odds(q,v.tick));
     if(s.i==7&&seen[t]<2&&v.tick!=0)demo<<s.i<<','<<cur<<','<<int(e.fr)<<','<<t<<','<<c<<','<<e.r<<','<<q<<','<<y<<','<<A<<','<<B<<','<<v.tick<<','<<v.row<<','<<paid(y,q)<<','<<paid(y,v.row)<<'\n';
    }
    loss[i][t]+=paid(y,v.row);moves[i][t]+=v.row!=q;
    lo[i][t]=min(lo[i][t],v.tick);hi[i][t]=max(hi[i][t],v.tick);
    ws.commit(m,input,y);
   }
   streamstate->update(e,idx);++cur;seen[t]++;
  });
  for(int i=0;i<5;i++)for(int t=0;t<37;t++)
   summary<<s.i<<','<<names[i]<<','<<t<<','<<seen[t]<<','<<moves[i][t]<<','<<old[t]<<','<<loss[i][t]<<','<<(seen[t]?lo[i][t]:0)<<','<<(seen[t]?hi[i][t]:0)<<'\n';
  summary.flush();cerr<<s.i<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
