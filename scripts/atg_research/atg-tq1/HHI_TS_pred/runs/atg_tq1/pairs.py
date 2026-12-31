"""Count all 0/2 and 1/3 magnitude swaps inside the remaining regular group.
Joint / single probes include only the mode and base Sig / greater context offsets."""
import numpy as np
OFF=((1,0),(0,1),(2,0),(0,2),(1,1))
def test(z,y,budget,taps,M,E,step,pool,charge,caseid):
    # position indices are consecutive from any eligible p to the last available explicit site
    out=[]; delta=charge-1
    ok=np.flatnonzero(pool & (step>=3) & (delta<=3))
    # per observed site k find previous tap owners d positions earlier, within suffix only.
    # If k >= q+1, fixed history before query k is the observed stencil minus contributions of q+1...k-1.
    def col(i,k):
        dx=z[i,34]-z[k,34];dy=z[i,35]-z[k,35]
        return np.where((dx>=0)&(dy>=0)&(dx+dy>0)&(dx+dy<=2),1,0)
    for gap in range(1,15):
        ii=ok[step[ok]>=gap+2]
        for j in range(gap):
            ix=ii+j
            ii=ii[budget[ix]-charge[ix]>=8]
        qq=ii+gap; h=step[qq]-1
        p=ii[(np.abs(delta[qq]-delta[ii])==2)&(delta[qq]<=3)&(budget[qq]-charge[qq]>=8*h+2)]
        if not len(p):continue
        q=p+gap; h=step[q]-1
        assert np.all((step[q]==step[p]-gap)&(step[q+h]==1)&(budget[q+h]>=10))
        dm=delta[q]-delta[p]; de=dm+(delta[q]==0).astype(int)-(delta[p]==0).astype(int)
        assert np.all(np.abs(dm)==2)
        dis=np.zeros((3,len(p)),int); geom=np.zeros(len(p),int)
        last=np.zeros(len(p),int); actual=np.zeros(len(p),int)
        for t in range(1, int(h.max())+1):
            a=np.flatnonzero(h>=t); k=q[a]+t
            assert np.all(step[k]==h[a]-t+1)
            base=M[k].copy(); excess=E[k].copy()
            for d in range(1,t):
                l=k-d
                for m,(dx,dy) in enumerate(OFF):
                    v=(z[l,34]-z[k,34]==dx)&(z[l,35]-z[k,35]==dy)
                    w=taps[k[v],m]
                    assert np.all(np.minimum(w,7)==delta[l[v]])
                    base[v]-=w;excess[v]-=w-(w!=0)
            P=col(p[a],k); Q=col(q[a],k)
            assert np.all(base>=0) and np.all(excess>=0)
            geom[a]+=P!=Q
            for j,c in enumerate((P,-Q,P-Q)):
                mm=base+c*dm[a]; ee=excess+c*de[a]
                assert (mm>=0).all() and (ee>=0).all()
                differs=(np.minimum(base,9)!=np.minimum(mm,9))|(np.minimum(excess,6)!=np.minimum(ee,6))
                dis[j,a]+=differs
                if j==2:
                    hit=(np.minimum(M[k],9)!=np.minimum(M[k]+c*dm[a],9))|((y[k]!=0)&(np.minimum(E[k],6)!=np.minimum(E[k]+c*de[a],6)))
                    assert not np.any(hit&~differs)
                    actual[a]+=hit
                    last[a[differs]]=t
        for typ in [0,1]:
            sub=np.minimum(delta[p],delta[q])==typ
            for depth in ['1','2-4','5+']:
                mask=sub&({'1':h==1,'2-4':(h>=2)&(h<=4),'5+':h>=5}[depth])
                if not np.any(mask):continue
                A,B,C=dis[:,mask]>0; G=geom[mask]==0
                assert np.all(~G|~C)
                assert not np.any(C&~(A|B))
                stats=dict(n=mask.sum(),visible1=A.sum(),visible2=B.sum(),dual=(A&B).sum(),same=(~C).sum(),
                  geometrical=G.sum(),cancel=(A&B&~C).sum(),sat_cancel=(A&B&~C&~G).sum(),
                  fixed_same=(actual[mask]==0).sum(),only_fixed=((actual[mask]==0)&C).sum(),
                  max2=(last[mask]<=2).sum(),within2=((last[mask]<=2)&C).sum(),
                  late=(last[mask]>2).sum())
                out.append(dict(**caseid,pair=['02','13'][typ],gap=gap,h=depth,**stats))
    return out
