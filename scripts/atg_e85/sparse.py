"""Post-freeze, targeted diagnosis. No coefficient re-quantization. No change to CP1."""
from pathlib import Path
import sys
t=Path(__file__).resolve().parent
r=Path(sys.argv[1])
s=(t/'price.cpp').read_text()
p='unsigned q=(m.split && w.p.a.inter ? m.alt[w.g]:m.rules[w.g]).apply'
assert s.count(p)==1
s=s.replace('struct Model{','struct Model{int mask=0;').replace('    alg.push_back(a);','''    if(a.name.rfind("probe",0)==0)a.mask=stoi(a.name.substr(5));
    alg.push_back(a);''')
s=s.replace(p,'''const auto &a=w.p.a;
             const unsigned span=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
             bool intra=((m.mask&1)&&w.g==5)||((m.mask&2)&&w.g==4)||
                ((m.mask&4)&&w.g==12&&span&&span<=16)||((m.mask&8)&&w.g==13&&span&&span<=16);
             unsigned q=(m.split && a.inter && !intra ? m.alt[w.g]:m.rules[w.g]).apply''')
(r/'sparse.cpp').write_text(s)
ref=(r/'release.spec').read_text().replace('+','')
law=(t/'final.spec').read_text().splitlines()[1].split(maxsplit=1)[1]
(r/'sparse.spec').write_text(ref+''.join('probe'+str(k)+' '+law+'\n'for k in (1,2,4,8,15)))
