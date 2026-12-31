from native0 import *
import native0 as nv
from extend import plus
from store0 import pilots
import random
modes=get('all_modes')
pl=idx(modes,'short')
def register():
 nv.rel=plus/'bin/release';nv.dec=nv.rel/'DecoderApp';nv.enc=nv.rel/'EncoderApp'
 nv.members=pl
 for sr in ['signal_points','post_points','diag_points','post_extra_points']:
  for q in get(sr):
   k=q['short'],q['case'];assert k not in nv.record;nv.record[k]=q
def check():
 q=[(m['short'],k,3)for m in modes for k in pilots]
 q+=[(h,k,0) for h in ['U5','U6','Full-U6']for k in extra]
 q+=[(h,k,0) for h in ['U6','Full-U6','U1']for k in windows if source0[k,]['window']=='hold']
 q+=[('Full-U6',k,0) for k in windows if source0[k,]['window']=='main']
 def lane(i):
  ans=[]
  for h,k,n in q[i::5]:
   ans.append(verify(h,k,addon0/'verify'/k,h,2*i,n))
   if len(ans)%50==0:log('pass',i,len(ans))
  return ans
 with cf.ThreadPoolExecutor(5)as th:a=sum(th.map(lane,range(5)),[])
 assert len(a)==len(q)
 write(tables/'ext_decode.csv',a);log('extension verified',len(a))
def native():
 # Check that the released encoder and decoder reproduce the primary T9 control.
 results=[]
 for cfg in ['LB','RA']:
  folder=addon0/'native'/cfg;prev=root/'native'/cfg
  args=rd(prev/'enc.cmd')[3:];args[0]=str(nv.enc)
  args=[s.replace(str(proj),str(plus)) for s in args]
  if cfg=='LB':
   test=run(args,folder,'encode',10)
   assert sha(prev/'v.bin')==sha(folder/'v.bin')and sha(prev/'rec.yuv')==sha(folder/'rec.yuv')
  run([nv.dec,'-b',prev/'v.bin','-o','rec2.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],folder,'decode',10)
  assert sha(prev/'rec.yuv')==sha(folder/'rec2.yuv')
  results.append(dict(method='T9',cfg=cfg,encoder=appid(nv.enc)if cfg=='LB'else'',stream=sha(prev/'v.bin'),decoder=appid(nv.dec),recon=sha(prev/'rec.yuv')))
 write(tables/'ext_native.csv',results)
 import enu6
 enu6.check()
def timing():
 sets={r['case']:int(r['core'])for r in fd('order')}
 deck=['Current','FD2','C','T9','U1','U5','U6']
 def one(i):
  r=[]
  for j,(k,core) in enumerate(sets.items()):
   if i!=core:continue
   ag=0
   for nr in range(5):
    if nr==0:warm=['Current','C']
    elif nr%2==1:
     warm=deck.copy();random.Random(j+191*nr+83017).shuffle(warm)
    else:warm.reverse()
    for h in warm:
     q=verify(h,k,addon0/'clock'/k,str(ag),i)
     r.append(dict(part='ext',round=nr,order=ag,**q));ag+=1
   log('ext timed',k,i,len(r))
  return r
 with cf.ThreadPoolExecutor(6) as th:rr=sum(th.map(one,range(0,12,2)),[])
 assert len(rr)==480;write(tables/'cpu_ext.csv',rr)
 import clock
 clock.analyze('ext')
addon0=root/'extended'
if __name__=='__main__':
 register()
 with cf.ThreadPoolExecutor(2)as t:
  f=t.submit(native);check();f.result()
 timing()
