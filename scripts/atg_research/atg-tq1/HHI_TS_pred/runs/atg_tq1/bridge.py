"""Nearest two parity flips in the four-state DQ. Check scope, support and qIdx geometry."""
import numpy as np
OFF=((1,0),(0,1),(2,0),(0,2),(1,1))
def test(z,y,b,tap,M,E,step,pool,charge,caseid,v,ptr):
    lvl=charge-1; st=z[:,33]
    assert np.all(st<4)
    # Check every observed continuation whose old charge determines parity.
    check=np.flatnonzero(pool&(b-charge>=8)&(lvl<7))
    nxt=lambda s,a: ((s&1)<<1)^((s>>1)^(a&1))
    assert np.all(st[check+1]==nxt(st[check],lvl[check]))
    out=[]
    # The second edited position is 2 scan steps after the first.
    p=np.flatnonzero(pool&(step>=4)&(lvl<=2)&(b-charge>=8))
    p=p[b[p+1]-charge[p+1]>=8]
    q=p+2
    p=p[(np.abs(lvl[q]-lvl[p])==1)&(lvl[q]<=2)&(b[q]-charge[q]>=8*(step[q]-1)+2)]
    if not len(p): return out
    q=p+2; h=step[q]-1
    assert np.all((step[q+h]==1)&(b[q+h]>=10)&(step[p]-step[q]==2))
    assert np.all(st[p+1]^nxt(st[p],lvl[q])==1)
    assert np.all(st[q+1]==nxt(st[q]^2,lvl[p]))
    u=np.minimum(lvl[p],lvl[q]);dm=lvl[q]-lvl[p];de=dm*u
    dist2=(2-(1-u)*(st[p]&1))**2+(2-(1-u)*(st[q]&1))**2+y[p+1]
    assert np.all((dist2>=2)&(dist2<=9))
    # Context tests against all common suffixes. First test 0 and then 1 if a future tap exists.
    any_diff=np.zeros(len(p),bool); fixed=np.zeros(len(p),bool)
    geometric=np.ones(len(p),bool)
    def col(i,k):
        dx=z[i,34]-z[k,34];dy=z[i,35]-z[k,35]
        return ((dx>=0)&(dy>=0)&(dx+dy>0)&(dx+dy<=2)).astype('i4')
    sig=lambda x: np.minimum((x+1)//2,5)
    for t in range(1,int(h.max())+1):
        a=np.flatnonzero(h>=t);k=q[a]+t
        base=M[k].copy();excess=E[k].copy();free=np.zeros(len(k),bool)
        for d in range(1,t):
            l=k-d
            for m,(dx,dy) in enumerate(OFF):
                sub=(z[l,34]-z[k,34]==dx)&(z[l,35]-z[k,35]==dy)
                free|=sub; w=tap[k[sub],m]
                assert np.all(np.minimum(w,7)==lvl[l[sub]])
                base[sub]-=w;excess[sub]-=w-(w!=0)
        c=col(p[a],k)-col(q[a],k)
        mm=base+c*dm[a]; ee=excess+c*de[a]
        assert (mm>=0).all() and (ee>=0).all()
        diff=(sig(base)!=sig(mm))|(free&(sig(base+1)!=sig(mm+1)))|(np.minimum(excess,6)!=np.minimum(ee,6))
        hit=(sig(M[k])!=sig(M[k]+c*dm[a]))|((y[k]!=0)&(np.minimum(E[k],6)!=np.minimum(E[k]+c*de[a],6)))
        assert np.all(~hit|diff)
        any_diff[a]|=diff;fixed[a]|=hit;geometric[a]&=c==0
    # External stencils. Restrict to 4 x 4 CGs for a full-TU certificate.
    four=(v[p,0]>=3)&(v[p,1]>=3)
    yx=z[:,34:36]-1
    assert np.all(yx[p[four]]//4==yx[q[four]]//4)
    assert np.all(((ptr[p[four]]-1)%16+1)==step[p[four]])
    outer=np.zeros(len(p),bool)
    for src,other in [(p,q),(q,p)]:
        for dx,dy in OFF:
            xy=yx[src]-np.array([dx,dy])
            outside=(xy>=0).all(axis=1)&(xy//4!=yx[src]//4).any(axis=1)
            diff=yx[other]-xy
            same=(diff>=0).all(axis=1)&(diff.sum(axis=1)>=1)&(diff.sum(axis=1)<=2)
            outer|=outside&~same
    assert np.all(~geometric|~any_diff)
    dc=ptr[q]==step[q]
    assert np.all(~dc|~four|~outer)
    for typ in (0,1):
        for label,where in [('1',h==1),('2-4',(h>=2)&(h<=4)),('5+',h>=5)]:
            f=where&(u==typ)
            if not f.any():continue
            def N(t):return int((f&t).sum())
            out.append(dict(**caseid,pair=['01','12'][typ],h=label,n=f.sum(),mid_nz=N(y[p+1]>0),
                     index_sq=dist2[f].sum(),same=N(~any_diff),geometric=N(geometric),fixed_same=N(~fixed),
                     group4=N(four),same4=N(four&~any_diff),outer_diff=N(four&~any_diff&outer),
                     cert=N(four&~any_diff&~outer),dc_cert=N(four&~any_diff&~outer&dc),
                     non_dc_cert=N(four&~any_diff&~outer&~dc),geom_cert=N(four&geometric&~outer)))
    return out
