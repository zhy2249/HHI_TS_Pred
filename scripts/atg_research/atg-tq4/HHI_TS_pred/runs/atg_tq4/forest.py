from partition import *
# RDO proof of concept. The picture covers a padded CTU grid split by its longer side down to 16x16.
def make_table(k,x,kind):
 g={'mean':26,'lower':27,'upper':28}[kind]
 word,ids=np.unique(x[:,0],return_inverse=True)
 N=len(word)
 z=x[(x[:,11]==0)&(x[:,24]==-1)];z=z[z[:,0].argsort()]
 assert np.array_equal(z[:,0],word)
 act=acts
 J=np.full((N,len(act)),-1.e20)
 A=np.searchsorted(acts,x[:,11].astype(int))
 np.maximum.at(J,(ids,A),x[:,g])
 b=cells(x);tab=[J]
 for name in ['mass','span']:
    m=b[name]>=2
    a=np.full_like(J,-1.e20);c=np.full_like(J,-1.e20)
    np.maximum.at(a,(ids[~m],A[~m]),x[~m,g])
    np.maximum.at(c,(ids[m],A[m]),x[m,g])
    choices=[0,1,2,6]
    tab.append(np.maximum(a[:,choices,None],c[:,None,choices]).reshape(N,-1))
 gain=np.column_stack(tab)
 return z, gain
def bits(i):
 if i==0:return '0'
 if i<=6:return '11'+format(i-1,'03b')
 return '11'+format(6+int(i>=23),'03b')+format((i-7)%16,'04b')
def codes(k,z,H,restrict=None,depth=16):
 w=(int(source(k)['TQ_W'])+127)//128*128;h=(int(source(k)['TQ_H'])+127)//128*128
 choices=np.array([i for i in range(H.shape[1])if restrict is None or i in restrict])
 fee=np.array([len(bits(i))for i in choices])
 def calc(idx,l,t,W,L):
    values=H[idx].sum(0)[choices]-fee
    j=values.argmax();best=values[j]
    a=int(choices[j]);mask=np.full(len(idx),a)
    string=bits(a)
    if len(idx) and max(W,L)>depth:
       hor=W>=L;length=W if hor else L
       mid=(length//2)//depth*depth;mid=mid or depth
       f=(z[idx,2]<(l+mid))if hor else(z[idx,3]<(t+mid))
       lo=calc(idx[f],l,t,mid if hor else W,L if hor else mid)
       hi=calc(idx[~f],l+mid*hor,t+mid*(not hor),W-mid if hor else W,L if hor else L-mid)
       if lo[0]+hi[0]-2>best+1.e-10:
          best=lo[0]+hi[0]-2;mask[f]=lo[1];mask[~f]=hi[1];string='10'+lo[2]+hi[2]
    return best,mask,string
 p=calc(np.arange(len(z)),0,0,w,h)
 assert abs(p[0]-(H[np.arange(len(z)),p[1]].sum()-len(p[2])))<1.e-6
 return p
def analyse(k):
 x=capture(k,True);z,H=make_table(k,x,'mean');rows=[]
 for space,r in [('joint',None),('spatial',range(7)),('tilt',[0,1,2]),('functional',[0]+list(range(7,39)))]:
    for depth in [16,128,2048]:
       g,b,s=codes(k,z,H,r,depth)
       pct=(g-24)*100/int(cat[k]['bits'])
       rows.append(dict(case=k,style=space,stop=depth,N=len(z),gross=g+len(s),payload=len(s),g=g,pct=pct,marked=(b!=0).sum(),features=(b>=7).sum()))
       if depth==16:print(k,space,round(g,1),len(s),round(pct,4),sum(b>0),sum(b>=7))
 return rows
if __name__=='__main__':save(R/'forest.csv',sum([analyse(k)for k in keys],[]))
