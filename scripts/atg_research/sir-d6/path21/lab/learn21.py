from twentyone import *
def gen():
 s=(lab21/'measure21.cpp').read_text().replace('namespace share21{','#include "tune21.hpp"\nnamespace share21{\nusing namespace update21;')
 s=s.replace(' int16_t d[16]', ' int16_t feed[16],target[16];\n int16_t d[16]')
 s=s.replace('  if(!live){','''  if(!live){
   alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
   int k0=keyRow(4,f_copy(p),bit);
   for(int l=0;l<16;l++){
    int coef=nibble(p.net.code[k0],l)-5;
    int m=(int(nibble(p.net.drift[2*group+bit],l))-8)*13;
    feed[l]=clamp(int(b[l]),-6000,6000);
    target[l]=int16_t(((drive*m+4)>>3)-((feed[l]*coef+2)>>2));
   }'''.replace('f_copy(p)','p.word'))
 i=s.index('struct Moments{');j=s.index(' void reverse(',i)
 s=s[:i]+'''struct Count{
 R21 block[48];Split21 ids;uint64_t counter=0;
'''+s[j:]
 i=s.index('   alignas(64) double x[W21]');j=s.index('   double q0=',i)
 s=s[:i]+s[j:]
 s=s.replace('   r[t].record(err,w,x,cols);','')
 s=s.replace('    b[t][u.y].record(future,max(0.,mass),x,cols);','''    Query21 q;int extra=ids.read(tx,source[u.at],u.at);
    q.set(u.u,u.r,u.q,u.z,u.k,u.drive,extra,u.y);
    bool pick=(uint32_t(++counter)*2654435761u>>27)==0;
    block[u.group].add(q,u.feed,u.target,a,psi,O,pick);''')
 s=s.replace('  observation21::Wave p;p.prepare(".");','  observation21::Wave p;p.prepare(".");')
 s=s.replace('  for(int i=th;i<int(all.size());','  agg[th].ids.init();\n  for(int i=th;i<int(all.size());')
 i=s.index(' static_assert(sizeof(Count)');j=s.index(' string txt=',i)
 s=s[:i]+''' for(int j=0;j<48;j++)agg[0].block[j].combine(agg[1].block[j]);
'''+s[j:]
 s=s.replace('part+".mom",agg.get(),sizeof(Count)','part+".gram",agg[0].block,sizeof(agg[0].block)').replace('save21("mom_"','save21("transfer_"')
 put(lab21/'transfer21.cpp',s)
if __name__=='__main__':gen()
