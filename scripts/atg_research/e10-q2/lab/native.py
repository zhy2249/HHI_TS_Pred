from price import *
from functools import lru_cache
from streams import nal,typ,prefix,count
rel=proj/'bin/release';dec=rel/'DecoderApp';enc=rel/'EncoderApp'
anchor=p/'e10-ma1/bin/Current/DecoderApp';previous=B/'HHI/bin/release/DecoderApp'
record=idx(get('points'),'name','case');tab=idx(get('modes'),'name')
def stream0(name,k):return origin0(k)[0]if name=='Current'else dest(name,k)
@lru_cache(None)
def appid(path0):return sha(path0)
@lru_cache(None)
def md(k):return origin0(k)[1]
def verify(u,k,folder,stem,cpu,n=0,save=False):
 h='Current'if u=='Internal'else 'R-F'if u=='Previous'else real(u)
 app=anchor if u=='Current'else previous if u=='Previous'else dec
 p0=cases[k];n=n or int(p0['frames']);digest=p0['source']if h=='Current'else record[h,k]['digest']
 path0=stream0(h,k);assert sha(path0)==digest
 base=dict(name=u,case=k,cfg=p0['cfg'],seq=p0['seq'],qp=p0['qp'],frames=n,app=appid(app),stream=digest,core=cpu)
 folder.mkdir(parents=True,exist_ok=True);mark=folder/(stem+'.ok')
 if mark.exists():
  x=rd(mark)
  if all(x[q]==v for q,v in base.items())and x['log']==sha(folder/(stem+'.log')):return x
 cut=n<int(p0['frames'])
 if cut:
  f=folder/(stem+'.bin');f.write_bytes(prefix(path0.read_bytes(),n));path0=f
 args=[app,'-b',path0,'--SEIDecodedPictureHash=1']
 yuv=folder/(stem+'.yuv')
 if save:args+=['--OutputBitDepth=10','--UpscaledOutput=2','-o',yuv]
 r=run(args,folder,stem,cpu)
 dest=folder/(stem+'.log');msg=dest.read_text()
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',msg)==md(k)[:n],(k,u,msg[-321:])
 if h!='Current':
  sp=tab[h,]['sps'];assert 'identity='+sp in msg,(k,u,sp,msg[:378])
  if u!='Previous':assert 'mode='+tab[h,]['id']+' identity='in msg
  
 if h=='Current':assert 'identity=0xBE'not in msg
 if cut:path0.unlink()
 recon=''
 if save:
  recon=sha(yuv);yuv.unlink()
  assert recon==rd(Y.parent/'e10-mixed/HHI_TS_pred/runs/e10_mixed/verify/ref'/k/'complete.json')['rec']
 t=dict(**base,log=sha(dest),recon=recon,**r)
 # Commit only completed and hash-checked decoder calls.
 for ext in ('.log','.time'):
  with (folder/(stem+ext)).open('rb')as fp:os.fsync(fp.fileno())
 put(mark,t)
 with mark.open('rb')as fp:os.fsync(fp.fileno())
 fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 return t
def encoder(u):
 if u=='S-F':return enc
 dr=root/'variants'/u;dr.mkdir(parents=True,exist_ok=True);app=dr/'EncoderApp'
 if app.is_file()and (dr/'ID').exists()and (dr/'ID').read_text()==sha(enc):return app
 def compile0(area,stem):
  z=area.split('/')[-1]
  flags=proj/'build/vscode-r/source'/area/'CMakeFiles'/(z+'.dir')/'flags.make'
  cmd=sum([shlex.split(t.split(' = ')[1]) for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
  file=proj/'source'/area/(stem+'.cpp');o=dr/(stem+'.o')
  subprocess.run(['g++',*cmd,'-DJVET_BJUT_NJ3_MODE='+tab[u,]['id'],'-c',file,'-o',o],check=True)
  return str(o)
 a=compile0('App/EncoderApp','encmain');b=compile0('Lib/EncoderLib','EncLib')
 cwd=proj/'build/vscode-r/source/App/EncoderApp';args=shlex.split((cwd/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 args[args.index('CMakeFiles/EncoderApp.dir/encmain.cpp.o')]=a
 j=args.index('-o');args[j+1]=str(app);args.insert(j,b);subprocess.run(args,cwd=cwd,check=True)
 put(dr/'ID',sha(enc));os.sync();return app
def encode(u,c,pin):
 app=encoder(u);tag='mode='+tab[u,]['id']+' identity='+tab[u,]['sps']
 d=root/'native'/u/c;r=p/'e10-st1/tests/native'/c/'Current'
 f=rd(r/'ok.json');n=f['n']
 a=rd(Y/'native'/c/'enc.cmd')[3:];a[0]=str(app)
 a=[t.replace(str(Y/'HHI'),str(proj)) for t in a];assert sha(a[a.index('-i')+1])==f['source']
 if not(d/'enc.json').exists()or rd(d/'enc.json')['app']!=sha(app):
  z=run(a,d,'enc',pin);put(d/'enc.json',dict(app=sha(app),cpu=z['cpu']))
 assert sha(d/'rec.yuv')==sha(r/'enc.yuv')==f['recon']and tag in(d/'enc.log').read_text()
 def test(s,ap,name,skip):
  run([ap,'-b',s,'-o',name+'.yuv','--OutputBitDepth=10','--UpscaledOutput=2','--SEIDecodedPictureHash=1'],d,name,pin)
  msg=(d/(name+'.log')).read_text();assert tag in msg and msg.count('(OK)')==n-skip
  assert (d/(name+'.yuv')).read_bytes()==(r/'enc.yuv').read_bytes()[skip*3*128*128:]
 test('v.bin',dec,'decode',0)
 if c=='LB':test('v.bin',rel/'DecoderAnalyserApp','analysis',0)
 else:
  chunks=nal((d/'v.bin').read_bytes());q=[i for i,z in enumerate(chunks)if typ(z[1])==17];assert len(q)==2
  (d/'cra.bin').write_bytes(b''.join(i+j for i,j in chunks[q[-1]:]));test('cra.bin',dec,'cra',32)
 os.sync();log('native',u,c,n)
 return dict(name=u,mode=tab[u,]['id'],sps=tab[u,]['sps'],cfg=c,n=n,bits=count((d/'v.bin').read_bytes()),base=f['bits'],cpu=rd(d/'enc.json')['cpu'],encoder=sha(app),decoder=appid(dec),stream=sha(d/'v.bin'),recon=f['recon'],extra='analyser' if c=='LB' else 'CRA at 32')
def guard():
 k='LB_BQMall_s64_f32_q27';w=root/'guard'
 for u in ['Current','Previous','Internal','R-06','R-14','R-Pair','R-F','S-06','S-14','S-Pair','S-F','K-Pair','V-F','H-Pair','S-06.1','S-14.3']:
  verify(u,k,w,u,0,3)
 a=subprocess.run([previous,'-b',dest('S-F',k)],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert a.returncode and b'mismatch'in a.stdout
 put(tables/'guard.json',dict(reject_old=True,old=sha(previous),new=sha(dec),anchor=sha(anchor)))
def go():
 guard()
 pilots=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
 jobs=[(q['name'],k,3,False)for k in pilots for q in menu[1:]]
 jobs+=[(u,k,0,True)for k in pilots for u in ['S-F','K-F','V-F','S-06','S-14','R-Pair','S-Pair','K-Pair']]
 more=[(u,k,0,False)for k,r in cases.items()if k not in main for u in (['S-F','S-Pair','K-F']+(['S-06','S-14','K-Pair']if r['qp']=='32'else []))]
 def lane(i):
  out=[]
  for u,k,n,save in jobs[i::4]:
   out.append(verify(u,k,root/'check'/k,(u+'.short'if n else u),i*2,n,save))
   if len(out)%40==0:log('verified prefix',i,len(out))
  for j in range(360):
   if (tables/'points.csv').is_file():break
   if 'Traceback' in (root/'logs/price').read_text():raise RuntimeError('review replay')
   time.sleep(2)
  z=idx(get('points'),'name','case')
  record.update(z)
  for u,k,n,save in more[i::4]:
   out.append(verify(u,k,root/'check'/k,u,i*2,n,save))
   if len(out)%20==0:log('checked',i,len(out))
  return out
 def encoder1():return [encode('S-F',c,8)for c in cfgs]
 def encoder2():return [encode(u,'LB',10)for u in ['S-06','S-14','S-Pair','K-Pair','V-F','S-14.1','S-06.2']]
 with cf.ThreadPoolExecutor(4)as pool:
  a=pool.submit(encoder1);b=pool.submit(encoder2)
  v=sum(pool.map(lane,range(4)),[])
  write(tables/'decode.csv',v);z=a.result()+b.result();write(tables/'native.csv',z)
 log('verified',len(v),len(z))
if __name__=='__main__':go()
