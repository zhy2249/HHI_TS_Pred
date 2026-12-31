from data import *
import numpy as np
def stages(keys):
    t=R/'lifts';t.mkdir(exist_ok=True)
    for k in keys:
        dst=t/(k+'.csv')
        if not dst.exists():subprocess.run([R/'lifts-bin',get(k),dst],check=True)
        yield k,np.genfromtxt(dst,delimiter=',',names=True)
def score(a,w):
    m=np.array([(a[f'm{i}']*w).sum() for i in range(4)])
    z=lambda i,j:(a[f'r{max(i,j)}{min(i,j)}']*w).sum()
    G=np.array([[z(i,j)for j in range(4)]for i in range(4)])
    s=sum(w*a['orig']);elim=sum(w*a['zero'])
    return m,G,s,elim
def run(keys):
    v=[]
    for k,a in stages(keys):
        m,G,s,elim=score(a,a['scale']);c=np.diag(G)
        print(k,len(a),'beta',np.round(m/c,4),'gainpct',np.round(m*m/(s*c)*100,4),'joint',round(float(100*m@np.linalg.solve(G,m)/s),5),flush=True)
        v.append(a)
    a=np.hstack(v)
    for t in ['all','intra','inter','sparse','dense']:
        z=a if t=='all'else a[{'intra':a['intra']>0,'inter':a['intra']==0,'sparse':a['nz']<=4,'dense':a['nz']>4}[t]]
        m,G,s,elim=score(z,z['scale']/(.57*np.exp2((z['qp']-12)/3)))
        c=np.diag(G)
        print(t,len(z),'beta',np.round(m/c,4),'gainpct',np.round(m*m/(s*c)*100,4),'joint',np.round(np.linalg.solve(G,m),3),round(float(100*m@np.linalg.solve(G,m)/s),5))
if __name__=='__main__':run(selected(['main']))
