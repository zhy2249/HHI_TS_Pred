from twentyfive import *
def gen():
 s=(lab24/'joined24.hpp').read_text().replace('namespace joined24{','namespace cut25{').replace('namespace common24{','namespace signal25{').replace('common24::Sign24','signal25::Sign24')
 s=s.replace(' int pathScore=0;', ' unsigned disable=0;\n unsigned active=0;\n int pathScore=0;')
 s=s.replace('  raw=e.u;role=e.role;bool repeat=hist.ongoing;', '''  raw=e.u;role=e.role;bool repeat=hist.ongoing;
  active=which(e)>=0?disable:0;
  if(active&1)amount=0;
  if(active&2)secondary=0;''')
 s=s.replace('  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));',r'''  auto h0=_mm256_loadu_si256((const __m256i*)state.h);
  auto v0=feed;
  if(active&4)v0=_mm256_setzero_si256();
  if(active&8)h0=_mm256_setzero_si256();
  if(active&16)v0=same;
  auto x=_mm256_add_epi16(v0,h0);''')
 s=s.replace('  d=_mm256_add_epi16(d,net.head.evaluate','  if(active&32)d=_mm256_setzero_si256();\n  if(!(active&64))d=_mm256_add_epi16(d,net.head.evaluate')
 s=s.replace('  if(word.kind)d=', '  if(word.kind&&!(active&128))d=')
 s=s.replace('  if(which(e)==1){','  if(which(e)==1&&!(active&256)){')
 s=s.replace('  int total=tick+act+advance;', '  if(active&512)act=filter.shift=0;\n  if(active&1024)advance=0;\n  int total=tick+act+advance;')
 s=s.replace('  if(!hist.ongoing){','  if(!hist.ongoing&&!(active&2048)){')
 s=s.replace('   net.template write<1>(state,word,feed,','   net.template write<1>(state,word,(active&4096)?_mm256_setzero_si256():feed,')
 s=s.replace('  if(Mean&&e.role!=37){','  if(Mean&&e.role!=37&&!(Base::active&8192)){')
 s=s.replace('  if(!writing)return adapt.read(*this,t,e.role==37?256:e.u,inc);','  if(!writing)return (Base::active&16384)?record:adapt.read(*this,t,e.role==37?256:e.u,inc);')
 s=s.replace('if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(y);}','if(!writing){if(!(Base::active&512))filter.write(row,record,y,hist.ongoing);if(!(Base::active&16384))adapt.observe(y);}')
 s=s.replace('  edge.push<0>(t,record,y);','  if(!(Base::active&32768))edge.push<0>(t,record,y);')
 put(lab25/'cut25.hpp',s)
if __name__=='__main__':gen()
