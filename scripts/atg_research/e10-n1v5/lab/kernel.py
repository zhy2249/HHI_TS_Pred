from registry import *
def compact(i,form):
 # Keep the score and bitstream definition unchanged. Use five bits for the byte
 # directly, plus one comparison to select the high/low nibble.
 s=compile_source(i,entry(i))
 def row(q):
  step,table,expr=q.groups()
  p=expr.split(' | ');assert len(p)==6
  low=' | '.join(p[:5])
  top=p[-1].split('<<')[0][1:]
  lut=f'v5table[{table}][{low}]'
  return f"({step}*int(({lut} >> ({top}<<2))&15))" if form in (1,3)else f"(({step}*int({lut}>>({top}<<2)))&{15*int(step)})"
 if form!=4:s=re.sub(r'v5score<(\d+)>\((\d+), (.*?)\);',lambda q:row(q)+';',s)
 if form in (3,4,5):s=s.replace('unsigned State::additive(','''#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))
#endif
unsigned State::additive(''')
 return s
def test(z):
 i,form=z;path=root/'work'/f'layout{i}_{form}';path.mkdir(exist_ok=True)
 f=path/'E10Models.inl';put(f,compact(i,form));t=path/'Contexts.cpp'
 put(t,replace((cm/'Contexts.cpp').read_text(),'#include "E10Models.inl"','#include "'+str(f)+'"'))
 o=path/'Contexts.o'
 v=run(['g++',*flags(),'-I'+str(cm),'-c',t,'-o',o],path,'compile')
 out=subprocess.check_output(['nm','-S','-C',o]).decode()
 n=int(next(s for s in out.splitlines()if ' T e10::State::additive(' in s).split()[1],16)
 log(i,form,n)
 return dict(mode=i,layout=form,text=n,object=sha(o),source=sha(f))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:r=list(pool.map(test,[(i,z)for z in (1,2,3,4)for i in (1,38,45)]))
 write(tables/'layout.csv',r)

