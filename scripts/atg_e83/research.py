"""Generate reproducible compact residual predictor learning and replay helpers."""
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parent/'atg_e81'
def make():
    table=[l.split(' ',2) for l in (here/'extra.txt').read_text().splitlines() if l]
    intro='''#include "Atg83Score.h"
using namespace Atg83;
Policy teacher83;
inline void extend(Features& z,const View&a,const Evidence&e,unsigned q,unsigned c,unsigned g,const Flow& state,unsigned baseRow){
  const unsigned j=(a.step-1)&3;
  z.n=0;
'''
    for ch,name,v in table:
        if ch=='L':v='g==10?('+v+'):0'
        if ch=='C':v='(g==12||g==13)?('+v+'):0'
        if ch=='S':v='g==16?('+v+'):0'
        intro+=f'  z.add("{name}", {v}, \'{ch}\');\n'
    intro+='}\n'
    (here/'extend.inc').write_text(intro)
    for name in ['probe.hpp','model.hpp']:
        s=(base/name).read_text()
        if name=='model.hpp':s=s.replace('MAXF=112','MAXF=188')
        (here/name).write_text(s)
    for prog in ('learn','score'):
        s=(base/(prog+'.cpp')).read_text().replace('using namespace e8;', 'using namespace e8;\n#include "extend.inc"')
        s=s.replace('core.read(root+"/base.tbl");','core.read(root+"/base.tbl");teacher83.read(root+"/selected.tbl");')
        s=s.replace("Path path{};", "Flow state83{};Path path{};").replace("Path p{};", "Flow state83{};Path p{};")
        if prog=='learn':
            s=s.replace('Raw x;View v;', 'ifstream ee(part+".extra",ios::binary);Evidence e;Raw x;View v;')
            s=s.replace('const unsigned c=x.ctx,q=x.st>>6;', 'const unsigned c=x.ctx;unsigned q=x.st>>6;')
            s=s.replace('Obs& o=train[family(c)].emplace_back();','''if(!ee.read((char*)&e,sizeof(e)))throw runtime_error("short evidence");
      unsigned base=q;
      q=teacher83.eval(c,q,d,z);state83.begin(v.node,v.tu);extend(z,v,e,q,c,family(c),state83,base);state83.commit(family(c),base,q,x.x);
      Obs& o=train[family(c)].emplace_back();''')
            s=s.replace('p.push(c,q,v,x.x);','p.push(c,base,v,x.x);')
            a=s.index('        const bool near=')
            b=s.index('        auto &c=a[j]',a)
            s=s[:a]+'''        char bank=Features::kind[j];
        if(text.find(bank)==string::npos || (bank=='C'&&g!=12&&g!=13) || (bank=='L'&&g!=10) || (bank=='S'&&g!=16))continue;
'''+s[b:]
            s=s.replace('   z.model.plus=z.add;', '   z.model.plus=false;')
            s=s.replace('z.model.silent=true;','z.model.silent=false;')
            s=s.replace('   for(auto& z:catalog)engine.grow','   for(auto& z:catalog)engine.grow')
            s=s.replace('    text=blocks;tag=name;robust=transfer;', '''    text=blocks;tag=name;robust=transfer;
    if(name=="sign" && gid_!=16)return;
    if(name=="band" && gid_!=12 && gid_!=13)return;'''.replace('gid_','g'))
            s=s.replace('  if(model','  if(model')
        else:
            s=s.replace('auto maps=take<View>', 'auto ev=take<Evidence>(pre+".extra");auto maps=take<View>')
            s=s.replace('auto a=maps.at(j++);Features f(path,c,r,a,d);','''auto a=maps.at(j++);Features f(path,c,r,a,d);
        const unsigned base=teacher83.eval(c,r,d,f);
        Features now=f;state83.begin(a.node,a.tu);extend(now,a,ev.at(j-1),base,c,g,state83,r);state83.commit(g,r,base,y);''')
            s=s.replace('const unsigned q=al.law.eval(c,r,d,f);','''const bool old=al.name=="current"||al.name=="e41"||al.name=="selected";
           const unsigned q=old ? al.law.eval(c,r,d,f) : al.law.eval(c,base,0,now);''')
        (here/(prog+'.cpp')).write_text(s)
if __name__=='__main__':make()
