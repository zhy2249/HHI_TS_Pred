from planes import *
def rzero(v,d):return np.sign(v)*((np.abs(v)+(d//2))//d)
def unit(z):
 ids=z['i'];h=z['h'];G=z['dot'];d=z['d'];R=z['r'];H=z['norm'];K=h[:,7];L=h[:,6]
 N=h[:,3]*h[:,4];n=N[ids]
 norm=H.clip(min=1)
 def fit(r):
    H=np.bincount(ids,r*r).astype('i8')
    G=np.bincount(ids,r*d).astype('i8')
    c=rzero(G*64,H.clip(min=1)).clip(-128,128)
    return rzero(c[ids]*r,256)
 q=np.arange(len(ids))-np.repeat(np.cumsum(N)-N,N)
 y=q//h[ids,3];x=q%h[ids,3]
 def sumup(a):return np.bincount(ids,a).astype('i8')[ids]
 mean_d=rzero(sumup(d),4*n)
 mean_r=rzero(sumup(R),n)
 yield 'pass',d*0
 yield 'DC',mean_d
 yield 'align',rzero(d,4)
 yield 'signed',fit(np.sign(R))
 yield 'ac',fit(R-mean_r)
 yield 'R',fit(R)
 yield 'R8',rzero(rzero(G*8,norm).clip(-16,16)[ids]*R,32)
 # r normalizer with integer nearest power of two, no variable division
 s=np.floor(np.log2(norm)).astype('i8');pow2=1<<s
 p=pow2*(1+(2*norm>=3*pow2))
 yield 'P',rzero(rzero(G*64,p).clip(-128,128)[ids]*R,256)
 yield 'DC+R',mean_d+fit(R-mean_r)
 # Low-budget two-zone or alternating prototypes, independent of R.
 top=(2*y<h[ids,4]);left=(2*x<h[ids,3])
 yield 'halves',np.where(L[ids]==0,mean_d,rzero(np.where(top,sumup(d*top),sumup(d*(~top))),2*n))
 yield 'left',np.where(L[ids]==0,mean_d,rzero(np.where(left,sumup(d*left),sumup(d*(~left))),2*n))
 yield 'slopeY',fit(2*y+1-h[ids,4])
 yield 'dcSlopeY',mean_d+np.where(L[ids]==0,0,fit(2*y+1-h[ids,4]))
 yield 'dcSlopeX',mean_d+np.where(L[ids]==0,0,fit(2*x+1-h[ids,3]))
 for label,op in [('shrink',-1),('expand',1)]:
    yield label,rzero(d*op,8)
def utility(k):
 z=rawbank(k);err=z['target']-z['v'];v=z['v'];ids=z['i']
 arr={}
 for key,adj in unit(z):
    p=np.clip(v+adj,0,1023)-v;arr[key]=np.bincount(ids,p*(2*err-p)*z['w'])
 arr.update(dict(np.load(F/f'utility_{k}.npz')))
 x=t(k);L=x['L'];K=x['K']
 res={}
 for tag,keep in [('L0',L<=0),('L1',L==1),('L3',L<=3),('L01',L<2),('K1',K==1),('K12',K<3),('Occ',x['neighbours']<2),('K34',(K>=3)&(K<=4)),('L7',L<8),('K32',K*32<x['n'])]:
    for name,values in arr.items():
        res[tag,name]=values[keep].sum()
 np.savez(F/f'ctrl_{k}.npz',**arr)
 return res
if __name__=='__main__':
 data=[utility(k)for k in dev]
 tab=[]
 for item in data[0]:
    s=[d[item] for d in data]
    tab.append(dict(part=item[0],rule=item[1],mean=st.mean(s),**dict(zip(dev,s))))
 write(F/'ctrl.csv',tab)
 for t0 in dict.fromkeys(r['part']for r in tab):
    rows=sorted([r for r in tab if r['part']==t0 and r['rule']in ('s','b','p','R','R8','P','DC','halves','slopeY','left','dcSlopeY','dcSlopeX','signed','nz','DC+R')],key=lambda r:-r['mean'])
    print(t0,' '.join(x['rule']+':%.4f'%x['mean']for x in rows[:7]))
