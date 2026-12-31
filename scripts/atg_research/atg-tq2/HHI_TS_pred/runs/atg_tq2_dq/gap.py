from decisions import *
def table(k):
 a=load(k);old,C,current,free,scores=work(a,True);b=int(cat[k]['bits']);n=len(a)
 D=current[:,None]-C.min(2);d=D.max(axis=1)
 # Test an explicitly charged selector, fixed or conditional.
 print(k,'n',n,'wins',(d>1e-6).sum(),'quantiles',np.round(np.quantile(d[d>1e-6],[.1,.5,.9,.99,1]),3),'n>2',(d>2).sum(),'over2',round(np.maximum(d-2,0).sum()/b*100,5))
 for ftr,x in [('K',a['K'][:,0,0]),('pixels',a['w'][:,0,0]*a['h'][:,0,0])]:
    for j in ([1,4,8,16,32] if ftr=='K'else [16,64,256]):
      z=x>=j
      if z.sum()==0:continue
      y=d[z];g=[]
      for cut in [0,.125,.25,.5,1,2,3,4,6,8]:
        t=y>cut
        p=t.mean()
        H=-p*math.log2(p)-(1-p)*math.log2(1-p) if p>0 and p<1 else 0
        g.append((y[t].sum()-H*len(y)-sum(t)*math.log2(3))*100/b)
      print(ftr,j,len(y),round(y.mean(),3),round(max(g),4),end='; ')
    print()
if __name__=='__main__':
 for k in selected(['main']):table(k)
