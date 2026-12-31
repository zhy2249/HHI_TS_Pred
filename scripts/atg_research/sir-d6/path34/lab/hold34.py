from thirtyfour import *
def emit(save=True):
 h=(lab34/'share34.hpp').read_text().replace('struct Policy{int kind=0,frac=0;};','struct Policy{int kind=0,frac=0,path=0,keep=0;};')
 i=h.index(' inline void post(');j=h.index('  auto a=bound(sum);',i)
 h=h[:i]+r''' inline void post(int i,Policy q,__m128i u,__m128i t,int y,int row,int raw,const Reader::Vec&v){
  auto d=_mm_sub_epi16(t,u);
  if(q.path==1||q.path==2){
   auto get=[](const int8_t*q){return step28::Chain<8,true>::read8(q);};
   auto dif=_mm_slli_epi16(_mm_sub_epi16(get(v.bias[1]),get(v.bias[0])),4);
   int p=q.path==1?row:raw;
   d=_mm_mulhrs_epi16(dif,_mm_set1_epi16(32*(1024*y-2*p-1)));
  }
  if(q.path==3)d=t;
  auto carry=_mm_mulhrs_epi16(side[i],_mm_set1_epi16(q.keep*128));
  auto cut=_mm_mulhrs_epi16(d,_mm_set1_epi16(128*q.frac));
  auto sum=_mm_adds_epi16(carry,cut);
''' +h[j:]
 p=(lab34/'share34.cpp').read_text().replace('share34.hpp','hold34.hpp')
 i=p.index(' for(int k=1;');j=p.index(' auto ls=',i)
 p=p[:i]+''' for(int kind: {1,3,4,5,7,8,11})for(int path=0;path<4;path++){
  for(int keep:{0,224})for(int v:{-16,16})plans.push_back({kind,v,path,keep});
 }
''' +p[j:]
 p=p.replace('v.h.post(choice,plan.frac,current,p.memory.h.h[0]);','v.h.post(choice,plan,current,p.memory.h.h[0],e.y,b,e.u,p.weights.fixed.get(e.c));')
 p=p.replace('<<plans[a].frac',"<<plans[a].path<<','<<plans[a].keep<<','<<plans[a].frac")
 p=p.replace('kind,frac','kind,path,keep,frac').replace('tables/share.csv','tables/hold.csv')
 for k,b in [('hold34.hpp',h),('hold34.cpp',p)]:
  if save:put(lab34/k,b)
  assert (lab34/k).read_text()==b
if __name__=='__main__':emit()
