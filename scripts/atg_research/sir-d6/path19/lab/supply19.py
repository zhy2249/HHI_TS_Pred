from nineteen import *
def emit():
 s=(lab18/'run18.hpp').read_text().replace('namespace direct18{','namespace path19{\nusing namespace direct18;')
 s=s.replace('template<bool Fine,int Speed>struct ArcCore{','template<bool Fine,int Speed>struct ArcCore{\n bool thin=false;\n U masks[49]{};\n bool upper=false;\n void switches(int i){std::ifstream in("path19/work/rules.dat",ios::binary);in.seekg(49*i);in.read((char*)masks,49);assert(in&&masks[37]==0);}\n')
 s=s.replace('  auto x=_mm256_add_epi16(feed,','''  if(thin){
   stage=0;correction=fix3::scaleof(word.r)-fix3::scaleof(e.u);
   token=net.alias[word.id];filter.read(word,e,s,tag,false,0,0);
   return row=e.r;
  }
  auto x=_mm256_add_epi16(feed,''')
 s=s.replace('template<bool Fine,int Speed,bool Mean=true>','template<bool Fine,int Speed,bool Mean=true,bool Edge=false,bool Spec=false>')
 s=s.replace('using Base::hist;','using Base::hist;using Base::thin;')
 s=s.replace('  t=e.role==37?', '''  if constexpr(Spec)thin=(e.role==31)&&((int(e.r)+31)&511)<62;
  else thin=(!hist.ongoing && e.role!=37 && ((this->masks[e.role]>>max(0,len(min(int(e.r),511-e.r))-1))&1));
  t=e.role==37?''')
 s=s.replace('  int inc=(t==37','  int inc=(thin||t==37')
 s=s.replace('  int r=q;','  if(thin){writing=false;return record=q;}\n  int r=q;')
 s=s.replace('filter.write(row,record,y,hist.ongoing);adapt.observe(t,y);','filter.write(row,record,y,hist.ongoing);if(!thin)adapt.observe(t,y);')
 s=s.replace('  edge.push<0>(t,record,y);','  if(Edge||!thin)edge.push<0>(t,record,y);')
 # role 31, k=0..4 corresponds to minor row q<32
 s=s.replace('((int(e.r)+31)&511)<62','((int(e.r)+32)&511)<64')
 s=s[:s.index('using Wave=')]+'''\nusing Light=Engine<true,3>;
using Push=Engine<true,3,true,true>;
using Flag=Engine<true,3,true,false,true>;
}
'''
 put(lab19/'fast19.hpp',s)
if __name__=='__main__':emit()
