from build35 import *
def tiny():
 h=(lab35/'basis35.hpp').read_text()
 h=h.replace('struct Mid{int score,slope;__m128i x,z;};','struct Mid{int score,slope;};')
 h=h.replace('this->x=this->z=_mm_setzero_si128();','')
 h=h.replace('this->x=_mm_insert_epi16(x,(base+32)>>6,0);this->z=z;','this->score=(base+32)>>6;this->slope=raw;')
 i=h.index('    auto f=_mm_sub_epi16(this->z');j=h.index('   }else this->score+=',i)
 h=h[:i]+'''    auto f=field(m,1);
    auto z=_mm_srai_epi16(_mm_add_epi16(_mm_add_epi16(h.h[0],f),_mm_set1_epi16(4)),3);
    uint64_t entry=uint16_t(this->score)|(uint64_t(anchor^0x80008000u)<<16)|(uint64_t(uint16_t((this->slope>>1)-128))<<48);
    auto x=_mm_unpacklo_epi64(_mm_cvtsi64_si128(entry),context);
    f=_mm_srai_epi16(f,3);
    this->score=m.dot(0,x,z,f);
    this->slope=m.dot(1,x,z,f);
'''+h[j:]
 return h
def early():
 h=tiny()
 h=h.replace('else if(k<0)h.h[0]=advance(m,v,r,z0,F,ss);','else if(k<0)h.h[0]=advance(m,v,r,z0,F,ss);else t.carry=advance(m,v,r,z0,F,ss);')
 h=h.replace('__m128i start,term,zero;','__m128i start,term,zero,carry;')
 h=h.replace('if(k>=0){auto F=field(m,k);h.h[0]=advance(m,v,t.role,_mm_add_epi16(h.h[0],F),F,t.s);}', 'if(k>=2){auto F=field(m,k);h.h[0]=advance(m,v,t.role,_mm_add_epi16(h.h[0],F),F,t.s);}else if(k>=0)h.h[0]=t.carry;')
 return h
def alternate(host):
 for name,z in [('Tiny',tiny()),('Early',early())]:
  d=work35/name;d.mkdir(exist_ok=True)
  src=work35/'Line35'
  for q in ('RouteBin.cpp','Ratio28.h'):put(d/q,(src/q).read_text())
  put(d/'Basis35.h',z)
  subprocess.run(opts(host,'DecoderLib')+['-c',d/'RouteBin.cpp','-o',d/'RouteBin.o'],check=True)
  link(host,[work21/'Split21/Ctx.o',src/'RouteVLC.o',d/'RouteBin.o',work33/'Slim30_Small/Syntax.o'],exe(name))
  print(name,sha(exe(name)),flush=True)
if __name__=='__main__':alternate(sys.argv[1])
