from twentynine import *
import numpy as np
def setup29():
 layout=[z for z in tab16('mixed_layout')if z['key']=='Z4']
 assert len(layout)==354
 a=np.fromfile(work16/'Z4.data','i1').reshape(-1,64)
 t=np.loadtxt(d5/'meta/teacher.txt',dtype=int)
 sign=np.fromfile(work21/'signs.data','i1').reshape(20,30)
 rules=[];l=[]
 for j,r in enumerate(layout):
  assert j==int(r['row'])
  m,s,z,k=map(int,(r['mask'],r['step'],r['zero'],r['bits']))
  assert (a[j]==a[j,np.arange(64)&m]).all()
  lo,hi=(-128,127)if k==8 else (z,z+15*s)
  assert a[j].min()>=lo and a[j].max()<=hi and ((a[j].astype(int)-lo)%s==0).all()
  sg=int(sign[tuple(t[j,:2])]);assert abs(sg)==1
  rules.append(f'{m} {s} {lo} {hi} {sg}\n')
  l.append(dict(table=j,mask=m,scale=s,lo=lo,hi=hi,sg=sg))
 put(work29/'table.txt',''.join(rules));return l
if __name__=='__main__':setup29()
