from hold32 import *
import numpy as np
def arms():
 return [(0,0,0)]+[(16,mask,0)for mask in range(1,16)]+[(w,1<<j,m)for j in range(4)for w in (2,4,8)for m in (0,2)]+[(w,1<<j,1)for j in range(4)for w in (4,16)]
def load32(k):
 return (np.fromfile(work32/(k+'_8.i16'),'<i2').astype(int).reshape(37,12)[:,8:]+16)>>5
def serialize(label,schemes,save=True):
 gains=load32('Mixed');other=load32('Direct')
 text='';data=[]
 for i,(name,layout) in enumerate(schemes):
  s=[i];assert len(layout)==37
  for j,(w,b,m)in enumerate(layout):
   k=other[j] if m==1 else gains[j]
   s+=[w,b,m,*k]
   data.append(dict(id=i,name=name,g=j,width=w,mask=b,mode=m,words=w*b.bit_count(),steps=b.bit_count(),k0=k[0],k1=k[1],k2=k[2],k3=k[3]))
  text+=' '.join(map(str,s))+'\n'
 if save:
  put(work32/(label+'.txt'),text);save32(label+'_plan',data)
 else:
  assert (work32/(label+'.txt')).read_text()==text
  assert tab32(label+'_plan')==[{k:str(y)for k,y in z.items()}for z in data]
def catalogue(save=True):
 options=arms()
 serialize('cell',[(str(i),[x]*37)for i,x in enumerate(options)],save)
if __name__=='__main__':catalogue()
