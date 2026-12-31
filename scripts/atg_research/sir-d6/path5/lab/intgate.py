from five import *
def generate():
 t=(srcdir/'run5.hpp').read_text()
 t=t.replace('"/V"','"/H"').replace('"path5/work/V"','"path5/work/H"').replace('N16_','H16_')
 a=t.index(' static constexpr bool supply');b=t.index(' void reset()',a)
 t=t[:a]+''' static constexpr bool supply=Variant==0||Variant==2||Variant==4||Variant==5;
 static constexpr bool widen=Variant==1||Variant==3;
 static constexpr bool warp=Variant==2||Variant==3||Variant==4;
 static constexpr bool reduce=Variant==4;
 unsigned int strength=4;
'''+t[b:]
 t=t.replace('if constexpr(Variant==0)return;','').replace('  if constexpr(warp){','''  if(strength!=4){
   auto scale=_mm256_set1_epi16(int(strength)*8192);
   z=_mm256_mulhrs_epi16(z,scale);
  }
  if constexpr(warp){''')
 t=t.replace('if constexpr(supply)same=','if constexpr(supply)if(!word.kind)same=').replace('if constexpr(widen)x=', 'if constexpr(widen)if(!word.kind)x=')
 t=t.replace('if constexpr(warp)d=','if constexpr(Variant==5)if(word.kind)x=_mm256_add_epi16(x,_mm256_mulhrs_epi16(z,_mm256_set1_epi16(16384)));\n  if constexpr(warp)if(word.kind)d=')
 put(srcdir/'intgate.hpp',t)
 s=(srcdir/'price5.cpp').read_text().replace('run5.hpp','intgate.hpp')
 s=s.replace('bool make){','bool make,int strength){').replace('size_t j=0;','model.strength=strength;size_t j=0;')
 s=s.replace("<<m.id<<','<<k<<','", "<<m.id<<','<<k<<'_'<<strength<<','")
 s=s.replace('vint_','hint_').replace('cost<false,k>(v,f,true);cost<true,k>(v,f,true)','cost<false,k>(v,f,true,4);cost<false,k>(v,f,false,3);cost<true,k>(v,f,true,4)')
 put(srcdir/'priceg.cpp',s)
 put(srcdir/'calcgate.py',(srcdir/'calc5.py').read_text().replace("vint_","hint_"))
if __name__=='__main__':generate();compile5('priceg')
