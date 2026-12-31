from data import *
import numpy as np
def choices():
    keys=list(selected(['main','hold']))
    for k,z in cat.items():
        if z['scope']=='dev32' and z['title']in ('BQMall','Johnny') and int(z['qp'])in [22,37]:keys.append(k)
    return keys
def one(q):
    path=R/'direction';path.mkdir(exist_ok=True)
    f=path/(q+'.csv')
    subprocess.run([R/'nl',get(q),f],check=True)
    return np.genfromtxt(f,names=True,delimiter=',')
def row(k,x):
    def S(c):return x[c].sum()
    return dict(case=k,n=len(x),zero=int(S('erased')),forced=int(S('forced')),new1=int(S('pred1')),new5=int(S('pred5')),
       max_diag=np.max(x['destroy']),max_gap=max(x['sgap']),proxy=S('den'),
       Phi=S('initial_final'),PhiLoss=int((x['initial_final']< -1e-8).sum()),
       pred1=-100*(2*S('A1')-S('B1'))/S('den'),pred5=-100*(2*S('A5')-S('B5'))/S('den'),
       int1=-100*S('C1')/S('den'),int5=-100*S('C5')/S('den'),beta5=S('A5')/S('B5'),zero_frac=S('E5')/S('den'))
if __name__=='__main__':
 keys=choices();print(len(keys),flush=True)
 plan=dict(method="zero AC subspace Huber-DCT with beta=1/8, normalized threshold sqrt(2/3); fixed 1 and 5 steps",keys=keys,fit=keys[:4],same_titles=keys[4:8],other_titles=keys[8:],hash=sha(R/'nonlinear.cpp'))
 p=R/'orientation.json'
 if p.exists():assert json.loads(p.read_text())==plan
 else:p.write_text(json.dumps(plan,indent=2))
 groups=[]
 for k in keys:
    x=one(k);z=row(k,x);print(k,len(x),*[round(z[c],5)for c in ('pred1','pred5','int1','int5','beta5')],flush=True)
    groups.append(x)
 save(R/'nonlinear.csv',[row(k,x)for k,x in zip(keys,groups)])
 for label,key in [('dev',groups[:4]),('same',groups[4:8]),('other',groups[8:]),('check',groups[4:])]:
    print(row(label,np.hstack(key)),flush=True)
