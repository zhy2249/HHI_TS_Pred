from core import *
cm=proj/'source/Lib/CommonLib'
def get():
 x=(cm/'Contexts.inl').read_text();h=(cm/'Contexts.h').read_text()
 for key in ['CABAC_RETRAINED_INIT','ENABLE_NNLF']:
  assert re.search('#define\\s+'+key+'\\s+1\\b',(cm/'TypeDef.h').read_text())
 x=re.sub(r'#if CABAC_RETRAINED_INIT(.*?)#else.*?#endif',r'\1',x,flags=re.S)
 x=re.sub(r"//[^\n]*","",x)
 fam=h[h.index('constexpr unsigned familyOf('):h.index('inline constexpr auto families')]
 mapped=[]
 for c in range(1362):
  # Interpret the numeric ranges only.
  for cond,g in re.findall(r'if \((.*)\) return (\d+);',fam):
   def member(q):
    t=re.fullmatch(r'c *(<|>=|==) *(\d+)',q.strip())
    assert t,(q,cond)
    return {'<':c<int(t[2]),'>=':c>=int(t[2]),'==':c==int(t[2])}[t[1]]
   if any(all(member(a) for a in b.split('&&'))for b in cond.replace('(','').replace(')','').split('||')):
    mapped.append(int(g));break
  else:mapped.append(19)
 j=0;out=[]
 for t in re.split(r'(?=const CtxSet ContextSetCfg::)',x)[1:]:
  item=t.split('::')[1].split('=')[0].strip()
  arrays=re.findall(r'ContextSetCfg::addCtxSet\s*\(\s*\{\s*\{([^}]+)\}',t)
  assert arrays and t.count('ContextSetCfg::addCtxSet')==len(arrays),(item,t[:134])
  for i,w in enumerate(arrays):
   k=j+len([q for q in w.split(',')if q.strip()]);n=item.split('[')[0]+(('['+str(i)+']')if'['in item else'')
   while j<k:
    g=mapped[j];z=j+1
    while z<k and mapped[z]==g:z+=1
    out.append(dict(family=g,syntax=names[g],context=n,first=j,last=z-1,count=z-j));j=z
 assert j==1362,j
 write(tables/'syntax.csv',out)
 for a,b in enumerate(names):print(a,b,' '.join(dict.fromkeys(r['context'].split('[')[0]for r in out if r['family']==a)))
if __name__=='__main__':get()
