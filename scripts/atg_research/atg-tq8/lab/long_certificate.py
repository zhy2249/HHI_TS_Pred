import long8
from records import *
from pairs import regions,long_rows
def extract():
 long8.scan=regions()
 rows=long_rows();d={}
 for i,b in enumerate(rows):
    a,n,e=long8.groups_of(b)
    for j,x in enumerate(a):
        if j==1:x=x.astype('i4')
        d['t%d_%d'%(i,j)]=x
 print('number of scalar items',sum(d['t%d_0'%i].size for i in range(len(rows))),flush=True)
 np.savez_compressed(out/'cosine.npz',**d)
 print('bytes',(out/'cosine.npz').stat().st_size)
if __name__=='__main__':extract()
