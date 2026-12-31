from twentythree import *
def edit(s,a,b):
 assert s.count(a)==1,(s.count(a),a[:56])
 return s.replace(a,b)
def generate():
 s=(lab21/'bank21.hpp').read_text()
 s=edit(s,'namespace joint21{','namespace bank23{')
 s=s[:s.index('template<bool Fine>struct Source18;')]+r'''template<bool Pack>struct Source23{
 U address[Pack?2304:3072]{};
 U table[512][8]{};
 inline unsigned addr(int i)const{
  uint16_t b;
  std::memcpy(&b,address+(Pack?((3*i)>>1):(2*i)),2);
  if constexpr(Pack)return (b>>(4*(i&1)))&4095;
  return b;
 }
 inline __m256i expand(int i)const{
  unsigned a=addr(i);int shift=Pack?1+(a>>9):a>>10;
  return _mm256_sll_epi16(decoded(table[a&511]),_mm_cvtsi32_si128(shift));
 }
 void validate()const{
  if constexpr(!Pack)for(int i=0;i<1536;i++)if((addr(i)&1023)>=512||(addr(i)>>10)>8)throw runtime_error("D6-23 map");
 }
};
struct Atom18{U read[8];};
'''+s[s.index('struct Lift18{'):]
 s=edit(s,'template<int Form>struct Data21:Source18<true>{','template<int Form,bool Pack>struct Data23:Source23<Pack>{')
 s=edit(s,'  for(unsigned z:alias)if((z&511)>=384||((z>>9)&15)>8)','  for(unsigned z:alias)if((z&511)>=384)')
 s=s[:s.index('static_assert(sizeof(Data21')]+'''static_assert(sizeof(Data23<2,false>)==28112);
static_assert(sizeof(Data23<2,true>)==27344);
}
'''
 put(lab23/'bank23.hpp',s.replace('D6-21','D6-23'))
 s=(lab22/'fuse22.hpp').read_text()
 s=s.replace('bank21.hpp','bank23.hpp').replace('gate18.hpp','read23.hpp').replace('namespace fuse22{','namespace link23{').replace('using namespace joint21;','using namespace bank23;')
 s=edit(s,'template<int Form,int Mode>struct ArcCore{','template<int Form,int Mode,bool Pack>struct ArcCore{')
 s=edit(s,'Data21<Form> net;','Data23<Form,Pack> net;')
 s=edit(s,'(token>>9)&15','(token>>9)&7')
 s=edit(s,'template<int Form,int Mode,bool Mean=true>struct Engine:ArcCore<Form,Mode>{','template<int W,int R,bool Var,bool Pack,bool Mean=true,int Form=2,int Mode=1>struct Engine:ArcCore<Form,Mode,Pack>{')
 s=edit(s,'using Base=ArcCore<Form,Mode>;','using Base=ArcCore<Form,Mode,Pack>;')
 s=edit(s,'gate18::Bank17<2,4> adapt;','root23::Live<W,R,Var> adapt;')
 s=edit(s,'adapt.load(root+"/path18/work/Gate18.bin",online);reset();','adapt.load(file+".pulse",online);reset();')
 s=s[:s.index(' void prepare(')]+s[s.index(' void enter('):]
 s=s[:s.index(' inline int project(')]+s[s.index(' int query(const Event&'):]
 s=edit(s,'  if(!writing)return adapt.pending=project(r,e.role==37?0:fix3::scaleof(e.u),inc);','''  if(!writing)return adapt.read(*this,t,e.role==37?256:e.u,inc);''')
 s=edit(s,'  Base::final=adapt.pending;Base::commit(y);','  Base::commit(y);')
 s=edit(s,'adapt.observe(t,y);','adapt.observe(y);')
 put(lab23/'link23.hpp',s)
 t=(lab22/'Fuse22.cpp').read_text().replace('fuse22.hpp','link23.hpp').replace('fuse22::Engine<FORM21,1>','link23::Engine<WIDTH23,REPS23,VAR23,PACK23>').replace('path21/work/','path23/work/').replace('VALUE21','VALUE23').replace('CODE21','CODE23').replace('BASE21','BASE23').replace('GATE18','PULSE23').replace('D6-21','D6-23')
 put(lab23/'readout23.cpp',t.replace('if constexpr(FORM21!=0)',''))
if __name__=='__main__':generate()
