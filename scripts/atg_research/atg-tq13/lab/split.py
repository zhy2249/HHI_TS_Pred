from wide import *
def tests(b):
 a=[]
 for name,h in b.tags.items():
  for r in np.unique(h):
   for mode in range(1,9):
    for switch in range(2):
     z=np.where(h==r,mode,0)
     # switch=1 allow classic plus explicitly signaled branch in the requested set
     valid=(b.F==z)|((b.F==0)&(switch>0))
     qscore=b.max(np.where(valid,b.g-switch*(h==r),-1e15))
     a.append(dict(i=b.i,tag=name,code=r,f=mode,explicit=switch,absent=int(sum(qscore<-1e10)),value=b.pc(np.maximum(qscore,-100)),pos=b.pc(np.maximum(0,qscore))))
 return a
if __name__=='__main__':
 t=[tests(WBank(i))for i in range(4)];write('single',sum(t,[]))
 for switch in [0,1]:
  for m in [[1,2,3,4],[5,6,7,8]]:
   z=[v for v in zip(*t)if v[0]['explicit']==switch and v[0]['f']in m and not any(r['absent']for r in v)]
   if not z:continue
   for v in sorted(z,key=lambda v:-np.mean([r['value']for r in v]))[:4]:
    print(switch,v[0]['tag'],v[0]['code'],v[0]['f'],np.round([w['value']for w in v],4))
