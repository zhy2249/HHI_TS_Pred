from compact33 import *
def test(save=True):
 info=arrange(False)
 x=[];out=[]
 for r in info:x.extend([stamp(w/r['label'].__add__('.bin'))[:-3]for w in (work30,work33)])
 for part in ('select','check'):
  if save:subprocess.run([work33/'proof33',part,*x],check=True)
  source=tab30('integer'if part=='select'else'review')
  lookup={(a['i'],a['label']):a for a in source}
  values=tab33('proof_'+part)
  assert len(values)==(75 if part=='select'else 105)
  for r in values:
   i,label=r['i'],r['label'];a=co[i];b=lookup[i,label]
   assert r['n']==a['regular'] and r['frames']==a['frames'] and a['part']==part
   assert r['digest']==b['digest'] and r['payload']==b['payload'],(i,label)
   assert int(r['oldState'])==608 and int(r['newState'])==640
  print(part,len(values),sum(int(w['n'])for w in values))
if __name__=='__main__':test()
