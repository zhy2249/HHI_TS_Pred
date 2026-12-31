from proj import *
def build():
 v=(root/'path2/lab/contrast.hpp').read_text()
 v=v.replace('inline int query(const','inline int query(const').replace('const Atom&f,__m256i&tail)const','const Atom&f,__m256i&tail,int&k0)const')
 v=v.replace('return rmap(f.r,int(rnd(_mm_cvtsi128_si32(a),14)));','k0=clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);return rmap(f.r,k0);')
 put(srcdir/'shift.hpp',v)
 s=(srcdir/'units.cpp').read_text().replace('units.hpp','shift.hpp')
 s=s.replace('ofstream out(string(dir6)+"ticks_', 'ofstream out("path3/tables/shift_')
 s=s.replace('ofstream user(unitfile(m.id),ios::binary);','ofstream user("path3/work/d_"+to_string(m.id)+".bin",ios::binary);')
 s=s[:s.index('   int q=net.query')]+'''   int k0=0;int q=net.query(state,z,tail,k0);
   int8_t t=int8_t(k0);int u=e.role==37?512:e.u;
   user.write((char*)&t,1);
'''+s[s.index('   net.commit'):]
 put(srcdir/'shift.cpp',s)
 compile3('shift');compile3('fused')
if __name__=='__main__':build()
