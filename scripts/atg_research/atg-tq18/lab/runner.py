"""TQ18: small paired test driver, invoking the project's canonical command builder."""
from pathlib import Path as P
from types import SimpleNamespace
import re,sys,os,time,csv,struct,json,hashlib,subprocess,statistics as stat,threading,queue
from concurrent.futures import ThreadPoolExecutor,as_completed
from functools import lru_cache
root=P(__file__).resolve().parents[1];repo=root/'HHI'
sys.path.insert(0,str(repo/'scripts'))
import batch_test as bt
out=root/'run'
titles=['RaceHorsesC','FourPeople'];Q=[22,27,32,37];cores=[0,2,4,6,8,10,1,3,5,7,9,11]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for a in iter(lambda:f.read(1<<20),b''):h.update(a)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def put(p,a):
 q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(a,indent=1,ensure_ascii=False)+'\n');q.replace(p)
def write(p,t):
 with p.open('w')as f:w=csv.DictWriter(f,fieldnames=list(t[0]),lineterminator='\n');w.writeheader();w.writerows(t)
def read(p):return list(csv.DictReader(p.open()))
def typ(u):
 h=u[0];return ((h>>7)<<4)+(h&8)+(h>>1&3)+((u[1]&2)<<1 if h&1 else 0)
def nal(data):
 a=re.split(b'(\x00\x00\x00?\x01)',data);assert not a[0]
 return [(a[j-1],a[j])for j in range(2,len(a),2)]
def count(data):return sum(8*(len(a)+len(b))for a,b in nal(data)if typ(b) not in (5,6))
def conv(x):return struct.unpack('>d',bytes.fromhex(x.zfill(16)))[0]
def encframes(log):
 p=re.compile(r'^POC\s+(\d+)\s+LId:\s*\d+ TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[ET\s+(-?\d+)\s*\].*?\[MD5:([\w,]+)\]',re.M)
 return [dict(order=i,poc=int(pc),temporal=int(t),nal=nt,frame=ft,qp=int(q),bits=int(b),y=conv(y),u=conv(u),v=conv(v),reported_ET=int(et),md5=m)for i,(pc,t,nt,ft,q,b,y,u,v,et,m)in enumerate(p.findall(log))]
def stamp():return time.strftime('%F %T')
def exe(mode,key):return root/'apps'/mode/(key+'App')
@lru_cache(None)
def source(cfg,seq):
 f=repo/bt._PRESET_CFGS[cfg+'_HIGH'];p=repo/'cfg/per-sequence'/(seq+'.cfg')
 val=lambda x:re.search('^'+x+r'\s*:\s*(\S+)',p.read_text(),re.M)[1]
 w=int(val('SourceWidth'));h=int(val('SourceHeight'));fps=int(val('FrameRate'))
 y=P.home()/'videos'/('classC'if seq==titles[0]else'classE')/val('InputFile')
 n={'AI':4,'LB':32,'RA':33}[cfg];ts=8 if cfg=='AI'else 1
 start={'AI':[64,192],'LB':[32,96],'RA':[128,320]}[cfg][titles.index(seq)]
 size=w*h*3//2;assert val('InputBitDepth')=='8' and val('InputChromaFormat')=='420'
 with y.open('rb')as fd:
  fd.seek(size*start);a=fd.read(size*ts*n)
 assert len(a)==size*n*ts
 return dict(cfg=cfg,seq=seq,file=str(y),video=hashlib.sha256(a).hexdigest(),param=str(f),config=sha(f),seqcfg=str(p),sc=sha(p),n=n,ts=ts,start=start,w=w,h=h,fps=fps)
def makejob(mode,cfg,seq,q,core):
 d=out/mode/f'{cfg}_{seq}_q{q}';u=source(cfg,seq)
 enc=exe(mode,'Encoder');dec=exe(mode,'Decoder')
 extra=['-fs',str(u['start']),'--TemporalSubsampleRatio='+str(u['ts']),'--PrintHexPSNR=1','--SEIDecodedPictureHash=1']
 cmd=bt._encode_command(SimpleNamespace(encoder=enc,cfgs=[u['param']],sequence_cfg=u['seqcfg'],input_path=u['file'],bitstream='stream.bin',recon='enc.yuv',write_recon=True,frames=u['n']*u['ts'],extra_args=extra,qp=q))
 return d,dict(**u,mode=mode,qp=q,core=core,enc=sha(enc),dec=sha(dec),cmd=cmd,decode=[str(dec),'-b','stream.bin','-o','dec.yuv','--OutputBitDepth=10'])
def run(cmd,core,path,log):
 env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
 start=time.time()
 with open(path/log,'wb') as f, open(path/(log+'.stderr'),'wb') as errorfile:
  proc=subprocess.Popen(['taskset','-c',str(core),*cmd],cwd=path,env=env,stdout=f,stderr=errorfile)
  put(path/(log+'.pid.json'),dict(pid=proc.pid,started=start))
  pid,status,u=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
  meta=dict(status=proc.returncode,wall=time.time()-start,cpu=u.ru_utime+u.ru_stime,peak=u.ru_maxrss)
  errorfile.flush()
  diagnostic=(path/(log+'.stderr')).read_bytes()
  if diagnostic:
   f.write(b'\n'+diagnostic)
   f.flush()
  put(path/(log+'.time.json'),meta)
  if proc.returncode:raise RuntimeError((path,log,meta,(path/log).read_text(errors='replace')[-490:]))
 return meta
def verify(d,u):
 s=(d/'enc.log').read_text(errors='replace');x=encframes(s);n=u['n']
 assert 'Total Time:' in s and 'SignPred:4'in s and 'DQ:1'in s and 'TS_FIXED_PREDICTOR=current'in s,d
 assert len(x)==n and sorted(j['poc']for j in x)==list(range(n)),(d,len(x))
 if u['cfg']=='AI': assert all(j['frame']=='I' for j in x)
 elif u['cfg']=='LB':assert [j['poc'] for j in x if j['frame']=='I']==[0]
 else:assert x[1]['poc']==32
 b=(d/'stream.bin').read_bytes();bits=count(b);assert bits==sum(j['bits']for j in x)
 enc=load(d/'enc.log.time.json');dec=load(d/'dec.log.time.json')
 v=(d/'dec.log').read_text(errors='replace')
 hits=re.findall(r'^POC\s*(\d+) .*?\[MD5:([\w,]+),\(OK\)\]',v,re.M)
 assert len(hits)==n and {int(pc):z for pc,z in hits}=={j['poc']:j['md5']for j in x},d
 if u['mode'] not in ['Current','off']:
  for log in [s,v]:assert 'TQ18-'+u['mode'] in log
 assert (d/'dec.yuv').stat().st_size==(d/'enc.yuv').stat().st_size==u['w']*u['h']*3*n
 rh=sha(d/'dec.yuv');assert rh==sha(d/'enc.yuv')
 write(d/'frames.csv',x)
 result=dict(mode=u['mode'],cfg=u['cfg'],seq=u['seq'],qp=u['qp'],n=n,bits=bits,bytes=len(b),kbps=bits*u['fps']/u['ts']/n/1000,
  **{k:stat.mean(j[k]for j in x)for k in 'yuv'},cpu=enc['cpu'],app=float(re.search(r'Total Time:\s*([\d.]+)',s)[1]),wall=enc['wall'],decCpu=dec['cpu'],rss=enc['peak'],stream=sha(d/'stream.bin'),recon=rh,md5=n,log=sha(d/'enc.log'),decoded=sha(d/'dec.log'),plan=sha(d/'plan.json'),points=sha(d/'frames.csv'))
 put(d/'ok.json',result)
 for f in ['enc.yuv','dec.yuv']:(d/f).unlink()
 return result
def point(m,c,t,q,core):
 d,u=makejob(m,c,t,q,core);d.mkdir(exist_ok=True,parents=True)
 if (d/'plan.json').exists():assert load(d/'plan.json')==u,d
 else:put(d/'plan.json',u)
 if (d/'ok.json').exists():
  z=load(d/'ok.json')
  for k,p in [('stream','stream.bin'),('log','enc.log'),('decoded','dec.log'),('plan','plan.json'),('points','frames.csv')]:assert sha(d/p)==z[k],d
  return z
 print(stamp(),'start',m,d.name,core,flush=True)
 for cmd,nm in [('cmd','enc.log'),('decode','dec.log')]:
  if (d/(nm+'.time.json')).exists()and load(d/(nm+'.time.json'))['status']==0:continue
  if (d/nm).exists():raise RuntimeError('Prior incomplete task '+str(d))
  run(u[cmd],core,d,nm)
 x=verify(d,u);print(stamp(),'ok',m,d.name,round(x['cpu'],2),flush=True);return x
def hub(modes,cfg):
 tasks=[(m,cfg,t,q,cores[j*2+l]) for j,q in enumerate(Q)for l,t in enumerate(titles)for m in modes]
 print('matrix',len(tasks),flush=True)
 def lane(t):return [point(*task)for task in tasks if task[-1]==t]
 with ThreadPoolExecutor(8)as pool:
  for f in as_completed([pool.submit(lane,c) for c in cores[:8]]):
   try:f.result()
   except Exception as ex:print(stamp(),'FAIL',ex,flush=True)
if __name__=='__main__':hub(sys.argv[2:],sys.argv[1])
