from port12 import *
def go():
 s=new(src('ctc11.py'))
 a=s.index('codes=');b=s.index('decoders=')
 s=s[:a]+names(codes(s[a:b]))+s[b:]
 s=sub(s,('path10/tables/ctc.csv','path11/tables/ctc.csv'),('path10/release/matrix10.json','path11/release/matrix11.json'),
  ("'Pulse4':wk/'Read12','Pulse8':wk/'Read12'","'Pulse4':work11/'Read11','Pulse8':work11/'Read11','Axis4':wk/'Read12','Axis8':wk/'Read12'"),
  ("identities['Scale4']=","identities['Pulse4']='0xD65B';identities['Scale8']='0xD68A';identities['Scale4']="),
  ("else work10/'ctc'","else work11/'ctc'/x['cid'].zfill(3)if l in ('Pulse4','Pulse8')else work10/'ctc'"),
  (sha(pub11/'frozen.json'),sha(pub12/'frozen.json')),("v['vsScale8']","v['vs'+v['label'].replace('Axis','Pulse')]"),("dist/'matrix11.json'","dist/'matrix12.json'"),
  ("if mode in ('Pulse4'","if mode in ('Axis4','Axis8','Pulse4'"),
  ("  d=json.loads(ready.read_text());","  d=json.loads(ready.read_text());"),
  (" with (w/'pack.log').open",""" f12=wk/'ctcsigns'/cid.zfill(3)
 a12=next(r for r in take('sources_ctc')if r['i']==cid)
 assert a12['raw']==sha(f12/'phase.bin') and a12['src']==x['source']and a12['log']==sha(f12/'trace.log')and a12['frames']==x['frames']
 with (w/'pack.log').open"""),
  ("stem,leaf/'node.data']","stem,leaf/'node.data',f12/'phase.bin']"),
  ("serial=dict(node_reader=","serial=dict(signs=sha(tb/'sources_ctc.csv'),node_reader="))
 put(lab12/'ctc12.py',s)
 z=names(new(src('proof11.py'))).replace('ctc11','ctc12').replace('scale8_exact','pulse8_exact').replace("('Axis8','Pulse8','expected unique SIR-D6-10 identity')","('Axis8','Pulse8','expected unique SIR-D6-11 identity')").replace("'A4','Pulse8','Pulse4','Flow8'","'A4','Pulse8','Pulse4','Scale8','Scale4','Flow8'")
 put(lab12/'proof12.py',z)
 z=names(new(src('time11.py'))).replace('ctc11','ctc12').replace('tb11/','tb12/')
 put(lab12/'time12.py',z)
 for k in ('rd','noise'):
  z=names(new(src(k+'11.py')))
  put(lab12/(k+'12.py'),z)
if __name__=='__main__':go()
