struct Address{
 int index,scale,sign;
};
struct Slot{
 int kind,exp,base,n;
 Address at(const Input&e,const History&h)const{
  const int sub=e.ctx,area=min(7,(e.lw+e.lh)/2),s=step(e.q-e.u),q=e.q/64,mode=e.mode%4,flag=e.skip%3;
  int i=0,side=1;
  switch(kind){
   case 0:i=sub;break;case 1:break;case 2:i=area;break;case 3:i=mode;break;
   case 4:i=s;break;case 5:i=q;break;case 6:case 16:side=e.q<256?-1:1;break;
   case 7:case 18:side=(e.q>e.u)-(e.q<e.u);break;
   case 8:i=h.prev[0].role%16;break;case 9:i=h.prev[0].bias();break;case 10:i=h.bits%8;break;
   case 11:i=e.phase%16;break;case 12:i=clamp(e.lw-e.lh+2,0,4);break;case 13:i=area;break;
   case 14:case 19:i=flag;break;case 15:case 17:break;
   case 20:i=area*2+(e.q>=256);break;case 21:i=min(3,e.mode)*4+area/2;break;
   case 22:i=e.u/64;break;case 23:i=min(3,e.plane)*4+s/2;break;
   case 24:i=area*3+flag;break;case 25:i=sub%4*4+s/2;break;
   case 26:i=(e.lw>e.lh?2:e.lw==e.lh?1:0)*4+min(3,e.depth);break;
  }
  if(i>=n)throw std::logic_error("slot range");
  return {base+i,exp,side};
 }
};
struct Query{int id;std::array<int8_t,256> weight;};
struct Read{Slot slot;int sign,amplitude;};
struct Task{vector<Query>maps;vector<Read>terms;vector<Slot>emit;};
struct Model{
 std::array<Task,37>tasks;
 std::array<uint8_t,37>owner{};
 int count=0;
 explicit Model(const std::string&path){
  std::ifstream f(path,std::ios::binary);
  auto num=[&](){int v=f.get();if(v<0)throw std::runtime_error("short file");return v;};
  for(char s:std::string("SD4A"))if(num()!=s)throw std::runtime_error("wrong model");
  int cap=num();if(cap>8)throw std::runtime_error("budget");
  for(auto&v:owner){v=num();if(v>8)throw std::runtime_error("direction");}
  std::map<std::tuple<int,int,int>,Slot>active;
  constexpr int sizes[]={1362,1,8,4,8,8,1,1,16,8,8,16,5,8,3,1,1,1,1,3,16,16,8,16,24,16,16};
  constexpr int exp0[]={3,7,11};
  for(int t=0;t<37;t++){
   Task&T=tasks[t];int n=num(),m=num();if(n>cap||m>16)throw std::runtime_error("length");
   for(int i=0;i<n;i++){
    Query q;q.id=num();q.id+=256*num();if(q.id>=331)throw std::runtime_error("address map");
    for(int b=0;b<256;b+=4){
     int word=num();word+=num()*256;word+=num()*65536;
     for(int k=0;k<4;k++){int v=word&63;word>>=6;q.weight[b+k]=int8_t(v>=32?v-64:v);}
    }
    T.maps.push_back(q);
   }
   for(int i=0;i<m;i++){
    int k=num(),w=num(),ex=0,j=0,sender=t;
    if(k>=207||w>=32||(w%16)>9)throw std::runtime_error("projection");
    if(k<99){
     int h=k/3;ex=exp0[k%3];
     if(h<15){j=h;sender=h==0?-1:h>=13?owner[t]:t;}
     else if(h<24){j=15;sender=h-15;}
     else{j=16;sender=h-24;}
    }else if(k<173){j=17;sender=(k-99)/2;ex=exp0[(k-99)%2];}
    else if(k<191){j=18;sender=(k-173)/2;ex=exp0[(k-173)%2];}
    else{j=19+(k-191)/2;ex=exp0[1+(k-191)%2];}
    const auto key=std::make_tuple(j,ex,sender);
    if(!active.count(key)){
     Slot a{j,ex,count,sizes[j]};count+=a.n;active[key]=a;
     for(int w0=0;w0<37;w0++)if(j==0||((j>=13&&j<=16)||j==18?owner[w0]==sender:w0==sender))tasks[w0].emit.push_back(a);
    }
    T.terms.push_back({active.at(key),w>=16?-1:1,w%16});
   }
  }
  if(f.peek()!=std::char_traits<char>::eof())throw std::runtime_error("unexpected suffix");
 }
};
struct DecoderState{
 History common;
 vector<int32_t>state;
 explicit DecoderState(const Model&m):state(m.count){}
 void reset(){std::fill(state.begin(),state.end(),0);common=History{};}
 template<class Odds> Output predict(const Model&m,const Input&e,const Odds&mapping)const{
  const Task&t=m.tasks.at(e.role);int A=0,B=0;
  for(const auto&q:t.maps)A+=q.weight.at(common.index(q.id,e,m.owner[e.role]));
  for(const auto&z:t.terms){
   auto a=z.slot.at(e,common);int v=state.at(a.index);
   // No signed left shift of negative values.
   B+=a.sign*z.sign*(v*(1<<z.amplitude));
  }
  int64_t prod=int64_t(B)*11+128;int s=prod<0?-int((-prod+255)/256):int(prod/256);
  int k=clamp(shift(9216*A+s,14),-48,48);
  return {A,B,k,mapping(e.q,k)};
 }
 void commit(const Model&m,const Input&e,int y){
  if(y!=0&&y!=1)throw std::logic_error("not binary");
  int res=1024*y-2*e.q-1;
  for(const auto&bank:m.tasks.at(e.role).emit){
   auto a=bank.at(e,common);
   auto&v=state.at(a.index);
   v=clamp(v-shift(v,a.scale)+res*a.sign,-65535,65535);
  }
  common.commit(e,m.owner[e.role],y);
 }
};
} // namespace sird4
