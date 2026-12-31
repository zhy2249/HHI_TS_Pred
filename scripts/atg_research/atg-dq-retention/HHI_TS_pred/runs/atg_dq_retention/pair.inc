namespace ret {
using D=DQIntern::Decision;
struct Run {
 TransformUnit&tu; const TCoeff *src; const ScanElement*scan; Trace&T;
 int step;
 Run(TransformUnit&o,const TCoeff*x,const ScanElement*s,Trace&t)
 :tu(o),src(x),scan(s),T(t),step(t.first){}
 bool word(const D*trellis,int end,const Edge*change,Word&out,bool need){
   out.assign(T.n,0);int id=end;bool hit=false;
   for(int j=0;id>=0&&j<=T.first;j++){
      require(id<8,101);
      D d=trellis[j*8+id];
      if(change&&j==change->j&&(id==change->to||(id==change->to+4&&d.rdCost<absent))){
         if(!need)d={change->cost,change->a,change->from};
         else require(d.prevId==change->from&&d.absLevel==change->a,102);
         hit=true;
      }
      if(d.absLevel<0)return false;
      int pos=scan[j].idx;
      out[pos]=(src[pos]<0?-d.absLevel:d.absLevel);id=d.prevId;
   }
   return id==-1&&(!change||hit);
 }
 Cand make(int mode,int end,Score diff,const Edge&e,int rank)const{
   Cand c;c.mode=mode;c.end=end;c.j=e.j;c.state=e.to;c.kind=e.kind;c.prev=e.from;c.mag=e.a;
   c.rem=e.rem;c.rice=e.rice;c.gap=e.gap;c.surplus=diff;c.rank=rank;return c;
 }
 void account(const D*tr){
   Score best=0;int winner=-1;
   for(int s=0;s<4;s++)if(tr[s].rdCost<best){best=tr[s].rdCost;winner=s;}
   if(T.all||T.want>=0){
      for(int s=0;s<4;s++)if(tr[s].rdCost<absent){
         Cand c;
         if(T.all){c.mode=5;c.end=s;c.surplus=tr[s].rdCost-best;}
         else{c=make(4,s,tr[s].rdCost-best,T.inject,T.want);}
         if(word(tr,s,T.all?nullptr:&T.inject,c.q,true))T.paths.push_back(std::move(c));
      }
      return;
   }
   T.orig=winner;require(winner>=0,103);
   std::vector<int> owner(T.n*4,-1);
   std::vector<int> mask(T.n*4,0);
   for(int s=0;s<4;s++)if(tr[s].rdCost<absent){
     Cand c;c.mode=1;c.end=s;c.surplus=tr[s].rdCost-best;
     require(word(tr,s,nullptr,c.q,false),104);
     if(s==winner)require(std::equal(c.q.begin(),c.q.end(),T.paths.front().q.begin()),105);
     T.paths.push_back(std::move(c));
     for(int j=0,id=s;id>=0&&j<=T.first;j++){
       const D d=tr[j*8+id];
       if(id<4||d.rdCost<absent){
          const int loc=j*4+(id&3);const int old=owner[loc];mask[loc]|=1<<s;
          if(old<0||tr[old].rdCost>tr[s].rdCost)owner[loc]=s;
       }
       id=d.prevId;
     }
   }
   T.nEdges=int(T.arcs.size());
   std::vector<Edge> lost;
   for(auto e:T.arcs){
      const D& win=tr[e.j*8+e.to];require(e.cost>=win.rdCost,106);
      if(win.prevId==e.from&&win.absLevel==e.a)continue;
      e.gap=e.cost-win.rdCost;
      int who=owner[e.j*4+e.to];
      const int h=mask[e.j*4+e.to];
      for(int s=0;s<4;s++)if((h>>s)&1){
         Cand c=make(e.j==0?2:3,s,e.gap+tr[s].rdCost-best,e,0);
         c.from=win.prevId;
         if(word(tr,s,&e,c.q,false)){
            T.paths.push_back(std::move(c));++T.splices;
         }
      }
      // All genuine losing arrivals can be forced, including dead ends.
      if(e.j>0)lost.push_back(e);
      if(who<0)require(h==0,107);
      T.losers++;
   }
   std::stable_sort(lost.begin(),lost.end(),[](const Edge&a,const Edge&b){return a.gap<b.gap;});
   int made=0;
   for(int b=0;b<int(lost.size())&&b<32&&made<48;b++){
      auto e=lost[b];const int h=mask[e.j*4+e.to];if(!h)continue;
      for(int i=0;i<b&&made<48;i++){
        Edge l=lost[i],r=e;
        if(l.j==r.j)continue;
        if(l.j>r.j)std::swap(l,r);
        int s=owner[l.j*4+l.to];if(s<0)continue;
        bool first=false,second=false;
        Cand c=make(6,s,l.gap+r.gap+tr[s].rdCost-best,l,b+1);
        c.q.assign(T.n,0);int st=s;
        for(int j=0;st>=0&&j<=T.first;j++){
           D v=tr[j*8+st];
           if(j==l.j&&((st==l.to)||(st==l.to+4&&v.rdCost<absent))){
             v={l.cost,l.a,l.from};first=true;
           }
           if(j==r.j&&((st==r.to)||(st==r.to+4&&v.rdCost<absent))){
             v={r.cost,r.a,r.from};second=true;
           }
           if(v.absLevel<0)break;
           const int pos=scan[j].idx;
           c.q[pos]=src[pos]<0?-v.absLevel:v.absLevel;
           st=v.prevId;
        }
        if(first&&second&&st==-1){T.paths.push_back(std::move(c));made++;}
      }
   }
   T.arcs.swap(lost);
 }
};
void replay(TransformUnit&tu,const QpParam&qp,Snapshot&in,Trace&t){
  static DQIntern::DepQuant engine;
  require(active==nullptr&&in.u,109);t.n=in.u->n();
  const int L=tu.lastPos[COMP_Y];auto *q=tu.getCoeffs(COMP_Y).buf;
  Cand ref;ref.q.assign(q,q+t.n);t.paths.push_back(ref);
  auto run=[&](){
     TCoeff sum=0;active=&t;
     engine.quant(tu,CCoeffBuf(in.x.data(),tu.blocks[COMP_Y]),COMP_Y,qp,in.lambda,in.ctx,sum,false,nullptr);
     active=nullptr;
  };
  run();int first=t.first;
  require(t.orig>=0&&L==tu.lastPos[COMP_Y]&&std::equal(ref.q.begin(),ref.q.end(),q),110);
  t.forces=std::min<int>(12,t.arcs.size());
  for(int i=0;i<t.forces;i++){
    t.want=i+1;t.inject=t.arcs[i];run();
  }
  t.want=-1;t.all=true;run();t.first=first;
  std::copy(ref.q.begin(),ref.q.end(),q);tu.lastPos[COMP_Y]=L;
}
}
