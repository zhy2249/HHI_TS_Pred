from twentyfive import *
from make13 import stamp
def gen():
 cards=tab25('cards')
 s=(lab24/'replay24.cpp').read_text().replace('#include "link23.hpp"\n#include "link24.hpp"','#include "model25.hpp"')
 s=s.replace('if(e.role!=37){','if(e.role!=37 && (Variant==0||e.role<14||e.role>16)){').replace('if constexpr(Variant==0)e.r=prior16::predict(e.u,p.amount);\n   else e.r=0;','e.r=0;')
 a=s.index(' int8_t compact');b=s.index(' template<int Variant')
 s=s[:a]+s[b:]
 s=s.replace('link23::Engine<16,1,1,1> baseline;','joined24::Engine<18> baseline;').replace('/path23/work/core42P.bin','/path24/work/Joint24.bin')
 for old,f,r in zip(['Axis24','Fold24','Band24','Joint24'],[2,7,10,18],cards):
  name=r['name']
  s=s.replace(f'link24::Engine<{f}> {old};',"survivor::Path<"+r['width']+","+r['g']+"> "+old+";")
  s=s.replace(old+'.load18(path+"/path24/work/'+old+'.bin",path);',name+'.load25(path+"/path25/work/'+r['model']+'",path,'+stamp(work25/r['model'])+');')
  s=s.replace(old,name)
 s=s.replace('path24/work/Path25.bin','path24/work/Joint24.bin').replace('0xd6b','0xd6c').replace('0xd6a1','0xd6b4')
 put(lab25/'replay25.cpp',s)
 src=(lab24/'bvi24.py').read_text().replace('twentyfour','twentyfive').replace('tab23','tab24').replace('work23','work24').replace('Pulse23','Joint24').replace('0xd6a1','0xd6b4')
 src=src.replace("tab24('cards')","tab25('cards')").replace("tab24('packed')","tab25('packed')").replace('work24/', 'work25/').replace("work25/'dev'/n/'Joint24.bin'","work24/'dev'/n/'Joint24.bin'").replace('replay24','replay25').replace('pub24','pub25').replace('save24','save25')
 put(lab25/'bvi25.py',src)
 c=(lab24/'joined24.cpp').read_text().replace('joined24.hpp','model25.hpp').replace('joined24::Engine<FORM24>','survivor::Path<WIDTH25,GAIN25>').replace('D6-24','D6-25').replace('CODE24','CODE25')
 a=c.index('model->load18');b=c.index(';',a)
 c=c[:a]+'model->load25("path25/work/" VALUE25,".",BASE25,P8_CHECK,Q4_CHECK)'+c[b:]
 c=c.replace('int bypass(){','''int resume25(unsigned c,unsigned u,unsigned role,unsigned k,unsigned mass,unsigned occ){
 auto&t=curr;t.c=c;t.u=u;t.role=role;
 if(role!=unsigned(last))run=0;
 t.extra.recency=8*smallLen(run)+smallLen(min(255,count));
 Side s{};s.val[12]=k;
 if constexpr(WIDTH25>=32){
  if(k==2){
   memcpy(s.val,origin6::pos,20);s.val[12]=k;s.val[14]=mass;s.val[15]=occ;s.layer=origin6::layer;
  }
 }
 if(fresh)throw runtime_error("D6-25 new block in suffix");
 return model->suffix(curr,s);
}
int bypass(){''')
 put(lab25/'readout25.cpp',c)
 b=(root/'path2/work/StageBin.cpp').read_text()
 b=b.replace('#include "frontend.hpp"','#include "frontend.hpp"\nnamespace stage2{int resume25(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);}')
 a=b.index('  const unsigned orig=path.run(');j=b.index('  uint32_t lpsRange=',a)
 b=b[:a]+'''  unsigned row;
  if(unsigned(id-14)<=2)row=stage2::resume25(ctxId,raw,id,path.a.kind,path.spectra[2],path.spectra[3]);
  else{
  '''+b[a:j].replace('const unsigned row=', 'row=')+'  }\n'+b[j:]
 put(work25/'Stage25Bin.cpp',b)
if __name__=='__main__':gen()
