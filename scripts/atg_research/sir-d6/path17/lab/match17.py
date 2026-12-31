from seventeen import *
from port12 import sub
def make():
 x=(lab16/'match16.cpp').read_text()
 x=sub(x,('input16.hpp','deploy17.hpp'),('template<bool Lite>void point','template<class Arc>void point'),(' fold16::Arc<Lite>p;p.prepare(dir);run16::Tape',' Arc p;p.prepare(dir);transport17::Replay'),('p.adapt.count[p.t]','p.adapt.count[feedback17::Bank17<1>::group(p.t)]'),('(Lite?"Sum384":"Sum512")','(is_same_v<Arc,live17::Pair>?"Pair17":is_same_v<Arc,live17::Lean>?"Lean17":"One17")'),('point<true>(m,x,s,z,nodes,w);point<false>(m,x,s,z,nodes,w);','point<live17::Pair>(m,x,s,z,nodes,w);point<live17::Lean>(m,x,s,z,nodes,w);point<live17::One>(m,x,s,z,nodes,w);'),('path16/tables/verified_','path17/tables/verified_'))
 put(lab17/'match17.cpp',x)
if __name__=='__main__':make()
