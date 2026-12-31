from core import *
info=rd(meta/'inputs.json')
def one(k,pin):
 t=info[k];source=Path(t['file']);base=root/'traces'/k;app=root/'bin/Observer'
 assert sha(source)==t['sha256']
 trial=dict(key=k,role=t['role'],src=t['sha256'],binary=sha(app),schema=sha(proj/'source/Lib/CommonLib/N1Engine.inl'))
 ok=base/'ok.json'
 data=base/'n1.dat'
 if ok.exists():
  old=rd(ok); assert old['trial']==trial and old['digest']==sha(data);return
 res=run([app,'-b',source,'--SEIDecodedPictureHash=1'],base,'read',pin)
 hits=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(base/'read.log').read_text(errors='replace'))
 assert hits==t['md5']and data.stat().st_size>0,(k,len(hits))
 with data.open('rb')as fp:os.fsync(fp.fileno())
 put(ok,dict(trial=trial,digest=sha(data),length=data.stat().st_size,md5=len(hits),**res))
 with data.open('rb')as fp:os.posix_fadvise(fp.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 log('ok',k,len(hits),data.stat().st_size,res['kib'])
if __name__=='__main__':
 tasks=[k for role in sys.argv[1:]for k,t in info.items()if t['role']==role]
 assert tasks
 with cf.ThreadPoolExecutor(2)as pool:
  def lane(i):
   for k in tasks[i::2]:one(k,2+4*i)
  list(pool.map(lane,[0,1]))
 log('finished',len(tasks))
