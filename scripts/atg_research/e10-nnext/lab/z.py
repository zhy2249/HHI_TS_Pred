from scale import *
def trials():
 allv=[]
 for z,(src,den,p0) in enumerate([('W0',4,256),('W1',4,256),('U0',1,256),('W0',4,64),('W1',4,64),('U0',1,64)]):
  h=model(5,src,1,den)
  for b in h.values():b['prec']=p0
  allv.append(series(f'Z{z}N5',5,1805+10*z,h))
 return allv
if __name__=='__main__':report('Z5',replay(trials(),'Z5',False,2))
