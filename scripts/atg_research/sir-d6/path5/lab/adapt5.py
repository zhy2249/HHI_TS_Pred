from five import *
old=root/'path4/lab'
def adapt():
 s=(old/'charge4.py').read_text().replace('from four','from five')
 s=s.replace('0xd684','0xd685').replace('0xd644','0xd645').replace('0xd683','0xd684').replace('P128','C8').replace('L128','C4').replace('R38','P128')
 s=s.replace("r['hash'] for r in take('verify_check')","r['identity'] for r in take('match_check')").replace("path3/tables/bvi_bits","path4/tables/bvi_bits").replace('replay4','replay5').replace('scheme.json','frozen.json')
 s=s.replace("i,root/'path3/work',stem]","i,root,stem,wk/'nodes'/i.zfill(3)/'node.data']")
 s=s.replace("put(tag,json.dumps","with stem.with_suffix('.csv').open('rb')as b:os.fsync(b.fileno())\n put(tag,json.dumps")
 put(srcdir/'charge5.py',s)
 s=(old/'ctc4.py').read_text().replace("from four","from five").replace('import time','import time\nimport node5')
 s=s.replace('0xd684','0xd685').replace('0xd644','0xd645').replace('0xd683','0xd684').replace("0xD643","0xD644").replace('P128','C8').replace('L128','C4').replace('R38','P128').replace('R10','L128')
 s=s.replace('path3/tables/ctc.csv','path4/tables/ctc.csv').replace('path3/work/Read03','path4/work/Read04').replace('path3/work/ctc','path4/work/ctc')
 s=s.replace("wk/'Read04'","wk/'Read05'").replace('replay4','replay5').replace('matrix4.json','matrix5.json').replace('path3/release/matrix3','path4/release/matrix4').replace('==264','==308').replace('scheme.json','frozen.json').replace('620a807c5f58b3bcfe308f64e3e4badfe8ac58c4cb213393783a97c94bd503eb','ecacb093fd82300d51c2fe5f0281de50d1aac2928c9f2015a07a9fe554e9b281')
 s=s.replace("serial=dict(**{","serial=dict(node_reader=sha(node5.exe),alignment=sha(wk/'order'),**{")
 s=s.replace("ready=w/'verified-streams.json';stem=w/'packet'","""ready=w/'verified-streams.json';stem=w/'packet'
 assert x in points and len(truth)==int(x['frames']) and x['source']==sha(src)
 leaf=w/'node';node5.get(cid,leaf,x,src,truth,d5/'work'/(x['case']+'.rich'))
 sync(leaf/'read.log')""")
 s=s.replace("cid,root/'path3/work',stem]","cid,root,stem,leaf/'node.data']").replace("put(ready,json.dumps","sync(stem.with_suffix('.csv'))\n put(ready,json.dumps")
 s=s.replace("with cf.ThreadPoolExecutor(2)as pool:out=sum(pool.map(lane,[0,1]),[])","with cf.ThreadPoolExecutor(2)as pool:out=sum(pool.map(lane,[0,1]),[])")
 put(srcdir/'ctc5.py',s)
 for a,b in [('rd4','rd5'),('time4','time5'),('noise','noise5'),('proof4','proof5')]:
  s=(old/(a+'.py')).read_text().replace('from four','from five').replace('from ctc4','from ctc5')
  s=s.replace('P128','C8').replace('L128','C4').replace('R38','P128').replace('R10','L128').replace('r38_exact','p128_exact')
  if a=='proof4':
   s=s.replace('D6-04','D6-05').replace('D6-03B','D6-04').replace('  packets=read',"""  cap=w/'node';d=json.loads((cap/'verified.json').read_text())
  assert d['app']==manifest['node_reader'] and sha(cap/'node.data')==d['node']and sha(cap/'read.log')==d['log']
  assert d['src']==x['source']and d['events']==z['events']
  assert md==re.findall(r'\\[MD5:([\\w,]+),\\(OK\\)\\]',(cap/'read.log').read_text())
  packets=read""")
   s=s.replace('checks.append(dict(**z,','checks.append(dict(**z,nodes=d["nodes"],node=d["node"],nodeLog=d["log"],')
  put(srcdir/(b+'.py'),s)
if __name__=='__main__':adapt()
