import held
from registry import *
w=Path.home()/'.codex/worktrees'
folders=[('LB','BasketballDrill',64,-1,'atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data'),('LB','FourPeople',96,-1,'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data'),('RA','RaceHorsesC',128,32,'ts-r85/HHI_TS_pred/runs/ts_r85/points'),('RA','BlowingBubbles',256,64,'ts-r85/HHI_TS_pred/runs/ts_r85/points')]
def find():
 sel=[];audit=[]
 for c,s,t,ip,f in folders:
  n=32 if c=='LB'else 33
  for name0,u in cases.items():
   if u['role']=='fit'and u['seq']==s:assert (t+n<=int(u['start'])or t>=int(u['start'])+int(u['frames'])),(s,u['case'])
  for qp in (22,27,32,37):
   k=f'{c}_{s}_s{t}_'+('f32'if n==32 else'n33')+f'_q{qp}'
   d=w/f/k
   if c=='RA':
    d=d/'reference';receipt=rd(d/'ok.json');h=receipt['signature'];p0=d/receipt['attempt']
    assert h['programs']['DecoderApp']==sha(app(0))and h['programs']['EncoderApp']==sha(app(0,'EncoderApp'))
    src=p0/'stream.bin';log0=p0/'encode.log'
    assert sha(src)==receipt['outputs'][src.name]and sha(log0)==receipt['outputs'][log0.name]
   else:
    src=d/'input.bin';log0=d/'encode.log';receipt=rd(d/'ready.json');assert sha(src)==receipt['hash']
   s0=sha(src);hits=re.findall(r'\[MD5:([\w,]+)\]',log0.read_text())
   assert len(hits)==n
   assert not any(t['sha256']==s0 for t in [*bvi.values(),*[q for q in cases.values()if q['role']=='fit']])
   if k in cases:assert cases[k]['role']=='dev'and cases[k]['sha256']==s0
   cases[k]=dict(role='validation',file=str(src),log=str(log0),md5=hits,sha256=s0,seq=s,config=c,qp=qp,ip=ip,frames=n,start=t)
   audit.append(dict(case=k,seq=s,cfg=c,qp=qp,start=t,frames=n,ip=ip,source=s0,log=sha(log0),event_app=sha(s2/'bin/TraceReader'),old_fit='disjoint',new_fit='disjoint'))
   sel.append(k)
 write(tables/'hold_catalog.csv',audit)
 return sel
def runone(k,pin):
 z=cases[k];d0=held.path/k;tr=s2/'traces'/k/'events.dat'
 if not tr.exists():
  tr=d0/'events.dat';ok=d0/'ok.json'
  if not ok.exists():
   run([s2/'bin/TraceReader','-b',z['file'],'--SEIDecodedPictureHash=1'],d0,'trace',pin)
   assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(d0/'trace.log').read_text())==z['md5']
   put(ok,dict(trial=dict(src=z['sha256']),digest=sha(tr)))
 z['events']=str(tr)
 return held.check(k,pin)
if __name__=='__main__':
 held.sel=find();held.path=root/'hold';held.bank=meta/'supplement.weights'
 assert rd(meta/'supplement.json')['bank']==sha(held.bank)
 def lane(i):return sum([runone(k,2*i+1)for k in held.sel[i::4]],[])
 with cf.ThreadPoolExecutor(4)as pool:ar=sum(pool.map(lane,range(4)),[])
 write(tables/'hold_points.csv',ar)
 for fn,r in held.calc(read('hold_points')).items():write(tables/(fn.replace('extra','hold')+'.csv'),r)
 log('done',len(ar))
