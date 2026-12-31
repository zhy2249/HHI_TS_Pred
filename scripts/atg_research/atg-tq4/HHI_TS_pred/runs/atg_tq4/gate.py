from blocks import *
def candidates(k,folder='atlas'):
 f=R/folder/k
 info=jsonfile(f/'receipt.json')
 assert sha(f/'costs.csv')==info['cost']and info['input']==cat[k]['sha256']
 x=np.loadtxt(f/'costs.csv',delimiter=',',skiprows=1)
 orig=x[x[:,11]==-1]
 assert len(orig)==len(list(blocks(k))) and np.array_equal(orig[:,0],np.arange(len(orig))+1)
 return x
def matrix(x):
 cost=x[:,14]+x[:,16]/x[:,15];n=int(x[:,0].max());M=int(x[:,11].max()+1)
 ref=cost[x[:,11]==-1]
 def opt(mask):
    z=np.full((n,M),1.e50)
    f=(x[:,11]>=0)&mask
    np.minimum.at(z,(x[f,0].astype(int)-1,x[f,11].astype(int)),cost[f])
    return z
 return ref,opt, opt(x[:,0]>0)
def calc(k,folder='atlas'):
 x=candidates(k,folder);bits=int(cat[k]['bits'])
 ref,opt,o=matrix(x);b=o[:,0]
 pp=lambda y:100*float(y.sum())/bits
 print(k,len(b),bits,'pool',round(pp(ref-b),4))
 sel=x[x[:,11]==-1]
 print('global',np.round((b[:,None]-o).sum(0)*100/bits,3),'free',np.round((b[:,None]-o).clip(0).sum(0)*100/bits,3))
 rows=[]
 for name,c in [('nz',13),('sum',17),('energy',18),('last',12)]:
    for cutoff in [1,4,8,16,32] if name=='nz' else [4,16]:
       above=opt(x[:,c]>=cutoff);off=opt(x[:,c]<cutoff)[:,0]
       for i in range(1,o.shape[1]):
          p=above[:,[0,i]].min(1)
          J=np.minimum(off,p+1)
          on=off>=p+1
          rows.append(dict(case=k,gate=name,min=cutoff,m=i,count=sum(on),selected=sum(on&(above[:,i]<above[:,0])),fee=int(sum(on)),raw=pp(b-o[:,i]),free=pp((b-o[:,i]).clip(0)),gain=pp(b-J),total=pp(ref-J)))
    if name=='nz':
      for cut in [1,4,8,16,32]:
          print(cut,np.round([v['gain']for v in rows if v['min']==cut],4))
 return rows
if __name__=='__main__':save(R/'gate.csv',sum([calc(k)for k in keys],[]))
