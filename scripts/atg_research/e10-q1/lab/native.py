from paths import *
from functools import lru_cache
from streams import nal,typ,prefix,count
rel=proj/'bin/release';dec=rel/'DecoderApp';enc=rel/'EncoderApp'
anchor=p/'e10-ma1/bin/Current/DecoderApp';previous=T/'HHI/bin/release/DecoderApp'
record=idx(get('points'),'name','case');tab=idx(get('modes'),'name')
def stream0(name,k):return origin0(k)[0]if name=='Current'else dest(name,k)
@lru_cache(None)
def appid(path0):return sha(path0)
@lru_cache(None)
def md(k):return origin0(k)[1]
def verify(u,k,folder,stem,cpu,n=0,save=False):
 h='Current'if u=='Internal'else 'Full'if u=='Previous'else real(u)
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
 put(mark,t);return t
def encoder(u):
 if u=='Full':return enc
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
 put(dr/'ID',sha(enc));return app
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
 log('native',u,c,n)
 return dict(name=u,mode=tab[u,]['id'],sps=tab[u,]['sps'],cfg=c,n=n,bits=count((d/'v.bin').read_bytes()),base=f['bits'],cpu=rd(d/'enc.json')['cpu'],encoder=sha(app),decoder=appid(dec),stream=sha(d/'v.bin'),recon=f['recon'],extra='analyser' if c=='LB' else 'CRA at 32')
def guard():
 k='LB_BQMall_s64_f32_q27';w=root/'guard'
 for u in ['Current','Previous','Internal','Full','Empty','Q','N','Q06','Full-Q14','Q-Q07','N+SetB']:
  verify(u,k,w,u,0,3)
 a=subprocess.run([previous,'-b',dest('Q',k)],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert a.returncode and b'mismatch'in a.stdout
 put(tables/'guard.json',dict(reject_old=True,old=sha(previous),new=sha(dec),anchor=sha(anchor)))
def go():
 guard()
 pilots=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
 jobs=[(q['name'],k,True)for k in pilots for q in menu[1:]]
 jobs+=[(u,k,False) for k,q in cases.items()if q['window']!='main'for u in (['Q','N']+(['Full','N+SetB']if q['qp']=='32'else[]))]
 def lane(i):
  out=[]
  for u,k,save in jobs[i::4]:
   out.append(verify(u,k,root/'check'/k,u,i*2,0,save))
   if len(out)%18==0:log('checked',i,len(out))
  return out
 def encode_first():
  return [encode('Q',c,8)for c in cfgs]
 def encode_second():
  return [encode(u,'LB',10)for u in ['Full','Q14','Full-Q07','N+SetB','Empty']]
 with cf.ThreadPoolExecutor(6)as pool:
  a=pool.submit(encode_first);b=pool.submit(encode_second)
  v=sum(pool.map(lane,range(4)),[]);write(tables/'decode.csv',v)
  z=a.result()+b.result();write(tables/'native.csv',z)
 log('verified',len(v),len(z))
if __name__=='__main__':go()
