from gate import *
def report(k):
 x=candidates(k);ref,opt,o=matrix(x)
 rows=x[x[:,11]==-1]
 q=rows[:,6];m=rows[:,8];u=rows[:,17];n=rows[:,4]*rows[:,5];l=rows[:,9]
 w=rows[:,15]/np.exp2((q-3.)/3.-2)
 vals=(o[:,0,None]-o[:,[1,2,3,4]])
 for mask,name in [(rows[:,1]==0,'first'),(rows[:,1]>0,'later'),(m==1,'one'),(m>1,'many'),(u==m,'small'),(u>m,'big')]:
    print(name,mask.sum(),np.round(vals[mask].sum(0),1),np.median(w[mask]).round(2)if mask.any()else '')
 for b in np.unique(w.round(2)):
    z=w.round(2)==b;print(b,z.sum(),np.round(vals[z].sum(0),1),int(np.median(q[z])))
if __name__=='__main__':
 for k in keys:print(k);report(k)
