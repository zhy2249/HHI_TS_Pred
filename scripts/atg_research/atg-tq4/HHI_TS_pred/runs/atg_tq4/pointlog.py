from profile import *
def pxy(k):
 x=np.loadtxt(R/'features'/k/'costs.csv',delimiter=',',skiprows=1)
 d=x[:,17]
 w=x[:,18]*d*d
 r=x[:,14]
 e=(x[:,15]-x[:,16])*np.sign(r)/d
 m=np.abs(r);s=x[:,13]%2
 assert np.all(np.abs(x[:,16]/d-np.sign(r)*(2*m-s))<.25)
 return x,e,w,m,s
def inspect(k):
 x,e,w,m,s=pxy(k)
 print(k,len(e),np.round(np.percentile(e,[0,2,50,98,100]),3))
 first=x[:,10]==x[:,11]; idx=x[:,11]
 for nm,z in [('role',np.where(m==1,s+first*2,np.minimum(m,4)+1)),('roleX',s+2*first+4*(m>1)),('K',np.digitize(x[:,9],[2,4,8,16,32])),('rho',np.digitize(1/w,[.21,.27,.33,.4])),('type',x[:,8]),('state',x[:,13]),('near',x[:,12]),('rank',np.digitize(idx,[1,3,6,16,64]))]:
    t=z.astype(int);b=np.bincount(t,w);a=np.bincount(t,w*e)
    print(nm,np.round(a/np.maximum(b,1.e-8),3),round(100*float((a*a/np.maximum(b,1.e-8)).sum())/int(cat[k]['bits']),3))
if __name__=='__main__':
 for k in keys:inspect(k)
