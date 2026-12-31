from events import *
def joint(keys,final=True):
 a=[events(k,final)for k in keys];x={t:np.concatenate([q[t]for q in a])for t in a[0]};x['case']=np.concatenate([np.full(len(q['lev']),i) for i,q in enumerate(a)])
 return x
def features(x):
 l=x['lev'];st=x['st']&1;e=x['L']==x['j'];nr=(x['O']>0)*1+(x['O']>=3)
 grp=(np.minimum(l,3)-1)+3*st+6*e
 b=(x['poc']!=0)
 v={'unit':l*0,'level':np.minimum(l,4),'S':grp,'SB':grp+b*12,'density':grp+nr*12,'context':grp+x['ctx']*12,'M':grp+12*np.maximum(x['M']-x['O'],0).clip(max=3)}
 for tag in ('raw','w1','j3'):
    gt=x['g'+tag];sg=x['s'+tag];end=x['t'+tag]
    for a,label in [(gt,'gt'),(sg,'sig'),(end,'stop')]:
        v[label+tag]=grp+12*(1+a//128)
    v['both'+tag]=grp+12*(1+sg//128)+60*(gt//128)
    v['dr'+tag]=grp+12*np.sign(gt-x['graw'])+12
    v['p'+tag]=grp+b*12+24*(gt//128)
 return v
def explore(keys,final):
 x=joint(keys,final);f=features(x);y=x['delta'];w=x['weight'];N=x['case']
 rates=np.array([load(wdir(k,3)/'meta.json')['bits']for k in keys]);w=w/rates[N]*100
 def means(v,mask):
    return np.bincount(v[mask],(w*y)[mask],minlength=v.max()+1),np.bincount(v[mask],w[mask],minlength=v.max()+1)
 val=[]
 for key,v in f.items():
    e=means(v,N>=0)
    oracle=np.sum(e[0]**2/(1e-15+e[1]))/len(keys)
    z=[]
    for j in range(len(keys)):
        m=(N//2)!=(j//2)
        a,h=means(v,m);pred=(a/(h+0.1))[v]
        g=w*pred*(2*y-pred);z.append(g[N==j].sum())
    val.append(dict(feature=key,full=oracle,out=st.mean(z),**dict(zip(keys,z))))
 print('final',final)
 for r in val:print(r['feature'],' '.join('%+.4f'%t for t in list(r.values())[1:]))
 write(V/('screen_final.csv'if final else'screen_entry.csv'),val)
 for i in range(4):
    ok=N==i;l=x['lev'];u=x['st']&1;v=x['j']==x['L'];M=x['M'];O=x['O'];q=x['gj3'];g=x['graw']
    print(keys[i],*[round(float(np.average(y[m],weights=w[m])),3)if m.sum()>24 else None for z in [(l==1)&(u==0)&(~v),(l==1)&(u==1)&(~v),(l==1)&v,l>=2]for ix in range(4)for m in [ok&z&(q//128==ix)]])
if __name__=='__main__':
 for b in (False,True):explore(dev,b)
