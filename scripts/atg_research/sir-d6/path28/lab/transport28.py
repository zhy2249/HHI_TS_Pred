from twentyeight import *
from make13 import stamp
def gen():
 s=(lab27/'replay27.cpp').read_text()
 s=s.replace('#include "joined27.hpp"','''#include "one28.hpp"
template<int K,int D,bool Early> struct Unit28{
 step28::Table<K,D,Early> weights;
 step28::Chain<D,Early> carry;
 int amount=0,secondary=0,id=-1;
 void reset(){carry.reset();id=-1;}
 int query(const Event&e,const Side&){
  if(e.role==37){id=-1;return 512;}
  id=e.c;
  return carry.predict(weights.get(id),e.u,amount,secondary,e.extra.quality,e.lw,e.lh,e.depth);
 }
 void commit(int y){if(id>=0)carry.apply(weights.get(id),y,amount);}
};''')
 s=re.sub(r'   if\(code==0xd6e.\).*?\.begin\(pos\[now\]\);\n','',s)
 s=re.sub(r'   else if\(method==0xd6e.\)r.feed\(.*?\);\n','',s)
 s=s.replace('if(e.role==37&&(z.line==','if(method==0xd6b4&&e.role==37&&(z.line==')
 s=s.replace('if(id!=65535&&id!=567)assert(m.a==m.direct.count.at(runs));','if(id==0xd6b4)assert(m.a==m.direct.count.at(runs));else assert(epmove[k]==0);')
 s=s.replace('0xd6e','0xd6f')
 for old,r in zip(['Twin27','Cell27','Joint27','Pair27'],tab28('cards'),strict=True):
  s=s.replace(old,r['name'])
  s=re.sub('joined27::Engine<[^>]+> '+r['name']+';',f"Unit28<{r['K']},{r['width']},{r['early']}> {r['name']};",s)
  i=s.index(r['name']+'.load18(');j=s.index(';',i)
  s=s[:i]+r['name']+'.weights.load(path+"/path28/work/'+r['model']+'",'+stamp(work28/r['model'])+')'+s[j:]
 put(lab28/'replay28.cpp',s)
 for key in ('audit','bvi'):
  a=(lab27/(key+'27.py')).read_text().replace('twentyseven','twentyeight')
  for k in ['work','tab','save','pub','replay','bvi']:a=a.replace(k+'27',k+'28')
  put(lab28/(key+'28.py'),a)
if __name__=='__main__':gen()
