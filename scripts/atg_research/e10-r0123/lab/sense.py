from stage import *
import zlib
cm=proj/'source/Lib/CommonLib'
dev={2,8,12,17,25,28}
names0=['split','split_type','skip','merge','index','advanced','cbf_y','cbf_c','last_x','last_y','last_tail','gt1','gt2','gt3p']
assign=[1,1,2,6,6,6,3,3,4,4,4,5,5,5]
def sense(k,idx):
 t=bvi[k];q=root/'data'/k;check=q/'ok.json';app=root/'bin/Observer'
 if check.exists():
  v=rd(check);assert v['bin']==sha(app)and v['source']==t['sha256'];return v
 assert sha(t['file'])==t['sha256']
 metric=run([app,'-b',t['file'],'--SEIDecodedPictureHash=1'],q,'observe',idx)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(q/'observe.log').read_text())==t['md5']
 raw=q/'fields.dat';sizes=[];dig=[]
 with raw.open('rb')as f:
  pop=struct.unpack('<14I',f.read(56))
  for j,count in enumerate(pop):
   block=f.read(min(8192,count)*928)
   assert len(block)==min(8192,count)*928
   dest=q/(str(j)+'.z');dest.write_bytes(zlib.compress(block,1));sizes.append(len(block)//928)
   dig.append(sha(dest))
  assert not f.read(1)
 v=dict(bin=sha(app),source=t['sha256'],case=k,cfg=t['config'],frames=t['frames'],role='dev'if int(k[:2])in dev else'train',pop=pop,sizes=sizes,digest=dig,**metric)
 put(check,v);raw.unlink();return v
if __name__=='__main__':
 assert len(rows(tables/'features.csv'))==462
 keys=list(bvi);assert len(keys)==137 and not any('Johnny' in k or'BQMall'in k for k in keys)
 def worker(i):
  for j,k in enumerate(keys[i::2]):
   r=sense(k,4+4*i)
   if not j%5:log('capture',i,j,k,sum(r['pop']),sum(r['sizes']),r['kib'])
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(worker,(0,1)))
 a=[]
 for k in keys:
  q=rd(root/'data'/k/'ok.json')
  for j in range(14):
   a.append(dict(case=k,cfg=q['cfg'],frames=q['frames'],role=q['role'],task=assign[j],bank=j,target=names0[j],events=q['pop'][j],sample=q['sizes'][j],feature_hash=q['digest'][j],source=q['source']))
 write(tables/'capture.csv',a)
 log('verified',len(keys),sum(r['events']for r in a),sum(r['sample']for r in a))
