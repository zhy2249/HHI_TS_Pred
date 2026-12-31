from packing import *
from means import cases,ids,exp,scopes,weights,head
def grouped(var,file0):
 # Retain separate answers for the two possible truths at lag 1. Normalize to half ticks.
 all0=dict((n,(early,m))for n,early,m in plans())
 a={}
 mode='D4y'if var=='pairAll'else'D4'
 for c,j,h in all0['D4y'][1]:
  if (c,0,h)in a and j==0:continue
  def ev(u):
   pre=var!='pairAll' and F[c]!=18
   z=all0['D4'if pre else'D4y'][1]
   return (1 if pre else 2)*z.get((c,j,(u//2 if pre and j==0 else u)),0)
  if j==0:
   k=(c,j,h//2);a[k]=(ev(h&~1),ev(h|1))if h else(ev(h),ev(h))
  else:a[c,j,h]=(ev(h),ev(h))
 a={k:y for k,y in a.items()if y!=(0,0)}
 gr=co.defaultdict(dict);raw={};wset=set()
 for (c,j,h),v in sorted(a.items()):
  gr[c,j][h]=v
  if not j and h:
   for i,w in enumerate(v):
    if w:raw[c,j,2*h+i]=w
  else:raw[c,j,h]=v[0]
  if v[0]!=v[1]:wset.add((c,j))
 control=by(loadfile(t/'members.csv'),lambda x:x['method'])
 assert set(raw).issubset(set(k for k in sparse()[0])|set((c,j,h^1)for c,j,h in sparse()[0]if j==0 and h))
 st,cls=counts0(mixbase(),raw)
 assert sum(map(lg,st))<=38
 # Use one payload struct per row. In a paired row bits 0..11 hold the full key, bits 12..27 the two signed scores.
 ids0=sorted(set(c for c,j,h in a));addr=np.zeros(1362,dtype=np.uint8);addr[ids0]=np.arange(1,len(ids0)+1)
 s0=[];s1=[];desc=bytearray();mem=[];checks=0
 for c in ids0:
  for j in range(4):
   u=gr[c,j];paired=(c,j)in wset
   if not u:desc+=bytes(5);continue
   # Reuse the identical collision search. Large pair words store the full key.
   seed,b,mask,y=findrow({t:1 if paired else w[0]for t,w in u.items()})
   seq=s1 if paired else s0;offset=len(seq)+1
   if paired:
    y=[4095]*(1<<b)
    for token,(x,z)in u.items():
     v=((token*(2*seed+1))&4095)>>(12-b)
     assert y[v]==4095 and -128<=x<128 and -128<=z<128
     y[v]=(token|((x%256)<<12)|((z%256)<<20))
   seq+=y;assert offset<2048 and b<=12
   val=(offset|(int(paired)<<11)|(b<<12)|(seed<<16)|(mask<<24))
   desc+=val.to_bytes(5,'little')
   if j==0:
    for x in sorted(u):mem.append([c,x])
 p16=np.asarray(s0,dtype='<u2');p32=np.asarray(s1,dtype='<u4')
 buf=addr.tobytes()+desc+p16.tobytes()+p32.tobytes()
 file0.write_bytes(buf)
 for c in range(1362):
  if not addr[c]:assert not any(gr[c,j]for j in range(4));continue
  for j in range(4):
   o=1362+20*(int(addr[c])-1)+j*5
   v=int.from_bytes(buf[o:o+5],'little');assert v or not gr[c,j]
   if not v:continue
   k=int(bool(v&2048));b=v>>12&15;seed=v>>16&255;mask=v>>24
   xx=labels//2 if j==0 else labels;key=xx*(2*seed+1)&4095;y=(p32 if k else p16)[(v&2047)-1+(key>>(12-b))].astype('i4')
   flag=(mask>>shade(xx))&1
   if k:
    tag=y&4095;val=(y>>(12+8*(labels&1)))&255
    ans=np.where((tag==xx)&(flag==1),(val^128)-128,0)
   else:
    ok=(((y^key)&((1<<(12-b))-1))==0)&(flag==1)
    ans=np.where(ok,((y^32768)-32768)>>(12-b),0)
   rr=np.array([raw.get((c,j,int(h)),0)for h in labels])
   assert np.array_equal(ans,rr)
   checks+=1
 assert checks==len(set((c,j)for c,j,h in a))
 return dict(variant=var,targets=len(ids0),rows=checks,routing_B=1362,mask_B=8*len(ids0),descriptor_B=12*len(ids0),n16=len(s0),n32=len(s1),words=len(a),two_choices=len(wset),slots=sum(map(lg,st)),classes=' '.join(map(str,st)),bytes=len(buf),net_B=len(buf)-480,verified=1362*4*2725,sha=sha(file0))
def go():
 stats=[];merged=[]
 y=idx(get('joint'),'case','method','reader')
 for v in ('pairFilter','pairAll'):
  sz=grouped(v,meta/(v+'.pkg'));stats.append(sz);print(v,sz)
  for k in cases:
   arr=[y[k,'D4y'if v=='pairAll'or i==0 else'D4',str(i)]for i in range(6)]
   # Same keys for projected age-1 values if the two weights do not cancel. Do not claim the unpaired mask as this version's access count.
   merged.append(dict(case=k,variant=v,**{'gain'+s:100*sum(float(a['save'+s])for a in arr)/exp(k)for s in ['508','567']},truth_swaps=sum(int(a['late'])for a in arr),regular=int(next(a['n']for a in scales if a['case']==k))))
 save('pair_hardware',stats);save('pair_points',merged)
 out=[]
 for (w,c),ks in scopes().items():
  for v in ('pairFilter','pairAll'):
   a=[u for u in merged if u['variant']==v and u['case']in ks];y0=weights(ks)
   d=dict(**head(w,c,ks),variant=v,**{s:sum(y0[u['case']]*u[s]for u in a)for s in ['gain508','gain567']},positive=sum(u['gain567']>0 for u in a),sensitive=sum(u['truth_swaps']for u in a)/sum(u['regular']for u in a))
   out.append(d)
   if w in ('main','LB7','RAC','outside'):print(v,w,c,round(d['gain567'],6),d['positive'],round(d['sensitive'],5))
 save('pair_summary',out)
if __name__=='__main__':scales=get('scales');go()
