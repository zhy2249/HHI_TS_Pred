from data import *
import numpy as np
t=R/'trial';t.mkdir(exist_ok=True)
def main(tags):
  a=[]
  for k in selected(tags):
    f=t/(k+'.csv')
    subprocess.run([R/'path',get(k),f],check=True)
    z=np.genfromtxt(f,delimiter=',',names=True)
    a.append(z)
  z=np.hstack(a)
  K=z['K']
  print('rows',len(z)//8,'coeffs',int(K.sum()/8),'sgn',int(z['sgn'].sum()/8))
  for m in [0,1]:
    print('price',m)
    for name,ind in [('1-4',K<5),('5-8',(K>=5)&(K<9)),('9-16',(K>=9)&(K<17)),('17-32',(K>=17)&(K<=32)),('33+',K>32),('17+',K>=17)]:
      y=z[ind&(z['mult']==m)]
      if not len(y):continue
      print(name,len(y)//4,int(y['K'].sum()/4),'baseline D',round(y['base'].mean(),4),'gains/K x1k',[(i,round(w['nom'].sum()/w['K'].sum()*1e3,3),int(w['win'].sum()))for i in (1,2,3)for w in [y[y['mode']==i]]])
if __name__=='__main__':main(sys.argv[1:] or ['main'])
