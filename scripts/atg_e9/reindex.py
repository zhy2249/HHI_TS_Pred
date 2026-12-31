from foundation import *
import numpy as np
def encode(tag,k,n,p):
    q=r/'land2'/k
    v=np.fromfile(q/'nodes.bin','<u4').reshape(-1,64)
    assert np.all(v[:,2]==1) and np.max(v[:,0])==n
    ix=v[:,8:].copy().view('<u2')
    assert ix[:,74:].max()==0
    ref=np.fromfile(r/'land'/k/'nodes.bin','<u4').reshape(-1,64)
    check=ref[ref[:,2]==1]
    assert np.array_equal(check[:,:8],v[:,:8])
    assert np.array_equal(check[:,8:24],v[:,8:24])
    codes=[]
    for j in range(n):
        nodes=v[v[:,0]==j+1]
        at=ix[v[:,0]==j+1]
        nn=(p/f'{j}.view').stat().st_size//88
        table=np.fromfile(p/f'{j}.ev',dtype='<u2').reshape(-1,4)[:,0]
        table=table[table<1362];assert len(table)==nn
        indices=np.where(v[:,0]==j+1)[0]
        # Store one reference record per spatial node, no system path or inaccessible suffix.
        pos=np.searchsorted(nodes[:,1],np.arange(nn),side='right')-1
        code=np.where(pos<0,0,indices[0]+pos+1)
        codes.append(np.array([code,table],dtype=np.uint32).T)
    pack=np.vstack(codes)
    with (q/'index.u32').open('wb')as f:pack.tofile(f)
    print(k,len(ix),len(pack),flush=True)
if __name__=='__main__':
    for sc,k,n,p in cases():
        if sc in ('fit','stability','transfer','main'):encode(sc,k,n,p)

