from fields7 import *
from collections import defaultdict
import itertools
def loadx(k):
 h=[];v=[];t=[]
 for a,q,u,z,e in values(k):
    n=len(q);b=q[:,3];level=abs(b)
    h.append(a+(int((b!=0).sum()),np.count_nonzero(level>1),u))
    v.append(np.vstack([q[:,0]-q[:,1]-q[:,2],e,z]))
 a=np.array(h);cnt=a[:,3]*a[:,4];i=np.repeat(np.arange(len(a)),cnt)
 x=np.hstack(v)
 return a,i,x
def group(a,mode):
 I=a[:,8];N=a[:,3]*a[:,4];c=a[:,26];k=a[:,27];q=a[:,7]
 if mode=='split':return I
 if mode=='one':return 0*I
 if mode=='weight':return 2*I+(c*12>N)
 if mode=='three':return 3*I+(c*24>N)*1+(c*6>N)*1
 if mode=='four':return 4*I+(c*32>N)*1+(c*12>N)*1+(c*4>N)*1
 if mode=='size':return 2*I+(N>=128)
 if mode=='label':return I*2+(k>0)
 if mode=='qp':return I*2+(q>=32)
 if mode=='freq':return I*2+(a[:,6]>=16)
 raise ValueError(mode)
modes='one split weight three four size label qp freq'.split()
def pre(k):
 path=cd(k)/'mom7.npz'
 a,i,t=loadx(k);lam=.57*2.**((a[:,7]+.25)/3)
 u=load(cd(k)/'fields.json')
 if path.exists():return
 data={}
 G=t.astype('f4')*(np.sqrt(100/u['bits']/lam[i])).astype('f4')[None,:];G[2:]*=1/16.
 order=['four','size','qp','freq','label','three','weight','split','one']
 for name in order:
    h=group(a,name)[i];xx=np.zeros((int(h.max())+1,len(t),len(t)))
    for j in np.unique(h):
        loc=np.where(h==j)[0]
        for l in range(0,len(loc),1<<18):
            m=G[:,loc[l:l+(1<<18)]]
            xx[j]+=m@m.T
    data[name]=xx
 np.savez(path,**data)
 print(k,len(a),len(i),flush=True)
def grams(ks):
 return {k:dict(np.load(cd(k)/'mom7.npz'))for k in ks}
def get(m,k):
 t=m[0][k] if isinstance(m,list)else m[k]
 return t
def base(m):return np.arange(24).reshape(-1,3)[m].flatten()
def solve(dic,mode,ids,goal=.0,tau=.02):
 arr=[v[mode]for k,v in dic.items()if k in learn];M=np.zeros((max(len(z)for z in arr),26,26))
 for z in arr:M[:len(z)]+=z/len(arr)
 w=np.zeros((len(M),24));ii=np.array(ids)+2
 for n,A in enumerate(M):
    B=A[ii][:,ii];g=A[ii,0]*(1-goal)+A[ii,1]*goal
    w[n,ids]=np.linalg.solve(B+np.eye(len(B))*tau,g)
 return w
def val(M,w):
 u=w[:len(M)];return np.array([sum((2*e[2:,j]-e[2:,2:]@v)@v for e,v in zip(M,u)) for j in range(2)])
def solvers():
 return dict(raw=[0,3,6,9,12,15,18,21],scalar=[3],all=list(range(24)),r=base([6,7]),main=base([0,1,2]),compact=base([0,1,3,4,6,7]),head=base([0,1,6]),z=base([0,1,2,3,4,5]))
def report():
 data=grams(learn+dev7)
 res=[]
 for mode in modes:
    for name,ix in solvers().items():
        for goal in (0,.5,1):
            w=solve(data,mode,ix,goal)
            t=np.array([val(d[mode],w)for d in data.values()])
            tr=np.mean(t[:len(learn)],0);devs=t[len(learn):];dv=np.mean(devs,0)
            res.append(dict(version=name,group=mode,post=goal,fit=tr[0],fp=tr[1],dev=dv[0],dp=dv[1],floor=min(devs[:,0]),worst=min(devs[:,1])))
            if mode=='split'and name=='all'and goal in (0,.5,1):print('w',goal,np.round(w.reshape(2,-1,3),3))
 write('field_select.csv',res)
 for v in res:
    if v['group']=='split' and v['post']in (0,1) or v['version']=='all' and v['post']==.5:print(v['group'],v['version'],v['post'],*['%.4f'%v[k]for k in ['fit','fp','dev','dp','floor','worst']])
if __name__=='__main__':
 if 'pre'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(pre,learn+dev7))
 report()
