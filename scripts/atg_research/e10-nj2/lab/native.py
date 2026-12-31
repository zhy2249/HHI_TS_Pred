from play import *
from functools import lru_cache
rel=proj/'bin/release';dec=rel/'DecoderApp';enc=rel/'EncoderApp';anchor=M0/'bin/Current/DecoderApp'
old=E/'bin/R1_3/DecoderApp';oldfd=X/'HHI/bin/release/DecoderApp'
record=idx(get('points'),'name','case')
@lru_cache(None)
def appid(path0):return sha(path0)
@lru_cache(None)
def md(k):return sourcepaths(k)[1]
def verify(u,k,folder,stem,cpu,n=0,save=False):
 h='R-ALL'if u in ('ER1','FD2')else u
 app={'Current':anchor,'ER1':old,'FD2':oldfd}.get(u,dec)
 p0=tests[k];n=n or int(p0['frames']);digest=p0['source']if h=='Current'else record[h,k]['digest']
 path0=bit(k,h);assert sha(path0)==digest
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
  if u not in ('ER1','FD2'):assert 'mode='+tab[h,]['id']+' identity='in msg
  elif u=='FD2':assert 'mode=18 identity=' in msg
 if cut:path0.unlink()
 recon=''
 if save:
  recon=sha(yuv);yuv.unlink()
  assert recon==rd(Y.parent/'e10-mixed/HHI_TS_pred/runs/e10_mixed/verify/ref'/k/'complete.json')['rec']
 t=dict(**base,log=sha(dest),recon=recon,**r)
 put(mark,t);return t
def encoder(u):
 if u=='M34-ALL':return enc
 dr=root/'variants'/u;dr.mkdir(parents=True,exist_ok=True);app=dr/'EncoderApp'
 if app.is_file()and (dr/'ID').exists()and (dr/'ID').read_text()==sha(enc):return app
 def compile0(area,stem):
  z=area.split('/')[-1]
  flags=proj/'build/vscode-r/source'/area/'CMakeFiles'/(z+'.dir')/'flags.make'
  cmd=sum([shlex.split(t.split(' = ')[1]) for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
  file=proj/'source'/area/(stem+'.cpp');o=dr/(stem+'.o')
  subprocess.run(['g++',*cmd,'-DJVET_BJUT_NJ2_MODE='+tab[u,]['id'],'-c',file,'-o',o],check=True)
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
def proof():
 d=root/'guard'
 for u in ['ER1','FD2','R-ALL','Pr-ALL','M34-ALL','H-ALL','PrM-ALL','M30-ALL','Private-ALL','Equal-ALL']:
  verify(u,pilots[0],d,u,0,3)
 (d/'anchor.bin').write_bytes(prefix(sourcepaths(pilots[0])[0].read_bytes(),3))
 run([dec,'-b',d/'anchor.bin','--SEIDecodedPictureHash=1'],d,'read',0)
 assert (d/'read.log').read_text().count('(OK)')==3
 proc=subprocess.run([oldfd,'-b',bit(pilots[0],'M34-ALL')],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 assert proc.returncode and b'mismatch'in proc.stdout
 put(tables/'guard.json',dict(current=True,old_reject=True,new=appid(dec),original=appid(old)))
def prefix_and_check():
 v=[(q['name'],k,3)for q in modes for k in pilots]
 v.extend((u,k,0)for k,r in tests.items()if r['window']!='main' for u in ['H-ALL','M34-ALL','M30-ALL','M32-ALL','PrM-ALL'])
 v.extend((u,k,0)for k,r in tests.items()if r['window']=='main'and int(r['qp'])==32 for u in ['H-ALL','M34-ALL','M30-ALL','PrM-ALL'])
 def lane(i):
  a=[]
  for u,k,n in v[i::4]:
   a.append(verify(u,k,root/'check'/k,u,2*i,n,not n and tests[k]['window']=='main'))
   if len(a)%60==0:log('checked',i,len(a))
  return a
 with cf.ThreadPoolExecutor(4)as pool:a=sum(pool.map(lane,range(4)),[])
 write(tables/'decode.csv',a);log('prefix+extra',len(a))
def native0():
 def one():
  return [encode(u,'LB',10) for u in ['M30-ALL','PrM-ALL','M32-ALL','Equal-ALL','Private-ALL']]
 with cf.ThreadPoolExecutor(2)as pool:
  f=pool.submit(one)
  x=[encode('M34-ALL',c,8)for c in ('LB','RA')]
  x+=f.result()
 write(tables/'native.csv',x)
if __name__=='__main__':
 proof()
 with cf.ThreadPoolExecutor(2)as t:
  f=t.submit(native0);prefix_and_check();f.result()
 log('all checked')
