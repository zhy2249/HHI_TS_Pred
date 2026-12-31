from core import *
def extract(i):
 p=P(os.environ['D'])/'data'/points()[i-6]['case']
 assert sha(p/'tu.bin')==points()[i-6]['data_sha']
 raw=np.fromfile(p/'tu.bin','<i4');x=0;plist=[];idx=0;v=dataset(i)
 while x<len(raw):
  r=raw[x:x+26];w,h=int(r[3]),int(r[4]);N=w*h;u=raw[x+26:x+26+N*6].reshape(N,6);x+=26+N*6
  if r[12]:continue
  if not(r[11]or r[15]or r[16]):
   a,b,c,d=u[[0,w-1,-w,-1],1].astype(int)
   plist.append([b+d-a-c,c+d-a-b])
  idx+=1
 np.save(data/f'corner{i}.npy',np.array(plist,'i2')[np.argsort(np.argsort(v["ids"]))])
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(4)as ex:list(ex.map(extract,range(6,32)))
