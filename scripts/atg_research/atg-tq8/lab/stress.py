from phase8 import *
def run(k):
 d=sample(k);p=['base','pair','g0_8'];rows=[]
 for tilt in [-14.,-8.,-4.,-2.,2.,4.,8.,14.]:
    v,n=evaluate(d,2,p,1.,15,tilt,unilateral=True)
    rows+=summarize(k,d,2,p,v,n,bits(k),1.,15,tilt)[1:-1]
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(4)as pool:rows=sum(pool.map(run,main()),[])
 write('stress',rows)
 for c in [-14,-8,-4,-2,2,4,8,14]:
    a=[x['eff']for x in rows if x['label']=='pair'and x['tilt']==c];print(c,np.round(a,4),round(np.mean(a),5))
