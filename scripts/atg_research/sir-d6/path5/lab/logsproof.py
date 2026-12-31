from five import *
from node5 import sources,exe
def intact():
 records=[]
 for v in take('observed'):
  i=v['i'];m=co[i];src=sources[m['source']]
  h=wk/'nodes'/i.zfill(3);j=json.loads((h/'verified.json').read_text())
  assert j['src']==m['source']==v['src']==sha(Path(src['file']))
  assert j['node']==v['node']==sha(h/'node.data')
  assert j['app']==v['app']==sha(exe)
  assert int(j['events'])==int(m['regular'])+int(m['ep'])
  log=h/('recapture.log'if v['repeated']=='1'else 'read.log')
  assert sha(log)==(v['updated_log']or v['log'])
  md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
  assert md==src['md5']and len(md)==int(m['frames'])
  if m['part']!='check':
   k=wk/'capture'/i.zfill(3);d=json.loads((k/'done5.json').read_text())
   assert sha(k/'read.log')==d['log'] and d['src']==m['source']and d['app']==sha(wk/'Listen5')
   assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(k/'read.log').read_text())==md
   assert d['data']==sha(wk/('s'+i+'.bin'))
   assert d['signs']==sha(root/'path4/work/signs'/i.zfill(3)/'phase.bin')
  records.append(dict(i=i,part=m['part'],frames=m['frames'],events=v['events'],primary=v['src'],node=v['node'],log=sha(log),recreated=v['repeated'],truth=hashlib.sha256('\n'.join(md).encode()).hexdigest()))
 export('logs_checked',records)
 print('logs',len(records),sum(int(x['frames'])for x in records),sum(int(x['events'])for x in records))
if __name__=='__main__':intact()
