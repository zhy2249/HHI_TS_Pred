// Linked in the same translation unit as the E2 adapter.
namespace geom {
static constexpr unsigned patterns[]={0,1,3,5,7,9,11,13,15};
static constexpr unsigned mass[]={0,1,5,8,10,12,13,14,15,16};
static U coded(Prob prob,U value) {
  if(reading())value=engine.read(prob);
  if(trace)events.push_back({EP,uint16_t(prob.f),uint16_t(prob.n),0,uint8_t(value)});
  return value;
}
}
size_t bo_start(){return geom::events.size();}
bool bo_reader(){return geom::reading();}
int bo_table(size_t mark,int offset[4],int original,int maxval) {
  using namespace geom;
  U id=0, origin=0;
  if(!reading()){
    demand(mark<events.size(),"missing BO");
    for(auto j=mark;j<events.size();j++)demand(events[j].ctx==EP,"BO not a bypass field");
    events.resize(mark);
    int first=0;
    while(first<4 && !offset[first])++first;
    U support=0;
    for(int j=0;j<4;j++){
      offset[j]=j+first<4?offset[j+first]:0;
      support|=U(offset[j]!=0)<<j;
    }
    origin=support?U(original+first)%32:0;
    while(patterns[id]!=support)++id;
  }
  U lo=0,hi=9;
  while(lo+1<hi){
    U mid=(lo+hi)/2;
    if(coded({mass[hi]-mass[mid],mass[hi]-mass[lo]},id>=mid))lo=mid;
    else hi=mid;
  }
  if(lo){
    U v=0;
    for(int j=4;j>=0;j--)v=2*v+coded({1,2},(origin>>j)&1);
    origin=v;
  }
  for(int j=0;j<4;j++) {
    if((patterns[lo]>>j)&1) {
      int mag=1;
      while(mag<maxval && coded({1,2},std::abs(offset[j])>mag))mag++;
      offset[j]=coded({1,2},offset[j]<0)?-mag:mag;
    }else offset[j]=0;
  }
  return int(origin);
}
void bo_finish(){
  using namespace geom;
  if(reading())return;
  Bytes bits;
  std::vector<Prob> q;
  for(auto e:events) {
    if(e.ctx==TRM)continue;
    bits.push_back(e.bit);
    q.push_back(e.ctx==EP && e.range ? Prob{e.state,e.range}:probability(State15,e.ctx,e.state,e.range));
  }
  auto a=pack(profiles[21],q,bits);
  a.bytes.insert(a.bytes.begin(),0xdd);
  dump(".e3",a.bytes.data(),a.bytes.size());
}
