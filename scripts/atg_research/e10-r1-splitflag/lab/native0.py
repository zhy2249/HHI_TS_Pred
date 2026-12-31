from play import *
from streams import nal,typ,prefix
rel=proj/'bin/release';dec=rel/'DecoderApp';enc=rel/'EncoderApp'
anc=A/'bin/Current/DecoderApp';baseapp=X/'HHI/bin/release/DecoderApp'
record=idx(get('points')+get('check_points'),'short','case')
extra=list(dict.fromkeys(q['case']for q in get('check_cases')))
@__import__('functools').lru_cache(None)
def appid(a):return sha(a)
@__import__('functools').lru_cache(None)
def mt(k):
 if k in windows:return files(k)[2]
 return inputs[k]['md5']
def verify(h,k,folder,z,pin,n=0):
 key='C' if h=='FD2' else h
 y=record['C',k];u=record[key,k]if key!='Current'else None
 theapp=anc if h=='Current'else baseapp if h=='FD2'else dec
 path=bit(k,key)
 sig=y['source']if u is None else u['digest'];assert sha(path)==sig
 if n==0:n=int(y['frames'])
 rec=dict(id=h,case=k,cfg=y['cfg'],seq=y['seq'],qp=y['qp'],frames=n,app=appid(theapp),stream=sig,core=pin)
 stamp=folder/(z+'.pass')
 if stamp.exists():
  old=rd(stamp)
  if all(old[k0]==v for k0,v in rec.items())and old['log']==sha(folder/(z+'.log')):return old
 folder.mkdir(exist_ok=True,parents=True)
 part=n<int(y['frames'])
 if part:
  f=folder/(z+'.bin');f.write_bytes(prefix(path.read_bytes(),n));path=f
 a0=run([theapp,'-b',path,'--SEIDecodedPictureHash=1'],folder,z,pin)
 t=(folder/(z+'.log')).read_text()
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',t)==mt(k)[:n],(h,k,t[-337:])
 if u:
  tag='mode='+('27'if h=='FD2'else members[h,]['id'])+' identity='+members[key,]['sps'];assert tag in t,(tag,t[:630])
 if part:path.unlink()
 rr=dict(**rec,**a0,log=sha(folder/(z+'.log')));put(stamp,rr);return rr
def testnative():
 oldv=rd(X/'native/X7/LB/enc.cmd')
 code=members['T9',]
 def one(cfg):
  here=root/'native'/cfg;parent=p/'e10-st1/tests/native'/cfg/'Current'
  ref0=rd(parent/'ok.json');n=ref0['n'];y=parent/'enc.yuv';assert sha(y)==ref0['recon']
  args=rd(X/f'native/X7/{cfg}/enc.cmd')[3:];args[0]=str(enc)
  args=[s.replace(str(X/'plus/HHI'),str(proj))for s in args]
  assert sha(args[args.index('-i')+1])==ref0['source']
  memo=here/'encoder.json'
  if memo.is_file()and rd(memo)['app']==sha(enc):rec=rd(memo)
  else:
   r0=run(args,here,'enc',0);rec=dict(app=sha(enc),cpu=r0['cpu'],stream=sha(here/'v.bin'));put(memo,rec)
  tag='mode='+code['id']+' identity='+code['sps']
  assert tag in(here/'enc.log').read_text()and sha(here/'rec.yuv')==ref0['recon']
  def check(st,app,bs,skip):
   run([app,'-b',bs,'--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1','-o',st+'.yuv'],here,st,0)
   msg=(here/(st+'.log')).read_text()
   assert msg.count('(OK)')==n-skip and tag in msg
   assert (here/(st+'.yuv')).read_bytes()==y.read_bytes()[skip*128*128*3:]
  check('dec',dec,'v.bin',0)
  if cfg=='LB':check('analyser',rel/'DecoderAnalyserApp','v.bin',0)
  else:
   parts=nal((here/'v.bin').read_bytes());where=[j for j,z in enumerate(parts)if typ(z[1])==17]
   assert len(where)==2
   (here/'cra.bin').write_bytes(b''.join(h+t for h,t in parts[where[-1]:]));check('cra',dec,'cra.bin',32)
  log('native',cfg,n);return dict(id='T9',cfg=cfg,mode=code['id'],sps=code['sps'],frames=n,qp=37,bits=count((here/'v.bin').read_bytes()),ref_bits=ref0['bits'],decoder=appid(dec),recon=ref0['recon'],extra='analyser'if cfg=='LB'else'CRA+32',**rec)
 write(tables/'native.csv',[one('LB'),one('RA')])
def checks():
 from store0 import pilots
 deck=[(r['short'],k,3)for r in plans for k in pilots]
 deck+=[(h,k,0)for h in ('C','T9','Full-T9')for k in extra]
 deck+=[(h,k,0)for h in ('C','T9','Full-T9','T7')for k in windows if source0[k,]['window']=='hold']
 deck+=[('T9',k,0)for k in windows if source0[k,]['window']=='main'][:1]
 def lane(i):
  out=[]
  for u,k,n in deck[i::4]:
   out.append(verify(u,k,root/'verify'/k,u,2*i+2,n))
   if len(out)%32==0:log('checked',i,len(out))
  return out
 with cf.ThreadPoolExecutor(4)as th:r=sum(th.map(lane,range(4)),[])
 write(tables/'decode.csv',r)
def guard():
 res=verify('Current',next(iter(windows)),root/'guard','Current',0,3)
 raw=prefix(files(next(iter(windows)))[0].read_bytes(),3);z=root/'guard';(z/'current.bin').write_bytes(raw)
 run([dec,'-b',z/'current.bin','--SEIDecodedPictureHash=1'],z,'fallback',0)
 assert (z/'fallback.log').read_text().count('(OK)')==3
 rv=subprocess.run([baseapp,'-b',bit(next(iter(windows)),'T9')],cwd=z,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert rv.returncode!=0 and b'E10 model mismatch'in rv.stdout
 put(tables/'guard.json',dict(current=True,old_reject=True,decoder=sha(dec),old=sha(baseapp)))
if __name__=='__main__':
 guard()
 with cf.ThreadPoolExecutor(2)as s:
  f=s.submit(testnative);checks();f.result()
 log('validation done')
