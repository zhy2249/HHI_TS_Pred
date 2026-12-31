from replacement import *
def shade(u):return (u^(u>>4)^(u>>8))&15
def findrow(edges):
 lo=max(lg(len(edges)),max(abs(v).bit_length()-3 for v in edges.values()))
 for b in range(lo,13):
  for seed in range(256):
   slot=1<<(12-b)
   a=[(k*(2*seed+1))&4095 for k in edges]
   if len({x//slot for x in a})!=len(edges):continue
   table=[0]*(1<<b);mask=0
   for x,(h,w) in zip(a,edges.items()):
    code=((w<<(12-b))|(x&(slot-1)))&65535
    assert code!=0
    table[x//slot]=code;mask|=1<<shade(h)
   return seed,b,mask,table
 raise AssertionError()
def pack(name,early,m):
 ids=sorted(set(k[0]for k in m));assert len(ids)<256
 pack=[];entries=[];g=co.defaultdict(dict)
 for (c,j,h),v in m.items():g[c,j][h]=v
 # Empty row has offset-plus-one = 0.
 for c in ids:
  for j in range(4):
   edge=g[c,j]
   if not edge:entries.append((0,0,0,0));continue
   key,b,mask,row=findrow(edge)
   entries.append((len(pack)+1,b,key,mask));pack+=row
 words=np.asarray(pack,dtype='<u2')
 route=np.zeros(1362,dtype='u1')
 route[ids]=np.arange(1,len(ids)+1)
 desc=bytearray()
 for offset,b,key,mask in entries:
  assert offset<4096 and b<16
  desc+=int(offset|(b<<12)|(key<<16)|(mask<<24)).to_bytes(5,'little')
 obj=route.tobytes()+desc+words.tobytes()
 if name in ('D0','D1','D2','D4','L1','L2','C0','C1','front','full'):
  (meta/(name+'.pkg')).write_bytes(obj)
 # Exhaustive inverse over all possible c, lag, history labels.
 N=0;z=np.frombuffer(obj[:1362],dtype='u1');K=len(ids)
 data=np.frombuffer(obj[1362+20*K:],dtype='<u2')
 for c in range(1362):
  if not z[c]:assert c not in ids;continue
  for j in range(4):
   pos=1362+20*(int(z[c])-1)+j*5
   offset=int.from_bytes(obj[pos:pos+5],'little')
   off=(offset&4095)-1;b=(offset>>12)&15;seed=(offset>>16)&255;mask=offset>>24
   if off<0:assert not g[c,j];continue
   xs=labels//2 if j==0 and early else labels
   hashed=(xs*(2*seed+1))&4095
   y=data[off+(hashed>>(12-b))].astype(np.int32)
   keymask=(1<<(12-b))-1
   ok=(((y^hashed)&keymask)==0)&(((mask>>shade(xs))&1)==1)
   ans=np.where(ok,((y^32768)-32768)>>(12-b),0)
   ref=np.zeros(2726,dtype='i4')
   for u,v in g[c,j].items():ref[u]=v
   assert np.array_equal(ans,ref[xs]),(name,c,j);N+=1
 return dict(method=name,active=K,rows=N,records=len(m),entries=len(pack),values_B=len(pack)*2,route_B=1362,control_B=12*K,filter_B=8*K,bytes=len(obj),bytes_no_mask=len(obj)-8*K,net_B=len(obj)-480,integrated_B=len(obj)-480+13312,largest=max([b for _,b,_,_ in entries]or[0]),verified_keys=1362*4*2725,sha=hashlib.sha256(obj).hexdigest())
if __name__=='__main__':
 z=[]
 for n,pre,items in plans():
  r=pack(n,pre,items)
  if not items:continue
  print(n,r['records'],r['entries'],r['bytes'],r['net_B'],flush=True)
  z.append(r)
 save('packing',z)
