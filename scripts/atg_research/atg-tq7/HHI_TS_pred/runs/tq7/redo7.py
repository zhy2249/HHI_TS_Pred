from measure7 import *
def regen(k):
 a,i,t=loadx(k);lam=.57*2.**((a[:,7]+.25)/3)
 u=load(cd(k)/'fields.json');rdo=np.load(cd(k)/'rdo.npz')
 data={}
 G=t.astype('f4');G[0]=rdo['e'];G*=np.sqrt(100/u['bits']/lam[i]).astype('f4')[None,:];G[2:]*=1/16.
 for name in modes:
    h=group(a,name)[i];xx=np.zeros((int(h.max())+1,len(t),len(t)))
    for j in np.unique(h):
        loc=np.where(h==j)[0]
        for l in range(0,len(loc),1<<18):
            m=G[:,loc[l:l+(1<<18)]]
            xx[j]+=m@m.T
    data[name]=xx
 np.savez(cd(k)/'momB.npz',**data)
def grams(ks):
 return {k:dict(np.load(cd(k)/'momB.npz'))for k in ks}
if __name__=='__main__':
 if 'pre'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(regen,learn+dev7+test))
 data=grams(learn+dev7+test)
 for mode in modes:
    for name,ix in solvers().items():
        for goal in (0,.5,1):
            if not (mode=='split'or name=='all')or goal==1:continue
            w=solve(data,mode,ix,goal)
            t=np.array([val(d[mode],w)for d in data.values()])
            dv=np.mean(t[len(learn):-2],0)
            print(mode,name,goal,*[round(z,4)for z in (*dv,*t[len(learn):,0])])
