from data import *
import numpy as np
def measure(tags):
 p=R/'free';p.mkdir(exist_ok=True);w=[]
 for k in selected(tags):
    dest=p/(k+'.csv')
    subprocess.run([R/'freewalk',get(k),dest],check=True)
    print(k,flush=True)
    a=np.genfromtxt(dest,names=True,delimiter=',')
    w.append(a)
 z=np.hstack(w)
 for fee in (0,1,2,4):
    v=z[z['fee']==fee]
    for label,t in [('all',v),('K>=17',v[v['K0']>=17]),('K<=4',v[v['K0']<=4])]:
      x=t[t['mode']==1]
      print(fee,label,len(x),round(x['K0'].mean(),3),round(x['D0'].sum(),3),[round(float(100*x1['net'].sum()/(x1['D0']+x1['K0']*fee+x1['L0']*int(fee>0)).sum()),4) for i in range(1,6)for x1 in [t[t['mode']==i]]])
if __name__=='__main__':measure(sys.argv[1:] or ['main'])
