from base import *
ob=root/'bin/Observe';build0=X/'HHI/build/vscode-r/source'
inputs=rd(X/'metadata/inputs.json')
windows={q['case']:q for q in fd('main_cases')+fd('hold_cases')}
catalog0=idx(fd('points')+fd('hold_detail'),'case','id')
def files(k):
 q=windows[k]
 if 'role'in q:
  ev=S/'traces'/k/'events.dat';f=Path(inputs[k]['file']);md=inputs[k]['md5'];label='main'
 else:
  ev=p/'e10-n1v5/hold'/k/'events.dat'
  if not ev.is_file():ev=S/'traces'/k/'events.dat'
  folder=Path.home()/'.codex/worktrees'
  if q['cfg']=='RA':
   y=folder/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
   y=y/rd(y/'ok.json')['attempt'];f=y/'stream.bin'
  else:
   y=folder/('atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data' if q['seq']=='BasketballDrill' else 'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data')/k
   f=y/'input.bin'
  lg=y/'encode.log'
  if not lg.is_file():lg=y/'encoder.log'
  assert sha(lg)==q['log']
  md=re.findall(r'\[MD5:([\w,]+)\]',lg.read_text());label='hold'
 assert f.is_file()and len(md)==int(q['frames'])
 return f,ev,md,label
def build():
 src=X/'holdout/compile';dest=root/'work/compile';dest.mkdir(exist_ok=True,parents=True)
 s=(src/'E10Models.inl').read_text()
 s='uint8_t sfKey[82];\n'+s
 for j,a0 in enumerate(ad):
  a1='('+a0+')'
  t0=['weights['+str(j)+']['+a0+']','(x)','(x)']
  if j in ai:s=replace(s,t0[0],f'weights[{j}][sfKey[{j}]=uint8_t({a0})]')
 s=replace(s,'unsigned v=coeff[i][x&31];','if(i<32)sfKey[20+i]=uint8_t(x);\n  unsigned v=coeff[i][x&31];')
 s=replace(s,'unsigned v = joint[table][addr & 31];','if(table<30)sfKey[52+table]=uint8_t(addr);\n  unsigned v = joint[table][addr & 31];')
 put(dest/'E10Models.inl',s);objects=[]
 for code,area in [('Contexts','CommonLib'),('BinDecoder','DecoderLib'),('VLCReader','DecoderLib')]:
  args=sum((shlex.split(v.split(' = ')[1])for v in (build0/'Lib'/area/'CMakeFiles'/(area+'.dir')/'flags.make').read_text().splitlines()if v.startswith('CXX_')),[])
  txt=(src/(code+'.cpp')).read_text()
  if code=='BinDecoder':
   txt=replace(txt,'  extern int fd2raw;','  extern int fd2raw; extern uint8_t sfKey[82];\n  if(ctxId<10)std::fill_n(sfKey,82,uint8_t(255));')
   txt=replace(txt,'  path.advance(ctxId,raw,val2,bin);','''  if(ctxId<10){
   static FILE*sf=fopen("sf.dat","wb");
   if(!sf||fwrite(sfKey,1,82,sf)!=82||path.slot>=0)std::abort();
  }
  path.advance(ctxId,raw,val2,bin);''')
  f=dest/(code+'.cpp');put(f,txt);o=f.with_suffix('.o')
  subprocess.run(['g++','-I'+str(dest),'-I'+str(lib/area),*args,'-c',f,'-o',o],check=True);objects.append(str(o))
 dr=build0/'App/DecoderApp'
 args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());j=args.index('-o');args[j+1]=str(ob);args[j:j]=objects
 subprocess.run(args,cwd=dr,check=True)
def observe(k,pin):
 src,ev,md,label=files(k)
 q=windows[k];parent=catalog0[k,'N1.1-C']
 u=root/'work'/k;f=u/'sf.dat';r=u/'banks.dat';stamp=u/'safe.json'
 assert sha(src)==q['source']==parent['source'] and sha(ev)==rd(ev.parent/'ok.json')['digest']
 if stamp.exists():
  old=rd(stamp);assert old['observer']==sha(ob)and old['addr']==sha(f)and old['banks']==sha(r if label!='main'else X/'work'/k/'banks.dat');return old
 run([ob,'-b',src,'--SEIDecodedPictureHash=1'],u,'observe',pin)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(u/'observe.log').read_text())==md
 z=np.fromfile(r,'<u2').reshape(-1,7)
 if label=='main':
  dst=X/'work'/k/'banks.dat';zz=np.fromfile(dst,'<u2').reshape(-1,7)
  assert z.shape==zz.shape and all(np.array_equal(z[:,j],zz[:,j])for j in (0,1,2,3,4,6))
  r.unlink();r=dst
 a0=np.fromfile(f,'u1').reshape(-1,82)
 mask=(z[:,0]%2048)<10
 assert np.sum(mask)==len(a0) and np.all(z[mask,6]==255)
 for start,stop in [(0,20),(20,36),(36,52),(52,82)]:
  t=a0[:,start:stop];assert np.all((t<64).all(axis=1)|(t==255).all(axis=1))
 assert (a0[:,20:36]<64).all()and (a0[:,52:]<64).all()
 out=dict(window=label,case=k,cfg=parent['cfg'],seq=parent['seq'],qp=parent['qp'],frames=len(md),regular=len(z),split=len(a0),inter=int(np.sum(a0[:,0]<64)),long=int(np.sum(a0[:,36]<64)),observer=sha(ob),addr=sha(f),banks=sha(r),source=sha(src),trace=sha(ev))
 put(stamp,out);log(label,k,len(a0));return out
def path0(k):return (X if 'role'in windows[k] else root)/'work'/k/'banks.dat'
if __name__=='__main__':
 if not ob.exists():build()
 def lane(i):return [observe(k,i*2)for k in list(windows)[i::3]]
 with cf.ThreadPoolExecutor(3)as pool:q=sum(pool.map(lane,range(3)),[])
 write(tables/'capture.csv',q)
