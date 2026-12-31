from port16 import *
def build():
 v=names(shift(src('verify15.py')))
 v=v[v.index('def bvi():'):]
 v=v.replace('path13/tables','path15/tables').replace('matrix15.json','matrix16.json').replace('rd15.','rd16.').replace("len(take('negative'))==21","len(take('negative'))==25").replace('fees15.run(False)','report16.run(False)').replace('audit15.calc(False)','report16.cost(False)')
 v=v.replace('len(u)==30 and len(s)==180','len(u)==36 and len(s)==252').replace('==5850','==8190').replace('list(range(5))','list(range(6))').replace('180 CPU records, 30 medians','252 CPU records, 36 medians')
 v=v.replace("('vsArc512','Arc512')","('vsArc512','Arc512'),('vsArc384','Arc384')").replace("'vs567','vsArc512'):","'vs567','vsArc512','vsArc384'):")
 v=v.replace("('vsA4','A4'),('vsArc512','Arc512'),('vsArc384','Arc384')","('vsA4','A4'),('vsArc512','Arc512')")
 put(lab16/'verify16.py','''from sixteen import *
import seal16,rd16,report16,pack16
take=tab16;dist=pub16;tb=tb16
def guards():
 assert sha(dist/'frozen.json')=='753aec25b1a10f01218df98bd2333d74a40d8cf4a025577966c0400bca0ef5f1'
 seal16.seal();pack16.run(False)
 assert not ({u['source']for u in take('panel')}&{u['source']for u in co.values()})
 for kind,n in [('train',77),('select',25),('check',35),('ctc',44)]:
  a=take('keys_'+kind)
  assert len(a)==len({x['i'] for x in a})==n
  for x in a:
   old=next(r for r in take('panel')if r['cid']==x['i']) if kind=='ctc' else co[x['i']]
   assert x['src']==old['source']and x['old']==old['extra'] and x['frames']==old['frames']and x['regular']==old['regular']
 for code in ['Sum384','Sum512']:
  assert pack16.generate(seal16.versions[code][1])==(lab16/(code+'.inl')).read_text()
 print('identity, split, addresses and packed representation OK')
'''+v)
if __name__=='__main__':build()
