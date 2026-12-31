from scale import *
def terms(t):
 trials=[]
 for i,(a,b) in enumerate([(9,8),(7,8),(5,4),(3,4)]):
  for g in [0,64]:
   p=model(5,'Y0',a,b*4)
   for h in p.values():h['prec']=g
   z=2*i+int(g!=0)
   trials.append(series(f'J{z}N5',5,2300+z,p))
 return trials
if __name__=='__main__':report('J5',replay(terms(5),'J5',False,2))

