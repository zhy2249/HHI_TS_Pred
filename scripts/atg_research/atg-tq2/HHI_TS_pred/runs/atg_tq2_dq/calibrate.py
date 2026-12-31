from project import *
def design(z):
    y=z[z['u']==1]
    b=y['block'].astype(int)
    n=np.bincount(b)
    mean=lambda t:np.bincount(b,weights=t)[b]/n[b]
    sign=(y['k']==1).astype(float);first=(y['j']==y['high']).astype(float)
    assert not np.any(sign*first)
    Y=y['err'];d=abs(y['about']);k=1/y['bitscale']
    H=sign-mean(sign);E=first-mean(first)
    X=np.column_stack([np.ones(len(Y)),sign,first,H,E])
    return X*d[:,None],Y,k
def fit():
    X,Y,k=[np.concatenate(v,axis=0)for v in zip(*(design(z)for _,z in profiles(['main'])))]
    Z={}
    for label,ids in [('common',[0]),('level',[0,1]),('local',[0,1,2]),('phase',[3]),('entrance',[4]),('balance',[3,4]),('hybrid',[0,3,4])]:
        u=X[:,ids];g=(u*k[:,None]).T@u;r=(u*k[:,None]).T@Y
        p=np.linalg.solve(g,r)
        fixed=np.zeros(5,int);fixed[ids]=np.rint(p*128).astype(int)
        Z[label]=fixed.tolist()
        print(label,np.round(p,6),Z[label],round(float(r@p),3))
    return Z
def freeze():
    z=fit();plan=dict(scale=128,fitted=[*selected(['main'])],validation=[*selected(['hold'])]+[*selected(['unseen32'])],rules=z)
    plan['coefficients']='absolute emitted level 1 only, all scan locations incl DC, no zero creation, ties prefer higher scan index, same syntax; signed reconstruction follows original sign'
    h=R/'weights.h'
    s='#pragma once\nnamespace shift {\ninline constexpr int co[][5]={{0,0,0,0,0},\n'+',\n'.join('{'+','.join(map(str,a))+'}' for a in z.values())+'};\n}\n'
    if h.exists():assert h.read_text()==s
    else:h.write_text(s)
    plan['hash']=sha(h)
    j=R/'freeze.json';s=json.dumps(plan,indent=2)
    if j.exists():assert j.read_text()==s
    else:j.write_text(s)
    print(sha(j))
if __name__=='__main__':freeze()
