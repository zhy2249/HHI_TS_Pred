from anchors import *
from collections import Counter
def check(k):
    val=[]
    for h,b in records(k):
        n=len(b);q,x,y=b[b[:,6]][:,[3,5,4]].T
        step=2**((int(h[5])-3)/6-1)*32/np.sqrt(n)
        k0=np.abs(q);event=(k0[1:-1]>0)&(k0[:-2]+k0[2:]==1)
        for i in np.nonzero(event)[0]+1:
            axis=1 if abs(y[i])/step < 2*k0[i]-.5 else -1
            val.append([i,axis,axis*np.sign(q[i])*(x[i]-y[i])/step,k0[i],i+1==h[6]])
    a=np.array(val)
    print(k,len(a),[(g.sum(),round(a[g,2].mean(),3))for g in [a[:,0]%3==1,a[:,1]>0,a[:,1]<0,a[:,3]==1,a[:,4]==1]])
if __name__=='__main__':
 for k in keys:check(k)
