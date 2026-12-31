from compare import *
current=db(read('identity'),'group','case')
def work(arg):
 g,k,n=arg;folder=root/'work'/str(g)/k;exe=E/'bin'/f'R0_{g}'/'DecoderApp'
 src=folder/f'joined_{n}.bin';h=sha(src);orig=current[str(g),k];q=prior(g,n,k)
 assert h==q['digest']and sha(exe)==audit[g]
 stem=n+'_decode';f=folder/(stem+'.yuv');mark=folder/(stem+'.ok');lg=folder/(stem+'.log')
 if mark.exists():
  r=rd(mark)
  assert r['stream']==h and r['app']==audit[g] and sha(lg)==r['log']
  return r
 runv=run([exe,'-b',src,'-o',f,'--OutputBitDepth=10','--SEIDecodedPictureHash=1','--UpscaledOutput=2'],folder,stem)
 msg=lg.read_text()
 assert ('identity=0x%04X'%int(q['code'],16))in msg
 hits=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',msg)
 assert hits==cases[k]['md5']and len(hits)==int(cat[k]['frames'])
 raw=sha(f);assert raw==orig['original_recon']==st['ref',k]['rec']
 y=dict(group=g,scope=n,case=k,cfg=q['cfg'],seq=q['title'],qp=q['qp'],stream=h,app=audit[g],md5=len(hits),recon=raw,anchor=st['ref',k]['rec'],status=runv['status'],peak_kib=runv['kib'],log=sha(lg))
 put(mark,y);f.unlink()
 log('verified',g,n,k,runv['kib'])
 return y
if __name__=='__main__':
 jobs=[(g,k,n)for k in cat for g in (1,2,3)for n in ('ALL','SIX')]
 # Each case has its own scratch path. Ensure unique paths for both scopes.
 with cf.ThreadPoolExecutor(4)as pool:result=list(pool.map(work,jobs))
 write(tables/'decode.csv',result);os.sync()
 print('passed',len(result),sum(v['md5']for v in result))

