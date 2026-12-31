from surroundings import *
def actions(k):
 x=f6(k);z=x['q']!=0;sig=x['sraw'];m=x['M'];o=x['O']
 i=x['idx'];j=x['j'];h=x['head'];b=x['start'];w=h[i,3];p=np.arange(len(i))-b[i];diag=p%w+p//w
 a,r,t,nn=cells2(k);prior=a['prior'];after=a['after'];tail=a['pastlast']==0
 cost0=np.where(z,2,-1)
 # Encode only an action for zero levels. The nonzero rule is held fixed.
 def assign(condition):return np.where(condition&(~z),1,cost0)
 reg=sig>=0
 ps=prior>0
 low=diag<2;near=diag<5
 seq=prior>1
 y={'F5':cost0,'F3':assign(sig>=128),'explicit':assign(reg),'sym8':assign(a['near8']>=2),'inverse':assign(after>0),
 'tail':assign(tail),'band':assign(tail&near),'cg':assign(a['active']==1),
 'Opos':assign(reg&(o>0)),'O2':assign(reg&(o>1)),'M2':assign(reg&(m>1)),'context':assign(reg&((m>0)|low)),'ctx2':assign(reg&((m>=2)|low)),
 'prior':assign(ps),'priortail':assign(ps&tail),'priorcg':assign(ps&(a['active']>0)),'occ2':assign(seq),'pureLF':assign(low),'DC+prior':assign(ps|low),
 'joint':assign((reg&(o>=1))|(low&tail)),'rawOr':assign(reg&((o>=1)|(sig>=128))),'rawAnd':assign(reg&((o>=1)&(sig>=128))),
 'main':assign(reg&((m>=2)|(diag<3)))}
 return y
def run(k):
 y=actions(k);x=f6(k)
 mats=np.stack(list(y.values()))
 sig=synthesis(k,np.clip(mats*x['d'][None,:],-32767,32767))
 out=measure(k,sig,list(y.keys()))
 for i,a in enumerate(out):
    a['labelled']=int((mats[i]==1).sum());a['gain_vs_f5']=a['eq']-out[0]['eq'];a['gain_vs_f3']=a['eq']-out[1]['eq']
    a['eq_current']=a['eq']*load(wdir(k,3)/'meta.json')['bits']/bits(k)
 canonical=[v for v in csvread(V/'local.csv')if v['key']==k]
 for j,z in enumerate(('F2','F1')):
    o=next(v for v in canonical if v['method']==z)
    assert int(o['dSSE'])==out[j]['deltaSSE']and abs(float(o['vs_g3_eq_pct'])-out[j]['eq'])<1.e-10
 print(k,'checked',flush=True);return out
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:res=[z for a in pool.map(run,dev)for z in a]
 write(F/'dev_cost.csv',res)
 for s in dict.fromkeys(z['method']for z in res):
    rows=[z for z in res if z['method']==s]
    print(s,round(st.mean(q['eq']for q in rows),5),*[round(q['gain_vs_f5'],4)for q in rows],sum(q['labelled']for q in rows))
