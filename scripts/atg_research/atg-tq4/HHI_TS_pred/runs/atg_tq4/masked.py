from profile import *
features={
'K':lambda x:x[:,13],
'Q':lambda x:x[:,17],
'density':lambda x:16*x[:,13]/(x[:,12]+1),
'ACsize':lambda x:x[:,17]-np.abs(x[:,22]),
'log':lambda x:x[:,12],
}
def run1(k):
 x,z=data(k);ref,opt,o=matrix(x);b=o[:,0]
 print(k,len(b),int(cat[k]['bits']))
 results=[]
 for name,func in features.items():
    a=func(x)
    for tau in [2,4,8,16,32]:
       low=opt(a<tau);high=opt(a>=tau)
       for m in (1,2,3):
          free=100*np.maximum(0,b-o[:,m]).sum()/int(cat[k]['bits'])
          for direct in [True,False]:
             f,p=(low,high)if direct else(high,low)
             val=np.minimum(f[:,0],p[:,m])
             paid=np.minimum(f[:,0],1+np.minimum(p[:,0],p[:,m]))
             if val.max()>1.e8:continue
             results.append(dict(case=k,feature=name,tau=tau,above=direct,mode=m,free=free,derived=100*(b-val).sum()/int(cat[k]['bits']),explicit=100*(b-paid).sum()/int(cat[k]['bits'])))
 return results
if __name__=='__main__':
 rows=sum([run1(k)for k in keys],[]);save(R/'masked.csv',rows)
 for label in ('derived','explicit'):
    groups={}
    for z in rows:groups.setdefault((z['feature'],z['tau'],z['above'],z['mode']),[]).append(z[label])
    out=[(np.mean(a),k,np.round(a,3)) for k,a in groups.items()if len(a)==4]
    print(label,sorted(out,reverse=True)[:5])
