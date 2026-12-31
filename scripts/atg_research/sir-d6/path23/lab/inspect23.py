from twentythree import *
def compare(save=True):
 x=tab23('scalar');y=tab23('cross_select')
 assert len(x)==50 and len({(q['i'],q['width'])for q in x})==50
 key={('16','42'),('8','30')}
 for q in x:
  z,=[r for r in y if r['base']=='0'and r['period']==r['pack']==r['mean']=='1'and r['width']==q['width']and(r['width'],r['id'])in key and r['i']==q['i']]
  assert q['digest']==z['digest']and z['adapt']==q['feedback'],(q,z)
  assert q['n']==next(v['active']for v in tab23('mom_select')if v['i']==q['i'])
 out=[];bounds=[]
 for width,entry in [(16,42),(8,30)]:
  a=[r for r in x if int(r['width'])==width]
  total=lambda k:sum(int(r[k])for r in a)
  worst=max(float(r['stability'])for r in a)
  data=(work23/f'core{entry}P.bin.pulse').read_bytes()
  assert len(data)==width*3*47
  for j in range(47):
   z=data[j*3*width:(j+1)*3*width]
   u=z[width:2*width]
   counts=[int(k>=128) if width==16 else int(h>=4)for h,k in enumerate(u)]
   vals=[(k&127)if width==16 else k for k in u]
   assert max(vals)<=127
   bound=sum((6*s)**2/(1+(32764 if h else 32512)/32768)for s,h in zip(vals,counts))*355/(1<<29)
   bounds.append(dict(width=width,slot=j,task=j if j<37 else j+2,fast=width-sum(counts),slow=sum(counts),nz=sum(v>0 for v in vals),gain=max(vals),stability=bound))
  top=max(v['stability']for v in bounds if v['width']==width);assert worst<=top+1.e-9
  row=dict(width=width,active=total('n'),stateclip=total('stateclip'),readclip=total('readclip'),paired=total('adjacent'),rate=total('adjacent')*100./total('n'),seen=worst,bound=top,object=int(a[0]['object']),feedback=int(a[0]['feedback']),live=2*47*width)
  out.append(row);print(row)
 ex=tab23('example');assert len(ex)==16
 const=lambda k:int(ex[0][k])
 dot=const('dc')*8192
 for q in ex:
  v=lambda k:int(q[k])
  lim=lambda x: min(max(x,-32768),32767)
  assert v('input')==(v('gain')*v('value')+8)//16
  assert v('weight')==lim(v('prior')+v('state'))
  assert v('after')==lim((v('decay')*v('state')+16384)//32768+(v('input')*v('err')+128)//256)
  dot+=v('input')*v('weight')
 assert dot==const('inner')
 step=max(-4096,min(4096,(dot+128)//256+const('fine')));assert step==const('step')
 r0=const('base');p=512 if r0==512 else 2*r0+1
 val=((step*355+8)//16)*((p*(1024-p)+8)//16)
 n=(abs(val)+(1<<22))>>23
 r=(512 if not n else 255+(n+1)//2 if val>0 else 256-(n+1)//2)if r0==512 else min(511,max(0,r0+((val+(1<<23))>>24)))
 assert r==const('row')and const('err')==1024*const('y')-(512 if r==512 else 2*r+1)
 for key,tab in [('state',out),('bounds',bounds)]:
  if save:save23(key,tab)
  else:assert tab23(key)==[{k:str(v)for k,v in q.items()}for q in tab]
if __name__=='__main__':compare()
