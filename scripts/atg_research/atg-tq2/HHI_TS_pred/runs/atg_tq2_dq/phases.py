from data import *
import numpy as np
def profiles(groups):
    t=R/'shapes';t.mkdir(exist_ok=True)
    for k in selected(groups):
        path=t/(k+'.csv')
        if not path.exists():subprocess.run([R/'shapes-bin',get(k),path],check=True)
        yield k,np.genfromtxt(path,names=True,delimiter=',')
if __name__=='__main__':
    z=np.hstack([a for k,a in profiles(['main'])])
    for j in [1,2,3]:
        print('index',j)
        y=z[z['k']==j]; print('n',len(y),'error',np.mean(y['err']))
        for b in ('left','right','loss0','opp','neigh','ctx','gap','kleft','kright','meanT'):
            x=np.minimum(y[b],6)
            print(b,' '.join(f"{int(g)}:{y[x==g]['err'].mean():.3f}/{(x==g).sum()}"for g in np.unique(x)if (x==g).sum()>=100))
