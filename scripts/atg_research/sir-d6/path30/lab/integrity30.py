from thirty import *
from make13 import stamp
def test():
 public={r['name']:r for r in tab30('cards')}
 src=tab30('integer');ref={(v['i'],v['label']):v for v in tab30('packed')};assert len(src)==75==len(ref)
 assert set(ref)==set((q['i'],q['label'])for q in src)
 for q in src:
  old=ref[q['i'],q['label']]
  assert q['payload']==old['payload']and q['digest']==old['digest']
  assert q['n']==co[q['i']]['regular'] and int(q['peakTemp'])<32768
  card=public[q['label']]
  bank=((1362+160*48+15)//16)*16+592+592+int(card['gate'])+int(card['vector'])
  assert q['state']==card['state'] and int(q['bank'])==(bank+15)//16*16
  obj=work30/q['label']/'RouteBin.o'
  if obj.exists():
   symbols=subprocess.check_output(['nm','-CS',obj],text=True)
   for field,member in [('state','state'),('bank','model')]:
    val,=[int(z.split()[1],16)for z in symbols.splitlines()if z.endswith('stage2::'+member)]
    assert val==int(q[field])
 print('scalar and two compact sums agree on',sum(int(q['n'])for q in src),'updates')
def run():
 args=[work30/'integer30']
 for r in tab30('cards'):
  args+=[r['name'],stamp(work30/r['file'])[:-3]]
 subprocess.run(args,check=True)
 test()
if __name__=='__main__':run()
