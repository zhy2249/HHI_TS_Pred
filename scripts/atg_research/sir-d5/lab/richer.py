from base import *
def make():
 definition=(lab/'signals.hpp').read_text()+''.join((lab/'enrich.cpp').read_text().splitlines(True)[1:4])+'\n'
 definition=definition.replace('struct Token2 {Token t;Rich rich;};','struct Token2:Token{Rich rich;};').replace('static_assert(sizeof(Token2)==42);','static_assert(sizeof(Token2)==42);')
 write(lab/'rich_signals.hpp',definition)
 s=(lab/'network.hpp').read_text().replace('signals.hpp','rich_signals.hpp').replace('Token','Token2').replace('N=9300','N=13800')
 s=s.replace('int obs[10],score[4],write[6],alpha[3]','int obs[22],score[5],write[8],alpha[5]')
 s=s.replace('auto &f=cell.score;',r'''auto&q=v.rich;
  k[10]=9300+q.geo;k[11]=9428+q.sp;k[12]=9492+q.fr;k[13]=9556+q.occupied;
  k[14]=9620+q.shape;k[15]=9684+q.quality;k[16]=9748+q.split;k[17]=9812+q.legal;
  k[18]=9876+q.route;k[19]=9940+q.loc;k[20]=10004+q.recency;k[21]=10068+q.vol;
  auto &f=cell.score;f[4]=4541+q.quality;''')
 s=s.replace('auto&g=cell.alpha;',r'''w[6]=10132+c*2+y;w[7]=12858+2*v.rich.geo+y;
  auto&g=cell.alpha;g[3]=13114+v.rich.quality;g[4]=13178+v.rich.loc;''')
 s=s.replace('auto in=sum(w);auto gt=sum(g);','''auto in=sum(w);auto gt=sum(g);''')
 s=s.replace('float scale=i<SPL?.075f:(i<4700?.005f:i<7600?.12f:.1f);','float scale=i<SPL?.065f:(i<4700?.004f:i<7600?.10f:i<9300?.08f:i<10132?.04f:.09f);')
 s=s.replace('Parameter recur[H];','Parameter recur[H],gateRec[H];')
 s=s.replace('  if(j==','  if(j==')
 s=s.replace(' void clear(){h=Vec();}',' void clear(){h=Vec();}')
 s=s.replace('for(int j=0;j<H;j++)in[j]+=z*R[j];','''for(int j=0;j<H;j++)in[j]+=z*R[j];
#ifdef CONTEXTGATE
   auto&rr=gateRec[i].value;
   for(int j=0;j<H;j++)gt[j]+=z*rr[j];
#endif''')
 s=s.replace('   adj[i]=clamp(z[i]+dot', '''#ifdef CONTEXTGATE
   auto &r2=gateRec[i];
   for(int j=0;j<H;j++){dot+=r2.value[j]*gate[j];r2.g[j]+=q*gate[j];}
#endif
   adj[i]=clamp(z[i]+dot''')
 s=s.replace('touched.clear();stamp++;','''touched.clear();stamp++;
#ifdef CONTEXTGATE
  for(auto&r:gateRec)r.change(.42f*scale,.0005f);
#endif
  ''')
 s=s.replace('  assert(out);','''#ifdef CONTEXTGATE
  for(auto&v:gateRec)out.write((char*)&v.value,sizeof(Vec));
#endif
  assert(out);''').replace('  assert(f&&f.peek()==EOF);','''#ifdef CONTEXTGATE
  for(auto&v:gateRec)f.read((char*)&v.value,sizeof(Vec));
#endif
  assert(f&&f.peek()==EOF);''')
 write(lab/'rich.hpp',s)
 for old,nm in [('mix.hpp','cal.hpp'),('assess.cpp','observe.cpp'),('learn.cpp','fit.cpp')]:
  src=(lab/old).read_text().replace('"network.hpp"','"rich.hpp"').replace('"mix.hpp"','"cal.hpp"').replace('.tok"','.rich"').replace('const Token&','const Token2&')
  if old=='learn.cpp':src=src.replace('.0023f*min(1.f,.1f+t++/500.f)*powf(.68f,float(epoch-1))','.00185f*min(1.f,.1f+t++/450.f)*powf(.68f,float(epoch-1))')
  write(lab/nm,src)
if __name__=='__main__':make()
