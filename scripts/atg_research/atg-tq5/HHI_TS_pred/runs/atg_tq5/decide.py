from recombine import *
def policyvals(x):
 non=x['q']!=0;u=non*3-1;out={'support':u}
 for s in ['raw','w1','j3']:
    g=x['g'+s];v=x['s'+s]
    mask=np.where(non,g>=320,v>=128)
    out[s]=u+mask*(2-non.astype(int))
    out[s+'n']=u+(non&(g>=320))
    out[s+'z']=u+2*((~non)&(v>=128))
 return out
def probe(k):
 x=full(k);v=policyvals(x)
 signal=np.stack(list(v.values()))*x['d'][None,:]
 delta=synthesis(k,signal.clip(-32767,32767))
 return measure(k,delta,list(v.keys()))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:rows=[z for a in pool.map(probe,dev)for z in a]
 write(V/'policy.csv',rows)
 for name in dict.fromkeys(z['method'] for z in rows):
    a=[v['eq']for v in rows if v['method']==name]
    print(name,*[round(v,4)for v in a],round(st.mean(a),5))
